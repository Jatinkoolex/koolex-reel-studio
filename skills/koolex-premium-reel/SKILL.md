---
name: koolex-premium-reel
description: Master playbook for Koolex reels at a "$1,000 editor" level — which effect to use for each story beat, motion rules, pacing, captions, sound. Read before building or upgrading any Koolex reel.
---

# Koolex premium reel playbook

Goal: a viewer thinks "this is too good" in the first second and watches to the CTA.
Tools: HyperFrames (`skills/hyperframes`) + its ~450 blocks (`tools/get-blocks.sh`), GSAP (`skills/gsap`),
3D Fluent emoji, fonts, three.js, lottie-web (`tools/get-assets.sh`). Remotion skills are reference only.

## 0. Workflow
1. Timing table from the voice (script alignment or speech-to-text). Every visual lands on its word (±0.1s).
2. Beat grid: `npx hyperframes beats --json` on the music; snap cuts and pops to beats near the words.
3. Storyboard: one idea per scene, new visual every 1.5–3s, one contrast moment + one reveal moment.
4. Pull the block for each beat (table below) → restyle to Koolex colours/fonts → never hand-build what a block does.
5. Render a contact sheet, look, fix, then render final. Check stills from the final MP4.

## 1. Beat → best blocks (search more with `npx hyperframes catalog --query "..."`)
| Story beat | First choice | Alternatives |
|---|---|---|
| Hook (frame 0 must already show it) | `headline-slam`, `char-slam-explode` + `product-turntable` (real Koolhug photo) | `kinetic-center-build`, `zoom-through-transition`, `glass-shard-title` |
| "Imagine…" / realisation | `push-in` + `rack-focus` + `vignette` (slow, dim) | `light-leak`, `flash-through-white`, `focus-blur-resolve` |
| Your own store (reveal) | `typewriter`/`typed-prompt` of "Riya's Store" + `ui-3d-reveal` | `vfx-iphone-device`, `parallax-device-dive`, `browser-device-stage` |
| Orders coming in | `notification-cascade`, `notification-pileup`, `native-notification-pop` | `count-up` (order count only, never ₹), `number-wheel`, `slot-machine-roll` |
| Contrast (brand busy vs creator empty) | `comparison-split` | `before-after-wipe`, `gooey-split`, `split-tilt-cards` |
| Koolex handles everything | `marker-checklist-card` + `success-check` | `stagger-cascade`, `three-orbiting-cards`, `grid-card-assemble` |
| Wrong idea ("need big followers") | `strikethrough-replace`, `rgb-glitch-text` | `glitch`, `text-state-swap`, `caret-swap` |
| You choose the split | `settings-toggle-flow` (slider/toggle, no numbers) | `toggle-flip`, `card-resize` |
| Dream / earn moment | `confetti` + `badge-pop` + `light-sweep-pass` | `spring-pop`, `sun-burst`, `godrays` |
| CTA "Comment STORE" | `typed-prompt` in a comment box + `press-ripple`/`gesture-tap` + `cta-lockup` | `onboarding-stepper-flow` for 3 steps, `logo-sting` end |
| Transitions (vary every cut) | `whip-pan-cut`, `zoom-through-transition`, `match-cut` | `transitions-*` packs, `chromatic-aberration-wipe`, `iris-reveal`, `torn-paper-rip` |
| Captions | `caption-pill-karaoke` (word lights up) | `caption-kinetic-slam` for punch lines, `caption-highlight`, `caption-emoji-pop` |
| Texture / finish | `grain-overlay` (subtle) + `vignette` | `gloss-sweep`, `organic-light-leak-overlay` |
| Backgrounds | `mesh-gradient-bg` in brand pastels | `aurora-drift`, `flowing-gradient`, `dynamic-grid` |
| Camera life | `camera-shake` on impacts, `parallax-zoom`, `camera-rig-depth-stack` | `focus-rack`, `pull-back-reveal`, `yt-camera-move` |

Blocks with real brands (chatgpt-, claude-, spotify-, tiktok-, yt-, reddit-, x-post, apple-, slack-, instagram-follow,
macos-, ios26-, heygen-) may be used only after rebranding to a generic UI. Never show a real logo.

## 2. Motion rules (what makes it look expensive)
- Never linear. Entrances `expo.out`/`power3.out` 0.4–0.7s; pops `back.out(1.7)`; exits faster than entrances (0.25s, `power2.in`).
- Anticipation + overshoot: small pull-back before a big move, slight overshoot and settle after.
- Stagger groups 0.04–0.08s per item; letters 0.02–0.03s. Nothing appears all at once.
- Three depth layers per scene (background drift, mid content, foreground accent) moving at different speeds.
- Something is always moving (slow drift/scale 1.00→1.04), but only one focal point at a time.
- Motion blur on fast moves; camera shake only on impacts (≤0.4s).
- Hold every text long enough to read (≈1s per 3 words). Fast cuts, slow reading.

## 3. Pacing
- 0–1.5s: hook with motion + bold claim. No logo intro, no fade from black.
- New visual every 1.5–3s; vary transition type each cut (never the same twice in a row).
- Slow down (push-in, dim) on the realisation line; speed up (flash, beat drop, fast cuts) right after.
- CTA held ≥3s; last frame repeats the CTA.

## 4. Look
- Navy #0e1b4d anchor; gradient #ff5c93→#a35cff→#4f8bff only on 1–2 key words; pastel backgrounds.
- Fonts: Poppins 800/900 headlines, Baloo 2 for playful Hinglish; solid text, no glow/neon.
- Icons: Fluent 3D emoji (clay 3D) instead of flat emoji. Product: real Koolhug photos only, cut-out, soft shadow.
- Safe zone 1080×1920: content in x 120–960, y 240–1460; captions y 1380–1460.

## 5. Sound
- Voice is king; music about −22 dB under it, ducking while she speaks. Different music style every reel.
- SFX on every visual hit, quiet: pop (text), whoosh (transition), tick (typing), ding (notification),
  impact-bass (slam), riser before the drop, sparkle (dream), glitch (wrong idea). Files: `skills/hyperframes/media-use/audio/assets/sfx`.

## 6. Brand rules
No ₹/commission/earnings amounts, no refunds, no fake people/testimonials/real brands. Every line subtitled.
The video must make sense to someone who has never heard of Koolex, even on mute.
