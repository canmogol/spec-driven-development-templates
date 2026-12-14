package cli

import (
	"go/ast"
	"go/parser"
	"go/token"
	"io/fs"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"testing"
)

// The module's boundaries, checked in every non-test Go file of the module, main.go and new packages included. The
// commands get their effects only through what Run is given; internal/apiclient, the client for the project's API, is
// the one package that reaches the network; only main.go exits the process and reads the environment (the commands
// get it as Run's lookup). Moving such a call elsewhere is a design
// change, and this test makes it a visible one.
const (
	moduleRoot    = "../.."
	clientPackage = "internal/apiclient"
)

// forbidden lists, per folder (relative to the module root), the imports it must not have. Every folder but the module
// root (main.go) gets the "*" list; a folder named here gets its own list as well.
var forbidden = map[string]map[string]string{
	"*": {
		"os/exec": "start processes", "syscall": "call the system directly", "unsafe": "use unsafe memory",
		"log": "log to stderr behind Run's back",
	},
	clientPackage: {"os": "read the environment or files: it is given what it needs"},
}

// check returns the rule violations in one non-test Go file; dir is its folder relative to the module root.
func check(fset *token.FileSet, dir, name string, src any) ([]string, error) {
	file, err := parser.ParseFile(fset, filepath.Join(dir, name), src, parser.SkipObjectResolution)
	if err != nil {
		return nil, err
	}
	var problems []string
	for _, imp := range file.Imports {
		path, _ := strconv.Unquote(imp.Path.Value)
		where := fset.Position(imp.Pos()).String()
		if (path == "net" || strings.HasPrefix(path, "net/")) && dir != clientPackage {
			problems = append(problems, where+" imports "+path+": only "+clientPackage+" reaches the network")
		}
		if dir == "." {
			continue
		}
		for _, list := range []map[string]string{forbidden["*"], forbidden[dir]} {
			if why, bad := list[path]; bad {
				problems = append(problems, where+" imports "+path+": "+dir+" doesn't "+why)
			}
		}
	}
	inMain := dir == "." && name == "main.go"
	ast.Inspect(file, func(n ast.Node) bool {
		sel, ok := n.(*ast.SelectorExpr)
		if !ok || inMain {
			return true
		}
		if pkg, ok := sel.X.(*ast.Ident); ok && pkg.Name == "os" {
			where := fset.Position(sel.Pos()).String()
			switch sel.Sel.Name {
			case "Exit":
				problems = append(problems, where+" calls os.Exit: only main.go exits; return an exit code from Run instead")
			case "Getenv", "LookupEnv", "Environ":
				problems = append(problems, where+" reads the environment: only main.go does; use Run's lookup")
			}
		}
		return true
	})
	return problems, nil
}

func TestTheModuleKeepsToItsBoundaries(t *testing.T) {
	fset := token.NewFileSet()
	files := 0
	err := filepath.WalkDir(moduleRoot, func(path string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if d.IsDir() && path != moduleRoot &&
			(d.Name() == "testdata" || d.Name() == "dist" || strings.HasPrefix(d.Name(), ".")) {
			return filepath.SkipDir
		}
		if d.IsDir() || !strings.HasSuffix(path, ".go") || strings.HasSuffix(path, "_test.go") {
			return nil
		}
		rel, err := filepath.Rel(moduleRoot, filepath.Dir(path))
		if err != nil {
			return err
		}
		src, err := os.ReadFile(path)
		if err != nil {
			return err
		}
		problems, err := check(fset, filepath.ToSlash(rel), d.Name(), src)
		if err != nil {
			return err
		}
		for _, p := range problems {
			t.Error(p)
		}
		files++
		return nil
	})
	if err != nil {
		t.Fatal(err)
	}
	// main.go, internal/cli/cli.go and internal/apiclient/doc.go at least.
	if files < 3 {
		t.Fatalf("checked %d files; the walk missed the module", files)
	}
}

// TestTheRulesCatchViolations: each rule fires on a file that breaks it, and stays quiet where the rule allows it.
func TestTheRulesCatchViolations(t *testing.T) {
	for _, c := range []struct {
		dir, name, src string
		want           string // "" means no problem
	}{
		{"internal/cli", "x.go", `package cli; import "net/http"; var _ = http.Get`, "only internal/apiclient reaches the network"},
		{"internal/cli", "x.go", `package cli; import "net"; var _ net.IP`, "only internal/apiclient reaches the network"},
		{".", "main.go", `package main; import "net/http"; var _ = http.Get`, "only internal/apiclient reaches the network"},
		{"internal/other", "x.go", `package other; import "net/url"; var _ url.URL`, "only internal/apiclient"},
		{"internal/cli", "x.go", `package cli; import "os/exec"; var _ = exec.Command`, "doesn't start processes"},
		{"internal/cli", "x.go", `package cli; import "log"; var _ = log.Print`, "doesn't log"},
		{"internal/apiclient", "x.go", `package apiclient; import "unsafe"; var _ unsafe.Pointer`, "doesn't use unsafe"},
		{"internal/apiclient", "x.go", `package apiclient; import "os"; var _ = os.Getenv`, "doesn't read the environment"},
		{"internal/apiclient", "x.go", `package apiclient; import "syscall"; var _ = syscall.Getpid`, "doesn't call the system"},
		{"internal/cli", "x.go", `package cli; import "os"; func f() { os.Exit(1) }`, "calls os.Exit"},
		{".", "other.go", `package main; import "os"; func f() { os.Exit(1) }`, "calls os.Exit"},
		{"internal/apiclient", "x.go", `package apiclient; import ("net/http"; "net/url"); var _ = http.Get; var _ url.URL`, ""},
		{".", "main.go", `package main; import "os"; func main() { os.Exit(0) }`, ""},
		{"internal/cli", "x.go", `package cli; import "os"; var _ = os.Stdout`, ""},
		{"internal/cli", "x.go", `package cli; import "os"; var _, _ = os.LookupEnv("X")`, "reads the environment"},
		{"internal/other", "x.go", `package other; import "os"; var _ = os.Getenv("X")`, "reads the environment"},
		{".", "main.go", `package main; import "os"; var _ = os.LookupEnv`, ""},
	} {
		problems, err := check(token.NewFileSet(), c.dir, c.name, c.src)
		if err != nil {
			t.Fatal(err)
		}
		got := strings.Join(problems, "; ")
		if (c.want == "") != (got == "") || !strings.Contains(got, c.want) {
			t.Errorf("%s/%s %q: got %q, want %q", c.dir, c.name, c.src, got, c.want)
		}
	}
}
