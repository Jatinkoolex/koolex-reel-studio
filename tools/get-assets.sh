#!/usr/bin/env bash
# Free assets for premium reels, into ./vendor/assets (all MIT / OFL / free for commercial use)
#  - 3,391 Microsoft Fluent 3D emoji (clay-style 3D icons, MIT)   - fonts: Poppins, Baloo 2, Bricolage Grotesque (OFL)
#  - gsap (all plugins free), three.js (3D), lottie-web (Lottie player)
set -e
cd "$(dirname "$0")/.."
mkdir -p vendor/assets && cd vendor/assets
[ -d node_modules/@lobehub/fluent-emoji-3d ] && { echo "already here"; exit 0; }
npm init -y >/dev/null
npm i -s @lobehub/fluent-emoji-3d @fontsource/poppins @fontsource/baloo-2 @fontsource/bricolage-grotesque gsap three@0.188.0 opentype.js lottie-web
echo "3D emoji: node_modules/@lobehub/fluent-emoji-3d/assets/<codepoint>.webp (e.g. 1f6cd-fe0f = shopping bags)"
