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

## Cine reels = the current standard (Dec 2026, Jatin: "one very nice reel beats five bad ones")
- `cine/`: real 3D world (three.js, `engine.js`: sets shop, phone, parcel, road, bubbles, trio, hero, store; themes night/peach/mint/lilac/dusk), one continuous camera.
- `cine/scripts/P*.json` = hand-written bank. When all are in `state/cine.json` done, `writer.py` writes new ones (hard checks + critic >= 8).
- `voice.py`: whole script in one take. Google `gemini-3.8-flash-tts` (per-line `tone`) and Sarvam `bulbul:v4-flash` persona ids (plain names like "aditya" silently fall back to old v3!). Voices in `cast.json` won a scored audition.
- `auto.yml`: prep (voice, timing) -> 10 parallel renders -> finish (music, loudness, quality gate) -> `creators/list.txt` on `media` -> Drive Apps Script (hourly).
- Preview locally: `python cine/shoot.py cine/scripts/X.json - out.jpg` (contact sheet), add `0,5,8` for chosen seconds.
- Drive: the script deployed in Jatin's account is the older one: it only copies files named `C<number>-*.mp4` and never deletes. Cine reels are therefore delivered as C101- (= P01), C102- ...
- Tone: respectful "aap", never bossy ("mujhe log chahiye" was rejected), one idea/metaphor per film. Old Pop and founder reels are retired from the automation.
- More worlds (27 Dec): studio, scale, cake, pitch (scoreboard flip; `id` makes a second copy), door (name plate flip), two (dialogue, `text` = bubble), hand (finger-down game, `cards`). Dialogue films: each line has `who` a/b, `cast` = list of {"a": voice, "b": voice} (Achird+Gacrux, Achird+Erinome, Leda+Puck scored 9).
- Every film says "creators" early (yellow pill + voice). On-screen cards must carry the story on mute. No invented testimonials, not even in sketches.
- State = one file per reel in `state/cine/`. Runs can be parallel (2 render at once, others queue). Re-render under a new name: spec key `ver` ("-v2"). Takes under 8.5 trigger more takes.
- Always look at the FINISHED mp4 (media branch `creators/`), not only the preview.

## Different looks (27 Dec night; Jatin: "completely different, non-stop, premium, until I say stop")
- Never make two reels in a row in the same look. Spec key `engine` picks a flat film engine (canvas 2D, 0.03 s/frame): `pixel` 8-bit game, `paper` self-drawing notebook, `bill` receipt printer, `type` giant letters, `chat` group chat, `rashi` horoscope cards, `lux` perfume ad on real photos, `flap` station board, `saanp` snakes and ladders, `shaadi` invitation card, `mausam` weather report, `chalk` blackboard. No `engine` = 3D world, with optional `look`: `doc` wildlife film, `news`, `silent` (black and white, `colour` on a shot brings colour), `vhs` teleshopping. New 3D sets: wild, news, report, museum.
- Files: `cine/flat.js` (base class: hook2 headline, pill subtitle) to `flat7.js`; register new ones in `cine/index.html`. Music moods and sound effects: `cine/score.py`.
- Each concept should be an Indian everyday format people already love, with STORE as the payoff inside the story, not after it.
- Render waves: `gh workflow run auto.yml -f script=scripts/X.json`; push to main first (scripts/push may need a pull --rebase retry).
- Ideas not made yet: court case (Creator vs Thank You), lift/elevator pitch in a real lift, cooking show recipe, exam paper, auto-rickshaw meter, treasure map, puppet show, origami, metro map, KBC-like quiz must stay generic.

