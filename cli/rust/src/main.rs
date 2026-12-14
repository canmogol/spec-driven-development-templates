//! Connects the commands to the process: arguments, standard streams and the exit code.

use std::io::{self, Write};
use std::process::ExitCode;

use clap::Parser;
use cli::{Cli, exit, run, usage};

fn main() -> ExitCode {
    let cli = match Cli::try_parse() {
        Ok(cli) => cli,
        Err(error) => {
            // Usage errors print to stderr, with the usage, and exit 2. --help and --version print to stdout and
            // exit 0, or 1 when stdout can't be written.
            if error.use_stderr() {
                let message = error.render().to_string();
                eprint!("{message}");
                if !message.contains("Usage:") {
                    let args: Vec<String> = std::env::args().skip(1).collect();
                    eprintln!("\n{}", usage(&args));
                }
                return ExitCode::from(exit::USAGE);
            }
            return match error.print().and_then(|()| io::stdout().flush()) {
                Ok(()) => ExitCode::from(exit::OK),
                Err(e) => {
                    eprintln!("{}: writing the output: {e}", env!("CARGO_PKG_NAME"));
                    ExitCode::from(exit::FAILURE)
                }
            };
        }
    };
    let mut out = io::stdout().lock();
    match run(&cli, &mut out).and_then(|()| out.flush()) {
        Ok(()) => ExitCode::from(exit::OK),
        Err(error) => {
            eprintln!("{}: writing the output: {error}", env!("CARGO_PKG_NAME"));
            ExitCode::from(exit::FAILURE)
        }
    }
}
