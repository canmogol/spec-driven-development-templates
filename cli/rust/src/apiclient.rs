//! Where the CLI's client for the project's API goes: the one module that may open connections. `clippy.toml`
//! refuses them everywhere else; this module opts in with `#[allow(clippy::disallowed_methods)]` on the items that
//! connect, and the commands reach it through what `run` is given, so their tests can pass a stand-in.
