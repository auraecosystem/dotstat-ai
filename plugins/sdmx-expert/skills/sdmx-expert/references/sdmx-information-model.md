# SDMX Information Model (IM)

The SDMX Information Model is the UML model underlying every SDMX format. Released spec line at time of writing: **SDMX 3.1 (May 2025)**. Most questions reduce to: *which artefact, at which version of the model, with which attachment/representation rules.*

> Authoritative sources — drill in via [`sdmx-sources-map.md`](sdmx-sources-map.md):
> - Information Model UML & functional description: `https://github.com/sdmx-twg/sdmx-im`
> - SDMX 3.1 Section 2 (Information Model): `https://sdmx.org/wp-content/uploads/SDMX_3-1-0_SECTION_2_FINAL.pdf` — ⚠️ this PDF **omits some constraint types (notably `AvailabilityConstraint`)**; for constraints use the schema + REST availability doc below, not the IM alone.
> - SDMX 2.1 Section 2 (still describes .Stat's 2.1 model + deprecated constructs): `https://sdmx.org/wp-content/uploads/SDMX_2-1_SECTION_2_InformationModel_2020-07.pdf`
> - Constraints — authoritative for SDMX 3: SDMX-ML schema `https://raw.githubusercontent.com/sdmx-twg/sdmx-ml/master/schemas/SDMXStructureConstraint.xsd` + REST `https://github.com/sdmx-twg/sdmx-rest/blob/master/doc/availability.md`

## 1. The inheritance backbone (SDMX Base)

Most artefacts inherit the chain:

```
AnnotableArtefact → IdentifiableArtefact → NameableArtefact → VersionableArtefact → MaintainableArtefact
```

- **MaintainableArtefact** is the unit independently maintained and exchanged. It carries `id`, `version`, `validFrom`/`validTo`, and a maintenance **Agency**. (DSD, Dataflow, Codelist, ConceptScheme, Categorisation, DataConstraint, etc. are all maintainables.)
- An **ItemScheme** is a maintainable whose members are **Item**s (Codelist→Code, ConceptScheme→Concept, CategoryScheme→Category, the OrganisationSchemes→organisations).

## 2. Structural artefacts

| Artefact | Purpose | Notes / version |
|---|---|---|
| **DataStructureDefinition (DSD)** | Defines the valid structure of data | 2.1 class `DataStructure` / legacy `KeyFamily`. Holds `DimensionDescriptor`, `MeasureDescriptor`, `AttributeDescriptor`, optional `GroupDimensionDescriptor` — each an ordered `ComponentList`. |
| **Dataflow** | The thing data is reported/disseminated *against*; uses exactly one DSD | 2.1 class `DataflowDefinition`. Can carry constraints; classified via Categorisation. |
| **Codelist** | Controlled enumeration of `Code`s | SDMX 3 adds codelist **extension** (`extends`), geospatial `GeographicCodelist`/`GeoGridCodelist`, and lightweight **ValueList**. |
| **ConceptScheme / Concept** | Semantics of DSD/MSD components; optional `coreRepresentation` (default value domain a structure may locally override) | |
| **CategoryScheme / Category / Categorisation** | Subject-matter classification. **Categorisation** is a *separate* maintainable linking any identifiable (e.g. a Dataflow) to a Category | SDMX 3 routes ALL classification through Categorisation (decoupled from versioning). |
| **OrganisationScheme** (abstract) | Concrete: **AgencyScheme**→Agency, **DataProviderScheme**→DataProvider, **DataConsumerScheme**→DataConsumer, **MetadataProviderScheme**→MetadataProvider *(new in SDMX 3)*, **OrganisationUnitScheme** | SDMX 3 replaced 2.1's "organisation role" mechanism with these role schemes. |
| **ProvisionAgreement** | Join point: a DataProvider ↔ a Dataflow they supply data for | Metadata analogue: **MetadataProvisionAgreement**. |
| **ContentConstraint / DataConstraint / AvailabilityConstraint** | A *subset* of what a structure allows / what data exists (see §4) | 2.1 `ContentConstraint` (role allowed/actual). **SDMX 3.0** splits it into **`DataConstraint`** (maintainable; reporting restrictions) + **`MetadataConstraint`**; **3.1** then drops the DataConstraint `type`/role and adds the separate **non-maintainable `AvailabilityConstraint`** (the `/availability` response — derives from `AnnotableType`, no agency/version/validity). |
| **Hierarchy + HierarchyAssociation** | A classification in levels; a code may have multiple parents | **SDMX 3 split** 2.1's `HierarchicalCodelist` into standalone **Hierarchy** + **HierarchyAssociation** (assigns a hierarchy to a dimension *in the context of* a dataflow). |
| **MetadataStructureDefinition (MSD) / Metadataflow** | Structure of reference metadata (only `MetadataAttribute`s) | SDMX 3 moved metadata target objects out of the MSD into Metadataflow / MetadataProvisionAgreement. |
| **StructureMap / RepresentationMap / ItemSchemeMap** | Mapping between structures/representations | **SDMX 3 deprecates StructureSet** and promotes these to standalone maintainables. RepresentationMap replaces 2.1's `CodelistMap`. |

## 3. The data model (DSD §5.4)

- **DataSet** — observations sharing one dimensionality; `structuredBy` a DSD, `describedBy` a Dataflow. Carries `action` (information/append/replace/delete), `reportingBegin/End`, `validFrom/To`, `setId`.
- **Dimension** — a key component; coded (Codelist) or uncoded. The full ordered set of Dimensions = the **key**.
- **TimeDimension** — at most one per DSD; cannot be coded (restricted time representations).
- **MeasureDimension** — *2.1 ONLY*: an enumerated dimension over a ConceptScheme used to model multiple measures. **Deprecated in SDMX 3**, replaced by directly defining ≥0 `Measure`s.
- **Measure / PrimaryMeasure** — 2.1: a single **PrimaryMeasure** (`OBS_VALUE`). SDMX 3: a `MeasureDescriptor` with **one or more `Measure`s**, each with its own representation, `usage`, `minOccurs`/`maxOccurs`; `OBS_VALUE` is no longer the single hard-wired primary measure.
- **DataAttribute** — `relatedTo` an **AttributeRelationship** fixing its attachment level: **Dataset** / **Group** / **Series (dimension set)** / **Observation**. SDMX 3 adds **MeasureRelationship**, per-attribute `usage` (mandatory/optional), and `minOccurs`/`maxOccurs`.
- **Key / SeriesKey / GroupKey** — `SeriesKey` = cross-product of non-observation dimension values; `GroupKey` = a *partial* key (subset of dimensions) used only to attach group-level attributes.
- **Observation** — measured value(s) at an observation-dimension value; coded → `CodedObservation`, uncoded → `UncodedObservation`. Carries its own attribute values.
- **Key projection in REST**: a data-query key is **dot-separated, positional**, in `DimensionDescriptor` order, e.g. `D.USD.EUR.SP00.A`. `+` = OR within a position, empty/`*` = wildcard, trailing positions may be dropped.

## 4. Constraints — the most commonly confused area

A constraint attaches to a `ConstrainableArtefact` (Dataflow, ProvisionAgreement, DSD…) and expresses a *subset* of content via ONE of two mechanisms (**unchanged** between 2.1 and SDMX 3):

- **CubeRegion** — per-component `MemberSelection`s, each listing permissible `MemberValue`s (the IM/UML class name; the XSD element is `Value`). It is effectively the **Cartesian product** of the per-component value lists — it does NOT enumerate specific key combinations. `MemberValue` default operator is "equals"; `%` is a **whole-field "any value" wildcard** (per `SDMXCommon.xsd` `WildCardValueType`: "the '%' character … indicat[es] that an entire field is wildcarded") — NOT a substring/partial match. `cascadeValues` (`false`/`true`/`excludeRoot`) pulls in child codes.
- **DataKeySet (KeySet)** — a set of `DataKey`s, each enumerating **complete/specific** dimension key combinations.

Every construct carries an include/exclude flag (default `true`). SDMX 3 renames it `include` (`isIncluded` is the 2.1 spelling); on `DataKeyType` it is `fixed="true"` — a DataKey can only ever be included, never excluded.

**The constraint *model* differs by SDMX version — this is the most common confusion:**

- **SDMX 2.1 (what .Stat uses today):** one maintainable **`ContentConstraint`** with a **role**:
  - `allowableContent` ("allowed") — for validation / building partial codelists ("what *may* be reported").
  - `actualContent` ("actual") — what a source/web-service actually holds. **The availability endpoint auto-generates this** (in .Stat, computed by the transfer service — see [`dotstat-sdmx-deltas.md`](dotstat-sdmx-deltas.md)).
- **SDMX 3 (3.1):** the single ContentConstraint is split into **three distinct structures**:
  - **`DataConstraint`** — *maintainable* (`MaintainableType`: agency/id/version + `validFrom`/`validTo`). Describes **reporting restrictions** (the old "allowed" content). Per-value validity (`validFrom`/`validTo`) is **optional** on CubeRegion member-selection terms (`MemberSelectionType` / `SimpleComponentValueType` / `TimeRangeValueType`) but **prohibited** on `DataKey` / `DataKeyValue` (`use="prohibited"`); there is **no** "SelectionValue" type. Carrying validity on the constraining terms rather than the whole constraint is an **SDMX 3.0** change. In **3.1** the `type`/role was removed (it is always reporting restrictions) and the Data-Source attachment dropped.
  - **`MetadataConstraint`** — maintainable; the reference-metadata analogue (uses `MetadataTargetRegion`).
  - **`AvailabilityConstraint`** — **NOT maintainable** (derives from `AnnotableType`: **no agency/id/version, no `validFrom`/`validTo`**; only `seriesCount`/`obsCount` + annotations). **Generated by the `/availability` REST API** to describe **data that exists** — the SDMX-3 home of the old "actual" content. ⚠️ The 3.1 IM Section 2 PDF **does not define** this type; it lives in the SDMX-ML schema (`SDMXStructureConstraint.xsd`) + REST `doc/availability.md`.

> Consequence for temporal data (PIT/embargo): because `AvailabilityConstraint` has **no `validFrom`/`validTo`**, time-validity must be carried another way (e.g. annotations, or separate availability queries) — an open design point, not a solved standard feature.
>
> ⚠️ Schema vs prose: the REST `doc/availability.md` says temporal coverage can be carried in the availability response's "`validFrom`/`validTo` … part of the Cube Region's Key Value", but the authoritative `SDMXStructureConstraint.xsd` gives `AvailabilityConstraintType` **only** `seriesCount`/`obsCount` (extends `AnnotableType`, no validity). **When they disagree, trust the schema.**

## 5. Version differences (the "which model?" question)

**2.0 → 2.1** (~2011, ISO 2013): four data formats (Generic/Compact/Cross-Sectional/Utility) consolidated to **GenericData + StructureSpecificData**; RESTful API introduced alongside SOAP; constraints, provision agreements, and flexible attribute attachment formalized.

**SDMX 3** — for the information model, "SDMX 3" in these notes means **3.1** (May 2025, the latest; .Stat targets the 3.1 IM). 3.0 (Sept 2021) was a real prior 3.x release whose changes (e.g. the `ContentConstraint` split, §4) carry into 3.1, and .Stat labels its own v2 REST surface "SDMX 3.0" — so don't treat 3.0 as never-used. Headline additions over 2.1 (introduced across the 3.x line, all present in 3.1):
- **Multiple measures** (`MeasureDescriptor`/`Measure`); `OBS_VALUE` no longer the single primary measure.
- Attributes attachable to a specific **Measure**; refined usage/multi-value.
- **Geospatial** support (`GeographicCodelist`, `GeoGridCodelist`, geo data types).
- **Reference metadata as data**: a `MetadataSet` reports metadata against a Metadataflow (structured by an MSD); new MetadataProvider/MetadataProvisionAgreement; retrievable via REST.
- **Hierarchy** + **HierarchyAssociation** (deprecates HierarchicalCodelist).
- Mapping artefacts (StructureMap/RepresentationMap/ItemSchemeMaps) replace StructureSet.
- **ValueList**; codelist **extension**.
- **Constraints reorganised** (see §4): in **3.0** `ContentConstraint` → maintainable **`DataConstraint`** (reporting restrictions) + **`MetadataConstraint`**; **3.1** then removes the DataConstraint `type`/role and drops its Data-Source attachment, and adds the new **non-maintainable `AvailabilityConstraint`** (the `/availability` response).
- **Semantic versioning** adopted (see [`sdmx-versioning-and-urns.md`](sdmx-versioning-and-urns.md)).
- **Horizontally Complex DSDs** (3.1-specific): very high / variable dimensionality — wide microdata, SDG-style cases. Backward compatible — 2.0/2.1 DSDs remain valid.
- **Deprecations:** MeasureDimension; cross-sectional format; legacy 2.0 Generic/Compact; **SDMX-EDI (EDIFACT)**; **SOAP API** (in favour of REST).

> ⚠️ "Deprecated" ≠ deleted. The MeasureDimension and HierarchicalCodelist deprecations are well established in SDMX 3 — state them as settled fact; older structures stay readable. Only verify against `sdmx-im` / Section 2 for exact per-artefact wording, not the deprecation itself.

## 6. How this maps to .Stat

.Stat Core today is largely **SDMX 2.1-modelled** (single PrimaryMeasure, MeasureDimension not implemented, NSI-WS speaks SDMX REST v1.x). See [`dotstat-sdmx-deltas.md`](dotstat-sdmx-deltas.md) for the precise implementation status, additions, and deviations.
