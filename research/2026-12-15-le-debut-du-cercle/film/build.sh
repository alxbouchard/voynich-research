#!/bin/bash
set -euo pipefail
if [[ $# != 2 ]]; then
  echo 'Usage: bash build.sh SCAN_DIRECTORY NEW_OUTPUT_DIRECTORY' >&2
  exit 1
fi
scans=$(cd "$1" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
python3 -B "$here/assertions.py" "$scans"
mkdir "$2"
out=$(cd "$2" && pwd)
export TMPDIR="$out"
cd "$out"
/usr/bin/clang -std=gnu11 -Wall -Wextra -O3 -fno-modules "$here/rings.c" \
    -framework CoreFoundation -framework CoreGraphics -framework CoreText -framework ImageIO -o rings
python3 -B "$here/music.py" Counterturn.wav
./rings "$scans" "$here/../resultats" | ffmpeg -nostdin -v error -n \
    -f rawvideo -pix_fmt bgra -s 1080x1350 -r 30 -i pipe:0 -i Counterturn.wav \
    -map 0:v -map 1:a -vf 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p' \
    -c:v libx264 -crf 17 -preset fast -threads 4 -profile:v high -level:v 4.1 \
    -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
    -g 60 -c:a aac -b:a 192k -ar 48000 -movflags +faststart \
    -metadata title="The Direction Test | Voynich MS 408" \
    -metadata comment="Studies 159 and 160. Beinecke Rare Book and Manuscript Library, Yale University. ZL 3b, IT 2a. Ryan Allen glyph map, CC BY 4.0." \
    Voynich-The-Direction-Test.mp4
ffprobe -v error -count_frames -show_streams -show_format -of json Voynich-The-Direction-Test.mp4 > probe.json
python3 -B - <<'PY'
import json
with open('probe.json') as fp:
    v,a=json.load(fp)['streams']
assert v['codec_name']=='h264' and a['codec_name']=='aac'
assert v['width']==1080 and v['height']==1350 and v['pix_fmt']=='yuv420p'
assert v['nb_read_frames']=='1200' and v['avg_frame_rate']=='30/1'
assert abs(float(v['duration'])-40)<.002 and abs(float(a['duration'])-40)<.05
assert a['channels']==2 and int(a['sample_rate'])==48000
print('40 s. 1200 frames at 30 fps, 1080 x 1350. Stereo 48 kHz.')
PY
ffmpeg -v error -xerror -nostdin -i Voynich-The-Direction-Test.mp4 -f null -
ffmpeg -v error -nostdin -ss 2.0 -i Voynich-The-Direction-Test.mp4 -frames:v 1 -q:v 2 Cover.jpg
shasum -a 256 Voynich-The-Direction-Test.mp4 Cover.jpg Counterturn.wav
