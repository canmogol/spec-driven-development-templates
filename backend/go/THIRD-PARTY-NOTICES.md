# Third-party notices

The third-party works in what `backend/` ships, with their licenses and copyright notices. Written by
`scripts/third_party_notices.py` from the part's build: runtime dependencies only, test and build tools left out. CI fails
when this file or `third-party-licenses/` differs from the build, or a license isn't allowed by
`config/license-allowlist.json` or `backend/third-party-notices.json`. To refresh both:
`python3 -I scripts/third_party_notices.py update backend`.

| Package | Version | License | Copyright |
| --- | --- | --- | --- |
| Go's standard library and runtime, compiled into the binary | the Go release of go.mod's go line | BSD-3-Clause | Copyright 2009 The Go Authors |

A copyright marked "named in" comes from the package's metadata, as its files have no copyright line.

## License texts

| License | Text |
| --- | --- |
| BSD-3-Clause | [third-party-licenses/BSD-3-Clause.txt](third-party-licenses/BSD-3-Clause.txt) |

## Other license files in the packages

License files the packages carry, for their own code and for works bundled inside them, copied unchanged.

| Package | File | Copy |
| --- | --- | --- |
| — | — | — |

## NOTICE files

No package has a NOTICE file.
