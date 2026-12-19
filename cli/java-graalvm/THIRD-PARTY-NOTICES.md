# Third-party notices

The third-party works in what `cli/` ships, with their licenses and copyright notices. Written by
`scripts/third_party_notices.py` from the part's build: runtime dependencies only, test and build tools left out. CI fails
when this file or `third-party-licenses/` differs from the build, or a license isn't allowed by
`config/license-allowlist.json` or `cli/third-party-notices.json`. To refresh both:
`python3 -I scripts/third_party_notices.py update cli`.

| Package | Version | License | Copyright |
| --- | --- | --- | --- |
| `info.picocli:picocli` | 4.7.7 | [Apache-2.0](http://www.apache.org/licenses/LICENSE-2.0.txt) | Remko Popma (named in the POM) |
| Oracle GraalVM Native Image: the runtime and the JDK class library compiled into the binary | the GraalVM for JDK 25 release that builds it (.github/actions/cli-setup) | GFTC | Copyright (c) Oracle and/or its affiliates |

A copyright marked "named in" comes from the package's metadata, as its files have no copyright line.

## License texts

| License | Text |
| --- | --- |
| Apache-2.0 | [third-party-licenses/Apache-2.0.txt](third-party-licenses/Apache-2.0.txt) |
| GFTC | [third-party-licenses/GFTC.txt](third-party-licenses/GFTC.txt) |

## Other license files in the packages

License files the packages carry, for their own code and for works bundled inside them, copied unchanged.

| Package | File | Copy |
| --- | --- | --- |
| — | — | — |

## NOTICE files

No package has a NOTICE file.
