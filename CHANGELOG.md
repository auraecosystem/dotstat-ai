# Changelog

All notable changes to the .Stat Suite AI toolkit are recorded here.
The format is loosely based on [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]

### Added
- Initial toolkit: the `dotstat-ai` Claude Code plugin marketplace with two plugins.
  - **`sdmx-expert` 0.1.0** — SDMX / .Stat domain-expert plugin (agent + skill + `/sdmx-expert:ask-sdmx` command). Migrated from `dotstatsuite-quality-assurance` (QA#142).
  - **`dotstat-workflow` 0.1.0** — cross-repo workflow plugin bundling the `create-mr` and `backend-release` skills. Migrated from `dotstatsuite-quality-assurance` (create-mr from `master`; backend-release from QA#150). See QA#147.
- **`dotstat-workflow` 0.2.0** — added the `k6-performance-tests` skill: run the generic and Data Explorer k6 performance test suites locally against a `dotstatsuite-docker-compose` demo stack via Docker, always targeting the demo's HPR dataspace. Structure/data imports always run smoke-only; data export lets the user pick smoke/load/stress/spike/soak.
- **`dotstat-workflow` 0.2.1** — `k6-performance-tests`: added `dotstatsuite-quality-assurance/PerformanceTests/Resources/initial-data-load.json`, a deduplicated data-import seed list (one file per dataset instead of the same dataset re-imported 2-3x across csv/xml/sdmx-url, as the default `test-cases-data-imports-all_files.json` does for format benchmarking). The skill's data-import step now always uses this file via `TEST_CASES_FILE`, and always runs immediately after structure import (auto-included even if only the data step was picked).
- **`dotstat-workflow` 0.2.2** — `k6-performance-tests`: requests now go through the Kong API gateway (`http://localhost:8000/hpr`) instead of hitting nsi-ws's container port directly, so runs exercise get-data (this org's own service) wherever real traffic would reach it, not just nsi-ws. Also fixed `TRANSFER_SERVICE_DATASPACE` to the docker-compose dataspace ID `demo-hpr` (was `hpr`, which doesn't match any of transfer-service's configured `SpacesInternal__*__Id` values and would have failed).
- **`dotstat-workflow` 0.3.0** — added the `benchmark-writers` skill: BenchmarkDotNet before/after comparisons for `dotstatsuite-core-getdata`'s CSV data, JSON data, and JSON availableconstraint writers. Freezes a pre-change ("Before") snapshot of the relevant writer (from the last commit if there are uncommitted changes, otherwise from the merge-base with the default branch), generates a throwaway benchmark harness against it and the working-tree/branch-tip ("After") writer, reports Mean/Allocated/Ratio per row-count size, then deletes everything it generated — nothing benchmark-related is ever committed. Migrated from a one-off benchmark harness built while fixing `dotstatsuite-core-getdata` WI-90 (CSV export performance).
