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

## Status

nuni is an alpha version, so both the language and this package may change.

It is under the [MIT licence](LICENSE-MIT) or the [Apache License 2.0](LICENSE-APACHE), as you like.
