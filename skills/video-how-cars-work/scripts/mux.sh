#!/bin/sh
# Usage: sh mux.sh video.mp4 narration.mp3 out.mp4
set -e
ffmpeg -v error -y -i "$1" -i "$2" -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -af apad -shortest "$3"
