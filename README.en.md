# Digital Human Video Coach

[简体中文](README.md) | English

A resumable, environment-aware workflow skill that guides creators end-to-end through digital-human video production—from local readiness auditing and platform onboarding to test clips, final 60–90s deliverables, and pipeline automation.

## One-Line Install

```bash
npx skills@latest add Piloting06/digital-human-video-coach
```

Or copy `skills/digital-human-video-coach` into `~/.codex/skills/` and restart your agent client.

## Automated Readiness Audit

- Detects existing links, videos, audio samples, portraits, screenshots, and scripts in context;
- Checks local toolchains (`Node.js`, `Python`, `FFmpeg`, `Codex`, `Claude`) and installed video/voice/browser skills;
- Verifies whether provider configs (e.g., Fish Audio, HeyGen) exist **without ever printing secret values**;
- Reports reachable milestones, hard blockers, fallback routes, and next concrete actions.

## Stage-by-Stage Production Route

1. Automated environment readiness audit;
2. Route selection (public vs. personal avatar, free vs. low-cost tier);
3. Guided platform onboarding and read-only account verification;
4. Authorized face and voice asset preparation;
5. 10–20s standalone voice and avatar smoke tests;
6. 20–30s subtitled test composite;
7. 60–90s final video with playback verification;
8. Incremental automation once single-shot generation is verified.

Every stage logs completion evidence and a single next action so work resumes cleanly across sessions.

## Safety Boundaries

- Operates strictly on the user's own or explicitly authorized face/voice assets;
- Never reads, logs, or commits credential values;
- Requires explicit user confirmation prior to paid generation, biometric uploads, or public publishing;
- Recommends transparent disclosure of AI-generated digital avatars.

## Repository Layout

```text
skills/digital-human-video-coach/
├── SKILL.md
├── agents/openai.yaml
├── scripts/
│   ├── audit_readiness.py
│   └── coach_progress.py
└── references/
```

## License

Released under the [MIT License](LICENSE).
