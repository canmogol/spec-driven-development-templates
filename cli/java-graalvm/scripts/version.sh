#!/bin/sh
# Prints the version from its one place, pom.xml's project version (the first <version> after the artifactId).
set -eu
awk '/<artifactId>{{PROJECT_SLUG}}<\/artifactId>/ { found = 1; next }
  found && /<version>/ { gsub(/.*<version>|<\/version>.*/, ""); print; exit }' "$(dirname "$0")/../pom.xml"
