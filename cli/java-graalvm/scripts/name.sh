#!/bin/sh
# Prints the program's name from its one place, pom.xml's <cli.name> property (the binary and version.properties
# follow it; MainTest checks Main.NAME against it). Rename the program there and in Main.NAME, then rewrite the golden
# files (./mvnw test -Dgolden.update=true) and the docs that show it.
set -eu
sed -n 's/^ *<cli\.name>\([^<]*\)<\/cli\.name>.*$/\1/p' "$(dirname "$0")/../pom.xml"
