#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export TMPDIR="$PWD"
movie="Room-for-ink-32s.mp4"
ff=${FFMPEG:-ffmpeg}
fp=${FFPROBE:-ffprobe}
"$fp" -loglevel error -count_frames -show_entries stream=codec_name,profile,width,height,r_frame_rate,pix_fmt,display_aspect_ratio,nb_read_frames,sample_rate,channels,duration,bit_rate,start_time,color_space,color_transfer,color_primaries:format=duration,size -of json "$movie" > quality.json
cat quality.json
grep -Eq '"nb_read_frames": "960"' quality.json
grep -Eq '"duration": "32.000000"' quality.json
grep -Eq '"r_frame_rate": "30/1"' quality.json
grep -Eq '"width": 1080' quality.json
grep -Eq '"height": 1350' quality.json
grep -Eq '"display_aspect_ratio": "4:5"' quality.json
grep -Eq '"color_transfer": "bt709"' quality.json
grep -Eq '"color_primaries": "bt709"' quality.json
grep -Eq '"codec_name": "aac"' quality.json
grep -Eq '"codec_name": "h264"' quality.json
grep -Eq '"pix_fmt": "yuv420p"' quality.json
perl -e 'open(my $f,"<",$ARGV[0]) or die; my ($buf,$found); while (read($f,$buf,8)==8){my ($sz,$id)=unpack("Na4",$buf); die "invalid atom size" if $sz<8; print "$id at ",(tell($f)-8),"\n"; $found=1 if $id eq "moov"; if($id eq "mdat"){die "moov after mdat" unless $found;exit 0} seek($f,$sz-8,1) or die;} die "missing mdat"' "$movie"
"$ff" -hide_banner -nostdin -xerror -i "$movie" -map 0:v:0 -map 0:a:0 -af ebur128=peak=true:framelog=verbose -f null - 2>&1 | tail -n 14
"$ff" -loglevel error -nostdin -xerror -y -i "$movie" -vf "select='eq(n,40)+eq(n,85)+eq(n,155)+eq(n,205)+eq(n,279)+eq(n,361)+eq(n,411)+eq(n,495)+eq(n,585)+eq(n,639)+eq(n,710)+eq(n,878)',scale=360:450:flags=lanczos,tile=4x3" -frames:v 1 -q:v 2 preview.jpg
shasum -a 256 film.c build.sh check.sh "$movie" > render.sha256
cat render.sha256
