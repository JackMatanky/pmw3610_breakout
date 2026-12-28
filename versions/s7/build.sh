#!/bin/sh
# Rebuild s7.kicad_pcb from the reduced variant and route it with Freerouting 2.6.0 (needs Java 25 or newer).
set -e
here=$(cd "$(dirname "$0")" && pwd)
root="$here/../.."
KP="$HOME/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
JAVA=${JAVA:-/Library/Java/JavaVirtualMachines/openjdk.jdk/Contents/Home/bin/java}
cd "$here"
cp ../../variants/reduced/reduced.kicad_pcb s7.kicad_pcb
"$KP" build.py place 2>&1 | grep -E '^placed'
cp s7.kicad_pcb s7-placed.kicad_pcb
"$KP" build.py dsn 2>&1 | grep -E '^dsn'
attempt=1
while [ "$attempt" -le 12 ]; do
  echo "route attempt $attempt"
  "$JAVA" -Djava.awt.headless=true -jar "$root/.cache/freerouting/freerouting-2.6.0.jar" -de s7.dsn -do s7.ses -mp 400 --gui.enabled=false 2>&1 | grep -E 'finished with state|unrouted' | tail -1
  cp s7-placed.kicad_pcb s7.kicad_pcb
  "$KP" build.py ses 2>&1 | grep -E '^ses|stitched|^unconnected '
  kicad-cli pcb drc --format json --severity-all --output s7.drc.json s7.kicad_pcb | tail -1
  "$KP" -c "import json,sys; d=json.load(open('s7.drc.json')); ok=not d.get('violations') and not d.get('unconnected_items'); print('CLEAN' if ok else 'DIRTY'); sys.exit(0 if ok else 1)" && break
  attempt=$((attempt+1))
done
