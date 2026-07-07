# SDMX REST API

Normative source: `https://github.com/sdmx-twg/sdmx-rest` (the OpenAPI `api/sdmx-rest.yaml` is the single authoritative artefact; the prose `doc/*.md` occasionally paraphrases enum spellings). Latest release line **v2.2.x**. The path grammars below are **v2.x** (SDMX 3 era; the v2.x line spans SDMX 3.0 and 3.1 — the information model .Stat targets is 3.1).

> ⚠️ .Stat note: the .Stat **NSI web service implements SDMX REST v1.x** (the older path shape), and the **GetData service** exposes `/rest/data/...` and `/rest/availableconstraint/...` (v1-style). So when reasoning about .Stat endpoints, use the **v1.x** shapes in §3 and [`dotstat-api-surface.md`](dotstat-api-surface.md), not the generic v2 grammar in §1. Know both.
>
> GetData is **not purely v1.x** anymore: it still speaks v1-style shapes but **also** exposes selected SDMX REST v2 features — a v2 data path (`/rest/v2/data/dataflow/{agency}/{id}/{version}/{key}`), the v2 `attributes`/`measures` params (used for the referential-metadata read, `attributes=msd&measures=none`), and a scoped `c[TIME_PERIOD]` time filter (inclusive `ge`/`le`/`eq` only; other operators/components → `501`). See [`dotstat-api-surface.md`](dotstat-api-surface.md) for detail.

## 1. v2.x endpoint families

All share the shape `/{endpoint}/{context}/{agency}/{resource}/{version}/...`:

1. **`/data`** — statistical observations.
2. **`/structure`** — structural metadata, one artefact type per query.
3. **`/schema`** — the effective DSD + applicable constraints for a context.
4. **`/availability`** — v2 name for v1's **`/availableconstraint`**: which values are actually present given a partial selection. Returns a **non-maintainable `AvailabilityConstraint`** (SDMX 3 — no agency/version/validity; see [`sdmx-information-model.md`](sdmx-information-model.md) §4), *not* a maintainable constraint.
5. **`/metadata`** — reference metadata.
6. **`/registration`** — registered data/metadata set registrations.

### Path grammars (v2.0.0+)

```
# Data
/data/{context}/{agencyID}/{resourceID}/{version}/{key}?{query}
   context ∈ datastructure | dataflow | provisionagreement
   agencyID, resourceID, version, key default to * / latest; droppable from the right; comma = multiple

# Availability
/availability/{context}/{agencyID}/{resourceID}/{version}/{key}/{componentID}?{query}
   componentID = dimension whose available values you want (default * = all)

# Structure
/structure/{artefactType}/{agencyID}/{resourceID}/{version}[/{itemID}]?{query}

# Schema
/schema/{context}/{agencyID}/{resourceID}/{version}?{query}
   context ∈ datastructure | metadatastructure | dataflow | metadataflow | provisionagreement | metadataprovisionagreement

# Metadata (three forms)
/metadata/metadataset/{providerID}/{metadatasetID}/{version}
/metadata/metadataflow/{agencyID}/{resourceID}/{version}/{providerID}
/metadata/structure/{artefactType}/{agencyID}/{resourceID}/{version}
```

`{artefactType}` (34 values) includes: `datastructure, metadatastructure, categoryscheme, conceptscheme, codelist, hierarchy, hierarchyassociation, valuelist, agencyscheme, dataproviderscheme, metadataproviderscheme, dataconsumerscheme, organisationunitscheme, dataflow, metadataflow, reportingtaxonomy, provisionagreement, metadataprovisionagreement, structuremap, representationmap, conceptschememap, categoryschememap, organisationschememap, reportingtaxonomymap, process, categorisation, dataconstraint, metadataconstraint, transformationscheme, rulesetscheme, userdefinedoperatorscheme, customtypescheme, namepersonalisationscheme, vtlmappingscheme` — plus the wildcard `*` (all types).

## 2. Key query parameters (v2)

