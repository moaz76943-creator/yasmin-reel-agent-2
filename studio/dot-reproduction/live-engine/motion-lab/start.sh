#!/usr/bin/env bash
set -eo pipefail
cd "$(dirname "$0")/.."
case "${1:-}" in
  "") ;;
  --render) python3 muse.py; source ./muse-env.sh ;;
  *) echo "Use bash motion-lab/start.sh [--render]" >&2; exit 2 ;;
esac
python3 -m unittest discover -s motion-lab -p test_lab.py
plan=$(python3 motion-lab/lab.py --prepare)
echo "$plan"
if [[ ${1:-} == --render ]]; then
  folder=$(python3 -c 'import json,sys;print(json.load(sys.stdin)["study"])' <<<"$plan")
  for k in A B C; do
    bash "$ST/tools/renderer-runtime/run.sh" node "$ST/tools/givemotion/package/src/cli.js" render "$folder/$k.html" -o "$folder/$k.mp4" --fps 30 --scale 0.25 --quality high --workers 1 --capture beginframe --muted --no-cache
  done
  python3 motion-lab/lab.py --auditions "$folder"
fi
