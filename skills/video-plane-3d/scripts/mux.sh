#!/bin/sh
# Usage: sh mux.sh narasi.mp3   -> adds the narration to both videos
set -e
A="$1"
for v in "Aviation Flight Explainer final" "Aviation Flight Explainer clean master"; do
  ffmpeg -v error -y -i "out/$v.mp4" -i "$A" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -af apad -shortest "out/$v (audio).mp4"
done
