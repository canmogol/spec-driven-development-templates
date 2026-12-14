#!/bin/sh
# Prints the program's name from its one place, main.go's `const name`. The scripts read it here; rename the program
# there, then rewrite the golden files (go test . -update) and the docs that show it.
set -eu
sed -n 's/^const name = "\([^"]*\)"$/\1/p' "$(dirname "$0")/../main.go"
