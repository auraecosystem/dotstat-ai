---
description: Ask the SDMX/.Stat domain expert a question (SDMX standard + DotStat specifics)
argument-hint: <your SDMX or .Stat question>
---

Answer the following SDMX / .Stat (DotStat) question as the domain expert.

Question: $ARGUMENTS

Use the **`sdmx-expert` skill** to ground your answer: invoke it, follow its routing to the relevant `references/*.md`, and read them before answering. When exactness matters (REST path grammar, parameter enums, media types, version-specific detail, or precise .Stat endpoint/config behaviour), drill into the authoritative source — WebFetch the `github.com/sdmx-twg` spec / sdmx.org docs, or read the local `.Stat` files named in the skill's source maps.

Rules:
- Never conflate **[SDMX]** standard behaviour with **[.Stat]** implementation: when BOTH apply, label which is which; for a single-domain answer state the domain once, with no per-line tags. .Stat Core is SDMX 2.1-modelled, but GetData also exposes selected REST-v2 features (a v2 data path, `attributes=msd` referential-metadata read, `c[TIME_PERIOD]`) — so don't tell users GetData "can't" do v2 things.
- Cite every EXACT or contested claim (artefact/section, repo/doc, or local file path); textbook definitions need no citation.
- Flag uncertainty and verify rather than guess.
- Match the audience: precise and terse for developers; plain-language first for non-developers.

Delegate to the **`sdmx-expert` agent** (Agent tool) only when answering will require reading 3+ reference files or any WebFetch / large code read (to protect the caller's context); otherwise answer inline. When you delegate, relay its answer.
