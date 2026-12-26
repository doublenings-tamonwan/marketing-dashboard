#!/bin/bash
# EP.1 travel dump (16.5 s, 18 shots) · rerun: bash run.sh · text only: bash run.sh subs
# no music / no SFX (silent track; owner picks a song in TikTok) · no colour filter (sources are SDR) · crf 16
set -e
D="$(cd "$(dirname "$0")" && pwd)"; cd "$D"
R=/home/user/marketing-dashboard
[ "$1" != "subs" ] && python3 build.py
python3 $R/office/editor/burn_subs.py --video base-td.mp4 --subs subs.json --out ep1-td.mp4 --crf 16 --mute
# sheet: middle frame of each shot
python3 - <<'PY'
import subprocess, sys
sys.path.insert(0, '.')
from build import timeline
shots, _ = timeline()
sel = '+'.join(f"eq(n\\,{int(round((s['start'] + s['dur'] / 2) * 30))})" for s in shots)
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', 'ep1-td.mp4', '-vf',
                f"select='{sel}',scale=270:480,tile=9x2", '-frames:v', '1', '-fps_mode', 'vfr', 'ep1-td-sheet.jpg'], check=True)
PY
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate -of compact ep1-td.mp4
# SFX version (sfx.py sounds only, no music) → ep1-td-sfx.mp4 · ep1-td.mp4 stays silent as backup
python3 make_sfx.py
ffmpeg -nostdin -v error -y -i ep1-td.mp4 -i sfx-td.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart ep1-td-sfx.mp4
ffmpeg -nostdin -i ep1-td-sfx.mp4 -af volumedetect -vn -f null - 2>&1 | grep max_volume
