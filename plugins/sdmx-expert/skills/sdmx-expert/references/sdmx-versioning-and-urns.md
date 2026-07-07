# SDMX Artefact Identification & Versioning

## 1. Identification

- **Shorthand:** `AGENCY:ID(VERSION)` — e.g. `ESTAT:NA_MAIN(1.6.0)`, `SDMX:CL_FREQ(2.0)`.
- **Canonical URN:** `urn:sdmx:org.sdmx.infomodel.<package>.<Class>=<agency>:<id>(<version>)`
  - `<package>` = IM package (`codelist`, `conceptscheme`, `categoryscheme`, `datastructure`, `metadatastructure`, `base`, `mapping`, `registry`, …)
  - `<Class>` = IM class (`Codelist`, `Code`, `DataStructure`, `Dataflow`, `Concept`, `Category`, …)
- **Item URNs:** parent maintainable URN + `.ITEM`; nested items chain with further dots.

Verified examples:
```
urn:sdmx:org.sdmx.infomodel.codelist.Codelist=SDMX:CL_FREQ(2.0)
urn:sdmx:org.sdmx.infomodel.codelist.Code=SDMX:CL_FREQ(2.0).A
urn:sdmx:org.sdmx.infomodel.conceptscheme.Concept=SDMX:CROSS_DOMAIN_CONCEPTS(2.0).FREQ
urn:sdmx:org.sdmx.infomodel.categoryscheme.Category=SDMX:STAT_SUBJECT_MATTER(1.0).DEMO_SOCIAL_STAT.HEALTH
```

## 2. Versioning rules

- **2.1:** two-part **`major.minor`** (`1.0`, `1.1`); no patch, no formal semantics beyond "new version = new artefact." *(This is what .Stat's NSI / structures use today.)*
- **SDMX 3 — Semantic Versioning** (`github.com/sdmx-twg/semver`): **`major.minor.patch`** + optional pre-release/extension suffix (e.g. `1.0.0-draft`).
  - **MAJOR** = backward-incompatible; **MINOR** = backward-compatible addition; **PATCH** = fully-compatible fix.
  - A three-part version with **no extension is immutable (stable)** — any change needs a new version. A **draft** (with extension) may be modified in place without a bump.
  - Two-digit and unversioned artefacts remain permitted for legacy/mutable use.

## 3. Version resolution / "latest" semantics (SDMX-REST 2.x)

The `version` path parameter accepts an exact version or:

| Notation | Meaning |
|---|---|
| `*` | **all** versions |
| `+` | **latest stable** (released, no pre-release extension) |
| `~` | **latest of any status** (stable, draft, or unversioned) |

> **Default when the version path element is omitted:** the documented default is **`*` (all versions)**, **not** `+`/`~` — per the `doc/data.md` parameter table (`version | … | * | Yes`) and the rule that trailing path elements may be dropped. (The OpenAPI marks `version` `required: true` with no machine-level `default:`; the `*` default lives in the prose table.) A v2 client must pass `+` or `~` explicitly to collapse to a single latest version. **.Stat deviation:** GetData/NSI are SDMX-2.1-modelled — an omitted/`latest` token resolves to the single v1-style "latest in production", and an actual `*`/`+`/`~` operator is rejected with **400** (no SemVer-operator support). In v1 (SDMX 2.1) the literal lowercase `latest` is a standard token in the data flowRef version slot and omission defaults to it.

**Component wildcards** (maximize the wildcarded part):
- `X.Y.Z+` → latest patch ≥ Z within `X.Y`
- `X.Y+.Z` → latest minor within major `X`
- `X+.Y.Z` → latest major

> These rows paraphrase the spec — see `doc/querying_versions.md` for exact wording (each form maximises the wildcarded component subject to the stated minimum).

Comma-separated lists allowed (`1.0.0,2.1+.7`).

> ⚠️ Two different `*` meanings: the **version** `*` (all versions) vs the **data-key wildcard** `*` (any value at a key position, e.g. `D.*.EUR.SP00.A`). Don't conflate them.

## 4. Drill-in

- `github.com/sdmx-twg/sdmx-rest` → `doc/querying_versions.md`, `doc/structures.md`
- `github.com/sdmx-twg/semver`
- URN resolver: `urn.sdmx.io` (`github.com/sdmx-twg/urn-resolver`); Fusion Registry URN wiki `wiki.sdmxcloud.org/URN` for resolver behaviour & item-URN examples.
