#!/usr/bin/env bash
# Install what a cloud machine needs. A download that hangs is stopped and tried again. Extra pip packages as arguments.
cd "$(dirname "$0")/.."
again() { for i in 1 2 3 4; do timeout -k 5 "$1" "${@:2}" && return 0; echo "slow or failed, try $((i + 1)): ${*:2}"; sleep 2; done; return 1; }
command -v ffmpeg > /dev/null || again 75 sudo timeout -k 5 70 apt-get install -y -qq ffmpeg > /dev/null || exit 1
again 100 pip install -q "$@" || exit 1
again 100 bash -c 'bash tools/get-assets.sh > /dev/null || { rm -rf vendor/assets; exit 1; }' || exit 1
