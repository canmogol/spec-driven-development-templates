# Third-party notices

The third-party works in what `cli/` ships, with their licenses and copyright notices. Written by
`scripts/third_party_notices.py` from the part's build: runtime dependencies only, test and build tools left out. CI fails
when this file or `third-party-licenses/` differs from the build, or a license isn't allowed by
`config/license-allowlist.json` or `cli/third-party-notices.json`. To refresh both:
`python3 -I scripts/third_party_notices.py update cli`.

| Package | Version | License | Copyright |
| --- | --- | --- | --- |
| `anstyle` | 1.0.15 | MIT OR Apache-2.0 | Copyright (c) Individual contributors |
| `clap` | 4.6.10 | MIT OR Apache-2.0 | Copyright Individual contributors; Copyright (c) Individual contributors |
| `clap_builder` | 4.6.10 | MIT OR Apache-2.0 | Copyright Individual contributors; Copyright (c) Individual contributors |
| `clap_lex` | 1.1.2 | MIT OR Apache-2.0 | Copyright Individual contributors; Copyright (c) Individual contributors |
| `strsim` | 0.11.1 | MIT | Copyright (c) 2015 Danny Guo; Copyright (c) 2016 Titus Wormer &lt;tituswormer@gmail.com&gt;; Copyright (c) 2018 Akash Kurdekar |
| Rust's standard library, compiled into the binary | the Rust release of rust-toolchain.toml | MIT OR Apache-2.0 | Copyright the Rust project contributors |
| musl, the C library linked statically into the binary | the release the Rust musl targets ship | MIT | Copyright © 2005-2020 Rich Felker, et al. |

A copyright marked "named in" comes from the package's metadata, as its files have no copyright line.

## License texts

| License | Text |
| --- | --- |
| MIT | [third-party-licenses/MIT.txt](third-party-licenses/MIT.txt) |

## Other license files in the packages

License files the packages carry, for their own code and for works bundled inside them, copied unchanged.

| Package | File | Copy |
| --- | --- | --- |
| `anstyle` | `LICENSE-APACHE` | [third-party-licenses/anstyle@1.0.15/LICENSE-APACHE](third-party-licenses/anstyle@1.0.15/LICENSE-APACHE) |
| `anstyle` | `LICENSE-MIT` | [third-party-licenses/anstyle@1.0.15/LICENSE-MIT](third-party-licenses/anstyle@1.0.15/LICENSE-MIT) |
| `clap` | `LICENSE-APACHE` | [third-party-licenses/clap@4.6.10/LICENSE-APACHE](third-party-licenses/clap@4.6.10/LICENSE-APACHE) |
| `clap` | `LICENSE-MIT` | [third-party-licenses/clap@4.6.10/LICENSE-MIT](third-party-licenses/clap@4.6.10/LICENSE-MIT) |
| `clap_builder` | `LICENSE-APACHE` | [third-party-licenses/clap_builder@4.6.10/LICENSE-APACHE](third-party-licenses/clap_builder@4.6.10/LICENSE-APACHE) |
| `clap_builder` | `LICENSE-MIT` | [third-party-licenses/clap_builder@4.6.10/LICENSE-MIT](third-party-licenses/clap_builder@4.6.10/LICENSE-MIT) |
| `clap_lex` | `LICENSE-APACHE` | [third-party-licenses/clap_lex@1.1.2/LICENSE-APACHE](third-party-licenses/clap_lex@1.1.2/LICENSE-APACHE) |
| `clap_lex` | `LICENSE-MIT` | [third-party-licenses/clap_lex@1.1.2/LICENSE-MIT](third-party-licenses/clap_lex@1.1.2/LICENSE-MIT) |
| `strsim` | `LICENSE` | [third-party-licenses/strsim@0.11.1/LICENSE](third-party-licenses/strsim@0.11.1/LICENSE) |

## NOTICE files

No package has a NOTICE file.
