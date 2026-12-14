package cli

import (
	"go/ast"
	"go/parser"
	"go/token"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"testing"
)

// The commands get their effects only through what Run is given: no process exits, no child processes, no network,
// no unsafe code. Moving such a call here is a design change, and this test makes it a visible one. The rules hold
// for every package under internal/; the network is allowed in internal/apiclient only, the client for the
// project's API.
var forbidden = map[string]string{
	"os/exec": "start processes", "net": "open connections", "net/http": "open connections",
	"syscall": "call the system directly", "unsafe": "use unsafe memory", "log": "log to stderr behind Run's back",
}

// allowed lists, per package folder under internal/, the imports it may use despite forbidden.
var allowed = map[string]map[string]bool{
	"apiclient": {"net": true, "net/http": true},
}

func TestThePackagesKeepToTheirBoundaries(t *testing.T) {
	folders, err := os.ReadDir("..")
	if err != nil {
		t.Fatal(err)
	}
	checked := 0
	for _, folder := range folders {
		if !folder.IsDir() {
			continue
		}
		checked += checkPackage(t, folder.Name())
	}
	if checked == 0 {
		t.Fatal("no Go files checked")
	}
}

func checkPackage(t *testing.T, pkg string) int {
	t.Helper()
	dir := filepath.Join("..", pkg)
	entries, err := os.ReadDir(dir)
	if err != nil {
		t.Fatal(err)
	}
	fset := token.NewFileSet()
	checked := 0
	for _, e := range entries {
		if !strings.HasSuffix(e.Name(), ".go") || strings.HasSuffix(e.Name(), "_test.go") {
			continue
		}
		checked++
		file, err := parser.ParseFile(fset, filepath.Join(dir, e.Name()), nil, parser.SkipObjectResolution)
		if err != nil {
			t.Fatal(err)
		}
		for _, imp := range file.Imports {
			path, _ := strconv.Unquote(imp.Path.Value)
			if why, bad := forbidden[path]; bad && !allowed[pkg][path] {
				t.Errorf("%s imports %s: the commands don't %s", fset.Position(imp.Pos()), path, why)
			}
		}
		ast.Inspect(file, func(n ast.Node) bool {
			if sel, ok := n.(*ast.SelectorExpr); ok {
				if pkg, ok := sel.X.(*ast.Ident); ok && pkg.Name == "os" && sel.Sel.Name == "Exit" {
					t.Errorf("%s calls os.Exit: return an exit code from Run instead", fset.Position(sel.Pos()))
				}
			}
			return true
		})
	}
	return checked
}
