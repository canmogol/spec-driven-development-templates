# Third-party notices

The third-party works in what `backend/` ships, with their licenses and copyright notices. Written by
`scripts/third_party_notices.py` from the part's build: runtime dependencies only, test and build tools left out. CI fails
when this file or `third-party-licenses/` differs from the build, or a license isn't allowed by
`config/license-allowlist.json` or `backend/third-party-notices.json`. To refresh both:
`python3 -I scripts/third_party_notices.py update backend`.

| Package | Version | License | Copyright |
| --- | --- | --- | --- |
| `atomic-waker` | 1.1.2 | Apache-2.0 OR MIT | Copyright (c) 2016 Alex Crichton; Copyright (c) 2017 The Tokio Authors |
| `axum` | 0.8.9 | MIT | Copyright (c) 2019 axum Contributors |
| `axum-core` | 0.5.6 | MIT | Copyright (c) 2019–2025 axum Contributors |
| `bytes` | 1.12.2 | MIT | Copyright (c) 2018 Carl Lerche |
| `errno` | 0.3.15 | MIT OR Apache-2.0 | Copyright (c) 2014 Chris Wong |
| `form_urlencoded` | 1.2.3 | MIT OR Apache-2.0 | Copyright (c) 2013-2016 The rust-url developers |
| `futures-core` | 0.3.34 | MIT OR Apache-2.0 | Copyright (c) 2016 Alex Crichton; Copyright (c) 2017 The Tokio Authors |
| `futures-task` | 0.3.34 | MIT OR Apache-2.0 | Copyright (c) 2016 Alex Crichton; Copyright (c) 2017 The Tokio Authors |
| `futures-util` | 0.3.34 | MIT OR Apache-2.0 | Copyright (c) 2016 Alex Crichton; Copyright (c) 2017 The Tokio Authors |
| `http` | 1.6.0 | MIT OR Apache-2.0 | Copyright 2017 http-rs authors; Copyright (c) 2017 http-rs authors |
| `http-body` | 1.1.0 | MIT | Copyright (c) 2019-2026 Sean McArthur &amp; Hyper Contributors |
| `http-body-util` | 0.1.5 | MIT | Copyright (c) 2019-2026 Sean McArthur &amp; Hyper Contributors |
| `httparse` | 1.10.1 | MIT OR Apache-2.0 | Copyright (c) 2015-2025 Sean McArthur |
| `httpdate` | 1.0.3 | MIT OR Apache-2.0 | Copyright (c) 2016 Pyfisch |
| `hyper` | 1.13.1 | MIT | Copyright (c) 2014-2026 Sean McArthur |
| `hyper-util` | 0.1.22 | MIT | Copyright (c) 2023-2025 Sean McArthur |
| `itoa` | 1.0.19 | MIT OR Apache-2.0 | David Tolnay (named in Cargo.toml) |
| `libc` | 0.2.191 | MIT OR Apache-2.0 | Copyright (c) The Rust Project Developers |
| `matchit` | 0.8.4 | MIT AND BSD-3-Clause | Copyright (c) 2022 Ibraheem Ahmed; Copyright (c) 2013, Julien Schmidt |
| `memchr` | 2.8.4 | Unlicense OR MIT | Copyright (c) 2015 Andrew Gallant |
| `mime` | 0.3.18 | MIT OR Apache-2.0 | Copyright (c) 2014 Sean McArthur |
| `mio` | 1.2.6 | MIT | Copyright (c) 2014 Carl Lerche and other MIO contributors |
| `percent-encoding` | 2.3.2 | MIT OR Apache-2.0 | Copyright (c) 2013-2025 The rust-url developers |
| `pin-project-lite` | 0.2.19 | Apache-2.0 OR MIT | not stated |
| `ryu` | 1.0.23 | Apache-2.0 OR BSL-1.0 | David Tolnay (named in Cargo.toml) |
| `serde` | 1.0.230 | MIT OR Apache-2.0 | Erick Tryzelaar, David Tolnay (named in Cargo.toml) |
| `serde_core` | 1.0.230 | MIT OR Apache-2.0 | Erick Tryzelaar, David Tolnay (named in Cargo.toml) |
| `serde_json` | 1.0.157 | MIT OR Apache-2.0 | not stated |
| `serde_path_to_error` | 0.1.20 | MIT OR Apache-2.0 | David Tolnay (named in Cargo.toml) |
| `serde_urlencoded` | 0.7.1 | MIT/Apache-2.0 | Copyright (c) 2016 Anthony Ramine |
| `signal-hook-registry` | 1.4.9 | MIT OR Apache-2.0 | Copyright (c) 2017 tokio-jsonrpc developers |
| `slab` | 0.4.12 | MIT | Copyright (c) 2019 Carl Lerche |
| `smallvec` | 1.16.6 | MIT OR Apache-2.0 | Copyright (c) 2018 The Servo Project Developers |
| `socket2` | 0.6.7 | MIT OR Apache-2.0 | Copyright (c) 2014 Alex Crichton |
| `sync_wrapper` | 1.0.3 | Apache-2.0 | Actyx AG (named in Cargo.toml) |
| `tokio` | 1.54.2 | MIT | Copyright (c) Tokio Contributors |
| `tower` | 0.5.3 | MIT | Copyright (c) 2019 Tower Contributors |
| `tower-layer` | 0.3.3 | MIT | Copyright (c) 2019 Tower Contributors |
| `tower-service` | 0.3.3 | MIT | Copyright (c) 2019 Tower Contributors |
| `zmij` | 1.0.23 | MIT | David Tolnay (named in Cargo.toml) |
| Rust's standard library, compiled into the binary | the Rust release of rust-toolchain.toml | MIT OR Apache-2.0 | Copyright the Rust project contributors |

