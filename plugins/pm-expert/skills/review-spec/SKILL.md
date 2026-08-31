---
name: review-spec
description: >-
  Review a .Stat Suite ticket, specification or requirements document for readiness before it
  moves on — against the literal PO Definitions of Done (a bug clear enough to identify and
  reproduce; a feature with clearly detailed functional/non-functional requirements, described
  functional specifications, and a priority indication), the enhancement template's
  functional-specification checklist, and acceptance-criteria testability in the QA environment.
  Reports what blocks the move, what weakens it, and what is merely missing polish, with concrete
  rewrites. Use when asked to review a ticket/spec/requirements before Design or Dev picks it up,
  to check whether something is ready to leave `s::review`, to sanity-check acceptance criteria,
  or to say why a ticket keeps coming back. Advisory: it reports and drafts, it does not edit the
  ticket.
---

# Review a .Stat Suite spec or ticket

The point of this review is narrow and consequential: **can the next team pick this up without
coming back to ask?** The Issue process says a DoD "must be met and completed before an issue goes
to any next step", and that at any step an issue "can be put on hold or be returned to an earlier
step". Every return trip is the cost this review exists to avoid.

**Ground yourself first:** invoke the **`pm-expert`** skill and read
`references/dotstat-product-process.md` (the exact DoD wording — quote it, don't paraphrase) and
`references/pm-craft.md` (the checklist and the anti-patterns).

---

## 0. Get the actual ticket

Never review from a summary. Fetch the real content, including the discussion — a requirement
agreed in comment 14 but never folded into the description is one of the most common causes of a
ticket that "keeps coming back".

```sh
glab api "projects/<url-encoded-path>/issues/<iid>" 2>/dev/null
glab api "projects/<url-encoded-path>/issues/<iid>/notes?per_page=100" 2>/dev/null
```

Note its current `s::`, `t::`, board and requester labels, and its milestone.

**Establish which move you're reviewing for** — the bar differs:

| Move | The DoD you're testing |
|---|---|
| `s::review` → onward (PO Review) | "The issue is created and quality checked": a **bug** clear enough to *identify and reproduce*; a **feature** with a clear detail of the *functional or non-functional requirements*. |
| Leaving PO "Implement" | "The issue is quality checked, **prioritised**, and functional specifications for a feature are described." |
| Leaving PO "Peer-review" | "The issue meets the PO quality criteria and it is ready for Graphical Design (if relevant) or Dev Team review." |
| Entering Dev Review | The Dev DoD: "the expected outcome of the fix/implementation/solution is clear, feasible and appropriate." |
| Reaching `s::qa` | The Dev step-4 DoD: "the issue is fully tested and meets the **user acceptance criteria**" — so AC must already exist and be executable. |

---

## 1. The blocking checks

These fail the DoD. Report them first, each with the DoD clause it violates.

**For a bug / support ticket:**

- [ ] Can a developer **reproduce** it from what's written? Steps, environment, .Stat Suite
      version (release name and component versions), data used.
- [ ] Is the **expected behaviour** stated, not just the wrong behaviour?
- [ ] Is there a **live example or link** to the actual behaviour, and the healthcheck response
      where relevant?
- [ ] Is the **organisation** recorded?
- [ ] Is it actually a bug, or is it `t::support` (a question, perceived slowness, a misused
      feature)? Re-typing is a real decision — flag it, don't make it silently.

**For a feature / enhancement:**

- [ ] Are the **functional or non-functional requirements clearly detailed**? (Literal Review DoD.)
- [ ] Are the **functional specifications described**? (Literal Implement DoD — the *how the user
      experiences it* layer, not just the requirement.)
- [ ] Is there a **priority indication**? The DoD requires one **for all types of issue** and it is
      the most commonly missing item.
- [ ] Is the **persona named** — and for DLM work, a real persona rather than "a user"? The DLM
      serves users with wildly different skill levels and guidance needs; an unnamed persona leaves
      the requirement genuinely ambiguous.
- [ ] Is the **benefit ("So that")** stated, or is a solution being presented as a requirement?

**For everything:**

- [ ] **Board label** (`.NET/SQL` / `JavaScript`) — without it the ticket is on no team board.
- [ ] `t::` and `s::` present and correct. (`s::review` with an open MR is mislabelled — code
      review is `s::peer-review`.)
- [ ] **Requester label** if an organisation asked for it.

---

## 2. Walk the functional-specifications checklist

The enhancement template's own prompts are the team's requirements checklist. Go through them and
report each as answered / partially answered / missing — with n/a acceptable when justified:

steps or actions the user takes · inputs or data the user provides · what the user sees at each
step · specific UI elements (buttons, forms, dropdowns) · feedback or confirmation on completion ·
**error scenarios and edge cases** · interaction with existing functionality · **performance
considerations** · **permissions or user roles** · **accessibility requirements**.

The bolded four are the ones most often skipped and most often expensive:

- **Error scenarios and edge cases** — the direct source of `t::QA bug`s.
- **Performance** — this product moves large statistical datasets; "should be fast" is not a
  requirement.
- **Permissions/roles** — .Stat CORE has granular permissions and multiple data spaces; a feature
  that ignores them is under-specified.
- **Accessibility** — high web accessibility is a stated Data Explorer product quality, and `wcag`
  is a tracked concern with its own board.

---

## 3. Test the acceptance criteria

The PM/PO owns user acceptance at `s::qa`. AC that can't be executed by someone else is the reason
that step becomes a negotiation.

- [ ] **Present at all.**
- [ ] **Executable by someone other than the author**, in the QA environment.
- [ ] **Observable** — no "works well", "is intuitive", "is fast". Give the measurable rewrite.
- [ ] **Scenario-shaped** (Given / When / Then), one per behaviour.
- [ ] **Negative and edge cases covered**, not just the happy path.
- [ ] **Data space and data state named** where they matter — test vs disseminated, embargoed,
      point-in-time. A .Stat-specific hazard that generic AC review misses.
- [ ] **Consistent with the functional specifications** — AC that tests something the spec doesn't
      describe means one of the two is wrong.

For anything SDMX-technical in the AC (artefacts, REST behaviour, constraints, versioning), consult
the **`sdmx-expert`** agent rather than assessing it yourself.

---

## 4. Scope and compatibility

- **Is it one ticket?** If it contains several independent user jobs, propose the split — and slice
  along the job, not the architecture.
- **Cross-stack?** If it needs both `.NET/SQL` and `JavaScript`, it runs the Dev workflow twice
  (backend first). Flag the elapsed-time consequence; check whether a thinner single-stack slice
  would deliver the job.
- **Cross-repo?** One ticket per repo, cross-referenced.
- **Compatibility.** Does it break backward compatibility, or force a mandatory update of a
  service/app/config once released? Then it needs `SemVer::major` — and the ticket should say so,
  because it lands on every deploying organisation.
- **Dependencies.** External ones (Eurostat, an SDMX standard version, a supplier) → `on hold`
  rather than an optimistic plan. A problem with the ticket itself → `RED BIN`.

---

## 5. Report

Structure the review as:

1. **Verdict** — ready to move / not ready, naming the specific move and the DoD.
2. **Blocking** — each item with the DoD clause it fails and the concrete fix.
3. **Weakening** — won't block the move but will cost time later (missing edge cases, vague AC,
   absent persona, missing requester label).
4. **Rewrites** — actual proposed text for the weakest sections, in the house format, ready to
   paste. A review that only diagnoses makes the PM do the work twice.
5. **Label/state corrections proposed** — as a list, not as actions taken.
6. **Questions for the reporter** — where genuinely only they can answer. The PO Review step's own
   instruction is to contact the reporter for clarification, so this is the sanctioned path.

Be direct about severity. "This cannot leave `s::review`: the bug has no reproduction steps and no
.Stat Suite version, so the Review DoD's 'clear enough to identify and reproduce' is not met" is
more useful than a list of suggestions.

## Boundaries

**Advisory.** Report and draft; do not edit the ticket, change its labels, or post comments —
those notify watchers and rewrite shared state. Read-only `glab api` GETs are yours to run.

## Availability

Ships in the **`pm-expert`** plugin (`dotstat-ai` marketplace, `dotstatsuite-ai-toolkit`).

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install pm-expert@dotstat-ai
```
