#!/bin/sh
# Makes a new project from these templates; see scripts/new_project.py for the options.
#   scripts/new-project.sh --name "To Do" --part backend/java --part frontend/react-vite --part cli/go --git ../todo
set -eu
exec python3 -I "$(dirname "$0")/new_project.py" "$@"
