#!/bin/sh
# Rebuild s8.kicad_pcb from the reduced variant and route it with Freerouting 2.6.0 (needs Java 25 or newer).
set -e
here=$(cd "$(dirname "$0")" && pwd)
root="$here/../.."
KP="$HOME/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
JAVA=${JAVA:-/Library/Java/JavaVirtualMachines/openjdk.jdk/Contents/Home/bin/java}
cd "$here"
cp ../../variants/reduced/reduced.kicad_pcb s8.kicad_pcb
"$KP" build.py place 2>&1 | grep -E '^placed|Error|Trace'
"$KP" build.py dsn 2>&1 | grep -E '^dsn'
"$JAVA" -Djava.awt.headless=true -jar "$root/.cache/freerouting/freerouting-2.6.0.jar" -de s8.dsn -do s8.ses -mp 40 --gui.enabled=false 2>&1 | grep -E 'finished with state|unrouted' | tail -2
"$KP" build.py ses 2>&1 | grep -E '^ses|Error|Trace'
kicad-cli pcb drc --format json --severity-all --output s8.drc.json s8.kicad_pcb | tail -1
