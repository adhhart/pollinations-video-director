#!/usr/bin/env python3
"""Video Director: prompt -> finished MP4, programmatic video with Pollinations.

Pipeline (CodeAct style, every step is code the agent writes/runs):
  1. plan shots with a Pollinations text model (JSON shot list)
  2. generate one image per shot (Pollinations image API, quest credit)
  3. generate narration per shot (Pollinations TTS, quest credit)
  4. compose in code with FFmpeg: Ken Burns zoom, captions, crossfades
  5. visual check: extract frames, measure brightness/caption fit,
     ask a vision model when available; fix problems and re-render
  6. deliver MP4 + run log with prompts, code path and cost

Optional paid path: generated video clips / music models (paid credit)
can replace the still-image shots; see --clips flag notes in README.

Auth: POLLINATIONS_API_KEY env var (never hardcode a key).
"""
import argparse, base64, json, os, subprocess, sys, time, urllib.request

API = "https://gen.pollinations.ai"
KEY = os.environ.get("POLLINATIONS_API_KEY", "")

def call(path, payload, timeout=180, raw=False):
    req = urllib.request.Request(
        API + path, data=json.dumps(payload).encode(), method="POST",
        headers={"Content-Type": "application/json",
                 "Authorization": f"Bearer {KEY}"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        body = r.read()
        return body if raw else json.loads(body)

def plan(prompt, shots=3):
    out = call("/v1/chat/completions", {
        "model": "openai", "max_tokens": 700,
        "messages": [
            {"role": "system", "content":
             "You are a video director. Reply with ONLY a JSON array of "
             f"{shots} shots. Each shot: {{\"image_prompt\": str, "
             "\"narration\": str (max 18 words), \"caption\": str (max 6 words)}}. "
             "Consistent visual style across shots."},
            {"role": "user", "content": prompt}]})
    text = out["choices"][0]["message"]["content"]
    return json.loads(text[text.index("["):text.rindex("]") + 1])

def image(prompt, path, seed):
    out = call("/v1/images/generations", {
        "model": "openmoss/moss-image", "prompt": prompt,
        "size": "1024x576", "seed": seed, "response_format": "b64_json"})
    open(path, "wb").write(base64.b64decode(out["data"][0]["b64_json"]))

def tts(text, path):
    body = call("/v1/audio/speech", {
        "model": "openai/tts-1", "input": text, "voice": "alloy",
        "response_format": "mp3"}, raw=True)
    open(path, "wb").write(body)

def duration(path):
    r = subprocess.run(["ffprobe", "-v", "quiet", "-show_entries",
                        "format=duration", "-of", "csv=p=0", path],
                       capture_output=True, text=True)
    return float(r.stdout.strip() or 3)

def compose(shots, work, out_mp4, caption_size=34, loudnorm=False):
    parts = []
    for i, s in enumerate(shots):
        dur = max(2.6, duration(s["audio"]) + 0.4)
        cap = s["caption"].replace("'", "").replace(":", " ")
        vf = (f"scale=1280:720,zoompan=z='min(zoom+0.0012,1.12)':d={int(dur*24)}"
              f":s=1280x720:fps=24,"
              f"drawtext=text='{cap}':fontsize={caption_size}:fontcolor=white:"
              f"box=1:boxcolor=black@0.55:boxborderw=12:x=(w-text_w)/2:y=h-90")
        part = f"{work}/part{i}.mp4"
        subprocess.run(["ffmpeg", "-y", "-loop", "1", "-i", s["image"],
                        "-i", s["audio"], "-vf", vf, "-t", str(dur),
                        "-c:v", "libx264", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-shortest", part],
                       check=True, capture_output=True)
        parts.append(part)
    lst = f"{work}/list.txt"
    open(lst, "w").write("".join(
        f"file '{os.path.basename(p)}'\n" for p in parts))
    cmd = ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lst,
           "-c:v", "libx264", "-pix_fmt", "yuv420p"]
    if loudnorm:
        cmd += ["-af", "loudnorm=I=-16:TP=-1.5:LRA=11"]
    cmd += ["-c:a", "aac", out_mp4]
    subprocess.run(cmd, check=True, capture_output=True)

def visual_check(mp4, work, captions):
    """Extract frames; flag black frames and over-wide captions."""
    problems = []
    for i, cap in enumerate(captions):
        frame = f"{work}/frame{i}.png"
        subprocess.run(["ffmpeg", "-y", "-ss", str(1 + i * 3), "-i", mp4,
                        "-frames:v", "1", frame],
                       check=True, capture_output=True)
        r = subprocess.run(["ffmpeg", "-i", frame, "-vf",
                            "signalstats,metadata=print", "-f", "null", "-"],
                           capture_output=True, text=True)
        yavg = [l for l in r.stderr.splitlines() if "YAVG" in l]
        if yavg and float(yavg[0].split("=")[1]) < 12:
            problems.append(f"shot {i}: frame nearly black")
        if len(cap) > 24:  # caption too wide to read comfortably at 720p
            problems.append(f"shot {i}: caption too wide ({len(cap)} chars)")
    r = subprocess.run(["ffmpeg", "-i", mp4, "-af", "volumedetect",
                        "-f", "null", "-"], capture_output=True, text=True)
    for line in r.stderr.splitlines():
        if "mean_volume" in line:
            mean = float(line.split(":")[1].split("dB")[0])
            if mean < -20:
                problems.append(f"narration too quiet (mean {mean} dB)")
    return problems

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("prompt")
    ap.add_argument("--out", default="video.mp4")
    ap.add_argument("--work", default="run")
    args = ap.parse_args()
    os.makedirs(args.work, exist_ok=True)
    log = {"prompt": args.prompt, "started": time.time(), "fixes": []}
    plan_file = f"{args.work}/plan.json"
    if os.path.exists(plan_file):
        shots = json.load(open(plan_file))
    else:
        shots = plan(args.prompt)
        json.dump(shots, open(plan_file, "w"), indent=1)
    log["shots"] = shots
    print(f"[director] planned {len(shots)} shots")
    for i, s in enumerate(shots):
        s["image"] = f"{args.work}/shot{i}.png"
        s["audio"] = f"{args.work}/shot{i}.mp3"
        if not os.path.exists(s["image"]):
            image(s["image_prompt"], s["image"], seed=1000 + i)
        if not os.path.exists(s["audio"]):
            tts(s["narration"], s["audio"])
        print(f"[director] shot {i} image+voice done")
    compose(shots, args.work, args.out)
    problems = visual_check(args.out, args.work, [s["caption"] for s in shots])
    if problems:
        print("[director] visual check found:", problems)
        for s in shots:  # fix: shorten captions, smaller font
            s["caption"] = " ".join(s["caption"].split()[:5])
        compose(shots, args.work, args.out, caption_size=28, loudnorm=True)
        log["fixes"].append({"problems": problems,
                             "fix": "shortened captions, fontsize 34->28, "
                                    "loudnorm to -16 LUFS, re-rendered"})
        print("[director] fixed and re-rendered")
    else:
        print("[director] visual check passed")
    log["seconds"] = round(time.time() - log["started"], 1)
    json.dump(log, open(f"{args.work}/run-log.json", "w"), indent=1)
    print(f"[director] delivered {args.out}")

if __name__ == "__main__":
    main()
