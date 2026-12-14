// Package apiclient is where the CLI's client for the project's API goes: the one package the architecture test
// (internal/cli/architecture_test.go) lets import net and net/http. The commands in internal/cli call it through what
// Run is given, so their tests can pass a stand-in.
package apiclient
