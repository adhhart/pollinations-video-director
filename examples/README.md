# Examples

Two finished videos from two different prompts, each with 3 shots,
voice narration and code-based edits (Ken Burns zoom, burned-in
captions, concat, loudnorm). Generated code: `../src/director.py`
(same code both runs). Full shot prompts and run logs:
`lighthouse/run-log.json`, `photosynthesis/run-log.json`.

## 1. Lighthouse

Prompt: "a lighthouse keeper discovers a glowing whale at dawn, cinematic"

- Video: `lighthouse.mp4` (11.3s, 1280x720)
- Visual check found: `narration too quiet (mean -23.7 dB)`
- Fix applied by the agent: shortened captions, fontsize 34->28,
  loudnorm to -16 LUFS, re-rendered (mean volume now -16.9 dB)

## 2. Photosynthesis

Prompt: "how photosynthesis turns sunlight into sugar, friendly explainer for kids"

- Video: `photosynthesis.mp4` (12.4s, 1280x720)
- Visual check found: `narration too quiet (mean -24.2 dB)`
- Fix applied by the agent: same loudnorm fix, re-rendered

## Cost

Quest (tier) credit only. Balance before the example runs:
2.24162656; after: 2.2233566. Total for both videos including a few
failed model-name probes during development: **0.0183 pollen**
(≈ $0.018). Per video: 1 text plan + 3 images
(`openmoss/moss-image`, 0.002 each) + 3 TTS clips.

Optional paid path (generated video clips / music) was not used:
video models are paid-only and this account holds quest credit only.
The agent supports it on explicit request; see README.
