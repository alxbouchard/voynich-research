#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD"
SCANS=${SCANS:-"$PWD"}
TABLES=${TABLES:-"$PWD"}
MUSIC=${MUSIC:-"$PWD/Margins.wav"}
CC=${CC:-/usr/bin/clang}
FF=${FFMPEG:-ffmpeg}
"$CC" -std=gnu11 -Wextra -Wall -O3 -fno-modules film.c -framework CoreFoundation -framework CoreGraphics -framework CoreText -framework ImageIO -o film
args=(-nostdin -v error -y -f rawvideo -pix_fmt bgra -video_size 1080x1350 -framerate 30 -i pipe:0)
case "${1:-render}" in
  sheet)
    ids=${2:-40,85,155,205,279,361,411,495,585,639,710,878}
    ./film "$SCANS" "$TABLES" "$ids" | "$FF" "${args[@]}" -vf "scale=360:450:flags=lanczos,tile=4x3" -frames:v 1 -q:v 2 test-sheet.jpg ;;
  frame)
    id=${2:-20}
    ./film "$SCANS" "$TABLES" "$id" | "$FF" "${args[@]}" -frames:v 1 test-frame.png ;;
  render)
    ./film "$SCANS" "$TABLES" | "$FF" "${args[@]}" -i "$MUSIC" \
      -vf 'scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1/1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709' \
      -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
      -map 0:v:0 -map 1:a:0 -c:v libx264 -x264-params 'colorprim=bt709:transfer=bt709:colormatrix=bt709' -profile:v high -preset medium -crf 17 -threads:v 4 -g 90 \
      -c:a aac -b:a 192k -ar 48000 -ac 2 -t 32 -movflags +faststart \
      -metadata title="Room for Ink | The Voynich Manuscript" \
      -metadata comment="Study 146 | Fols. 104r and 112v | Beinecke MS 408, Yale University | github.com/alxbouchard/voynich-research" \
      -metadata:s:v:0 language=eng Room-for-ink-32s.mp4
    "${FFPROBE:-ffprobe}" -loglevel error -show_entries stream=codec_name,width,height,r_frame_rate,pix_fmt,nb_frames,sample_rate,channels,duration,bit_rate:format=duration,size -of json Room-for-ink-32s.mp4 > probe.json
    cat probe.json ;;
  *) echo 'Use render, sheet [12 comma-separated indices] or frame [index]' >&2; exit 2 ;;
esac
