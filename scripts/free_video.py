"""Make a short AI video for free by calling a public Hugging Face Space anonymously.

Runs on GitHub's computers from the "Free video" workflow. No key, no account, no cost.
Free Spaces give anonymous visitors only a small amount of GPU time, so a run can be refused
with a "quota" message. Then try again later or try another Space.

Settings come from environment variables: PROMPT, SECONDS, SEED, SPACES (comma list, tried in order),
and SIZE (optional, e.g. 864x1536 for a vertical video).
The video is saved to out/.
"""
import json
import os
import shutil
import sys
import time

from gradio_client import Client

PROMPT = os.environ.get("PROMPT", "").strip()
SECONDS = float(os.environ.get("SECONDS", "3") or 3)
SEED = int(os.environ.get("SEED", "-1") or -1)
SPACES = [s.strip() for s in os.environ.get("SPACES", "Lightricks/LTX-2-3").split(",") if s.strip()]
SIZE = os.environ.get("SIZE", "").lower().replace(" ", "")
WIDTH, HEIGHT = (int(x) for x in SIZE.split("x")) if "x" in SIZE else (None, None)
OUT_DIR = "out"
SUMMARY = os.environ.get("GITHUB_STEP_SUMMARY")


def note(text):
    print(text, flush=True)
    if SUMMARY:
        with open(SUMMARY, "a") as f:
            f.write(text + "\n\n")


def words(p):
    return " ".join(str(p.get(k) or "") for k in ("parameter_name", "label")).lower()


def pick_endpoint(api):
    best, best_score = None, -1
    for name, info in (api.get("named_endpoints") or {}).items():
        params = info.get("parameters") or []
        if not any("prompt" in words(p) and "negative" not in words(p) for p in params):
            continue
        score = 0
        lname = name.lower()
        if "generate" in lname or "video" in lname or "t2v" in lname or "infer" in lname:
            score += 2
        if any(k in lname for k in ("enhance", "example", "upload", "random", "update", "change")):
            score -= 3
        score += sum(1 for p in params if any(k in words(p) for k in ("duration", "second", "frames")))
        if score > best_score:
            best, best_score = name, score
    return best


def value_for(p):
    w = words(p)
    comp = str(p.get("component") or "").lower()
    has_default = p.get("parameter_has_default")
    default = p.get("parameter_default")
    if "prompt" in w and "negative" not in w and "enhance" not in w:
        return PROMPT
    if comp in ("image", "video", "audio", "file", "imageslider"):
        return None
    if "randomize" in w or "random seed" in w or "random_seed" in w:
        return SEED < 0
    if "seed" in w and SEED >= 0:
        return SEED
    if WIDTH and ("width" in w):
        return WIDTH
    if HEIGHT and ("height" in w):
        return HEIGHT
    if "duration" in w or "second" in w:
        return SECONDS
    if "enhance" in w:
        return False
    if has_default:
        return default
    return None


def find_video(obj):
    if isinstance(obj, str):
        return obj if os.path.isfile(obj) else None
    if isinstance(obj, dict):
        for k in ("video", "path", "value", "name"):
            if k in obj:
                found = find_video(obj[k])
                if found:
                    return found
        for v in obj.values():
            found = find_video(v)
            if found:
                return found
    if isinstance(obj, (list, tuple)):
        for v in obj:
            found = find_video(v)
            if found:
                return found
    return None


def try_space(space):
    note(f"### Trying `{space}`")
    client = Client(space, verbose=False)
    api = client.view_api(return_format="dict", print_info=False)
    endpoint = pick_endpoint(api)
    if not endpoint:
        raise RuntimeError("no endpoint with a prompt box")
    params = api["named_endpoints"][endpoint]["parameters"]
    args = [value_for(p) for p in params]
    shown = {(p.get("parameter_name") or p.get("label")): a for p, a in zip(params, args)}
    note(f"Endpoint `{endpoint}` with settings:\n```\n{json.dumps(shown, indent=1, default=str)[:3000]}\n```")
    start = time.time()
    result = client.predict(*args, api_name=endpoint)
    path = find_video(result)
    if not path:
        raise RuntimeError(f"the Space answered but gave no video file: {str(result)[:300]}")
    os.makedirs(OUT_DIR, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    ext = os.path.splitext(path)[1] or ".mp4"
    dest = os.path.join(OUT_DIR, f"free-video-{stamp}{ext}")
    shutil.copy(path, dest)
    note(f"Done in {time.time() - start:.0f} s with `{space}`: `{dest}` ({os.path.getsize(dest) / 1e6:.1f} MB)")
    return dest


def main():
    if not PROMPT:
        sys.exit("Type a prompt first.")
    if not 1 <= SECONDS <= 10:
        sys.exit("Seconds must be between 1 and 10.")
    errors = []
    for space in SPACES:
        try:
            dest = try_space(space)
            if os.environ.get("GITHUB_OUTPUT"):
                with open(os.environ["GITHUB_OUTPUT"], "a") as f:
                    f.write(f"video={dest}\nspace={space}\n")
            return
        except Exception as e:  # try the next Space
            msg = str(e)
            hint = " (its free GPU time for anonymous visitors is used up; try again later)" if "quota" in msg.lower() else ""
            note(f"`{space}` didn't work{hint}: {msg[:500]}")
            errors.append(space)
    sys.exit("No Space made a video: " + ", ".join(errors))


if __name__ == "__main__":
    main()
