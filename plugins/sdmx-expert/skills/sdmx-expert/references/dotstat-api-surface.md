# .Stat (DotStat) — API Surface

Concrete endpoints, headers, parameters, and formats. .Stat's public read APIs use **SDMX REST v1.x** shapes (not the v2 grammar in [`sdmx-rest-api.md`](sdmx-rest-api.md)). Canonical references: `dotstatsuite-core-getdata/README.md` and `dotstatsuite-documentation/content/using-api/restful.md`.

## GetData service (`core-getdata`) — data + availability read

```
GET    /rest/data/{flowRef}/{key=ALL}/{providerRef?}
POST   /rest/data/{flowRef}/body/{providerRef?}          # key as a FORM field (application/x-www-form-urlencoded), URL-length workaround
GET    /rest/availableconstraint/{flowRef}/{key=ALL}/{providerRef?}/{componentId?}
POST   /rest/availableconstraint/{flowRef}/body/{providerRef?}/{componentId?}   # key as a FORM field
OPTIONS …                                                # CORS preflight
# /rest/v1/data and /rest/v1/availableconstraint are aliases of the above.
# SDMX REST v2 (SDMX 3.0) split-segment data path (GET/POST/OPTIONS):
GET/POST/OPTIONS  /rest/v2/data/dataflow/{agency}/{id}/{version}/{key}/{providerRef?}
```
- `attributes`/`measures` (and therefore referential-metadata reads) are **v2-only** SDMX 3.0 features; the data-explorer issues its metadata-value request on the v2 grammar.

- **`flowRef`** = `AGENCY,ID,VERSION` (e.g. `OECD.CFE,DF_DOMESTIC_TOURISM,5.0`).
- **`key`** = dimension values in DSD order, `.`-separated; empty = wildcard; `+` = multiple (`D.NOK+RUB.EUR.SP00.A`, `D..EUR.SP00.A`).
- **Query params:** `startPeriod`/`endPeriod` (ISO8601 or SDMX reporting period), **`c[TIME_PERIOD]`** (v2 time filter; REST v2 drops `startPeriod`/`endPeriod`, so this is the v2 way to express a range — inclusive `ge`/`le`/`eq` only, mapped onto the start/end-period bounds (no operator ⇒ `eq`); `gt`/`lt`/other operators, comma-OR values, or `c[…]` on any other component → `501`), `dimensionAtObservation` (`TIME_PERIOD` default / `AllDimensions` / a dimension ID), `detail` (only `full`), `firstNObservations`/`lastNObservations`, **`attributes`/`measures`** (v2; `attributes=msd&measures=none` = a referential-metadata read), **`offset`/`limit`/`sort`** (`sort` = component IDs with `:asc|:desc`, `*` = all dims), **`lang`** (overrides `Accept-Language`), **`format`** shorthand (`jsondata`/`csv`/`csvfile`/`csvfilewithlabels`/`structure`).
- **Request headers:** **`X-DataSpace`** (target data space; default = first configured), **`X-Release: PIT`** (point-in-time data; default Live), `X-Range` (legacy pagination, superseded by limit/offset), plus `Accept`, `Accept-Encoding`, `Accept-Language`, `If-Modified-Since`, `If-None-Match`.
- **Response headers:** `Last-Modified`, **`ETag`** (content checksum, **language-aware**), **`Vary: Accept-Language, X-DataSpace`**, `Content-Language`.
- Content constraints are auto-applied to dimension + attribute values (NSI `applyContentConstraintsOnDataQueries`).
- **`availableconstraint` output:** an **unfiltered** request (`key=ALL`, no period/component selection, pre-generated constraint present) reads back the persisted `AVAILABLE_CONSTRAINT_OBJECTS`; a **filtered** request recomputes the cube regions live and returns an auto-generated `SDMX:CC(1.0)` constraint. Serialization: structure+json **1.0** → `contentConstraints[]` with `type="Actual"` (2.1 `ContentConstraint`); **2.0** → `dataConstraints[]` with `role="Actual"` and a `DataConstraint` URN (a .Stat hybrid — SDMX-3 `DataConstraint` shape, 2.1 `Actual` role). The obs count rides in an `obs_count` annotation, not a `seriesCount`/`obsCount` field. See [`dotstat-sdmx-deltas.md`](dotstat-sdmx-deltas.md).
- **Referential metadata (read):** served on the **data** endpoint via `attributes=msd&measures=none` (this exact combination takes precedence over `detail`), reusing the SDMX-CSV 2.0 / SDMX-JSON 2.0 **data** media types (default JSON 2.0). Uses the **v2 route** (also the comma-form). The non-SDMX **`X-Level`** header selects attachment levels: `all` [default] / `upperOnly` / `currentOnly`. On the metadata path the `format` query param is not a full alternative: only `csvfilewithlabels` maps to CSV 2.0; the v1 tokens resolve to 1.0 and → `501`; there is **no** JSON-2.0 `format` token (use `Accept`). See [`dotstat-sdmx-deltas.md`](dotstat-sdmx-deltas.md).
- **Empty-result / not-initialized status** (verified in `StreamWritingHandlerBase.cs` / `BaseApiController.cs`): empty **referential-metadata** result → **204 No Content**; dataflow **not initialized in the data DB** (or no live/PIT table version) → **204**; empty **data** result → **404 Not Found**.

