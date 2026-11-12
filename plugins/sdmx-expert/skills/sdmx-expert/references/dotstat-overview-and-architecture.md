# .Stat Suite (DotStat) — Architecture & SDMX Integration

The .Stat Suite is a set of services for managing and disseminating SDMX statistical data. This file maps **who does what** and **how SDMX flows through the system**. For the precise additions/deviations vs. the standard, see [`dotstat-sdmx-deltas.md`](dotstat-sdmx-deltas.md); for endpoints/headers/formats, [`dotstat-api-surface.md`](dotstat-api-surface.md).

> Conformance snapshot: .Stat Core is **SDMX 2.1-modelled**; **NSI-WS implements SDMX REST v1.x**; **GetData** exposes v1-style `/rest/data` and `/rest/availableconstraint`. SDMX-JSON is the primary dissemination format; SDMX-ML SubmitStructureRequest is used to write constraints to NSI; SDMX-CSV is used for bulk import/export.

## 1. Services and their SDMX role

| Service (repo) | Role | SDMX surface | Stores |
|---|---|---|---|
| **GetData** (`core-getdata`) | Observation-level **data + availability read API** | Exposes `/rest/data`, `/rest/availableconstraint`; emits SDMX-JSON/CSV. Serves **both** the v1 comma-form (`/rest/data/{agency},{id},{version}/{key}`) and the v2 split-segment path (`/rest/v2/data/dataflow/{agency}/{id}/{version}/{key}`). Resolves DSD/dataflow structure. | Reads data DB (`DotStatSuiteCoreData_<ds>`); reads structures from NSI over HTTP and/or from `data.DATAFLOW_STRUCTURE`. SQL Server **or** PostgreSQL. |
| **Transfer** (`core-transfer`) | **Bulk import / transfer** of data & referential metadata; constraint computation; PIT; HPR build | Fetches full structures from NSI over HTTP (`references=all`, SDMX-JSON); validates against DSD; submits computed **content constraints** to NSI as SDMX-ML SubmitStructureRequest. | Writes data DB; persists dataflow structure into `data.DATAFLOW_STRUCTURE` for GetData. |
| **NSI Web Service + MAAPI** (`core-sdmxri-nsi-ws`) | **Central structure repository** (Eurostat SDMX-RI) | SDMX REST **v1.x** `/rest/structure`, `/rest/data` (structure-store data), accepts SubmitStructureRequest. MAAPI initializes mapping store + mapping sets. | Owns the **mapping/structure store** DB (`DotStatSuiteCoreStruct_<ds>`). Does **not** store observations. |
| **Auth-Management** (`core-auth-management`) | **Authorization rules** API | `GET /1.1/AuthorizationRules/me` → permission bitflags per dataspace/artefact. OIDC (e.g. Keycloak) for authn. | `DotStatSuiteCoreCommon` (`AuthorizationRules`). |
| **Data-Access** (`core-data-access`) | NuGet **data-access library** + DbUp DB init/upgrade | CRUD for observations/attributes/codelists/ref-metadata; SQL Server + PostgreSQL. | (library) |
| **Config / Common** (`core-config`, `core-common`) | Shared NuGet libs (config defaults, config model, logging) | — | (libraries) |
| **docker-compose** | Deployment topology | — | API gateway (production repo `dotstatsuite-api-gateway`, realized by **Kong** in the docker-compose demo), Keycloak, SQL Server, NSI/transfer/auth/getdata, front-ends (DLM, DE, DV, SFS). |

## 2. Where structures vs. data physically live

- **Structures** (DSD, dataflow, codelist, concept scheme, MSD): owned by **NSI** in the **mapping store** (`DotStatSuiteCoreStruct_<ds>`). NSI is the source of truth; GetData/Transfer **consume** structures over HTTP, they don't author them.
- **Dataflow structure cache**: Transfer persists a `references=all` SDMX-JSON payload into `data.DATAFLOW_STRUCTURE` (in the data DB) so GetData can resolve a dataflow without always hitting NSI.
- **Observations**: in the **data DB** (`DotStatSuiteCoreData_<ds>`), per-DSD tables — `FACT_*` (observations), `FILT_*` (dimension coordinates), `ATTR_*` (attributes), `META_*` (referential metadata), `AVAILABLE_CONSTRAINT_OBJECTS` (computed actual constraints). Transfer writes; GetData/NSI read.
- **Auth rules**: shared `DotStatSuiteCoreCommon`.

## 3. The three flows

