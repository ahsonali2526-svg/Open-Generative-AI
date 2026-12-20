# Make a video with one button

This repo has a **Make a video** button (a GitHub Actions workflow). You type a prompt,
it asks [Muapi.ai](https://muapi.ai) to make the video, waits for it, and saves the
video for you to download.

**Every real run charges your Muapi balance.** A dry run is free.

## Step 1: save your Muapi key as a secret (once)

1. Make a key in your Muapi account (muapi.ai, API keys). Never paste it in a chat,
   an issue or a file in this repo.
2. In this repo on GitHub, open **Settings**, then **Secrets and variables**, then **Actions**.
3. Tap **New repository secret**.
4. Name: `MUAPI_API_KEY`. Secret: paste your key. Tap **Add secret**.

GitHub hides the secret from everyone, including the workflow's logs.

**Want to test for free first?** Muapi's docs say you can create a "Sandbox (Testing)"
key in your dashboard. It costs nothing and returns mock data instead of a real video.
Save that as `MUAPI_API_KEY`, press the button once to check everything works, then
update the secret with your real key.

## Step 2: make a video

1. Open the **Actions** tab, then **Make a video** on the left.
2. Tap **Run workflow**, fill in the boxes, and tap the green **Run workflow**.
3. When the run turns green (usually a few minutes), open it and download **video**
   at the bottom of the page. It's a zip with the .mp4 inside. It stays there for 30 days.

## Settings and cost

Prices are from Muapi's own pages on 20 Dec 2026 and may change, so check muapi.ai.

| Model | What it costs | Notes |
|---|---|---|
| `grok-imagine-text-to-video` (default) | about $0.025 per second at 480p, $0.05 per second at 720p. The default 6 s at 480p is about **$0.15** | 6 to 30 seconds; 9:16, 16:9, 1:1, 2:3, 3:2 |
| `wan2.2-text-to-video` | about **$0.30** per clip | always 5 seconds; 9:16 or 16:9 |

- **max_cost_usd** (default $1): the run stops before sending anything if the
  estimate is higher. Raise it on purpose for longer videos.
- **dry_run**: checks your settings and shows the cost without contacting Muapi.

## Good to know

- This repo is public, so anyone can see the run page, including your prompt, and
  anyone signed in to GitHub can download the video. Make the repo private in
  Settings if you want them hidden.
- If a run fails, the red step says why in plain words (missing key, low balance,
  wrong setting). Nothing is charged when it fails before the request id appears.
