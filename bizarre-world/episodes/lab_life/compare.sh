#!/bin/bash
# Side-by-side ALT | NEU of the five lab scenes (draft renders) -> out/preview/LAB_alt_vs_neu.mp4 (+ one file per scene)
set -e
cd "$(dirname "$0")"
F=../../engine/fonts/InterDisplay-ExtraBold.otf
D=out/shots_draft; O=out/preview; mkdir -p $O
T=("1 Tiko steht (Mikro-Animation)" "2 Dialog Tiko + Schwester" "3 Laufen + Tracking-Kamera" "4 Emotionale Nahaufnahme" "5 Comedy mit mehreren Figuren")
L=""
for i in 1 2 3 4 5; do
  ffmpeg -v error -y -i $D/L${i}_old.mp4 -i $D/L${i}_new.mp4 -filter_complex \
  "[0:v]scale=540:960,drawtext=fontfile=$F:text='ALT':x=20:y=20:fontsize=44:fontcolor=white:borderw=4[a];\
   [1:v]scale=540:960,drawtext=fontfile=$F:text='NEU':x=20:y=20:fontsize=44:fontcolor=yellow:borderw=4[b];\
   [a][b]hstack,pad=1080:1040:0:80:black,drawtext=fontfile=$F:text='${T[$((i-1))]}':x=(w-tw)/2:y=22:fontsize=40:fontcolor=white" \
   -c:v libx264 -crf 20 -pix_fmt yuv420p -r 30 $O/LAB_L${i}.mp4
  L="$L file 'LAB_L${i}.mp4'\n"
done
printf "$L" > $O/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $O/list.txt -c copy $O/LAB_alt_vs_neu.mp4
echo done
