# Sharing the SDMX expert with a non-developer (PM) — claude.ai Project

The Claude Code plugin reaches developers in the CLI/IDE. A PM who works in the browser gets the **same knowledge core** through a **claude.ai Project**. You maintain the content once (the `references/*.md` in this plugin) and publish it to both channels.

## Why a Project (not the plugin)

- Claude Code plugins (agents/skills/commands) run in the Claude Code runtime — CLI, IDE, desktop. A PM typically uses **claude.ai** in a browser.
- A **claude.ai Project** gives the PM a dedicated chat with: persistent **custom instructions** (the expert persona) + **Project knowledge** (the reference files). Optionally a **Skill** uploaded to the Project if/when your plan supports skill upload there.

## Setup (≈10 minutes)

1. **Create a Project** in claude.ai → name it e.g. "SDMX / .Stat Expert".
2. **Set the custom instructions** to the expert persona. Reuse the body of `agents/sdmx-expert.md` (the persona + rules), trimmed of Claude-Code-tool-specific lines (no Skill/WebFetch tool references). Keep the core rule: *always distinguish the SDMX standard from the .Stat implementation; .Stat Core is SDMX 2.1-modelled; cite sources; plain-language first for non-developers.*
3. **Add the knowledge** — upload the reference files as Project knowledge:
   - `references/sdmx-information-model.md`
   - `references/sdmx-rest-api.md`
   - `references/sdmx-formats.md`
   - `references/sdmx-versioning-and-urns.md`
   - `references/sdmx-sources-map.md`
   - `references/dotstat-overview-and-architecture.md`
   - `references/dotstat-sdmx-deltas.md`
   - `references/dotstat-api-surface.md`
   - (Skip `dotstat-doc-source-map.md` — its local file paths aren't useful in the browser. Optionally replace with links to the GitLab docs.)
4. **Test** with PM-level questions: "In plain terms, what is a dataflow vs a data structure?", "What does 'embargo' / Point-in-Time mean in our system?", "What's the difference between what SDMX allows and what .Stat supports today?"
5. **Share** the Project with the PM (and anyone else) per your claude.ai plan's sharing options.

## Keeping both channels in sync

- **Single source of truth:** the `references/*.md` in this plugin. When you update them for the dev plugin, re-upload the changed files to the Project knowledge.
- Consider a short checklist in your release notes: *"Updated sdmx-expert references → also refresh the claude.ai Project knowledge."*
- If/when you want this automated, the reference set is plain Markdown, so a small script can push the same files to both the plugin and a Project export — but manual re-upload is fine to start.

## Notes / limits

- claude.ai Projects can't WebFetch your local `.Stat` repos. The PM-facing answers rely on the uploaded references plus the model's general knowledge; for deep/exact specifics the PM should still ask a developer (or the Claude Code agent).
- Don't upload anything secret — these references are all non-sensitive documentation distilled from public specs and the team docs.
