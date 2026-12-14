//! The program's commands. They read parsed arguments and write to the writer they are given; process exits, child
//! processes and network connections stay out (clippy.toml refuses them). A client for the project's API goes in
//! `apiclient`.

pub mod apiclient;

use std::io::{self, Write};

use clap::{Parser, Subcommand};

/// Exit codes, as README.md lists them.
pub mod exit {
    /// Done.
    pub const OK: u8 = 0;
    /// The command ran and failed, for example writing its output.
    pub const FAILURE: u8 = 1;
    /// Bad usage: no command, an unknown command or flag, a missing or empty `--name`, extra arguments.
    pub const USAGE: u8 = 2;
}

/// The command line.
#[derive(Debug, Parser)]
#[command(name = env!("CARGO_PKG_NAME"), version, about, subcommand_required = true, arg_required_else_help = true)]
pub struct Cli {
    #[command(subcommand)]
    pub command: Command,
}

/// The commands.
#[derive(Debug, Subcommand)]
pub enum Command {
    /// Print a greeting
    Hello {
        /// Who to greet
        #[arg(long, value_parser = non_blank)]
        name: String,
        /// Print the greeting as JSON
        #[arg(long)]
        json: bool,
    },
}

fn non_blank(value: &str) -> Result<String, String> {
    if value.trim().is_empty() { Err("must not be empty".to_owned()) } else { Ok(value.to_owned()) }
}

/// Runs the parsed command, writing its result to `out`.
///
/// # Errors
///
/// When `out` can't be written.
pub fn run(cli: &Cli, out: &mut impl Write) -> io::Result<()> {
    match &cli.command {
        Command::Hello { name, json } => writeln!(out, "{}", render(&greeting(name), *json)),
    }
}

/// The text the hello command prints for `name`.
#[must_use]
pub fn greeting(name: &str) -> String {
    format!("Hello, {name}!")
}

/// The greeting as one line: the text, or with `json` an object `{"greeting": text}`.
#[must_use]
pub fn render(greeting: &str, json: bool) -> String {
    if json { format!(r#"{{"greeting":{}}}"#, json_string(greeting)) } else { greeting.to_owned() }
}

/// `text` as a JSON string, quotes included.
#[must_use]
pub fn json_string(text: &str) -> String {
    let mut out = String::with_capacity(text.len() + 2);
    out.push('"');
    for c in text.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            c if u32::from(c) < 0x20 => {
                let n = u32::from(c);
                out.push_str("\\u00");
                out.extend([n >> 4, n & 0xf].map(|d| char::from_digit(d, 16).unwrap_or('0')));
            }
            c => out.push(c),
        }
    }
    out.push('"');
    out
}

#[cfg(test)]
mod tests {
    use super::*;

    fn parse(args: &[&str]) -> Result<Cli, clap::Error> {
        Cli::try_parse_from(std::iter::once("demo").chain(args.iter().copied()))
    }

    fn output(args: &[&str]) -> String {
        let mut out = Vec::new();
        run(&parse(args).expect("parses"), &mut out).expect("writes");
        String::from_utf8(out).expect("UTF-8")
    }

    #[test]
    fn hello_greets() {
        assert_eq!(output(&["hello", "--name", "Ada"]), "Hello, Ada!\n");
    }

    #[test]
    fn hello_json() {
        assert_eq!(output(&["hello", "--name", "Ada", "--json"]), "{\"greeting\":\"Hello, Ada!\"}\n");
    }

    #[test]
    fn json_strings_escape_quotes_backslashes_and_control_characters() {
        assert_eq!(json_string("a\"b\\c\nd\u{1}é"), r#""a\"b\\c\nd\u0001é""#);
    }

    #[test]
    fn usage_errors_exit_two() {
        for args in [
            &[][..],
            &["hello"],
            &["hello", "--name", ""],
            &["hello", "--name", "  "],
            &["hello", "--name", "Ada", "extra"],
            &["--no-such-flag"],
            &["no-such-command"],
        ] {
            let error = parse(args).expect_err("refused");
            assert_eq!(error.exit_code(), i32::from(exit::USAGE), "{args:?}");
        }
    }

    struct Broken;

    impl Write for Broken {
        fn write(&mut self, _: &[u8]) -> io::Result<usize> {
            Err(io::Error::other("disk full"))
        }
        fn flush(&mut self) -> io::Result<()> {
            Ok(())
        }
    }

    #[test]
    fn a_failed_write_is_an_error() {
        assert!(run(&parse(&["hello", "--name", "Ada"]).expect("parses"), &mut Broken).is_err());
    }
}
