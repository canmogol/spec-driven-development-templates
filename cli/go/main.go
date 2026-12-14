// Command {{PROJECT_SLUG}} is the project's command-line program. The commands live in internal/cli; this file only
// connects them to the process: arguments, standard streams and the exit code.
package main

import (
	_ "embed"
	"os"
	"strings"

	"{{PROJECT_SLUG}}/cli/internal/cli"
)

// version is the one place the version lives (VERSION); a release tag must match it.
//
//go:embed VERSION
var version string

// name is the program's name, as the help and --version print it.
const name = "{{PROJECT_SLUG}}"

func main() {
	os.Exit(cli.Run(name, strings.TrimSpace(version), os.Args[1:], os.Stdout, os.Stderr))
}