A copyright marked "named in" comes from the package's metadata, as its files have no copyright line.

## License texts

| License | Text |
| --- | --- |
| Apache-2.0 | [third-party-licenses/Apache-2.0.txt](third-party-licenses/Apache-2.0.txt) |
| BSD-3-Clause | [third-party-licenses/BSD-3-Clause.txt](third-party-licenses/BSD-3-Clause.txt) |
| MIT | [third-party-licenses/MIT.txt](third-party-licenses/MIT.txt) |

## Other license files in the packages

License files the packages carry, for their own code and for works bundled inside them, copied unchanged.

| Package | File | Copy |
| --- | --- | --- |
| `atomic-waker` | `LICENSE-APACHE` | [third-party-licenses/atomic-waker@1.1.2/LICENSE-APACHE](third-party-licenses/atomic-waker@1.1.2/LICENSE-APACHE) |
| `atomic-waker` | `LICENSE-MIT` | [third-party-licenses/atomic-waker@1.1.2/LICENSE-MIT](third-party-licenses/atomic-waker@1.1.2/LICENSE-MIT) |
| `atomic-waker` | `LICENSE-THIRD-PARTY` | [third-party-licenses/atomic-waker@1.1.2/LICENSE-THIRD-PARTY](third-party-licenses/atomic-waker@1.1.2/LICENSE-THIRD-PARTY) |
| `axum` | `LICENSE` | [third-party-licenses/axum@0.8.9/LICENSE](third-party-licenses/axum@0.8.9/LICENSE) |
| `axum-core` | `LICENSE` | [third-party-licenses/axum-core@0.5.6/LICENSE](third-party-licenses/axum-core@0.5.6/LICENSE) |
| `bytes` | `LICENSE` | [third-party-licenses/bytes@1.12.2/LICENSE](third-party-licenses/bytes@1.12.2/LICENSE) |
| `errno` | `LICENSE-APACHE` | [third-party-licenses/errno@0.3.15/LICENSE-APACHE](third-party-licenses/errno@0.3.15/LICENSE-APACHE) |
| `errno` | `LICENSE-MIT` | [third-party-licenses/errno@0.3.15/LICENSE-MIT](third-party-licenses/errno@0.3.15/LICENSE-MIT) |
| `form_urlencoded` | `LICENSE-APACHE` | [third-party-licenses/form_urlencoded@1.2.3/LICENSE-APACHE](third-party-licenses/form_urlencoded@1.2.3/LICENSE-APACHE) |
| `form_urlencoded` | `LICENSE-MIT` | [third-party-licenses/form_urlencoded@1.2.3/LICENSE-MIT](third-party-licenses/form_urlencoded@1.2.3/LICENSE-MIT) |
| `futures-core` | `LICENSE-APACHE` | [third-party-licenses/futures-core@0.3.34/LICENSE-APACHE](third-party-licenses/futures-core@0.3.34/LICENSE-APACHE) |
| `futures-core` | `LICENSE-MIT` | [third-party-licenses/futures-core@0.3.34/LICENSE-MIT](third-party-licenses/futures-core@0.3.34/LICENSE-MIT) |
| `futures-task` | `LICENSE-APACHE` | [third-party-licenses/futures-task@0.3.34/LICENSE-APACHE](third-party-licenses/futures-task@0.3.34/LICENSE-APACHE) |
| `futures-task` | `LICENSE-MIT` | [third-party-licenses/futures-task@0.3.34/LICENSE-MIT](third-party-licenses/futures-task@0.3.34/LICENSE-MIT) |
| `futures-util` | `LICENSE-APACHE` | [third-party-licenses/futures-util@0.3.34/LICENSE-APACHE](third-party-licenses/futures-util@0.3.34/LICENSE-APACHE) |
| `futures-util` | `LICENSE-MIT` | [third-party-licenses/futures-util@0.3.34/LICENSE-MIT](third-party-licenses/futures-util@0.3.34/LICENSE-MIT) |
| `http` | `LICENSE-APACHE` | [third-party-licenses/http@1.6.0/LICENSE-APACHE](third-party-licenses/http@1.6.0/LICENSE-APACHE) |
| `http` | `LICENSE-MIT` | [third-party-licenses/http@1.6.0/LICENSE-MIT](third-party-licenses/http@1.6.0/LICENSE-MIT) |
| `http-body` | `LICENSE` | [third-party-licenses/http-body@1.1.0/LICENSE](third-party-licenses/http-body@1.1.0/LICENSE) |
| `http-body-util` | `LICENSE` | [third-party-licenses/http-body-util@0.1.5/LICENSE](third-party-licenses/http-body-util@0.1.5/LICENSE) |
| `httparse` | `LICENSE-APACHE` | [third-party-licenses/httparse@1.10.1/LICENSE-APACHE](third-party-licenses/httparse@1.10.1/LICENSE-APACHE) |
| `httparse` | `LICENSE-MIT` | [third-party-licenses/httparse@1.10.1/LICENSE-MIT](third-party-licenses/httparse@1.10.1/LICENSE-MIT) |
| `httpdate` | `LICENSE-APACHE` | [third-party-licenses/httpdate@1.0.3/LICENSE-APACHE](third-party-licenses/httpdate@1.0.3/LICENSE-APACHE) |
| `httpdate` | `LICENSE-MIT` | [third-party-licenses/httpdate@1.0.3/LICENSE-MIT](third-party-licenses/httpdate@1.0.3/LICENSE-MIT) |
| `hyper` | `LICENSE` | [third-party-licenses/hyper@1.13.1/LICENSE](third-party-licenses/hyper@1.13.1/LICENSE) |
| `hyper-util` | `LICENSE` | [third-party-licenses/hyper-util@0.1.22/LICENSE](third-party-licenses/hyper-util@0.1.22/LICENSE) |
| `itoa` | `LICENSE-APACHE` | [third-party-licenses/itoa@1.0.19/LICENSE-APACHE](third-party-licenses/itoa@1.0.19/LICENSE-APACHE) |
| `itoa` | `LICENSE-MIT` | [third-party-licenses/itoa@1.0.19/LICENSE-MIT](third-party-licenses/itoa@1.0.19/LICENSE-MIT) |
| `libc` | `LICENSE-APACHE` | [third-party-licenses/libc@0.2.191/LICENSE-APACHE](third-party-licenses/libc@0.2.191/LICENSE-APACHE) |
| `libc` | `LICENSE-MIT` | [third-party-licenses/libc@0.2.191/LICENSE-MIT](third-party-licenses/libc@0.2.191/LICENSE-MIT) |
| `matchit` | `LICENSE` | [third-party-licenses/matchit@0.8.4/LICENSE](third-party-licenses/matchit@0.8.4/LICENSE) |
| `matchit` | `LICENSE.httprouter` | [third-party-licenses/matchit@0.8.4/LICENSE.httprouter](third-party-licenses/matchit@0.8.4/LICENSE.httprouter) |
| `memchr` | `COPYING` | [third-party-licenses/memchr@2.8.4/COPYING](third-party-licenses/memchr@2.8.4/COPYING) |
| `memchr` | `LICENSE-MIT` | [third-party-licenses/memchr@2.8.4/LICENSE-MIT](third-party-licenses/memchr@2.8.4/LICENSE-MIT) |
| `memchr` | `UNLICENSE` | [third-party-licenses/memchr@2.8.4/UNLICENSE](third-party-licenses/memchr@2.8.4/UNLICENSE) |
| `mime` | `LICENSE-APACHE` | [third-party-licenses/mime@0.3.18/LICENSE-APACHE](third-party-licenses/mime@0.3.18/LICENSE-APACHE) |
| `mime` | `LICENSE-MIT` | [third-party-licenses/mime@0.3.18/LICENSE-MIT](third-party-licenses/mime@0.3.18/LICENSE-MIT) |
| `mio` | `LICENSE` | [third-party-licenses/mio@1.2.6/LICENSE](third-party-licenses/mio@1.2.6/LICENSE) |
| `percent-encoding` | `LICENSE-APACHE` | [third-party-licenses/percent-encoding@2.3.2/LICENSE-APACHE](third-party-licenses/percent-encoding@2.3.2/LICENSE-APACHE) |
| `percent-encoding` | `LICENSE-MIT` | [third-party-licenses/percent-encoding@2.3.2/LICENSE-MIT](third-party-licenses/percent-encoding@2.3.2/LICENSE-MIT) |
| `pin-project-lite` | `LICENSE-APACHE` | [third-party-licenses/pin-project-lite@0.2.19/LICENSE-APACHE](third-party-licenses/pin-project-lite@0.2.19/LICENSE-APACHE) |
| `pin-project-lite` | `LICENSE-MIT` | [third-party-licenses/pin-project-lite@0.2.19/LICENSE-MIT](third-party-licenses/pin-project-lite@0.2.19/LICENSE-MIT) |
| `ryu` | `LICENSE-APACHE` | [third-party-licenses/ryu@1.0.23/LICENSE-APACHE](third-party-licenses/ryu@1.0.23/LICENSE-APACHE) |
| `ryu` | `LICENSE-BOOST` | [third-party-licenses/ryu@1.0.23/LICENSE-BOOST](third-party-licenses/ryu@1.0.23/LICENSE-BOOST) |
| `serde` | `LICENSE-APACHE` | [third-party-licenses/serde@1.0.230/LICENSE-APACHE](third-party-licenses/serde@1.0.230/LICENSE-APACHE) |
| `serde` | `LICENSE-MIT` | [third-party-licenses/serde@1.0.230/LICENSE-MIT](third-party-licenses/serde@1.0.230/LICENSE-MIT) |
| `serde_core` | `LICENSE-APACHE` | [third-party-licenses/serde_core@1.0.230/LICENSE-APACHE](third-party-licenses/serde_core@1.0.230/LICENSE-APACHE) |
| `serde_core` | `LICENSE-MIT` | [third-party-licenses/serde_core@1.0.230/LICENSE-MIT](third-party-licenses/serde_core@1.0.230/LICENSE-MIT) |
| `serde_json` | `LICENSE-APACHE` | [third-party-licenses/serde_json@1.0.157/LICENSE-APACHE](third-party-licenses/serde_json@1.0.157/LICENSE-APACHE) |
| `serde_json` | `LICENSE-MIT` | [third-party-licenses/serde_json@1.0.157/LICENSE-MIT](third-party-licenses/serde_json@1.0.157/LICENSE-MIT) |
| `serde_path_to_error` | `LICENSE-APACHE` | [third-party-licenses/serde_path_to_error@0.1.20/LICENSE-APACHE](third-party-licenses/serde_path_to_error@0.1.20/LICENSE-APACHE) |
| `serde_path_to_error` | `LICENSE-MIT` | [third-party-licenses/serde_path_to_error@0.1.20/LICENSE-MIT](third-party-licenses/serde_path_to_error@0.1.20/LICENSE-MIT) |
| `serde_urlencoded` | `LICENSE-APACHE` | [third-party-licenses/serde_urlencoded@0.7.1/LICENSE-APACHE](third-party-licenses/serde_urlencoded@0.7.1/LICENSE-APACHE) |
| `serde_urlencoded` | `LICENSE-MIT` | [third-party-licenses/serde_urlencoded@0.7.1/LICENSE-MIT](third-party-licenses/serde_urlencoded@0.7.1/LICENSE-MIT) |
| `signal-hook-registry` | `LICENSE-APACHE` | [third-party-licenses/signal-hook-registry@1.4.9/LICENSE-APACHE](third-party-licenses/signal-hook-registry@1.4.9/LICENSE-APACHE) |
| `signal-hook-registry` | `LICENSE-MIT` | [third-party-licenses/signal-hook-registry@1.4.9/LICENSE-MIT](third-party-licenses/signal-hook-registry@1.4.9/LICENSE-MIT) |
| `slab` | `LICENSE` | [third-party-licenses/slab@0.4.12/LICENSE](third-party-licenses/slab@0.4.12/LICENSE) |
| `smallvec` | `LICENSE-APACHE` | [third-party-licenses/smallvec@1.16.6/LICENSE-APACHE](third-party-licenses/smallvec@1.16.6/LICENSE-APACHE) |
| `smallvec` | `LICENSE-MIT` | [third-party-licenses/smallvec@1.16.6/LICENSE-MIT](third-party-licenses/smallvec@1.16.6/LICENSE-MIT) |
| `socket2` | `LICENSE-APACHE` | [third-party-licenses/socket2@0.6.7/LICENSE-APACHE](third-party-licenses/socket2@0.6.7/LICENSE-APACHE) |
| `socket2` | `LICENSE-MIT` | [third-party-licenses/socket2@0.6.7/LICENSE-MIT](third-party-licenses/socket2@0.6.7/LICENSE-MIT) |
| `sync_wrapper` | `LICENSE` | [third-party-licenses/sync_wrapper@1.0.3/LICENSE](third-party-licenses/sync_wrapper@1.0.3/LICENSE) |
| `tokio` | `LICENSE` | [third-party-licenses/tokio@1.54.2/LICENSE](third-party-licenses/tokio@1.54.2/LICENSE) |
| `tower` | `LICENSE` | [third-party-licenses/tower@0.5.3/LICENSE](third-party-licenses/tower@0.5.3/LICENSE) |
| `tower-layer` | `LICENSE` | [third-party-licenses/tower-layer@0.3.3/LICENSE](third-party-licenses/tower-layer@0.3.3/LICENSE) |
| `tower-service` | `LICENSE` | [third-party-licenses/tower-service@0.3.3/LICENSE](third-party-licenses/tower-service@0.3.3/LICENSE) |
| `zmij` | `LICENSE-MIT` | [third-party-licenses/zmij@1.0.23/LICENSE-MIT](third-party-licenses/zmij@1.0.23/LICENSE-MIT) |

## NOTICE files

No package has a NOTICE file.
