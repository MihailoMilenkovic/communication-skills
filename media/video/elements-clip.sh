#!/usr/bin/env bash
# The clip on the website about visualizations: SVD, applied to the periodic table, in 30 seconds.
# Usage: bash media/video/elements-clip.sh FILM FLATTEN FONT OUT
#   FILM     the finished film, build/video/communication-film.mp4
#   FLATTEN  the scene `Flatten` of src/ecmedia/manim_flatten.py, drawn with Manim
#   FONT     Noto Sans as a TTF file
#   OUT      the name of the clip without its ending: it writes OUT.mp4, and OUT.webp for its still
# The times are those of the scenes `Best` and `Map` in the film. The text stands at the top, because
# the controls of a browser cover the bottom.
set -euo pipefail
film=$1 flatten=$2 font=$3 out=$4
size="fps=30,scale=1120:630,pad=1280:720:80:84:black,setsar=1,format=yuv420p"
text="drawtext=fontfile=$font:fontcolor=white:fontsize=34:x=(w-text_w)/2:y=26"
bar="drawtext=fontfile=$font:fontcolor=white:fontsize=24:x=1104-text_w/2:y=118:text='share of the spread'"
work=$(mktemp -d)
trap 'rm -r "${work:?}"' EXIT
ffmpeg -y -loglevel error -ss 935.6 -t 7.3 -i "$film" -i "$flatten" -ss 959.6 -t 9.3 -i "$film" -ss 968.9 -t 13.9 -i "$film" -filter_complex "
[0:v]setpts=PTS-STARTPTS,$size,$text:text='Each dot is an element of the periodic table, with 7 measurements':enable='lt(t,3.8)',$text:text='SVD finds the angle where the data is most spread out':enable='gte(t,3.8)',$bar[tip];
[1:v]setpts=PTS-STARTPTS,$size,$bar:alpha='max(0,1-t/0.6)',$text:text='That takes the elements from 7 dimensions down to 2'[flat];
[2:v]setpts=(PTS-STARTPTS)/2,$size,$text:text='That takes the elements from 7 dimensions down to 2'[name];
[3:v]setpts=PTS-STARTPTS,$size,$text:text='And each line is a column of the periodic table'[table];
[tip][flat][name][table]concat=n=4:v=1:a=0[v]" -map "[v]" -an -c:v ffv1 "$work/clip.mkv"
ffmpeg -y -loglevel error -i "$work/clip.mkv" -c:v libopenh264 -b:v 600k -maxrate 1600k -rc_mode bitrate \
  -allow_skip_frames 0 -g 300 -pix_fmt yuv420p -movflags +faststart "$out.mp4"
ffmpeg -y -loglevel error -sseof -0.3 -i "$work/clip.mkv" -frames:v 1 -c:v libwebp -quality 85 "$out.webp"