## Self-explaining rule (27 Dec, strongest rule)
- A viewer sees ONE reel. Every film must say: who it is for (creators), the problem, what Koolex is (Indian brand), what Koolhug is (soft toy + hot water bottle), the store in their own name, that they earn on every sale, that Koolex does payment/delivery/support, any follower count + public account, comment STORE -> DM. Scripts P50+ follow it. P30-P47 mostly do not.
- Voice tone: natural, full conversational sentences. Acting tones ("comic horror", "thrilled") ruined C142.
- Voice limits: `gemini-3.8-flash-tts` = 10 requests/day per key (4 keys, ~40 takes/day, resets about 1:30 pm IST). Never fall back to the lite model. Sarvam persona `sunny_hi_reels` has a separate quota (single narrator only; dialogue needs Gemini).
- A take score of exactly 8.5 can mean "not scored"; read `note`.
- More flat engines: `rasoi` (cooking), `split` (two creators), `demo` (store on a phone), `naksha` (treasure map), `lift` (doors per floor), `auto` (rickshaw ride), `kathputli` (puppet show), `call` (phone call), `case` (detective board), `adaalat` (court), `jaadu` (magic show), `radio` (vintage radio), `panja` (claw machine), `patang` (kites), `calendar` (2026 to 2027 pages), `mela` (giant wheel), `cinema` (cinema hall), `dabba` (tiffin tiers), `chitthi` (long handwritten letter), `chauraha` (village crossroads, story with a twist), `diya` (night town, lamp maker, story with a twist), `beej` (bird grows a forest, puddle twist), `naav` (boatman, fog lifts and the boat is a phone), `darzi` (tailor will not sell one coat, the label inside has your name), `rail` (night train, the ticket shows the problem, coaches carry the offer), `suraj` (funny: the sun takes leave, tiny round planet turns, sun = ring light), `gullak` (emotional: clay bank breaks, only thank-you slips; glass banks carry the offer), `daud` (race won in someone else's jersey, relay team carries the offer), `khilone` (real Koolhug photos talk on a night shelf, then look into your camera), `ret` (sand castles wiped by waves, a wave leaves writing, store on rock), `pinjra` (paper craft: open cage, bars are doubts, each doubt answered and torn), `comic` (pop-art: hoarding vs a friend's word, city windows light into a heart, comic panels), `rocket` (all ready but one button missing, the button is the store; planets carry the offer), `shatranj` (chess: the pawn's shadow is a crowned creator, pieces carry the offer), `gallery` (museum: the costliest frame is empty, cloth falls, it is a mirror and visitors turn to you), `cheenti` (macro garden: camera climbs the tower on an ant's back, each cube is a creator's work, cubes become the store), `safar` (one endless zoom: phone, room, building, city, planet and back home, `z` = [[fraction, level, seconds]]), `ekpercent` (comedy: your phone talks with 1% battery, bold colour per beat, phone acts with face and hands), `signal` (true-or-false game on a highway: signs ask, traffic light answers, car drives only on the truth), `jinn` (two-voice comedy: lamp spirit offers three wishes, Koolex already does them all), `iceberg` (the reel is the tip, camera dives past the hidden work to a treasure chest on the sea floor, submarine opens the store), `tapri` (two friends, chai and rain: two-voice talk, big acting faces, best characters so far), `commentary` (two cricket commentators with headsets call a creator's day on a big LIVE screen), `khoya` (lost-and-found counter, two voices: the unclaimed box has the creator's name, her store is inside), `domino` (satisfying chain reaction: reel, views, trust, order fall; the coin rolls to someone else until the track is turned), `scanner` (airport X-ray: "doubt us, then check us", five questions as bags, answers the scam worry), `balcony` (two mothers gossip on the balcony, two voices), `vending` (machine takes reels and gives only thank-you; it is someone else's, Koolex wheels in yours), `aaina` (creator and her talking mirror at night, two voices), `samay` (time machine, two versions of 2027 in a round window), `bhoot` (comedy, the ghost of exposure in a power cut, lights come on with the store, two voices), `lori` (lullaby-calm, creator sleeps while her reel works), `origami` (a sheet really folds: bird flies to someone else, then your store), `dakiya` (postman passes your house every day, today he stops with a letter), `marks` (red-pen report card of a brand deal: A+ in all, earnings = thank you, deal fails, new card), `vimaan` (captain speaks: earnings took another flight, plane lands at your store), `haathi` (parable: big elephant, thin rope = the idea that only brand deals pay; rope snaps, store on its back), `nai` (barber shop talk, two men's voices), `pipe` (pipe puzzle: your tap fills someone else's bucket, one joint turns), `tota` (street fortune parrot picks three cards), `shehad` (bee makes honey, a hand takes the jar; next jar is yours), `dadaji` (grandfather hears influenza for influencer, two-voice comedy), `concert` (your stage, someone else's ticket money; next show has your name), `class` (maths teacher and student, answers in chalk, two voices), `dophone` (two phones talk: one rings with orders, the creator's is silent), `chalaan` (traffic policeman fines a creator for working free, two men's voices), `magnet` (your reel is a magnet, orders drop into someone else's box; change the box), `rassa` (tug of war for your earnings, Koolhugs join your side), `talaab` (fishing pun: the reel is yours, the fish land in someone else's basket), `ganna` (sugarcane juice cart: your effort, someone else's glass), `toll` (highway: your reel is the road, the toll gate is someone else's; road ends at your store), `murga` (rooster and cow at dawn, two voices, comedy), `jugnu` (fireflies light someone else's shop, then 500 of them draw your store), `moza` (laundry: the 'mehnat' sock is found, the 'kamai' sock hangs on someone else's line), `library` (the book of your work is issued in someone else's name, two voices), `girgit` (chameleon changes colour for every brand, then keeps its own), `band` (wedding band player, the envelope goes to someone else's pocket), `gps` (talking map refuses the free-work turn, moving 3D-style city, two voices), `puzzle` (jigsaw: the middle piece, earnings, is in someone else's pocket; the store piece fits), `chashma` (eye test: last line is blurred, new glasses show S T O R E, two voices), `matka` (potter's wheel, someone else's stamp on your pot, then your own name), `fridge` (2 am: the fridge talks, only thank-yous inside, two voices), `mirchi` (tiny chilli laughed at by big vegetables, then the pan explodes: small following, full effect), `chuha` (two mice and the cheese trap: is this offer a trap? two voices), `kitaab` (pop-up story book: `pop` = [cutout, x, width, depth 0-2, delay fraction, lift on a stick]).

