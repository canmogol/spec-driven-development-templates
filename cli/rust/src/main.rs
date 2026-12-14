//! Connects the commands to the process: arguments, standard streams and the exit code.

use std::io::{self, Write};
use std::process::ExitCode;

use clap::Parser;
use cli::{Cli, exit, run};

fn main() -> ExitCode {
    let cli = match Cli::try_parse() {
        Ok(cli) => cli,
        Err(error) => {
            // --help and --version print to stdout and exit 0; usage errors print to stderr and exit 2.
            let _ = error.print();
            return if error.use_stderr() { ExitCode::from(exit::USAGE) } else { ExitCode::from(exit::OK) };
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
