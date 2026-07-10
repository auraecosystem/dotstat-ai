---
name: benchmark-writers
description: Benchmark dotstatsuite-core-getdata's writers (CSV data, JSON data, JSON availableconstraint) with BenchmarkDotNet, always comparing the pre-change ("Before") implementation against the working-tree/branch-tip ("After") implementation. Generates a frozen snapshot of the pre-change writer plus a throwaway BenchmarkDotNet harness inside dotstatsuite-core-getdata, runs it, reports Mean/Allocated/Ratio, then deletes everything it generated so nothing benchmark-related is ever committed. Use when asked to benchmark, perf-test, or measure the before/after impact of a change to a CSV or JSON data/availableconstraint writer in dotstatsuite-core-getdata.
---

# Benchmark GetData writers (CSV/JSON data, JSON availableconstraint)

## Prerequisites

This skill operates directly on `dotstatsuite-core-getdata` source files — run it **from inside**
that repo checkout (not a sibling repo passing paths in, unlike `k6-performance-tests`). If the
current working directory isn't a `dotstatsuite-core-getdata` checkout, ask the user for its path
before starting.

Everything this skill creates is generated fresh on each run and deleted at the end (Step 5). Never
commit anything under `DotStatServices.Test/Benchmarks/_Generated/` - if that folder is present at
the start of a run, a previous run didn't clean up; remove it before starting.

## Step 1 - Ask which benchmark to run

Use AskUserQuestion (single-select) with these options, in this order:

1. **Data: CSV + JSON (Recommended)** - benchmarks both data writers side by side. Default/first
   option.
2. **Data: CSV only**
3. **Data: JSON only**
4. **AvailableConstraint: JSON only**

Map the answer to a set of "targets". Each target has: a display name, the pre-change/post-change
source file pair, the frozen class names to generate, and the benchmark class name.

| Target | Base writer file | Concrete writer file | Frozen "Before" class | Benchmark class |
|---|---|---|---|---|
| Data CSV | `DotStat.GetData/Writers/Csv/CsvDataWriterBase.cs` | `DotStat.GetData/Writers/Csv/2.0/CsvV20DataWriter.cs` | `CsvDataWriterBaseBefore` / `CsvV20DataWriterBefore` | `CsvDataBenchmarks` |
| Data JSON | `DotStat.GetData/Writers/Json/JsonDataWriterBase.cs` | `DotStat.GetData/Writers/Json/2.0/JsonV20DataWriter.cs` | `JsonDataWriterBaseBefore` / `JsonV20DataWriterBefore` | `JsonDataBenchmarks` |
| AvailableConstraint JSON | `DotStat.GetData/Writers/Json/JsonAvailableConstraintWriterBase.cs` | `DotStat.GetData/Writers/Json/2.0/JsonV20AvailableConstraintWriter.cs` | `JsonAvailableConstraintWriterBaseBefore` / `JsonV20AvailableConstraintWriterBefore` | `AvailableConstraintBenchmarks` |

"Data: CSV + JSON" means run both the Data CSV and Data JSON targets (two benchmark classes, one
`dotnet run` invocation, two summary tables in the final report).

## Step 2 - Determine the "Before" baseline ref

For each target's two source files, decide the git ref to diff against:

```bash
git fetch origin --quiet 2>/dev/null || true
# pick whichever of these exists
default_branch=$(git rev-parse --verify origin/develop 2>/dev/null && echo origin/develop || \
                  (git rev-parse --verify origin/master 2>/dev/null && echo origin/master) || \
                  echo origin/main)

git status --short -- <base writer file> <concrete writer file>
```

- **If `git status --short` shows uncommitted changes** to either file: `BASELINE_REF=HEAD`,
  "After" = the working tree (current file contents on disk).
