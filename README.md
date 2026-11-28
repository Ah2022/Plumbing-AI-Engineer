# Plumbing AI Engineer

Plumbing AI Engineer helps a plumbing designer or BIM reviewer answer questions like **“Will the highest fixture have enough pressure?”** Enter the pipe sizes, elevations, flows and design requirements, or map them from a model. The engine calculates the result, identifies the limiting pipe path and saves the inputs and findings for the checker.

The engine runs locally in a browser. You can start with a fixture list or a small pipe network. For BIM coordination, you can also inspect imported IFC or Revit data, review connections and compare model revisions.

[Explore the illustrated demo](#riverside-clinical-pavilion-demo) · [Install the engine](#quick-start) · [Browse all capabilities](#capabilities)

## Riverside Clinical Pavilion demo

**Can direct supply reach the upper ward?** In this fictional hospital, the upper ward sits 25 m above the inlet and needs 12 m of pressure head at its fixtures. The direct supply provides 30 m. Elevation alone leaves only 5 m, even before the water loses pressure through pipes and fittings. A larger pipe alone cannot solve this case.

[![Watch the Riverside demo showing why direct supply fails at the upper ward](docs/riverside/Thumbnail-Direct-Supply-Fails.png)](https://github.com/Ah2022/Plumbing-AI-Engineer/raw/refs/heads/main/docs/riverside/Riverside-Plumbing-Engine-Promo.mp4)

**Read the two runs side by side.** Both use the same pipes and demands. The second run draws from a break tank with a pump supplying 45 m of discharge head. This replaces the 30 m direct-supply assumption.

| At the upper ward | Direct supply | Break tank and pump |
| --- | ---: | ---: |
| Head at the source | 30 m | 45 m |
| Elevation rise + pipe and fitting losses | 25 + 5.68 m | 25 + 5.68 m |
| Head remaining at the ward | −0.68 m | 14.32 m |
| Margin against the required 12 m | **12.68 m short** | **2.32 m spare** |

| Original network result | Pumped network result |
| --- | --- |
| [![Original Riverside run showing the upper ward as the limiting terminal](docs/riverside/network-water.png)](docs/riverside/network-water.png) | [![Pumped Riverside run showing a positive pressure margin at the same terminal](docs/riverside/network-water-pumped.png)](docs/riverside/network-water-pumped.png) |

In **Models & networks → Network Review**, look for **minimum pressure margin**. A negative margin means the design falls short at the specified flow. The pumped trial meets this pressure check. The project stays open for source verification and engineering review.

- **Follow in your browser.** The [illustrated walkthrough](docs/riverside/README.md) follows the project from fixture demand and pipe sizing through drainage, equipment checks and issue review.
- **Try it yourself on Windows.** After [installing the engine](#quick-start), extract the [runnable demo](https://github.com/Ah2022/Plumbing-AI-Engineer/raw/refs/heads/main/docs/riverside/Riverside-Demo.zip), run `Open-Demo.cmd` and select **Riverside Clinical Pavilion**. In Network Review, compare `inputs/water.json` with `inputs/water-pumped.json`.
- **Take the guided tour offline.** Extract the [visual walkthrough](https://github.com/Ah2022/Plumbing-AI-Engineer/raw/refs/heads/main/docs/riverside/Riverside-Visual-Walkthrough.zip) and open `START-HERE.html` for screenshots and a chaptered recording.

## How it works

![Workflow from project basis to reviewed evidence, with plumbing, network and BIM capabilities](docs/images/engine-workflow.svg)

A result keeps its inputs, references and open checks together. If the design changes, rerun the calculation so the checker can review the new revision. See the [workspace guide](docs/PROJECT_WORKSPACE.md) for the six workspaces.

## Use the engine

1. **Start at Overview.** Select a project and follow its readiness blockers and next actions.
2. **Set up the project.** In **Project setup**, confirm code edition/adoption, criteria, team roles and reusable evidence references. IPC 2024 is the first verification target.
3. **Review the model.** In **Models & networks**, inspect geometry, map services/bores/flows and save connectivity diagnostics. Use the visual schematic editor for explicit network connections.
4. **Calculate and resolve.** Run tools in **Calculations**; inspect margins and unevaluated checks. Track owners, due dates and resolutions in **Review & approval → Issues**.
5. **Route and export.** Record the four review stages in **Approval workflow**; use **Reports** for evidence packets. Final approval requires resolved source blockers and independent engineering acceptance. Data changes supersede earlier routing steps.

Roles are attributed workflow responsibilities, not authenticated permissions or digital signatures. The viewer shows extracted centrelines and the editor handles schematics; native BIM authoring and enterprise simultaneous collaboration remain outside this interface.

| Result label | Meaning |
| --- | --- |
| `PASS` / `FAIL` | The evaluated technical criterion is met / exceeded. |
| `MISSING_DATA` / `NOT_EVALUATED` | Required data or supported evaluation is unavailable. |
| `REVIEW_REQUIRED` | Engineering acceptance remains outstanding. |

## Quick start

Use **Python 3.12** from the repository root:

```bash
git clone https://github.com/Ah2022/Plumbing-AI-Engineer.git
cd Plumbing-AI-Engineer
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS / Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
# Optional SWMM dynamic-wave drainage backend:
python -m pip install -r requirements-hydraulics.txt
python -m streamlit run app/streamlit_app.py --server.port 8504
```

Open [localhost:8504](http://localhost:8504/) on the computer running the app. It initializes a database on first use. Replace bundled synthetic examples with reviewed project data.

See [setup and data requirements](docs/SETUP.md) for parsers, private workbooks, calculation libraries, EPANET and database isolation. Private sources are excluded from public Git. No verified public deployment URL is provided.

## Capabilities

| Area | Available tools |
| --- | --- |
| **Water and fixtures** | Fixture schedules, demand calculations, supported pipe sizing, velocity and fixture minimum-size checks. |
| **Hot water and equipment** | Demand, heaters, shared-pipe recirculation and controls; experimental stratified storage, fixture draws/TMV behavior; pump/system curves and manufacturer CSV import. |
| **Drainage and stormwater** | IPC 2024 fixture-load register; DFU/slope/vent checks; Manning and SWMM liquid networks; air/trap checks; experimental conservative liquid/air/dilute-solids coupling. |
| **Pressure networks** | Tree hydraulics; EPANET 2.2 loops, pumps, tanks, valves, pressure-dependent demand, extended-period simulation and scenarios. |
| **Medical gas and vacuum** | Clinical demand, isothermal tree pressure, plant N+1/reserve; separate HTM / Saudi SBC-NFPA / ISO bases; experimental AGSS interfaces, liquid-source inventory and commissioning/quality-evidence audits. |
| **Physical effects and safety equipment** | Elastic water hammer, airborne acoustics, stress/expansion and relief checks; experimental 3D frame flexibility and structure-borne path response. |
| **Source and pressure-service review** | Detached source signatures with independently enrolled trust keys; model-matched zone pressure, control-boundary and PDA delivery audits. |
| **Models and drawings** | IFC/Revit mapping, physical-port diagnostics, snapshots and revision comparison; DXF, DWG conversion intake and PDF review. |
| **Project coordination** | Readiness/model-health dashboard; team/evidence registers; issue ownership, due dates and audit history; staged Designer → Checker → BIM coordinator → Approver routing. |
| **Visual navigation** | Local centreline explorer with object selection and plan/elevation views; schematic node arrangement, connection and property editing. |
| **Sheets and evidence** | Interactive workbook forms, saved calculations, QA/QC, evidence packets, revision history and guarded Revit result handoffs. |
| **Public software benchmarks** | Pinned repository/source register, screened SWMM and IFC inputs, local-only EPANET mapping comparison, retained failed checks and non-approval safeguards. |

Each scoped tool states its source requirements, validation status and unevaluated checks. See the [extended methods and medical-gas guide](docs/ADVANCED_PLUMBING.md) and [original method guide](docs/PLUMBING_ENGINEERING_MODULES.md). Calculation examples are fictional; public benchmark sources retain their separate provenance and software-only status.

## Source review and licensing

The project team reports that a group of experienced technical engineers reviewed the code editions, numerical tables and manufacturer data for the applicable project scope and confirmed licensing for project use. The public checkout excludes private source files. For a project calculation, select the reviewed edition and link its evidence in **Project setup → Code Profiles** and **Team & evidence**. The Riverside demo retains its fictional inputs and recorded review status.

## Current limits
- **Drainage:** the coupled prototype uses chambers/flooded links and dilute tracers. Annular/slug stack transitions, discrete solids/blockage and complete vent arrangements remain outside scope; failed continuity invalidates acceptance.
- **Medical gas:** adopted editions/clinical criteria need review. AGSS and liquid inventory are bounded prototypes; gas assays, patient-interface/plant certification and authorized commissioning require actual evidence.
- **Physical effects:** surge stops at vapour pressure. Linear frame/radiation prototypes exclude elbow ovalization, nonlinear supports, full building flanking paths, fatigue and certified code stress/relief design.
- **Hot water:** modeled temperatures/age/TMV response do not establish microbial safety or certified scald protection; measured validation and a project water-safety process remain required.
- **Trust and zones:** signed data needs independently enrolled issuer keys. EPANET 2.2 cannot represent heterogeneous zone PDA curves through its global demand parameters.
- **Drawings:** IFC requires explicit mapping; missing ports remain unevaluated. DWG needs conversion, PDF needs drawing review, and the model explorer pages extracted objects in groups of up to 2,000. Importer size limits still apply.
- **Revit:** live property reads and rollback probes do not establish a completed native extraction/write-back/re-extraction test.
- **Deployment:** trusted local use; public multi-user project access control is not implemented.

## Detailed guides

| Guide | Contents |
| --- | --- |
| [Setup and data](docs/SETUP.md) | Installation, optional dependencies, private workbooks and project databases. |
| [Engineering methods](docs/PLUMBING_ENGINEERING_MODULES.md) | Formulas, source requirements and boundaries for the scoped modules. |
| [Extended methods and medical gases](docs/ADVANCED_PLUMBING.md) | Shared recirculation, SWMM, air/trap response, gas bases, surge, acoustics, stress, relief and CSV workflows. |
| [Coupled research and source authentication](docs/COUPLED_RESEARCH.md) | Eight experimental methods, actual calculation boundaries, source-signature setup and pressure-zone treatment. |
| [Hydraulic solver](docs/GENERAL_HYDRAULIC_SOLVER.md) | EPANET setup, network inputs, scenarios and diagnostics. |
| [BIM ingestion](docs/BIM_INGESTION_PHASE4A.md) | IFC/Revit mapping, connectivity, snapshots and the native test procedure. |
| [Interactive calculations](docs/INTERACTIVE_CALCULATIONS.md) | Import and use converted calculation forms. |
| [DWG / PDF intake](docs/DWG_PDF_UPLOADS.md) | Drawing conversion and review workflow. |
| [Engineering validation](docs/ENGINEERING_VALIDATION.md) | Independent reference candidates and acceptance requirements. |
| [Public benchmark candidates](docs/PUBLIC_BENCHMARKS.md) | Source terms/provenance, pinned imports, executed comparison scope and failed-model diagnostics. |
| [Reports and release review](docs/REVIEW_AND_RELEASE.md) | Provenance, evidence packets, revisions and guarded handoffs. |

GitHub Actions runs [public-checkout validation](.github/workflows/validation.yml). Full local tests require private sources and optional solver evidence. Native Revit acceptance requires its own execution record. Software tests do not grant engineering approval.

## License

[MIT](LICENSE). Referenced standards and third-party design/manufacturer data retain their own terms.
