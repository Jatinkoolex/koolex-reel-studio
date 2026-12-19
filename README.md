# Koolex Reel Studio

You send a voice file and its script to your Telegram bot, and the finished reel comes back in the same chat.
It runs on GitHub's free cloud computers, so your laptop can be off and it uses no Claude tokens.

---

## One-time setup (about 15 minutes, from a phone or laptop)

### 1. Create the Telegram bot (3 min)
1. Install **Telegram** and open it.
2. Search for **@BotFather** (the one with the blue tick) and tap **Start**.
3. Send `/newbot`.
4. Name: `Koolex Reels`.
5. Username: anything ending in `bot`, for example `koolex_reels_jatin_bot`.
6. BotFather replies with a **token** that looks like `7123456789:AAH...`. Copy it.

### 2. Put the studio on GitHub (8 min, easier on a laptop)
1. Go to **github.com** and **Sign up** (it's free).
2. Click **+** (top right), then **New repository**.
3. Name it `koolex-reel-studio`, choose **Public**, and click **Create repository**.
   It has to be public, because public projects get unlimited free cloud time. Nothing secret goes in it.
4. On the next page click **uploading an existing file**.
5. Unzip `koolex-reel-studio.zip`, open the folder, select **everything inside it** (including the `.github` folder) and drag it onto the page.
6. Click **Commit changes**.

### 3. Give GitHub the bot token (2 min)
1. In your repository, go to **Settings**, then **Secrets and variables**, then **Actions**.
2. Click **New repository secret**.
3. Name: `TG_TOKEN`
4. Secret: paste the token from BotFather, then click **Add secret**.

### 4. Switch it on (1 min)
1. Open the **Actions** tab. If GitHub asks, click **I understand my workflows, go ahead and enable them**.
2. Click **Koolex Reel Studio**, then **Run workflow**, then **Run workflow**.
3. In Telegram, open your bot and tap **Start**. The first person to message the bot becomes its only owner, so do this before anyone else.

Setup is now done.

---

## Every day

1. Send the bot the **voice file**, named like the reel (`B12.mp3` makes a reel called `B12`).
2. Send the **script**: paste it as the caption, or as the next message, with one spoken line per line.
3. You get the reel back in about **10–20 minutes**.

Optional: add a line to the script to choose the look. If you don't, it rotates on its own.

```
theme: keynote        (premium minimal)
theme: infographic    (explainer, paper and charts)
theme: phone          (phone screens)
theme: chalk          (chalkboard)
```

**Need it faster?** On GitHub, go to **Actions**, then **Koolex Reel Studio**, then **Run workflow**, and it checks right away.

---

## Good to know
- **Script lines:** each line in the script should be one spoken sentence or phrase, as you gave it to the voice tool. The bot uses it for exact subtitles.
- **Timing:** GitHub's 10-minute timer is sometimes late by a few minutes.
- **If a reel fails:** the bot tells you why in the chat.
- **Cost:** ₹0. No Claude, no laptop.
