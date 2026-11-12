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
| SDMX model types used by the services (SDMX-JSON 1.0 and 2.0 structure messages) | `dotstatsuite-core-common/DotStat.SdmxModels/` |
| How GetData and Transfer query the SDMX structure registry (NSI web service, FMR): request rules, `Accept-Language` setting, timeout and retry, MSD and `HIER_CONTEXT` references | `dotstatsuite-core-common/README.md`, `dotstatsuite-core-common/DotStat.SdmxStructureRegistry/` |
| GetData internals (controllers, handlers, repositories, query builders, writers) | `dotstatsuite-core-getdata/DotStatServices.GetData/`, `DotStat.DataAccess/`, `DotStat.GetData/` |
| Transfer import/transfer/PIT/HPR/constraint logic | `dotstatsuite-core-transfer/` |
| NSI-WS + MAAPI **deployment and configuration** (`nsi-Dockerfile` / `maapi-Dockerfile`, `config-templates/`, `scripts/`, CHANGELOG, the CI that builds the `siscc/sdmxri-nsi*` images, the `estat-repository-sync/` mirror scripts) — **contains no C# source** | `dotstatsuite-core-sdmxri-nsi-ws/`; for how the NSI *implements* a behaviour see the **NSI web service source** section below |
| Auth rules service | `dotstatsuite-core-auth-management/` |
| Data-access library + DbUp migrations (SQL Server + PostgreSQL) | `dotstatsuite-core-data-access/` |
| Deployment topology / ports / which services talk to which | `dotstatsuite-docker-compose/` |
| Kubernetes manifests (qa/staging) | `dotstatsuite-kube-core-rp/` |
| Shared AI guidance (suite QA repo) | `dotstatsuite-quality-assurance/ai/`, `CONTRIBUTING.md` |
| Referential-metadata **read** (data endpoint, `attributes=msd&measures=none`, X-Level, 204) | `dotstatsuite-core-getdata/README.md` + `dotstatsuite-core-getdata/DotStatServices.GetData/Controllers/DataV10Controller.cs` |
| Referential-metadata **upload** (CSV2 only) | `dotstatsuite-core-transfer/DotStat.Transfer/Producer/BaseFileProducer.cs` |
| Gateway routing (GetData vs NSI predicates/priorities, X-DataSpace path mapping) | `dotstatsuite-docker-compose/demo/kong-config/kong.json` |
| Permission bitflags (exact values) | `dotstatsuite-core-getdata/DotStat.Configuration/Auth/PermissionType.cs` |

## NSI web service source — Eurostat SDMX-RI mirrors

`dotstatsuite-core-sdmxri-nsi-ws/` holds configuration and Docker files only. The NSI web service, MAAPI and their libraries are Eurostat's **SDMX-RI** projects. The upstream is the EC SDLC GitLab, `https://sdlc.webcloud.ec.europa.eu/sdmxri/source/<NAME>.git` (upper-case project names; needs an EU Login account, so it is not readable by the public). The SIS-CC keeps **public mirrors** under `https://gitlab.com/sis-cc/eurostat-sdmx-ri/<name>.mirrored` (lower-case), refreshed by the `sync-mirrors` CI job of `dotstatsuite-core-sdmxri-nsi-ws` (fallback: its `estat-repository-sync/` scripts). **Cite the mirrors in answers**, never the upstream URL. To read source, clone the mirror you need next to the suite repos (any folder — the paths below are relative to the mirror root), or fetch the file from the mirror on gitlab.com.

Branches: the suite builds the version branch pinned as `nsi_branch` / `maapi_branch` / `authorization_branch` in `dotstatsuite-core-sdmxri-nsi-ws/.gitlab-ci.yml` (e.g. `10.11.8`); upstream development for .Stat is on `develop-dotstat-10` (`MSDB.SQL` and `AUTHDB.SQL` use `master`/`develop` and version branches instead). Read the branch that matches the deployment you are asked about.

| Question about … | Mirror | Where to read |
|---|---|---|
| Web service host, controllers, request pipeline, configuration keys, OpenID middleware, plugins, the extended API | `nsiws.net.mirrored` (NSIWS.NET) | `src/NSIWebServiceCore/Controllers/`, `src/Estat.Sri.Ws.Configuration/`, `src/Estat.Sri.Ws.AuthorizationMiddleware/`; `doc/` (`CONFIGURATION.md`, `openid-middleware.md`, `PLUGINS.md`, `AUTH.md`, `CACHING.md`, `EXTENDED_API.md`, `SUBMIT_STRUCTURE.md`, `compatibility_matrix.md`) |
| How the observation SQL is built; confidentiality (`CONF_STATUS`) and embargo (`EMBARGO_TIME`) filtering on data reads | `dr.net.mirrored` (DR.NET, Data Retriever) | `src/DataRetriever/Builders/SqlBuilderBase.cs` (`GenerateWhere`), `src/DataRetriever/Utils/SqlBuilderUtils.cs` (`GenerateConfidentialityStatusFilter`) |
| Availability / `availableconstraint`: dynamic computation vs the cached constraint, the SQL per component | `sr.net.mirrored` (SR.NET, Structure Retriever) | `src/StructureRetriever/Engines/DynamicConstraintRetriever.cs`, `CachedAvailableConstraintRetriever.cs`, `AvailableConstraintReferencesRetriever.cs`, `DdbQueryEngine.cs`; `src/StructureRetriever/Builders/ComponentSqlBuilder.cs` |
| Mapping store access, mapping sets, component mappings (how a dimension/attribute maps to a column and its WHERE fragment), the MAAPI tool, DB-specific plugins | `maapi.net.mirrored` (MAAPI.NET) | `src/Estat.Sri.Mapping.Api/`, `src/Estat.Sri.Mapping.MappingStore/` (`Builder/MappingLogic/ComponentMappingCommon.cs`), `src/Estat.Sri.MappingStore.Store/`, `src/Estat.Sri.Mapping.Tool/`, `src/Estat.Sri.Plugin.SqlServer/`, `src/Estat.Sri.Plugin.PostgreSql/` |
| Mapping store (structure DB) schema and its version | `msdb.sql.mirrored` (MSDB.SQL) | Version-named branches (`7.10`, `7.11`, …; each tip tagged `rel-<version>`). Read the branch matching the `Estat.Sri.Msdb.Sql` version pinned in `NSIWS.NET/Directory.Packages.props` (the direct pin wins over MAAPI's transitive one) |
| Authorization library (`estat.sri.ws.auth.*`, incl. the `.dotstat` variant) and the auth DB schema (`defaultAccessRules.xml`, per-DB `.sql` scripts) | `authorization.net.mirrored` (AUTHORIZATION.NET), `authdb.sql.mirrored` (AUTHDB.SQL) | `src/` of the library; the SQL files at the root of the schema repo |
| SDMX object model, parsers and writers the NSI uses; Eurostat's extensions on top (e.g. `Accept`-header handling in `Builder/GenericFromAcceptBuilder.cs`) | `sdmxsource.net.mirrored` (SDMXSOURCE.NET), `estat_sdmxsource_extension.net.mirrored` (ESTAT_SDMXSOURCE_EXTENSION.NET) | `EstatSdmxSourceExtension/` in the extension repo |

## Upstream SDMX

For the standard itself, see [`sdmx-sources-map.md`](sdmx-sources-map.md) — `github.com/sdmx-twg` + `sdmx.org`.
