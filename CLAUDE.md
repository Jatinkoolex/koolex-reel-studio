# Koolex Reel Studio — notes for Claude

Jatin wants reels that look like a top paid editor made them. Plain icon-chip scenes now look boring to him.

## Start here
The Telegram bot now renders with `studio/premium.py` (HyperFrames scene library: hook, chips, store reveal, order flood with 3D orbit, discount slider, FREE slam, backend checklist, followers myth, invite ticket, comment-box CTA, outro). Classic engine (`engine/`) is the automatic backup. Improve reels by adding/upgrading scenes there and testing with `python studio/premium.py timing.json voice.wav workdir name seed`.

Read `skills/koolex-premium-reel/SKILL.md` (master playbook: effect per story beat, motion, pacing, sound).

## Editing toolkit (all free)
- `skills/gsap/` — official GSAP skills (timelines, easing, SplitText, MorphSVG…).
- `tools/get-assets.sh` — 3,391 Fluent 3D emoji (MIT), Poppins/Baloo 2/Bricolage fonts, gsap, three.js, lottie-web.
- `skills/hyperframes/` — HyperFrames skills (HeyGen, Apache 2.0). HTML + GSAP rendered to MP4. Read
  `skills/hyperframes/hyperframes/SKILL.md` first, then `hyperframes-registry` for ready-made effects.
  CLI: `npm i hyperframes` then `npx hyperframes render`.
- Ready-made effects: run `tools/get-blocks.sh` (≈450 blocks/components: transitions, kinetic type,
  captions, camera moves, glitch, light leaks, 3D, notifications, counters, confetti…). Copy, then restyle.
- `skills/remotion/` — Remotion skills (reference). Remotion is free only for companies of up to 3 people.
- GSAP (all plugins incl. SplitText, MorphSVG) is free for commercial use.

## Product assets (made by the product-lab workflow)
- `assets/hd/` — Koolhug photos at 4x (≈2.7k px, cut-out). Use these for every close-up.
- `assets/depth/` — depth maps: use for 2.5D "real camera" moves (parallax push-in/orbit). Best premium look.
- `assets/3d/*.glb` — 3D models (vertex colours). Shape is right but surface is lumpy: use only for quick
  turns/spins with motion blur at small size, never a slow close-up 360. Front view = HD photo.

## Brand rules for any reel
- Never show real third-party brands: skip/rebrand blocks like chatgpt-, claude-, spotify-, tiktok-, yt-,
  reddit-, x-post, apple-, slack-, instagram-follow (restyle as a generic UI first).
- No ₹ amounts, refunds, fake people or testimonials. Real Koolhug photos only. Subtitles for every line.
- Text solid and readable (no glow/neon); music soft under the voice; every reel looks different.

## Story machine (entertainment reels, brand only at the end)
- Idea bank: `content/IDEA_BANK.md`. Scripts: `stories/NNN_*.json` (scenes: prompt, say (Devanagari for TTS), cap (Roman subtitle), move, mood, fx, optional reveal/note).
- Engine: `stories/engine.py` (AI stills -> depth camera moves -> voice -> subtitles -> real Koolhug reveal -> end card "Choose comfort. Choose Koolex." -> piano score).
- Render: workflow `story.yml` (one runner per still, DreamShaper XL Lightning on CPU, ~10 min/still in parallel). Output -> Telegram + `media` branch `stories/`.
- Telegram: `stories` lists scripts, `story` makes the next, `story S004`, `story all`.
- Voice: Sarvam if SARVAM_API_KEY secret exists, else Microsoft neural Hindi (hi-IN-SwaraNeural via edge-tts).

## Auto reels to Drive (no chat needed)
- Workflow `auto.yml` runs every 3 h: `studio/auto_run.py` -> `autowriter.py` (Gemini writes a new Version B Pop script, rule checker, `autolayout.py` places items) -> `creator.py` render -> Gemini visual check (retry up to 3) -> upload to Drive folder "Buffer Upload - Version B Reels" through the Apps Script in `tools/drive-uploader.gs` -> script + `state/auto_reels.json` committed, mp4 backup on `media`.
- Secrets: GEMINI_API_KEY, DRIVE_UPLOAD_URL (Apps Script web app URL), SARVAM_API_KEY1. Stops at `until` (default C122) in state/auto_reels.json.

## Founder reels ("Hi, main Jatin...")
- `studio/founder.py` + `founder.css` (clean big type, large real product photos), `studio/founder_writer.py` (Gemini script, own checker, 7 rotating angles). Reference: `creators/J01_hi_main_jatin.json`.
- Every odd-numbered auto reel is a founder reel, every even one is a Pop reel. A reel that fails the visual check is no longer delivered.
- GitHub skips many scheduled runs, so expect fewer than 7 reels a day.