## Voice rule (28 Dec, Jatin: "voiceovers are the main part"; he left every choice to me, so do not ask him for a voice again)
- Measured: the reels he loved (C101-C106, C115) use Gemini Achird / Iapetus, 74-96 words, 2.0-2.4 words a second. C180-C190 were 125-155 words sped up 14% by unscored Sarvam personas: too rushed.
- So: cast g:Achird + g:Iapetus, at most about 115 words, few commas, no speed-up (make.py caps it at 3%), a voice that no judge has scored is never used unless it is one of these two.
- New films from P91: written in `cine/new.py` (function `film`).
- Better versions of C180-C190: `cine/v2.py` writes `scripts/P8x-*-v2.json`. Gemini quota resets about 1:30 pm IST. Sarvam credits ran out on 28 Dec (402).
- Two voices also work on gemini-3.1 now (`film(..., who='baba', tone={a,b}, cast=[{a,b}])`).
- Write full flowing sentences, not fragments (P112: 8.0 -> 9.2 after joining lines and the tone "warm storyteller sharing a small memory with a close friend, alive and expressive, natural ups and downs").
- NEVER pause for a quota (28 Dec, Jatin was angry about it). `voice.gemini_say` uses the same Achird / Iapetus on `gemini-3.1-flash-tts-preview` and `gemini-2.5-flash-preview-tts`, which have their own daily limits. If one road is closed, find another at once; keep building in the meantime.
- Before a render, test a new engine at a frame every 0.3 s (shoot.py with a list of seconds): a short move can crash between the preview frames (P138: a method named `spec` hid `this.spec`).
- If only the pictures of a run failed, fix the code, push, then `gh run rerun <id> --failed`: it takes the newest code and keeps the scored voice (kept 5 days). Do not start a new run, that spends voice quota.
