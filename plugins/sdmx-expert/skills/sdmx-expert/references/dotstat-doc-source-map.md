# .Stat (DotStat) — Local Source Map

Where to read authoritative .Stat detail in this multi-root workspace. Paths are relative to the shared parent that holds the sibling repos (`dotstatsuite-*`). When a question needs current, exact behaviour, **read these files** rather than trusting the summaries in the other reference notes.

## Documentation repo — `dotstatsuite-documentation/content/using-api/`

| Topic | File |
|---|---|
| Core data model (DSD components, data types, ref-metadata, intentionally-missing, uniqueness, constraints) | `core-data-model.md` |
| NSI structural & data query syntax, formats, content constraints | `restful.md` |
| API feature overview (structure import, validation, transfer queuing, index tuning, high-freq time) | `api-main-features.md` |
| Real-world query examples (DE filters, dimension roles, reporting periods) | `typical-use-cases.md` |
| Confidential data (`CONF_STATUS`, embargo, access) | `confidential-data.md` |
| Point-in-Time release (storage, params, retrieval, rollback/restoration) | `embargo-management.md` |
| High-Performance Read data spaces | `hpr.md` |
| Data synchronisation (`updatedAfter`) | `data-synchronisation.md` |
| SDMX-ML/CSV data upload, actions (M/R/D/I/A), conventions | `data/upload-data-sdmx-file.md` |
| Excel/EDD upload | `data/upload-data-edd.md` |
| Referential-metadata upload (MSD, SDMX-CSV v2) | `ref-metadata/upload-referential-metadata.md` |
| Permission model (granular permissions, roles, scope) | `permission-management.md` |
| Caching (response + HTTP validation) | `caching-system.md` |
| Programmatic auth (OIDC, tokens, R/Python) | `programmatic-auth.md` |
| Tenant / data-space configuration | `content/configurations/tenant-model.md`, `content/configurations/core-configuration.md` (directly under `content/`, **not** `content/using-api/`) |
| Architecture overview | `content/about/`, `MANIFEST.md`, `full_architecture.drawio` |

## Service repos (READMEs + code)

| Topic | Where |
|---|---|
| GetData endpoints, headers, caching, config schema (`BaseConfiguration`, `DataSpace`, `AuthConfiguration`, `CacheControl`, `MemoryCacheSettings`) | `dotstatsuite-core-getdata/README.md` |
| SDMX model types used by the services | `dotstatsuite-core-getdata/DotStat.SdmxModels/` |
| GetData internals (controllers, handlers, repositories, query builders, writers) | `dotstatsuite-core-getdata/DotStatServices.GetData/`, `DotStat.DataAccess/`, `DotStat.GetData/` |
| Transfer import/transfer/PIT/HPR/constraint logic | `dotstatsuite-core-transfer/` |
| NSI-WS + MAAPI (structure store, mapping sets) | `dotstatsuite-core-sdmxri-nsi-ws/` |
| Auth rules service | `dotstatsuite-core-auth-management/` |
| Data-access library + DbUp migrations (SQL Server + PostgreSQL) | `dotstatsuite-core-data-access/` |
| Deployment topology / ports / which services talk to which | `dotstatsuite-docker-compose/` |
| Kubernetes manifests (qa/staging) | `dotstatsuite-kube-core-rp/` |
| Shared AI guidance (suite QA repo) | `dotstatsuite-quality-assurance/ai/`, `CONTRIBUTING.md` |
| Referential-metadata **read** (data endpoint, `attributes=msd&measures=none`, X-Level, 204) | `dotstatsuite-core-getdata/README.md` + `dotstatsuite-core-getdata/DotStatServices.GetData/Controllers/DataV10Controller.cs` |
| Referential-metadata **upload** (CSV2 only) | `dotstatsuite-core-transfer/DotStat.Transfer/Producer/BaseFileProducer.cs` |
| Gateway routing (GetData vs NSI predicates/priorities, X-DataSpace path mapping) | `dotstatsuite-docker-compose/demo/kong-config/kong.json` |
| Permission bitflags (exact values) | `dotstatsuite-core-getdata/DotStat.Configuration/Auth/PermissionType.cs` |

## Upstream SDMX

For the standard itself, see [`sdmx-sources-map.md`](sdmx-sources-map.md) — `github.com/sdmx-twg` + `sdmx.org`.
