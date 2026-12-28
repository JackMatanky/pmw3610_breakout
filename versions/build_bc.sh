#!/bin/sh
# Rebuild layout B or C from the reduced variant and route it with Freerouting 2.6.0 (needs Java 25 or newer).
# Usage: build_bc.sh B|C
set -e
here=$(cd "$(dirname "$0")" && pwd)
root="$here/.."
L=$(echo "$1" | tr 'A-Z' 'a-z')
KP="$HOME/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
JAVA=${JAVA:-/Library/Java/JavaVirtualMachines/openjdk.jdk/Contents/Home/bin/java}
mkdir -p "$here/$L"
cd "$here/$L"
for f in fp-lib-table sym-lib-table spec.json; do cp ../s7/$f $f; done
cp ../../variants/reduced/reduced.kicad_pro $L.kicad_pro
cp ../../variants/reduced/reduced.kicad_sch $L.kicad_sch
cp ../../variants/reduced/reduced.kicad_dru $L.kicad_dru
cp ../../variants/reduced/reduced.kicad_pcb $L.kicad_pcb
[ "$1" = C ] && python3 -I ../strip_slot.py $L.kicad_pcb
"$KP" ../place_bc.py "$1" place 2>&1 | grep -E '^placed|Error|Trace'
"$KP" ../place_bc.py "$1" dsn 2>&1 | grep -E '^dsn'
"$JAVA" -Djava.awt.headless=true -jar "$root/.cache/freerouting/freerouting-2.6.0.jar" -de $L.dsn -do $L.ses -mp 40 --gui.enabled=false 2>&1 | grep -E 'finished with state|unrouted' | tail -2
"$KP" ../place_bc.py "$1" ses 2>&1 | grep -E '^ses|Error|Trace'
kicad-cli pcb drc --format json --severity-all --output $L.drc.json $L.kicad_pcb | tail -1