**Data:**
- **`c`** — component-value filter on dimensions, attributes *and* measures, e.g. `c[FREQ]=A`, `c[TIME_PERIOD]=ge:2000+le:2010`. Operators: `eq ne lt le gt ge co nc sw ew`. `eq` is the default only when no operator is given **and** there is a single value (e.g. `c[FREQ]=M` ≡ `c[FREQ]=eq:M`). Within one component: `,` = OR, `+` = AND.
- **`updatedAfter`** (`xs:dateTime`) — only data changed since the timestamp (incl. deletes).
- **`firstNObservations` / `lastNObservations`** — cap observations per series.
- **`dimensionAtObservation`** — `TIME_PERIOD` (time series), a dimension ID (cross-section), or `AllDimensions` (flat).
- **`attributes`** — `dsd|msd|dataset|series|obs|all|none` or IDs. **`measures`** — `all|none` or IDs.
- **`includeHistory`** (bool), **`offset`/`limit`** (pagination), **`sort`** (`*`/IDs/`series_key` each `:asc|:desc`), **`asOf`** (`xs:dateTime`, time-travel), **`reportingYearStartDay`** (`--MM-DD`).

**Structure:**
- **`detail`** — `full` (default) | `allstubs` | `referencestubs` | `allcompletestubs` | `referencecompletestubs` | `referencepartial` | `raw`.
- **`references`** — `none` (default) | `parents` | `parentsandsiblings` | `ancestors` | `children` | `descendants` | `all`, **or a specific artefact type** (e.g. `codelist`). Array-valued (`style=form`, `explode=false` → comma-separated), default `none` — not single-valued. The artefact-type tokens are its **own** enum, **not** identical to the structureType path enum: `references` additionally allows `structureset` and `namealiasscheme` (and omits some path-only types).
- **`asOf`**.

**Availability:** `c`, `updatedAfter`, `references`, and **`mode`** = `exact` (values in the *current* result) vs `available` (values still selectable next).

## 3. v1.x → v2.x — the practical differences (matters for .Stat)

| | v1.x (SDMX 2.1; what .Stat speaks) | v2.x (SDMX 3.1) |
|---|---|---|
| Data path | `/data/{flowRef}/{key}/{providerRef}` — `flowRef` = `agency,id,version` packed in one segment | `/data/{context}/{agencyID}/{resourceID}/{version}/{key}` — explicit `context` + split segments |
| Availability | **`/availableconstraint`** | **`/availability`** (context/.../componentID grammar) |
| Structure | `/{resourceType}/{agencyID}/{resourceID}/{version}/...` | `/structure/{artefactType}/...` (32 types, incl. v3-only) |
| Filtering | rigid positional key + ad-hoc params | rich `c[...]` operators on dims/attrs/measures |
| Pagination / sort / time-travel | — | `offset`/`limit`/`sort`/`asOf` |
| Versions | two-part `major.minor` | semantic `major.minor.patch` + `+`/`~` wildcards |
| Alignment | SDMX-REST **v1.5.0 ↔ SDMX 2.1** | **v2.x ↔ SDMX 3.1** |

## 4. Content negotiation

Format is chosen by the **`Accept`** header: `application/vnd.sdmx.{type}+{format};version={v}`.

Concrete v2 **data** media types:
- JSON: `application/vnd.sdmx.data+json;version=2.1.0` *(default)*, `;version=2.0.0`
- XML: `application/vnd.sdmx.data+xml;version=3.1.0`, `;version=3.0.0` *(unified `data+xml`; the separate `genericdata+xml` / `structurespecificdata+xml` belong to the 2.1 / REST-v1 era)*
- CSV: `application/vnd.sdmx.data+csv;version=2.1.0` with sub-params `labels=id|name|both`, `timeFormat=original|normalized`, `keys=none|obs|series|both`

Structure/schema use `+xml`/`+json` analogues, e.g. `application/vnd.sdmx.structure+json;version=2.0.0`, `application/vnd.sdmx.schema+json;version=2.1.0`.

Other negotiation headers: **`Accept-Language`** (weighted `q`) selects localisation of names/descriptions; **`Accept-Encoding`** enables compression. The spec advises clients to always send a fully-qualified `Accept` rather than relying on server defaults (2.1 services default to SDMX-ML, SDMX 3 services to SDMX-JSON).

## 5. Drill-in URLs

- OpenAPI (authoritative): `https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/master/api/sdmx-rest.yaml`
- Per-endpoint docs: `.../master/doc/{data,structures,availability,schema,metadata,registration,content_negotiation,querying_versions}.md`
- Cheat sheet PDF: `https://github.com/sdmx-twg/sdmx-rest/blob/master/doc/rest_cheat_sheet.pdf`

See [`sdmx-sources-map.md`](sdmx-sources-map.md) for the full list.
