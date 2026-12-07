# kb-custom-skills

Personal custom skills for GitHub Copilot and Agent Skill importers (`skills.sh` layout).

## Skills

| Skill | Path | Description |
|---|---|---|
| `ai-explainer-video` | [`skills/ai-explainer-video/SKILL.md`](./skills/ai-explainer-video/SKILL.md) | 3-stage animated 1080p AI explainer & trend news video production (Outline → Local 1080p MP4 with mobile-readable zero-overlap animation & Frame-0 cover → Automated Bilibili upload + GitHub Pages publishing). |

## Local Install

Copy or symlink any skill directory under `skills/` into `~/.copilot/skills/`:

```bash
cp -R skills/ai-explainer-video ~/.copilot/skills/
```
