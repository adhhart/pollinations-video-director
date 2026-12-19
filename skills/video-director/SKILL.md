---
name: video-director
description: Turn one prompt into a finished MP4 by writing code. Plans shots, generates images and narration with Pollinations (quest credit), composes with FFmpeg in code, visually checks frames, fixes problems, delivers the video with prompts, code and cost. Use when asked to make a video from a prompt.
---

# Video Director

Programmatic video ("video as code") driven by an agent that acts by
writing code. Built for Pollinations quest #22497.

## Install

```bash
npx skills add adhhart/pollinations-video-director
```

## Workflow

1. **Plan** — split the prompt into 3–5 shots; per shot: image prompt
   (one consistent style), narration (≤18 words), caption (≤6 words).
2. **Generate** — Pollinations image model per shot (16:9) and TTS
   narration per shot, via the vendored `polli` skill. Default path
   runs on quest credit. Generated video clips and music are optional
   paid extras; only on explicit request.
3. **Compose in code** — FFmpeg script per the vendored `ffmpeg-skill`:
   Ken Burns zoom on stills, burned-in captions, narration muxed,
   shots concatenated with one codec. For HTML/CSS compositing use the
   vendored `hyperframes` skill; for explainer/math shots use the
   vendored `manim` skill.
4. **Visual check** — extract one frame per shot, look at them, check
   black frames, caption overflow, aspect ratio, narration length.
   Found a problem? Fix the code and re-render before delivering.
5. **Deliver** — MP4 link/file, shot prompts, composition code, run
   cost, and any problem found + fixed.

Reference implementation: `src/director.py` in this repository
(`POLLINATIONS_API_KEY=... python3 src/director.py "your prompt"`).

## Upstream skills (unchanged, credited)

Vendored verbatim under `skills/vendor/` with their licences:

- `polli` — Pollinations CLI skill (Pollinations)
- `ffmpeg-skill` — kajisho5, MIT
- `hyperframes` — HeyGen, Apache-2.0
- `manim` (manim-composer) — adithya-s-k, MIT

Shot-planning and visual-check ideas follow ViMax (HKUDS, MIT) and
Code2Video (showlab, MIT). No AGPL code. Remotion is not used.
