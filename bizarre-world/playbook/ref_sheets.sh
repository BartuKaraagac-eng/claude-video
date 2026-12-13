#!/bin/bash
# Kontaktbögen (1 Bild alle 2 s) aller Referenzvideos und der eigenen Folge zum Bild-für-Bild-Vergleich.
# Aufruf: bash playbook/ref_sheets.sh <ordner-mit-referenz-mp4s> <eigene-folge.mp4> <ausgabeordner>
# Die Referenz-MP4s sind fremdes Material: nur lokal, nie ins Git. Zuordnung R01-R15 -> Dateipräfix: referenzen/transkripte/map.txt
set -e
SRC=$1; OWN=$2; OUT=$3; MAP="$(dirname "$0")/referenzen/transkripte/map.txt"
mkdir -p "$OUT"
VF="scale=120:-2,drawtext=text='%{pts\:hms}':x=2:y=2:fontsize=12:fontcolor=yellow:box=1:boxcolor=black,tile=10x7"
while read r h; do f=$(ls "$SRC"/$h-*.mp4 2>/dev/null | head -1); [ -n "$f" ] && ffmpeg -v error -y -i "$f" -vf "fps=1/2,$VF" -frames:v 1 "$OUT/$r.jpg" & done < "$MAP"
wait
[ -n "$OWN" ] && ffmpeg -v error -y -i "$OWN" -vf "fps=1,$VF" -frames:v 1 "$OUT/OWN.jpg"
ls "$OUT"
