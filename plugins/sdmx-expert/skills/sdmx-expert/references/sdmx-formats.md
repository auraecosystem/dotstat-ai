# SDMX Data & Structure Formats

Three interchange families (SDMX-ML, SDMX-JSON, SDMX-CSV) plus VTL. Each format has its own spec repo under `github.com/sdmx-twg`. Current serialization versions (SDMX 3.1 line): **SDMX-ML 3.1, SDMX-JSON 2.1.0, SDMX-CSV 2.1.0**.

## SDMX-ML (XML) — `github.com/sdmx-twg/sdmx-ml` · schemas `https://xml.sdmx.org`

The XML serialization of the IM: **Structure** messages (DSDs, dataflows, codelists, concept/category schemes, constraints/availability), **Data** messages, and **Metadata/Registry** messages.

- **2.1:** two data flavours —
  - **GenericData** — self-describing, structure-agnostic (parseable without the DSD).
  - **StructureSpecificData** — compact; element/attribute names derived from the DSD (DSD required to parse). Replaced 2.0's Compact + Cross-Sectional.
- **SDMX 3:** consolidated to a **single XML data format — StructureSpecificData; GenericData was dropped**. Only StructureSpecific (SDMX 3) can carry new IM features (multiple measures, multi-value/multi-lingual attributes & measures).
- Registry messages include **SubmitStructureRequest** — used by .Stat's transfer service to submit computed content constraints back to NSI (see [`dotstat-sdmx-deltas.md`](dotstat-sdmx-deltas.md)).

## SDMX-JSON — `github.com/sdmx-twg/sdmx-json` · schemas `https://json.sdmx.org`

Three message types: `/data-message`, `/structure-message`, `/metadata-message`.

- **1.0** (SDMX 2.1 era): **data message only**; single-measure.
- **2.0 / 2.1.0** (aligned to SDMX 3; 2.1.0 is the 3.1 line): adds **structure** and **metadata** messages; data message gains **multiple measures** (a `measures` object), reference-metadata attributes, and a `DimensionGroup` attachment level.
- Message top level = `meta`, `data` (with `structures` + `dataSets`), optional `errors`. The `structures` array carries everything needed to interpret the data.

> .Stat GetData emits SDMX-JSON; default when no `Accept` is `version=1.0`. It supports `version=1.0`/`2.0` with a `urn=true|false` variant. See [`dotstat-api-surface.md`](dotstat-api-surface.md).

## SDMX-CSV — `github.com/sdmx-twg/sdmx-csv`

One observation per row. `/data-message` and `/metadata-message`.

- **2.1(.0) fixed leading columns** (2.1 is current; 2.0 is its predecessor): `STRUCTURE` (`dataflow`/`datastructure`/`dataprovision`), `STRUCTURE_ID` (`AGENCY:ID(VERSION)`, e.g. `ESTAT:NA_MAIN(1.6.0)`), `ACTION` — then components ordered **dimensions → measures → attributes**.
  - **ACTION codes (2.1):** live actions are `M` merge (default) / `R` replace / `D` delete. Both `I` (Information) and `A` (Append) are **deprecated** — treated as Merge when updating a store. (Field guide: `github.com/sdmx-twg/sdmx-csv`.)
- **Changes vs 1.0:** 1.0's single `DATAFLOW` column became the `STRUCTURE`+`STRUCTURE_ID` pair; `ACTION` added; **multiple measures** as distinct columns (1.0 had only `OBS_VALUE`); **multi-valued components** via a declared sub-field delimiter (e.g. `ATTR1[;]`); optional `SERIES_KEY`/`OBS_KEY` columns.
- **Label modes:** `id` (default) / `name` / `both` (`id: name`). **Time:** `original` (default) / `normalized` (ISO 8601).

> .Stat supports SDMX-CSV **v1.0 and v2.0**, the latter with the full action set (incl. legacy `A`→treated as `M`). Referential-metadata upload is **SDMX-CSV v2.0 only**. Note the .Stat culture-specific separators behaviour (see [`dotstat-api-surface.md`](dotstat-api-surface.md)).

## VTL (Validation and Transformation Language) — `github.com/sdmx-twg/vtl`

A standard, technology-neutral, business-level language of operators for **validation and transformation** rules over statistical data and structures. Separate but SDMX-aligned (also mappable to GSIM/DDI); SDMX binds it via Transformation/Expression structures. Repo holds User Manual, Reference Manual (operator library), EBNF/ANTLR grammar (`Vtl.g4`), and a TCK. Current **VTL 2.1** (2.2 in progress). Engines live outside sdmx-twg (e.g. `InseeFr/Trevas`). .Stat Core does not currently expose a VTL engine.

## Quick format-selection cheat sheet

| You want… | Format | .Stat support |
|---|---|---|
| Self-describing data, no DSD needed | SDMX-ML GenericData (2.1) | read |
| Compact, schema-validatable data | SDMX-ML StructureSpecificData | read |
| Web/JS consumption | SDMX-JSON | GetData default (v1.0) |
| Tabular / spreadsheet / bulk load | SDMX-CSV | read + write (v1.0/2.0) |
| Incremental sync (changed rows only) | SDMX-CSV v2 (+ `updatedAfter`) | yes — **not** SDMX-ML |
| Reference metadata exchange | SDMX-CSV v2 | upload only, separate calls |
