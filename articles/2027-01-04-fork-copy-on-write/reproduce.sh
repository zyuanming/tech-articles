#!/bin/sh
set -eu
cd "$(dirname "$0")"
target=$(mktemp -d)
trap 'rm -rf "$target"' EXIT
cc -O2 -Wall -Wextra probe.c -o "$target/probe"
"$target/probe" > measurements.csv
cc -O2 -Wall -Wextra shared-control.c -o "$target/control"
"$target/control" > shared-control.csv
