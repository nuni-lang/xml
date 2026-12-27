# nuni/xml

Reads and writes [XML](https://www.w3.org/TR/xml/), as of feeds, maps and invoices, in [nuni](https://github.com/nuni-lang/nuni).

```sh
nuni add github.com/nuni-lang/xml
```

```nuni
module Main exposing (main)

import Xml


main : String
main =
    case Xml.parse "<rss><item><title>One</title></item><item><title>Two</title></item></rss>" of
        Ok rss ->
            Xml.children "item" rss
                |> List.filterMap (Xml.child "title")
                |> List.map Xml.text
                |> String.join "\n"

        Err error ->
            Xml.errorToString error
```

`Xml.elements` gives the elements of a large file one by one. What a `DOCTYPE` declares is not read: a text can fetch nothing, and cannot make
itself longer than it is.

All of it: `nuni doc Xml`.

## Where it is made

This repository is written from [`packages/xml`](https://github.com/nuni-lang/nuni/tree/master/packages/xml) of nuni, where its issues and
changes belong. nuni is an alpha version, so both may change.

It is under the [MIT licence](LICENSE-MIT) or the [Apache License 2.0](LICENSE-APACHE), as you like.
