# Third-party notices

The third-party works in what `cli/` ships, with their licenses and copyright notices. Written by
`scripts/third_party_notices.py` from the part's build: runtime dependencies only, test and build tools left out. CI fails
when this file or `third-party-licenses/` differs from the build, or a license isn't allowed by
`config/license-allowlist.json` or `cli/third-party-notices.json`. To refresh both:
`python3 -I scripts/third_party_notices.py update cli`.

| Package | Version | License | Copyright |
| --- | --- | --- | --- |
| `github.com/spf13/cobra` | v1.10.2 | Apache-2.0 | not stated |
| `github.com/spf13/pflag` | v1.0.9 | BSD-3-Clause | Copyright (c) 2012 Alex Ogier. All rights reserved.; Copyright (c) 2012 The Go Authors. All rights reserved. |
| Go's standard library and runtime, compiled into the binary | the Go release of go.mod's go line | BSD-3-Clause | Copyright 2009 The Go Authors |

A copyright marked "named in" comes from the package's metadata, as its files have no copyright line.

## License texts

| License | Text |
| --- | --- |
| Apache-2.0 | [third-party-licenses/Apache-2.0.txt](third-party-licenses/Apache-2.0.txt) |
| BSD-3-Clause | [third-party-licenses/BSD-3-Clause.txt](third-party-licenses/BSD-3-Clause.txt) |

## Other license files in the packages

License files the packages carry, for their own code and for works bundled inside them, copied unchanged.

| Package | File | Copy |
| --- | --- | --- |
| `github.com/spf13/cobra` | `LICENSE.txt` | [third-party-licenses/github.com/spf13/cobra@v1.10.2/LICENSE.txt](third-party-licenses/github.com/spf13/cobra@v1.10.2/LICENSE.txt) |
| `github.com/spf13/pflag` | `LICENSE` | [third-party-licenses/github.com/spf13/pflag@v1.0.9/LICENSE](third-party-licenses/github.com/spf13/pflag@v1.0.9/LICENSE) |

## NOTICE files

No package has a NOTICE file.
