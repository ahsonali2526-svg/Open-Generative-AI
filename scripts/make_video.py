#!/usr/bin/env python3
"""Make one video through Muapi.ai and save it to out/.

Reads the Muapi key only from the MUAPI_API_KEY environment variable
(a GitHub repository secret). The key is never printed or written to a file.
Uses only the Python standard library.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

API_BASE = "https://api.muapi.ai/api/v1"

# Prices from Muapi's own pages, read 20 Dec 2026. Check muapi.ai for changes.
MODELS = {
    "grok-imagine-text-to-video": {
        "aspects": ["9:16", "16:9", "1:1", "2:3", "3:2"],
        "resolutions": ["480p", "720p"],
        "durations": (6, 30),
        "price_per_second": {"480p": 0.025, "720p": 0.05},
    },
    "wan2.2-text-to-video": {
        "aspects": ["16:9", "9:16"],
        "resolutions": ["480p", "720p"],
        "fixed_duration": 5,
        "price_per_run": 0.30,
    },
}


def fail(msg):
    print(f"::error::{msg}")
    sys.exit(1)


def build_request(model, prompt, aspect, resolution, duration):
    spec = MODELS.get(model)
    if not spec:
        fail(f"Unknown model {model}. Choose one of: {', '.join(MODELS)}")
    if not prompt.strip():
        fail("The prompt is empty. Type what the video should show.")
    if aspect not in spec["aspects"]:
        fail(f"{model} takes aspect ratios {', '.join(spec['aspects'])}, not {aspect}.")
    if resolution not in spec["resolutions"]:
        fail(f"{model} takes {', '.join(spec['resolutions'])}, not {resolution}.")
    payload = {"prompt": prompt.strip(), "aspect_ratio": aspect, "resolution": resolution}
    if "durations" in spec:
        lo, hi = spec["durations"]
        if not lo <= duration <= hi:
            fail(f"{model} takes {lo} to {hi} seconds, not {duration}.")
        payload["duration"] = duration
        cost = duration * spec["price_per_second"][resolution]
        seconds = duration
    else:
        seconds = spec["fixed_duration"]
        cost = spec["price_per_run"]
    return payload, round(cost, 3), seconds


def call(method, url, key, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method)
    req.add_header("x-api-key", key)
    req.add_header("Content-Type", "application/json")
    req.add_header("User-Agent", "open-generative-ai-make-video")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        detail = e.read().decode(errors="replace")[:300]
        if e.code in (401, 403):
            fail(f"Muapi refused the key ({e.code}). Check the MUAPI_API_KEY secret. {detail}")
        if e.code == 402:
            fail(f"Muapi says the balance is too low (402). Add credits at muapi.ai. {detail}")
        fail(f"Muapi answered {e.code}: {detail}")


def main():
    model = os.environ.get("MODEL", "grok-imagine-text-to-video")
    prompt = os.environ.get("PROMPT", "")
    aspect = os.environ.get("ASPECT", "9:16")
    resolution = os.environ.get("RESOLUTION", "480p")
    duration = int(os.environ.get("DURATION", "6") or 6)
    max_cost = float(os.environ.get("MAX_COST_USD", "1") or 1)
    dry_run = os.environ.get("DRY_RUN", "false").lower() == "true"

    payload, cost, seconds = build_request(model, prompt, aspect, resolution, duration)
    print(f"Model: {model}")
    print(f"Settings: {seconds} s, {resolution}, {aspect}")
    print(f"Estimated cost: about ${cost:.2f} from your Muapi balance")
    summary = os.environ.get("GITHUB_STEP_SUMMARY")

    if cost > max_cost:
        fail(f"Estimated ${cost:.2f} is above your limit of ${max_cost:.2f}. Raise max_cost_usd to go ahead.")

    if dry_run:
        print("Dry run: nothing was sent to Muapi and nothing was charged.")
        print("Request that would be sent:")
        print(json.dumps(payload, indent=2))
        if summary:
            with open(summary, "a") as f:
                f.write(f"### Dry run, nothing charged\n\n{model}, {seconds} s, {resolution}, {aspect}, about ${cost:.2f}\n")
        return

    key = os.environ.get("MUAPI_API_KEY", "").strip()
    if not key:
        fail("No Muapi key found. Add a repository secret named MUAPI_API_KEY (see MAKE-A-VIDEO.md).")

    submit = call("POST", f"{API_BASE}/{model}", key, payload)
    request_id = submit.get("request_id") or submit.get("id")
    if not request_id:
        fail(f"Muapi gave no request id: {json.dumps(submit)[:300]}")
    print(f"Muapi request id: {request_id}")

    deadline = time.time() + 25 * 60
    result = {}
    while time.time() < deadline:
        time.sleep(5)
        result = call("GET", f"{API_BASE}/predictions/{request_id}/result", key)
        status = result.get("status", "")
        print(f"Status: {status}")
        if status == "completed":
            break
        if status in ("failed", "cancelled"):
            fail(f"Muapi says the video {status}: {result.get('error') or 'no reason given'}")
    else:
        fail(f"Gave up waiting after 25 minutes. Request id {request_id} may still finish in your Muapi dashboard.")

    outputs = result.get("outputs") or []
    url = outputs[0] if outputs else (result.get("url") or (result.get("output") or {}).get("url"))
    if not url:
        fail(f"Muapi finished but gave no video address: {json.dumps(result)[:300]}")

    os.makedirs("out", exist_ok=True)
    path = os.path.join("out", f"video-{request_id}.mp4")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "open-generative-ai-make-video"})
        with urllib.request.urlopen(req, timeout=300) as r, open(path, "wb") as f:
            f.write(r.read())
    except Exception as e:  # noqa: BLE001
        fail(f"The video was made but the download failed ({e}). Muapi link: {url}")
    size_mb = os.path.getsize(path) / 1e6
    print(f"Saved {path} ({size_mb:.1f} MB)")
    if summary:
        with open(summary, "a") as f:
            f.write(f"### Video ready\n\n{model}, {seconds} s, {resolution}, {aspect}, about ${cost:.2f}\n\n"
                    f"Download it from the **video** artifact at the bottom of this page.\n")


if __name__ == "__main__":
    main()
