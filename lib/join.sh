#!/bin/bash
# bash lib/join.sh e002  picture + sound, loudness for YouTube -> out/<id>.mp4
cd "$(dirname "$0")/.."; ffmpeg -v error -y -i out/$1.silent.mp4 -i out/$1.wav -map 0:v -map 1:a -c:v copy -af "volume=2.5dB,alimiter=limit=0.82:attack=2:release=60:level=false" -ar 48000 -c:a aac -b:a 192k -shortest -movflags +faststart out/$1.mp4
ffmpeg -hide_banner -i out/$1.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "^ +(I|Peak):"
