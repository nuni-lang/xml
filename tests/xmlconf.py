#!/usr/bin/env python3
"""Fetches the W3C's test suite and makes tests/xmlconf.json of it, which tests/SuiteTest.nuni reads:

    python3 tests/xmlconf.py

It is not kept in the repository, as parts of it may only be passed on as the archive they came in.

Of its cases there are those for XML 1.0, fifth edition, that are UTF-8. `expected` is the tree that expat reads, "wrong" where it finds a mistake outside of the DOCTYPE,
and null where the DOCTYPE decides, which this package goes over.

An older expat refuses names that the fifth edition allows, and then most of what is expected here would be wrong. 2.11.0 is known to be right, and CI has it from an image of Python.
"""
import glob
import hashlib
import io
import json
import os
import re
import tarfile
import tempfile
import urllib.request
from pyexpat import EXPAT_VERSION, ExpatError, ParserCreate

FROM = "https://www.w3.org/XML/Test/xmlts20130923.tar.gz"
SHA256 = "9b61db9f5dbffa545f4b8d78422167083a8568c59bd1129f94138f936cf6fc1f"
# Of what is written, so that no other expat decides unseen.
MADE = "0ef0423ec8cc671e44e76339f2efbb0367c6cdfb658e84c97de8a692ea73829f"
# It says that it is UTF-16, which says nothing once it is a `String`.
LEFT_OUT = ["eduni/errata-2e/E61.xml"]


def tests(root):
    for file in sorted(glob.glob(root + "/**/*.xml", recursive=True)):
        text = open(file, "rb").read().decode("utf8", "replace")
        for found in re.finditer(r"<TEST\s([^>]*?)>", text, re.S):
            at = {k: a or b for k, a, b in re.findall(r"""([A-Z]+)\s*=\s*(?:"([^"]*)"|'([^']*)')""", found[1])}
            if at.get("RECOMMENDATION", "XML1.0").startswith("XML1.0") and at["TYPE"] != "error" and "5" in at.get("EDITION", "5").split():
                yield at["TYPE"], os.path.normpath(os.path.join(os.path.dirname(file), at["URI"]))


def tree(data):
    """The tree as a line for each start, end, text, comment and instruction, or None if the DOCTYPE has a mistake or decides what is in it."""
    out, state = [], {"doctype": b"<!DOCTYPE" in data, "over": False, "in": False}
    parser = ParserCreate()
    parser.buffer_text = True
    parser.buffer_size = 1 << 20
    parser.specified_attributes = True
    parser.ordered_attributes = True

    def add(kind, *what):
        if state["in"]:
            return
        if kind == "T" and out and out[-1][0] == "T":
            out[-1][1] += what[0]
        else:
            out.append([kind, *what])

    parser.StartDoctypeDeclHandler = lambda *_: state.update({"in": True})
    parser.EndDoctypeDeclHandler = lambda: state.update({"in": False, "over": True})
    parser.StartElementHandler = lambda name, a: add("S", name, *a)
    parser.EndElementHandler = lambda name: add("E", name)
    parser.CharacterDataHandler = lambda t: add("T", t)
    parser.CommentHandler = lambda t: add("C", t)
    parser.ProcessingInstructionHandler = lambda n, t: add("P", n, t)
    try:
        parser.Parse(data, True)
    except ExpatError:
        return "wrong" if state["over"] or not state["doctype"] else None
    # What it says of attributes and entities changes the tree.
    if state["doctype"] and re.search(rb"<!ATTLIST|<!ENTITY|%|<!DOCTYPE[^\[>]*(SYSTEM|PUBLIC)", data):
        return None
    # Only what is in the root: this package keeps nothing around it.
    first = next(i for i, e in enumerate(out) if e[0] == "S")
    last = max(i for i, e in enumerate(out) if e[0] == "E")
    return "\n".join(" ".join(quoted(x) if i else x for i, x in enumerate(e)) for e in out[first : last + 1])


def quoted(text):
    for a, b in ("\\", "\\\\"), ("\n", "\\n"), ("\r", "\\r"), ('"', '\\"'):
        text = text.replace(a, b)
    return f'"{text}"'


def cases(root):
    for kind, path in tests(root):
        name = os.path.relpath(path, root)
        try:
            text = open(path, "rb").read()
            text.decode("utf8")
        except UnicodeDecodeError:
            continue
        expected = tree(text)
        if kind == "not-wf" and expected != "wrong":
            expected = None
        if name not in LEFT_OUT:
            yield {"name": name, "text": text.decode("utf8"), "expected": expected}


with urllib.request.urlopen(FROM, timeout=60) as answer:
    archive = answer.read()
if hashlib.sha256(archive).hexdigest() != SHA256:
    raise SystemExit(f"{FROM} is not what it was")
with tempfile.TemporaryDirectory() as scratch:
    tarfile.open(fileobj=io.BytesIO(archive)).extractall(scratch, filter="data")
    all_cases = list(cases(scratch + "/xmlconf"))
made = json.dumps(all_cases, ensure_ascii=False, separators=(",", ":")).encode("utf8")
if hashlib.sha256(made).hexdigest() != MADE:
    raise SystemExit(f"{EXPAT_VERSION} reads some of the cases differently than expat 2.11.0, so nothing was written")
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "xmlconf.json"), "wb") as out:
    out.write(made)
print(len(all_cases), "cases,", sum(c["expected"] not in ("wrong", None) for c in all_cases), "with a tree")
