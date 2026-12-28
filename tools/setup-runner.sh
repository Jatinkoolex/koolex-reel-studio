#!/usr/bin/env bash
# Install what a cloud machine needs. A download that hangs is stopped and tried again. Extra pip packages as arguments.
cd "$(dirname "$0")/.."; ROOT=$PWD
again() { for i in 1 2 3 4; do timeout -k 5 "$1" "${@:2}" && return 0; echo "slow or failed, try $((i + 1)): ${*:2}"; sleep 2; done; return 1; }
other_ffmpeg() { # the apt mirror is down sometimes: take the same programs from npm
  d=/tmp/ff; mkdir -p $d && cd $d && npm init -y > /dev/null && npm i -s @ffmpeg-installer/ffmpeg @ffprobe-installer/ffprobe || return 1
  for n in ffmpeg ffprobe; do sudo ln -sf "$(node -p "require('@$n-installer/$n').path")" /usr/local/bin/$n || return 1; done; 
  pip install -q imageio-ffmpeg && sudo ln -sf "$(python3 -c 'import imageio_ffmpeg as f; print(f.get_ffmpeg_exe())')" /usr/local/bin/ffmpeg   # the npm ffmpeg is from 2018 and washed out the colours of C249
  ffmpeg -version | head -1; }
apt_ffmpeg() { for i in 1 2; do sudo timeout -k 5 80 apt-get install -y -qq ffmpeg > /dev/null 2>&1 && return 0; echo "apt was slow, try $i"; sudo timeout 40 apt-get update -qq > /dev/null 2>&1; done; return 1; }
command -v ffmpeg > /dev/null || apt_ffmpeg || other_ffmpeg || exit 1
cd "$ROOT"
again 150 pip install -q "$@" || exit 1
again 100 bash -c 'bash tools/get-assets.sh > /dev/null || { rm -rf vendor/assets; exit 1; }' || exit 1
