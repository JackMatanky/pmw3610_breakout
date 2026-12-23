#!/bin/sh
# usage: view.sh NAME  -> NAME/NAME.png (F.Cu red, B.Cu blue, courtyard, edge)
n=$1
kicad-cli pcb export svg --layers F.Cu,B.Cu,Edge.Cuts,F.CrtYd,Dwgs.User --page-size-mode 2 --exclude-drawing-sheet --black-and-white -o $n/$n.svg $n/$n.kicad_pcb >/dev/null 2>&1
rsvg-convert -w 1400 -b white $n/$n.svg -o $n/$n.png
