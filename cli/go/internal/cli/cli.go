// Package cli holds the program's commands. It reads the arguments and writes to the writers it is given; it never
// exits the process, starts processes or opens network connections (architecture_test.go checks its imports).
package cli

import (
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"strings"

	"github.com/spf13/cobra"
)

// Exit codes, as README.md lists them.
const (
	ExitOK      = 0 // done
	ExitFailure = 1 // the command ran and failed, for example writing its output
	ExitUsage   = 2 // bad usage: no command, an unknown command or flag, a missing or empty --name, extra arguments
)

// failure marks an error that happened while a command ran, as opposed to a usage error.
type failure struct{ err error }

func (f failure) Error() string { return f.err.Error() }
func (f failure) Unwrap() error { return f.err }

// Lookup reads one environment variable: its value, and whether it is set at all (os.LookupEnv in main.go). The
// commands read settings through it, never through os, so their tests pass their own environment.
type Lookup func(key string) (string, bool)

// Run runs the program with args (without the program's name) and returns its exit code. A usage error prints the
// message and the failing command's usage; output that can't be written, --help and --version included, is exit 1.
func Run(name, version string, args []string, lookup Lookup, stdout, stderr io.Writer) int {
	out := &recordingWriter{w: stdout}
	root := newRoot(name, version, lookup, out, stderr)
	root.SetArgs(args)
	cmd, err := root.ExecuteC()
	if out.err != nil {
		// cobra ignores a failed write of --help and reports one of --version as a usage error; both are exit 1.
		err = failure{fmt.Errorf("writing the output: %w", out.err)}
	}
	if err == nil {
		return ExitOK
	}
	_, _ = fmt.Fprintf(stderr, "%s: %v\n", name, err)
	var f failure
	if errors.As(err, &f) {
		return ExitFailure
	}
	if cmd == nil {
		cmd = root
	}
	_, _ = fmt.Fprint(stderr, "\n"+cmd.UsageString())
	return ExitUsage
}

// recordingWriter keeps the first error a write to stdout gave, whoever wrote it.
type recordingWriter struct {
	w   io.Writer
	err error
}

func (r *recordingWriter) Write(p []byte) (int, error) {
	n, err := r.w.Write(p)
	if err != nil && r.err == nil {
		r.err = err
	}
	return n, err
}

// newRoot builds the command tree. lookup is for the settings a command reads from the environment; the sample
// reads none.
func newRoot(name, version string, _ Lookup, stdout, stderr io.Writer) *cobra.Command {
	root := &cobra.Command{
		Use:           name,
		Short:         "The project's command-line program",
		Version:       version,
		Args:          cobra.NoArgs,
		SilenceErrors: true,
		SilenceUsage:  true,
		RunE: func(*cobra.Command, []string) error {
			return errors.New("no command given")
		},
	}
	root.SetOut(stdout)
	root.SetErr(stderr)
	root.SetVersionTemplate(name + " {{.Version}}\n")
	root.CompletionOptions.DisableDefaultCmd = true
	root.AddCommand(newHello(stdout))
	return root
}

func newHello(stdout io.Writer) *cobra.Command {
	var name string
	var asJSON bool
	hello := &cobra.Command{
		Use:   "hello",
		Short: "Print a greeting",
		Args:  cobra.NoArgs,
		RunE: func(*cobra.Command, []string) error {
			if strings.TrimSpace(name) == "" {
				return errors.New("--name must not be empty")
			}
			line, err := Render(Greeting(name), asJSON)
			if err != nil {
				return failure{err}
			}
			if _, err := fmt.Fprintln(stdout, line); err != nil {
				return failure{fmt.Errorf("writing the greeting: %w", err)}
			}
			return nil
		},
	}
	hello.Flags().StringVar(&name, "name", "", "who to greet (required)")
	hello.Flags().BoolVar(&asJSON, "json", false, "print the greeting as JSON")
	_ = hello.MarkFlagRequired("name")
	return hello
}

// Greeting is the text the hello command prints for name.
func Greeting(name string) string {
	return "Hello, " + name + "!"
}

// Render gives the greeting as one line: the text, or with asJSON an object {"greeting": text}.
func Render(greeting string, asJSON bool) (string, error) {
	if !asJSON {
		return greeting, nil
	}
	b, err := json.Marshal(struct {
		Greeting string `json:"greeting"`
	}{greeting})
	return string(b), err
}
