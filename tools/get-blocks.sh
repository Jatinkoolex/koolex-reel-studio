#!/usr/bin/env bash
# Downloads the ~450 ready-made HyperFrames animation blocks (free, Apache 2.0) into ./vendor/hf-registry
set -e
cd "$(dirname "$0")/.."
[ -d vendor/hf-registry/blocks ] && { echo "already here"; exit 0; }
git clone -q --depth 1 --filter=blob:none --sparse https://github.com/heygen-com/hyperframes vendor/hf-src
git -C vendor/hf-src sparse-checkout set registry
mkdir -p vendor && mv vendor/hf-src/registry vendor/hf-registry && rm -rf vendor/hf-src
echo "blocks: $(ls vendor/hf-registry/blocks | wc -l), components: $(ls vendor/hf-registry/components | wc -l)"
