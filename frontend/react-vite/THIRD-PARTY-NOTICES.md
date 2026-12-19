# Third-party notices

The third-party works in what `frontend/` ships, with their licenses and copyright notices. Written by
`scripts/third_party_notices.py` from the part's build: runtime dependencies only, test and build tools left out. CI fails
when this file or `third-party-licenses/` differs from the build, or a license isn't allowed by
`config/license-allowlist.json` or `frontend/third-party-notices.json`. To refresh both:
`python3 -I scripts/third_party_notices.py update frontend`.

| Package | Version | License | Copyright |
| --- | --- | --- | --- |
| `react` | 19.3.1 | MIT | Copyright (c) Meta Platforms, Inc. and affiliates. |
| `react-dom` | 19.3.1 | MIT | Copyright (c) Meta Platforms, Inc. and affiliates. |
| `scheduler` | 0.28.0 | MIT | Copyright (c) Meta Platforms, Inc. and affiliates. |
| Vite's module preload polyfill, which the build adds to the bundle | the vite release of package.json | MIT | Copyright (c) 2019-present, VoidZero Inc. and Vite contributors |
| Rolldown's runtime helpers, which Vite's bundler adds to the bundle | the rolldown release Vite brings (package-lock.json) | MIT | Copyright (c) 2024-present VoidZero Inc. &amp; Contributors |

A copyright marked "named in" comes from the package's metadata, as its files have no copyright line.

## License texts

| License | Text |
| --- | --- |
| MIT | [third-party-licenses/MIT.txt](third-party-licenses/MIT.txt) |

## Other license files in the packages

License files the packages carry, for their own code and for works bundled inside them, copied unchanged.

| Package | File | Copy |
| --- | --- | --- |
| `react` | `LICENSE` | [third-party-licenses/react@19.3.1/LICENSE](third-party-licenses/react@19.3.1/LICENSE) |
| `react-dom` | `LICENSE` | [third-party-licenses/react-dom@19.3.1/LICENSE](third-party-licenses/react-dom@19.3.1/LICENSE) |
| `scheduler` | `LICENSE` | [third-party-licenses/scheduler@0.28.0/LICENSE](third-party-licenses/scheduler@0.28.0/LICENSE) |

## NOTICE files

No package has a NOTICE file.
