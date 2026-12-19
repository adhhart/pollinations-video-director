# Problems report (quest #22497)

Problems and limitations hit while building Video Director, each with
steps to reproduce and a suggested fix. Also filed as a linked issue
on pollinations/pollinations.

1. **Image model aliases in docs/quests do not resolve.**
   `flux.1-schnell` (used in quest examples) returns
   `400 Invalid model or alias` on `POST /v1/images/generations`;
   the working quest-credit model is `openmoss/moss-image`.
   Reproduce: POST that model id. Fix: keep a stable alias for the
   cheapest quest-credit image model, or return the closest valid
   model ids in the error.

2. **TTS returns raw audio bytes, image returns JSON.**
   `POST /v1/audio/speech` returns binary MP3 while
   `/v1/images/generations` returns JSON with `b64_json`. A client
   written against one shape breaks on the other.
   Fix: document response shapes per endpoint in the OpenAPI spec,
   or support `response_format: "b64_json"` on speech too.

3. **No quest-credit video model.**
   Every video model is paid-only, so the "optional generated clips"
   path cannot be demonstrated on quest credit at all, and the
   `use_video_model` quest is unreachable without a top-up.
   Fix: one low-res/short quest-credit video model, even heavily
   rate-limited.

4. **Hosted agent limits shape the design.**
   Code agents get 16 MCP calls, 64 outgoing requests and 5s CPU per
   request; a 5-shot video (plan + 5 images + 5 TTS + compose +
   check + fix) is close to the MCP call ceiling, and `machines`
   is unavailable to agent tokens, so composition must go through
   `computer`/`ffmpeg` MCP with 60s command limits.
   Fix: raise MCP call ceiling for media agents, or let agent tokens
   call `machines` with the caller's permissions.

5. **No claim endpoint for quests.**
   Quest rewards can only be claimed in the dashboard; the API only
   exposes `GET /account/quests`. Agents that earn quests cannot
   finish the loop. Fix: `POST /account/quests/{id}/claim`.