**Gateway routing decision (GetData vs NSI):** `/rest/data` + `/rest/availableconstraint` are shared. Kong routes by **Accept / `format` media type**: a **priority-100** NSI-exceptions guard diverts to NSI when `detail != full` OR `providerRef != all` OR `asOf`/`includeHistory`/`updatedAfter` is present OR the `format` is one GetData does not support; a **priority-90** rule sends the rest (SDMX-data Accept / supported `format`, structure+json for availableconstraint) to GetData. An **absent** query field in a Kong predicate evaluates **FALSE** (so a missing `detail` does not trip the guard). Source: `dotstatsuite-docker-compose/demo/kong-config/kong.json`; see [`dotstat-api-surface.md`](dotstat-api-surface.md).

**A — Reading data (GetData):**
```
Client → API gateway (Kong) → GetData
  1. GET /rest/data/{flowRef}/{key}/{providerRef}  (+ X-DataSpace, Accept-Language, lang)
  2. Resolve dataflow structure: data.DATAFLOW_STRUCTURE → fallback NSI GET /rest/structure?references=all → cache
  3. Authz: auth-management GET /1.1/AuthorizationRules/me → require CanReadData (cached by token hash, single-flight)
  4. Query FACT/FILT/ATTR (time filter, confidentiality filter on CONF_STATUS)
  5. Serialize SDMX-JSON/CSV + ETag (language-aware), Vary, Content-Language
```

**B — Importing / transferring (Transfer → NSI):**
```
User (Keycloak) → DLM / Transfer API
  1. POST /import/sdmxFile | /transfer/dataflow  (dataspace, flowRef, targetVersion LIVE/PIT)
  2. Transfer fetches structure: NSI GET /rest/structure?references=all (SDMX-JSON), MSD separately if present
  3. Authz: require CanImportData
  4. Validate (basic/advanced) → write FILT/FACT/ATTR/META
  5. Compute actual content constraints → AVAILABLE_CONSTRAINT_OBJECTS
  6. Submit constraint to NSI (SDMX-ML SubmitStructureRequest)
  7. Persist data.DATAFLOW_STRUCTURE for GetData
  8. PIT table-version swap (A/B) if targetVersion=PIT; HPR flat-table (re)build if HPR dataspace
  9. Async transaction-result email
```

**C — Authorization (any service):**
```
Request → extract JWT → auth-management /1.1/AuthorizationRules/me
  → lookup AuthorizationRules in DotStatSuiteCoreCommon (per user/group/*, dataspace, artefact type/agency/id/version)
  → combine into additive permission bitflags → cache (TTL ≤ token exp) → enforce per endpoint
```

## 4. Multi-tenancy, data spaces, language

- A deployment is **mono-tenant** but hosts **multiple data spaces** (e.g. `design`, `release`/`disseminate`, `hpr`). Each data space = its own `Struct_<ds>` + `Data_<ds>` databases; a single shared `Common` DB for auth/logs.
- Data space selection: **`X-DataSpace` header** (GetData/NSI), URL/form field (Transfer), else configured default. **Behind the gateway** the data space comes from a **URL path prefix** (`/design/`, `/release/`, `/hpr/`) that Kong maps both to the upstream host and to the `X-DataSpace` header (via `request-transformer`); a **client-set `X-DataSpace`** is the direct-to-service form. Source: `dotstatsuite-docker-compose/demo/kong-config/kong.json`.
- Authorization is **per data space** — a user can have different permissions in `design` vs `disseminate`.
- Language: `Accept-Language` (weighted) or `?lang=` (GetData; takes precedence); fallback to the data space's `DefaultLanguageCode`. Responses carry `Content-Language` and `Vary: Accept-Language, X-DataSpace`; **ETag is language-aware**.
- Data space types: **LIVE**, **PIT** (point-in-time releases), **HPR** (high-performance read; columnstore + denormalized flat tables).

## 5. Local source map (this workspace)

| Topic | Where |
|---|---|
| GetData endpoints/headers/caching/config | `dotstatsuite-core-getdata/README.md` |
| .Stat data model & API narrative | `dotstatsuite-documentation/content/using-api/` |
| SDMX model surface | `dotstatsuite-core-common/DotStat.SdmxModels/` |
| Structure registry client (GetData and Transfer) | `dotstatsuite-core-common/DotStat.SdmxStructureRegistry/` |
| Deployment topology / ports | `dotstatsuite-docker-compose/` |

See [`dotstat-doc-source-map.md`](dotstat-doc-source-map.md) for exact file paths per topic.
