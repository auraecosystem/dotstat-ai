# SDMX Authoritative Source Map

Use this to **fetch the current spec on demand** (WebFetch) rather than trusting memory for byte-exact detail. The two roots are `https://github.com/sdmx-twg` (technical specs) and `https://sdmx.org` (standard + guidelines). The sdmx-twg org holds *specifications*, not reference implementations.

## github.com/sdmx-twg — repository map

| Repo | Scope | URL |
|---|---|---|
| **sdmx-rest** | Normative SDMX RESTful API (data, structure, schema, availability, metadata, registration). OpenAPI `api/sdmx-rest.yaml` + `doc/`. **NSI implements v1.x; GetData serves v1-style shapes PLUS selected v2 features (v2 data path, `attributes`/`measures`, `c[TIME_PERIOD]`).** | https://github.com/sdmx-twg/sdmx-rest |
| **sdmx-json** | SDMX-JSON data/structure/metadata messages (field guides + JSON schemas). | https://github.com/sdmx-twg/sdmx-json |
| **sdmx-csv** | SDMX-CSV data & metadata messages. | https://github.com/sdmx-twg/sdmx-csv |
| **sdmx-ml** | SDMX-ML (XML) XSD schemas + docs (structure/data/metadata/registry). | https://github.com/sdmx-twg/sdmx-ml |
| **sdmx-im** | SDMX Information Model — UML + functional description. | https://github.com/sdmx-twg/sdmx-im |
| **vtl** | Validation and Transformation Language (manuals + grammar). | https://github.com/sdmx-twg/vtl |
| **semver** | Semantic Versioning guidelines for SDMX artefacts. | https://github.com/sdmx-twg/semver |
| **sdmx-registry** | SDMX Registry specification. | https://github.com/sdmx-twg/sdmx-registry |
| **sdmx-tck** | Technical Compliance Kit (conformance test suite). | https://github.com/sdmx-twg/sdmx-tck |
| **urn-resolver** | URN Resolver Service spec (`urn.sdmx.io`). | https://github.com/sdmx-twg/urn-resolver |
| **sgds** | SDMX Global Discovery Service. | https://github.com/sdmx-twg/sgds |
| **sdmx-docs** | General SDMX documentation. | https://github.com/sdmx-twg/sdmx-docs |
| sdmx-soap *(archived)* | Legacy SOAP web services. | https://github.com/sdmx-twg/sdmx-soap |
| sdmx-ml-v2_0 *(archived)* | Legacy SDMX-ML 2.0. | https://github.com/sdmx-twg/sdmx-ml-v2_0 |

> ⚠️ There is **no** `sdmx-twg/sdmx-it-tools` repo. External tooling lives elsewhere: community catalogue `SDMX-Outreach/sdmx-tools-catalogue`; VTL engine `InseeFr/Trevas`.

## REST spec — direct (raw) URLs for WebFetch

```
https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/master/api/sdmx-rest.yaml          # OpenAPI (authoritative)
https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/master/doc/index.md
https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/master/doc/data.md
https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/master/doc/structures.md
https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/master/doc/availability.md
https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/master/doc/schema.md
https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/master/doc/metadata.md
https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/master/doc/content_negotiation.md
https://raw.githubusercontent.com/sdmx-twg/sdmx-rest/master/doc/querying_versions.md
```
For legacy v1.x comparison, use the repo's release **tags** (e.g. `v1.5.0`).

## sdmx.org — standard documents

- Standards index: `https://sdmx.org/standards-2/`
- SDMX 3.1 Section 2 (Information Model): `https://sdmx.org/wp-content/uploads/SDMX_3-1-0_SECTION_2_FINAL.pdf` — ⚠️ omits some constraint types (e.g. `AvailabilityConstraint`); for constraints use the schema + availability doc below.
- SDMX 2.1 Section 2 (Information Model — still describes .Stat's 2.1 model): `https://sdmx.org/wp-content/uploads/SDMX_2-1_SECTION_2_InformationModel_2020-07.pdf`
- Constraints — authoritative for SDMX 3: SDMX-ML schema `https://raw.githubusercontent.com/sdmx-twg/sdmx-ml/master/schemas/SDMXStructureConstraint.xsd`; REST availability `https://github.com/sdmx-twg/sdmx-rest/blob/master/doc/availability.md`
- SDMX 3.x Section 6 (Technical Notes / formats): `https://sdmx.org/wp-content/uploads/SDMX_3-1-0_SECTION_6_FINAL.pdf`
- Schema hosts: `https://xml.sdmx.org` (SDMX-ML), `https://json.sdmx.org` (SDMX-JSON)

## Practice: when to fetch vs. answer from these notes

- **Conceptual / model / "what is" questions** → answer from the reference files here; cite the repo/doc.
- **Byte-exact parameter enums, current path grammar, exact media types, newest-version specifics** → WebFetch the OpenAPI YAML or the relevant `doc/*.md` and quote it. Prefer the **OpenAPI** over prose docs for enum spellings.
- **Anything where the answer changed between SDMX 2.1 and 3.x** → state which model the answer is for. For the information model, **"SDMX 3" means 3.1**; but .Stat's own README/code label the v2 REST surface "SDMX 3.0", so mirror the source's wording rather than treating 3.0 as never-used. For .Stat behaviour, default to its **2.1** model unless told otherwise.
