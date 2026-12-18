# Third-party notices

The third-party works in what `backend/` ships, with their licenses and copyright notices. Written by
`scripts/third_party_notices.py` from the part's build: runtime dependencies only, test and build tools left out. CI fails
when this file or `third-party-licenses/` differs from the build, or a license isn't allowed by
`config/license-allowlist.json` or `backend/third-party-notices.json`. To refresh both:
`python3 -I scripts/third_party_notices.py update backend`.

| Package | Version | License | Copyright |
| --- | --- | --- | --- |
| `@hono/node-server` | 2.1.12 | MIT | Copyright (c) 2022 - present, Yusuke Wada and Hono contributors |
| `hono` | 5.0.3 | MIT | Copyright (c) 2021 - present, Yusuke Wada and Hono contributors |

A copyright marked "named in" comes from the package's metadata, as its files have no copyright line.

## License texts

| License | Text |
| --- | --- |
| MIT | [third-party-licenses/MIT.txt](third-party-licenses/MIT.txt) |

## Other license files in the packages

License files the packages carry, for their own code and for works bundled inside them, copied unchanged.

| Package | File | Copy |
| --- | --- | --- |
| `@hono/node-server` | `LICENSE` | [third-party-licenses/@hono/node-server@2.1.12/LICENSE](third-party-licenses/@hono/node-server@2.1.12/LICENSE) |
| `hono` | `LICENSE` | [third-party-licenses/hono@5.0.3/LICENSE](third-party-licenses/hono@5.0.3/LICENSE) |

## NOTICE files

No package has a NOTICE file.