## NSI Web Service (`core-sdmxri-nsi-ws`) — structure (+ structure-store data)

```
GET/POST  /rest/{structureType}/...        # datastructure, dataflow, codelist, conceptscheme,
                                           # categoryscheme, agencyscheme, …  (SDMX REST v1.x)
GET/POST  /rest/data/{flowRef}/{key}/{providerRef}
          (accepts SubmitStructureRequest for constraint writes from transfer)
```

- **Structure query params:** `detail` (`full`/`allstubs`/`referencestubs`/`referencepartial`), `references` (`none`/`parents`/`children`/`descendants`/`all`/a concrete type). `detail=referencepartial` applies "allowed" constraints; returns "actual" constraints once data is uploaded / the dataflow is initialized.
- **Format negotiation:** `Accept` header or `format` param (`structure`, `structurespecificdata`, `genericdata`, `jsondata`, `csv`, `csvfile`).

## Transfer service (`core-transfer`) — import / transfer / lifecycle

```
POST  /{version}/import/sdmxFile     |  /import/excel
POST  /{version}/transfer/dataflow                # SQL→SQL between data spaces (+ targetVersion/sourceVersion)
POST  /{version}/validate/sdmxFileImport | /validate/excel | /validate/transferDataflow
POST  /{version}/optimize/dsd   GET /{version}/optimize/info     # HPR
POST  /{version}/tune/dsd       GET /{version}/tune/info         # index tuning
POST  /pointintime/rollback     POST /pointintime/restoration    # PIT
# {version}: 1.2, 2 and 3 are kept; 4 is current. Version 4 has no mappingset operation: the
# service no longer manages the NSI mappingsets (GetData reads the data database directly).
```
Common params: `dataspace`, `dataflow` (`AGENCY:ID(VERSION)`), `validationType` (`basic`/`advanced`), `targetVersion`/`sourceVersion` (0 Live / 1 PIT), `PITReleaseDate`, `restorationOptionRequired`, `Optimize`, `lang`. See [`dotstat-sdmx-deltas.md`](dotstat-sdmx-deltas.md) for action types and PIT/HPR semantics.

## Auth-Management (`core-auth-management`)

```
GET  /1.1/AuthorizationRules/me      # Bearer token → permission bitflags per data space / artefact
```

## Supported formats (read/write)

- **SDMX-ML** 2.0, 2.1 (`application/vnd.sdmx.structure+xml`, `…structurespecificdata+xml`, `…genericdata+xml`).
- **SDMX-JSON** data: **default (no `Accept`/`*/*`) = `version=2.0;urn=true`**; also `1.0`, `1.0;urn=true`, `2.0`; structure `1.0`, `1.0.0-wd`, `2.0`, `2.0.0-wd`.
- **`format` shorthand mapping** (GetData, `AcceptHeaderParser.cs`): `jsondata` → SDMX-JSON **1.0**; `csv`/`csvfile` → SDMX-CSV **1.0** (`csvfile` = `file=true`); `csvfilewithlabels` → SDMX-CSV **2.0** (`file=true`, `labels=name`); `structure` → structure+json **1.0**. (`labels=name` is downgraded to `id` on CSV 1.0.)
- **SDMX-CSV** v1.0 (observations) and **v2.0** (observations + referential metadata; actions I/M/R/D/A). `labels=id|name|both`, `file=true`. **Culture-specific separators** (NSI `useCultureSpecificColumnAndDecimalSeparators`, default true): EN → `,` column / `.` decimal; FR/DE/IT/ES → `;` column / `,` decimal.
- `NaN` missing-value support for numeric types (SDMX-ML, SDMX-CSV) since 2022-04-28.
- Referential metadata exchange: **SDMX-CSV v2.0 only**, separate calls.

## Gateway routing (Kong)

The `/rest/data` and `/rest/availableconstraint` paths are shared by GetData and NSI; the gateway routes by **Accept / `format` media type**. A **priority-100** `nsi-exceptions-not-supported-by-new-service-route` diverts to NSI when `detail != full` OR `providerRef != all` OR `asOf`/`includeHistory`/`updatedAfter` is present OR `format` is one GetData does not support; **priority-90** `ds-data-route`/`ds-availableconstraint-route` send the rest (SDMX-data `Accept` / supported `format`, structure+json for availableconstraint) to GetData. Note: an **absent** query field in a Kong predicate (e.g. `http.queries.detail != "full"`) evaluates **FALSE**, so a missing `detail` does **not** trigger the NSI guard. Source: `dotstatsuite-docker-compose/demo/kong-config/kong.json`.

> When asked for exact current request/response behaviour of a .Stat endpoint, read `dotstatsuite-core-getdata/README.md` (and the relevant `using-api/*.md`) in this workspace rather than relying on this summary — see [`dotstat-doc-source-map.md`](dotstat-doc-source-map.md).
