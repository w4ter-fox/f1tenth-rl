#!/usr/bin/env bash
# Fetch pinned third-party dependencies and link race tracks into f1tenth_gym.
# Usage: source .venv/bin/activate && bash scripts/setup_external.sh
set -euo pipefail

EXT="${EXT_DIR:-$HOME/dev/external}"
GYM_COMMIT=5a301bd0ae1ceaf7dec653e7549c8d099db58a6b   # f1tenth_gym, branch v1.0.0
TRACKS_COMMIT=b95c4eff766f6367d66b310ea20cd2c9563712c0                       # f1tenth_racetracks
TRACKS=(Spielberg)

mkdir -p "$EXT"

# f1tenth_gym (v1.0.0 branch; main pins gym==0.19 / numpy<=1.22 and does not install on Python 3.11)
[ -d "$EXT/f1tenth_gym" ] || git clone https://github.com/f1tenth/f1tenth_gym.git "$EXT/f1tenth_gym"
git -C "$EXT/f1tenth_gym" fetch -q origin
git -C "$EXT/f1tenth_gym" checkout -q "$GYM_COMMIT"

# Race tracks (the auto-download in f1tenth_gym fetches old file names such as Spielberg.yaml)
[ -d "$EXT/f1tenth_racetracks" ] || git clone https://github.com/f1tenth/f1tenth_racetracks.git "$EXT/f1tenth_racetracks"
git -C "$EXT/f1tenth_racetracks" fetch -q origin
git -C "$EXT/f1tenth_racetracks" checkout -q "$TRACKS_COMMIT"

mkdir -p "$EXT/f1tenth_gym/maps"
for t in "${TRACKS[@]}"; do
  ln -sfn "$EXT/f1tenth_racetracks/$t" "$EXT/f1tenth_gym/maps/$t"
done

uv pip install -e "$EXT/f1tenth_gym"
echo "done: f1tenth_gym@${GYM_COMMIT:0:7}, tracks@${TRACKS_COMMIT:0:7}, maps: ${TRACKS[*]}"
