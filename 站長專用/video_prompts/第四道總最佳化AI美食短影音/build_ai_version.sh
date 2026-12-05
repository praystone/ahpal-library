#!/usr/bin/env bash
# AI 額度恢復後使用：放入 assets/ai_shot1.mp4 ... ai_shot4.mp4（每段 >=3 秒、任意直式畫面）
# 腳本會統一裁切為 1080x1920 / 30fps / 每段 3 秒，沿用既有旁白與硬字幕、品牌角標。
set -e
cd /home/user/Dola/chats/38418673184454417/recipe04-shorts
mkdir -p segments_ai

for i in 1 2 3 4; do
  ffmpeg -y -t 3 -i assets/ai_shot$i.mp4 \
    -vf "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p,setsar=1" \
    -c:v libx264 -crf 20 -preset veryfast -an segments_ai/seg$i.mp4 -loglevel error
done

ffmpeg -y -i segments_ai/seg1.mp4 -i segments_ai/seg2.mp4 -i segments_ai/seg3.mp4 -i segments_ai/seg4.mp4 \
  -filter_complex "[0:v][1:v][2:v][3:v]concat=n=4:v=1:a=0[v]" -map "[v]" \
  -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p segments_ai/concat.mp4 -loglevel error

ffmpeg -y -i segments_ai/concat.mp4 -i audio_slot/mix.wav \
  -vf "ass=subtitles.ass" -map 0:v -map 1:a \
  -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 128k -shortest -movflags +faststart \
  "RECIPE-04-瓜仔蒸肉餅-Shorts-12s-9x16-AI全動態版.mp4" -loglevel error

ffprobe -v error -show_entries format=duration:stream=width,height -of default=noprint_wrappers=1 \
  "RECIPE-04-瓜仔蒸肉餅-Shorts-12s-9x16-AI全動態版.mp4"
