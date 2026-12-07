#!/usr/bin/env bash
# RECIPE-04 12s Shorts 後製腳本：4 段 3 秒 + 繁體硬字幕 + 品牌角標 + 旁白混音
set -e
cd /home/user/Dola/chats/38418673184454417/recipe04-shorts
mkdir -p segments audio_slot

# ---------- 1. 旁白：壓速至每格 <=2.85s，補滿 3 秒 ----------
for i in 1 2 3 4; do
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 audio/l$i.mp3)
  at=$(python3 -c "d=float('$dur'); print(round(d/2.85,3) if d>2.85 else 1.0)")
  ffmpeg -y -i audio/l$i.mp3 -filter:a "atempo=$at,apad=whole_dur=3.0,atrim=0:3.0" -ar 44100 -ac 2 audio_slot/l$i.wav -loglevel error
done

# ---------- 2. 四段畫面（每段 3.0s / 90 frames / 1080x1920 / 30fps） ----------
zoom_in="scale=2160:3840:flags=lanczos,zoompan=z='min(1.0+0.0011*on,1.10)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=90:s=1080x1920:fps=30,format=yuv420p,setsar=1"
zoom_out="scale=2160:3840:flags=lanczos,zoompan=z='max(1.12-0.00133*on,1.0)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=90:s=1080x1920:fps=30,format=yuv420p,setsar=1"

ffmpeg -y -i assets/shot1_stir.jpg -vf "$zoom_in" -frames:v 90 -c:v libx264 -crf 20 -preset veryfast -an segments/seg1.mp4 -loglevel error
ffmpeg -y -t 3 -i assets/clip2_raw.mp4 -vf "scale=1080:1920:flags=lanczos,fps=30,format=yuv420p,setsar=1" -c:v libx264 -crf 20 -preset veryfast -an segments/seg2.mp4 -loglevel error
ffmpeg -y -i assets/shot3_steam.jpg -vf "$zoom_in" -frames:v 90 -c:v libx264 -crf 20 -preset veryfast -an segments/seg3.mp4 -loglevel error
ffmpeg -y -i assets/shot4_table.jpg -vf "$zoom_out" -frames:v 90 -c:v libx264 -crf 20 -preset veryfast -an segments/seg4.mp4 -loglevel error

# ---------- 3. 拼接 ----------
ffmpeg -y -i segments/seg1.mp4 -i segments/seg2.mp4 -i segments/seg3.mp4 -i segments/seg4.mp4 \
  -filter_complex "[0:v][1:v][2:v][3:v]concat=n=4:v=1:a=0[v]" -map "[v]" \
  -c:v libx264 -crf 20 -preset veryfast -pix_fmt yuv420p segments/concat.mp4 -loglevel error

# ---------- 4. 旁白混音：0 / 3 / 6 / 9 秒 ----------
ffmpeg -y -i audio_slot/l1.wav -i audio_slot/l2.wav -i audio_slot/l3.wav -i audio_slot/l4.wav \
  -filter_complex "[0:a]adelay=0|0[a0];[1:a]adelay=3000|3000[a1];[2:a]adelay=6000|6000[a2];[3:a]adelay=9000|9000[a3];[a0][a1][a2][a3]amix=inputs=4:duration=longest:dropout_transition=0,loudnorm=I=-16:TP=-1.5:LRA=11,apad=whole_dur=12,atrim=0:12[aout]" \
  -map "[aout]" -ar 44100 -ac 2 audio_slot/mix.wav -loglevel error

# ---------- 5. 燒錄硬字幕 + 品牌角標，輸出成品 ----------
ffmpeg -y -i segments/concat.mp4 -i audio_slot/mix.wav \
  -vf "ass=subtitles.ass" -map 0:v -map 1:a \
  -c:v libx264 -crf 20 -preset medium -pix_fmt yuv420p -r 30 \
  -c:a aac -b:a 128k -shortest -movflags +faststart \
  "RECIPE-04-瓜仔蒸肉餅-Shorts-12s-9x16.mp4" -loglevel error

ffprobe -v error -show_entries format=duration:stream=codec_type,width,height,r_frame_rate -of default=noprint_wrappers=1 "RECIPE-04-瓜仔蒸肉餅-Shorts-12s-9x16.mp4"