- **Else** (fully committed): `BASELINE_REF=$(git merge-base HEAD $default_branch)`, "After" =
  `HEAD`. If `merge-base` equals `HEAD` itself (branch has no unique commits over the default
  branch), tell the user there's nothing to compare and ask whether to compare `HEAD` directly
  against `$default_branch` instead (useful for benchmarking someone else's already-merged change),
  or stop.

Report the resolved `BASELINE_REF` (and what it resolves to - a short SHA and subject line via
`git log -1 --oneline $BASELINE_REF`) to the user before proceeding, so they know what "Before"
actually means for this run.

## Step 3 - Generate the benchmark harness

Create `DotStatServices.Test/Benchmarks/_Generated/` and do the following per selected target.

### 3a. Freeze the "Before" snapshot

For each of the target's two source files, extract the baseline content and transform it into a
benchmark-only class:

```bash
mkdir -p DotStatServices.Test/Benchmarks/_Generated
git show $BASELINE_REF:<source file> > /tmp/orig.cs   # use the scratchpad dir, not /tmp, on Windows

# Rename the class and move it to the generated namespace. Do this with sed, then hand-fix imports
# (see "Known gotchas" below) - a plain namespace/class rename is not enough to compile standalone.
sed -e 's/namespace <original namespace>/namespace DotStatServices.Test.Benchmarks._Generated/' \
    -e 's/\b<OriginalClassName>\b/<OriginalClassName>Before/g' \
    /tmp/orig.cs > DotStatServices.Test/Benchmarks/_Generated/<OriginalClassName>Before.cs
```

Do this for **both** files of the target (the abstract base writer and the concrete V20 writer),
since the concrete writer's constructor references the base class by name too.

After the mechanical rename, open the generated file and fix it up - see "Known gotchas" below for
the specific issues you will hit. Then `dotnet build DotStatServices.Test/DotStatServices.Test.csproj
-c Release` and iterate until it's clean. Do **not** proceed to running benchmarks until the
generated project builds without errors.

### 3b. Copy the shared stream helper (once, if not already present this run)

Copy `templates/YieldingMemoryStream.cs` (next to this SKILL.md) to
`DotStatServices.Test/Benchmarks/_Generated/YieldingMemoryStream.cs` unmodified. Every benchmark
class writes through this instead of a plain `MemoryStream` - see the comment in that file for why
(a plain MemoryStream's WriteAsync always completes synchronously and hides the exact overhead most
writer changes in this codebase touch).

### 3c. Generate the benchmark class

Copy the matching template (`templates/CsvDataBenchmarks.cs`, `templates/JsonDataBenchmarks.cs`, or
`templates/AvailableConstraintBenchmarks.cs`) into `DotStatServices.Test/Benchmarks/_Generated/`
and fill in the placeholders:

- `{{SUFFIX}}` → `Before` (matches the frozen class name from step 3a)
- `{{BASELINE_REF}}` → the resolved ref from Step 2, for the comment
- `{{DF_AGENCY}}` / `{{DF_ID}}` / `{{DF_VERSION}}` → **pick deliberately, don't default blindly.**
  Read the diff of the changed writer file(s) (`git diff $BASELINE_REF -- <file>` or, if uncommitted,
  plain `git diff -- <file>`) to understand what structurally changed, then pick a dataflow from
  `DotStatServices.Test/samples/sdmx/*.json` whose DSD actually exercises that change. `IT1,
  264D_264_SALDI,1.0` is a safe default for generic per-row throughput/allocation changes (it has a
  time dimension, several dimensions, several observation-level attributes, no group/series-level
  attributes). If the change is specifically about attribute attachment levels, series-vs-observation
  handling, hierarchical codelists, or anything structural, check whether the default dataflow
  actually has that feature before trusting a "no difference" result - it may just mean the test
  dataflow never exercises the changed code path. `OECD.EDU.IMEP, DSD_EAG_LSO_EA@DF_LSO_NEAC_DISTR_GENDER,
  1.0` has a genuine non-time-dependent ("series-level") attribute (`DECIMALS`) if that's what's
  needed.
- `{{IS_FLAT}}` (JSON data only) → `true` if the change is in `WriteObservations()` (flat /
  `dimensionAtObservation=AllDimensions` mode), `false` if in `WriteSeries()`. Check which method the
  diff touches. If genuinely unsure, generate the benchmark class twice (e.g.
  `JsonDataBenchmarksFlat` / `JsonDataBenchmarksSeries`) rather than guessing.

Build again after filling in the template.

### 3d. Wire `Program.cs`

Edit `DotStatServices.Test/Program.cs`'s `Main` to call `BenchmarkRunner.Run<T>()` for each
generated benchmark class (one call per class, in `DotStatServices.Test.Benchmarks._Generated`).
Keep the existing commented-out calls in place; add new ones below them. Example for one class:

```csharp
BenchmarkRunner
    .Run<DotStatServices.Test.Benchmarks._Generated.CsvDataBenchmarks>(
        ManualConfig
            .Create(DefaultConfig.Instance)
            .WithOptions(ConfigOptions.DisableOptimizationsValidator)
    );
```

Do not add `[InProcess]` to the generated benchmark classes - it produces extra failed benchmark
permutations on Windows (antivirus interferes with the in-process toolchain's process spawn) without
adding value here.

## Step 4 - Build, run, and monitor

1. `dotnet build DotStatServices.GetData.sln -c Release` - confirm clean build first.
2. `dotnet test DotStatServices.Test/DotStatServices.Test.csproj -c Release --no-restore` - confirm
   the existing suite still passes (the generated files must not break anything by being present).
3. Run the benchmark in the background, **redirecting full output to a log file - never pipe through
   `tail`**. A truncating pipe silently drops earlier benchmark classes' summary tables from a
   multi-class run; this has actually happened. Use the scratchpad directory:

   ```bash
   dotnet run --project DotStatServices.Test/DotStatServices.Test.csproj -c Release \
     > <scratchpad>/benchmark_run.log 2>&1
   ```

   Run this as a background task. Warm-up + 5 iterations per Size × 2 methods (Before/After) × 3
   Size values × N target classes takes roughly 1-2 minutes per class - schedule a wakeup in the
   250-300s range rather than polling, and re-check/re-schedule if still running.

4. If the log ever looks truncated or a summary section is missing, check
   `BenchmarkDotNet.Artifacts/results/*-report-github.md` - BenchmarkDotNet writes one report file
   per benchmark class independent of console output, so results survive even if the console log
   got cut off.

## Step 5 - Report, then clean up (always, even on failure)

Extract each class's `// * Summary *` table (or the corresponding `*-report-github.md` file) and
present a Before/After comparison per target: Mean, Ratio, and Allocated/Alloc Ratio per `Size`.
State plainly if a target shows no measurable difference rather than searching for a way to make it
look like a win - a genuine "no difference" result (e.g. because the test dataflow didn't exercise
the changed path, or because the change touches something too cheap to matter) is a valid, useful
finding. Re-check the dataflow choice (Step 3c) before concluding a fix has zero real-world effect.

Then, regardless of outcome (success, build failure, or user cancellation), remove every trace this
run left behind:

```bash
rm -rf DotStatServices.Test/Benchmarks/_Generated
rm -rf BenchmarkDotNet.Artifacts
git checkout -- DotStatServices.Test/Program.cs
```

Finish with `dotnet build DotStatServices.GetData.sln -c Release` and `git status --short` to
confirm the repo is back to exactly the state it was in before this run (only the user's own
pre-existing changes, if any, remain).

## Known gotchas (learned the hard way - check these before debugging from scratch)

- **`StructureType` ambiguity in the CSV writer.** `DotStat.GetData.Writers.Csv` defines its own
  `StructureType` enum (`CSVUtils.cs`), distinct from `Org.Sdmxsource.Sdmx.Api.Constants.StructureType`.
  The original `CsvDataWriterBase.cs` relies on implicit same-namespace resolution; once moved to
  `DotStatServices.Test.Benchmarks._Generated`, add
  `using StructureType = DotStat.GetData.Writers.Csv.StructureType;` (a type alias, not a plain
  `using`, since both namespaces are otherwise in scope and a plain `using` is ambiguous).
- **`JsonNodes` is `internal`.** The JSON writer base classes use `DotStat.GetData.Writers.Json.JsonNodes`,
  which is `internal` to the `DotStat.GetData` assembly. A frozen JSON snapshot living in
  `DotStatServices.Test` cannot see it unless `DotStat.GetData.csproj` grants
  `<InternalsVisibleTo Include="DotStatServices.Test" />` (an `ItemGroup` entry). Check whether this
  is already present before adding it (`grep InternalsVisibleTo DotStat.GetData/DotStat.GetData.csproj`);
  if you add it, remove it again in Step 5's cleanup along with everything else - unless it was
  already there before this run, in which case leave it.
- **`SdmxModels._1._0.Link` unqualified reference.** The original `JsonDataWriterBase.cs` uses
  `SdmxModels._1._0.Link` relying on relative namespace resolution from `DotStat.GetData.Writers.Json`.
  Fully qualify it as `DotStat.SdmxModels._1._0.Link` in the frozen copy.
- **`MoqDataRepository` caps rows at 100,000** (`Math.Min(100000, pagination.Limit ?? 0)`) and
  generates 10 observations per SID for dataflows with a time dimension (years 2001-2010). Keep
  `[Params]` values well under that cap; `20000` is already a reasonably large/slow benchmark.
- **A dataflow that doesn't exercise the changed code path gives a false "no difference" result.**
  This happened for real: a JSON flat-mode attribute-caching fix benchmarked against
  `IT1/264D_264_SALDI` (whose attributes are all observation-level) showed Ratio ≈ 1.00 - not
  because the fix didn't work (a separate correctness regression test proved it did), but because
  that dataflow has no series-level attribute for the fix to matter on. Always sanity-check the
  dataflow choice against what the diff actually changes (see Step 3c).
- **Windows temp paths**: use the scratchpad directory given in your system prompt for intermediate
  files (`git show` output, logs), not `/tmp` - it doesn't reliably map to a Windows path from the
  Read tool.

## Availability

This skill ships in the **`dotstat-workflow`** plugin from the **`dotstat-ai`** marketplace
(`dotstatsuite-ai-toolkit`). Install it once and it is available in **any** repo — no symlink, no
per-repo setup:

```
/plugin marketplace add https://gitlab.com/sis-cc/dotstatsuite-ai-toolkit.git
/plugin install dotstat-workflow@dotstat-ai
```

Update later with `/plugin marketplace update dotstat-ai`.
