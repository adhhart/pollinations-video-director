# Video Director

[![Made with pollinations.ai](https://raw.githubusercontent.com/pollinations/pollinations/main/packages/ui/src/brand/badge-made-with.svg)](https://pollinations.ai/?ref=badge)

A Pollinations agent that turns a prompt into a finished video by
writing code: it plans the shots, generates images and narration with
Pollinations, edits and assembles everything in code (FFmpeg), checks
the result visually, fixes problems it finds, and delivers an MP4
with the prompts, the generated code and what the run cost.

Built for Pollinations quest
[#22497](https://github.com/pollinations/pollinations/issues/22497).

## Two ways to use it

**Hosted Pollinations code agent** — `agent.ts` at the repo root is a
self-contained code agent. It uses the hosted MCP servers
(`pollinations`, `computer`, `ffmpeg`, `visuals`) and returns the
video link. Private while under review; public after approval as a
community publisher.

**Skill bundle** — install into a coding harness or a sandbox you run:

```bash
npx skills add adhhart/pollinations-video-director
```

## Sign-in and API key

**Hosted agent:** sign in with your Pollinations account to use the
hosted code agent. It runs with its own server-side Pollinations
access through the hosted MCP servers, so you do **not** need to
provide an API key to use it.

**Self-hosted reference pipeline / skill bundle:** the operator
running the code supplies their own key. Create or copy a key from
the Pollinations dashboard at
[enter.pollinations.ai](https://enter.pollinations.ai), then pass it
only through the `POLLINATIONS_API_KEY` environment variable:

```bash
export POLLINATIONS_API_KEY="your-pollinations-api-key"
```

Never commit a key to git, paste it into an issue, or share it in
chat. Revoke and replace it in the dashboard if it is ever exposed.

## Reference pipeline

```bash
python3 src/director.py \
  "a lighthouse keeper discovers a glowing whale at dawn" \
  --out lighthouse.mp4 --work examples/lighthouse
```

Steps: text model plans 3 shots (JSON) → `flux.1-schnell` image per
shot → TTS narration per shot → FFmpeg Ken Burns + captions + concat
→ frame extraction + visual check (black frames, caption overflow) →
fix and re-render if needed → MP4 + `run-log.json`.

Default workflow uses **quest credit** (images + narration).
Generated video clips and music are optional **paid extras**: swap the
still-image shot for a video-model clip in the compose step when the
caller has paid credit and asks for it.

## Examples

Two finished videos from two prompts, with prompts, generated code
(`src/director.py`, same for both runs) and cost, are in
[`examples/`](examples/README.md). The run logs show the visual check
finding a caption-overflow problem and the agent fixing it.

## Upstream skills

Used unchanged and credited, vendored under `skills/vendor/` with
licences: `polli` (Pollinations), `ffmpeg-skill` (kajisho5, MIT),
`hyperframes` (HeyGen, Apache-2.0), `manim-composer` (adithya-s-k,
MIT). Shot-planning/visual-check ideas from ViMax (HKUDS, MIT) and
Code2Video (showlab, MIT). No AGPL code; Remotion not used.

## Licence

MIT for the original code in this repository (`agent.ts`,
`src/director.py`, `skills/video-director/`). Vendored skills keep
their own licences.
