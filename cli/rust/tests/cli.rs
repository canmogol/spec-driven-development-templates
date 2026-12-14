//! Runs the built binary, so the tests see what a user sees: the help texts (golden files in testdata/golden/), the
//! version, and the exit codes. `UPDATE_GOLDEN=1 cargo test --test cli` rewrites the golden files.

// Starting the binary is what these tests are for.
#![allow(clippy::disallowed_methods)]

use std::fs::{self, File};
use std::path::Path;
use std::process::{Command, Output, Stdio};

const BIN: &str = env!("CARGO_BIN_EXE_{{CLI_NAME}}");

fn run(args: &[&str]) -> Output {
    Command::new(BIN).args(args).stdin(Stdio::null()).output().expect("the binary runs")
}

fn stdout(output: &Output) -> &str {
    std::str::from_utf8(&output.stdout).expect("UTF-8")
}

#[test]
fn help_matches_the_golden_files() {
    for (file, args) in [("help.txt", &["--help"][..]), ("hello-help.txt", &["hello", "--help"])] {
        let output = run(args);
        let path = Path::new(env!("CARGO_MANIFEST_DIR")).join("testdata/golden").join(file);
        if std::env::var_os("UPDATE_GOLDEN").is_some() {
            fs::write(&path, &output.stdout).expect("golden file written");
        }
        let want = fs::read_to_string(&path).expect("golden file");
        assert_eq!(output.status.code(), Some(0), "{args:?}");
        assert_eq!(stdout(&output), want, "{args:?} differs from {}", path.display());
    }
}

#[test]
fn version_comes_from_cargo_toml() {
    let output = run(&["--version"]);
    assert_eq!(output.status.code(), Some(0));
    assert_eq!(stdout(&output), format!("{} {}\n", env!("CARGO_PKG_NAME"), env!("CARGO_PKG_VERSION")));
}

#[test]
fn exit_codes() {
    for (code, args) in [
        (0, &["hello", "--name", "Ada"][..]),
        (2, &[]),
        (2, &["hello"]),
        (2, &["hello", "--name", ""]),
        (2, &["hello", "--name", "  "]),
        (2, &["hello", "--name", "Ada", "extra"]),
        (2, &["--no-such-flag"]),
        (2, &["no-such-command"]),
    ] {
        let output = run(args);
        assert_eq!(output.status.code(), Some(code), "{args:?}");
        if code == 2 {
            let stderr = String::from_utf8_lossy(&output.stderr);
            assert!(output.stdout.is_empty() && stderr.contains("Usage:"), "{args:?}: {stderr}");
        }
    }
}

#[test]
fn an_unwritable_stdout_exits_one() {
    for args in [&["hello", "--name", "Ada"][..], &["--help"], &["--version"]] {
        let Ok(full) = File::options().write(true).open("/dev/full") else {
            return;
        };
        let status = Command::new(BIN).args(args).stdout(full).stderr(Stdio::null()).status().expect("the binary runs");
        assert_eq!(status.code(), Some(1), "{args:?}");
    }
}
