#!/bin/sh
set -eu
cd "$(dirname "$0")"
target=$(mktemp -d)
trap 'rm -rf "$target"' EXIT
cp panel-source.png godot-probe.gd "$target/"
printf '[application]\nconfig/name="NinePatch educational probe"\n' > "$target/project.godot"
mkdir -p "$target/data" "$target/config"
XDG_DATA_HOME="$target/data" XDG_CONFIG_HOME="$target/config" godot --headless --path "$target" --script godot-probe.gd > "$target/probe.log"
sed -n 's/^PROBE_JSON://p' "$target/probe.log" > godot-measurements.json
test -s godot-measurements.json
