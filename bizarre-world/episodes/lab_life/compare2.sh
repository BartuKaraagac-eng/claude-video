#!/bin/bash
# 1) LAB_AB_animation.mp4: ALT | ACTING - same camera, light and set (only the animation differs)
# 2) LAB_AB_kamera.mp4:    alte Kamera | neue Kamera - same acting animation (only the camera differs)
set -e
cd "$(dirname "$0")"
F=../../engine/fonts/InterDisplay-ExtraBold.otf
D=out/shots_draft; O=out/preview; mkdir -p $O
T=("1 Tiko wartet, Hupe von links" "2 Dialog Tiko + Schwester" "3 Laufen, Winken" "4 Schlechte Nachricht" "5 Comedy: Geld faellt")
pair() {  # a b labelA labelB title out
  ffmpeg -v error -y -i $1 -i $2 -filter_complex \
  "[0:v]scale=540:960,drawtext=fontfile=$F:text='$3':x=20:y=20:fontsize=40:fontcolor=white:borderw=4[a];\
   [1:v]scale=540:960,drawtext=fontfile=$F:text='$4':x=20:y=20:fontsize=40:fontcolor=yellow:borderw=4[b];\
   [a][b]hstack,pad=1080:1040:0:80:black,drawtext=fontfile=$F:text='$5':x=(w-tw)/2:y=22:fontsize=38:fontcolor=white" \
   -c:v libx264 -crf 20 -pix_fmt yuv420p -r 30 $6
}
LA=""; LC=""
for i in 1 2 3 4 5; do
  pair $D/L${i}_old.mp4 $D/L${i}_act.mp4 "ALT" "ACTING" "${T[$((i-1))]}" $O/AB_anim_L${i}.mp4
  pair $D/L${i}_act.mp4 $D/L${i}_actcam.mp4 "alte Kamera" "neue Kamera" "${T[$((i-1))]}" $O/AB_cam_L${i}.mp4
  LA="$LA file 'AB_anim_L${i}.mp4'\n"; LC="$LC file 'AB_cam_L${i}.mp4'\n"
done
printf "$LA" > $O/la.txt; printf "$LC" > $O/lc.txt
ffmpeg -v error -y -f concat -safe 0 -i $O/la.txt -c copy $O/LAB_AB_animation.mp4
ffmpeg -v error -y -f concat -safe 0 -i $O/lc.txt -c copy $O/LAB_AB_kamera.mp4
echo done
