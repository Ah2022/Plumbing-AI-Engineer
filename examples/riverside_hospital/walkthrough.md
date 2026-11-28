# Riverside Clinical Pavilion
## A plumbing design walkthrough for Plumbing Engine

**Design brief.** A fictional seven-level clinical pavilion serves 240 occupants. Two simultaneous demand groups share a plant main. The clinic is at +8 m and the upper ward at +25 m. Determine whether a 30 m supply head serves both groups, revise the design, and take the decision through coordination and review. Values are training assumptions. The IPC 2024 profile is a study basis pending adoption and source review.

**Open the project.** Extract the entire ZIP. Run **Open-Demo.cmd** and select **Riverside Clinical Pavilion** in the project selector. Use **Project setup → Project** if the dashboard asks you to open a project. The launcher uses the included Riverside.db. For another installation, run Open-Demo.ps1 with the engine directory as its first argument. Open **Walkthrough.html** in a browser alongside the engine. All input and result links are relative to the extracted folder.

### 1. Establish who owns each input

Open **Project setup → Project**, then **Code Profiles**. Inspect the edition, numeric-table verification state, supported domains, and proposed jurisdiction. In **Design Basis**, inspect the pending entries for source head, upper-ward demand, rainfall, and storage. Change a criterion only in a working copy. A basis revision can invalidate older results. In **Team & evidence**, open the design-envelope reference. Designer, checker, BIM coordinator and approver have distinct roles. The demo names identify training actions.

Open **Overview → Project dashboard**. Follow a finding to its source. An issue owner can close a coordination task while a calculation or source still requires review. Keep those two statuses visible.

In **Code Profiles**, expand a domain to inspect individual rule coverage, exceptions and verification benchmarks. A rule review records applicability and evidence. Benchmark recording attaches a software comparison. Project-adoption approval requires an actual reviewer and authority. Leave all three evidence types visible as separate records.

### 2. Build the fixture list before selecting a pipe

In **Calculations → Fixtures & Water → Fixture-unit demand**, select four public flushometer water closets and six public faucet lavatories. Compare the displayed options against [the clinic schedule](inputs/clinic-fixtures.json). Run the cold-water total. The installed dataset returns **17 cold-water fixture units**. On **Pipe sizing from demand**, use that total with the flushometer curve. On **Velocity check**, enter 3.5 L/s and a 58 mm actual bore. Compare the computed velocity against the cited limit and record the material or missing criterion.

The clinic fixture list is a branch takeoff. Flow for the two-group riser is a separately stipulated coincident envelope. A WSFU is a loading index. Adding the value 17 to a flow in L/s would double count part of the hospital and mix units.

The clinic branch calculation returns **38.14 mm required internal diameter** under the loaded flush-valve demand curve. Select the next product bore that meets that value, then rerun losses. The main's separate velocity check returns **1.325 m/s**.

### 3. Identify the hydraulic constraint in the building

In **Models & networks → Network Review**, choose **Domestic water → Mapped network JSON** and load [the original network](inputs/water.json). Inspect the same topology in **Editable tables** and **Graphical editor**. S supplies J through P0. P1 serves clinic group A and P2 serves upper-ward group B. The catalogue carries separate nominal and internal diameters. The analysis accumulates flows upstream, calculates pipe friction and fitting losses, then subtracts elevation and losses from source head at each terminal.

| Segment | Duty | Length | Nominal / bore | Purpose |
|---|---:|---:|---:|---|
| P0 · S to J | 3.5 L/s | 35 m | 63 / 58 mm | Carries both groups |
| P1 · J to A | 2.0 L/s | 45 m | 50 / 46 mm | Clinic needs 10 m residual |
| P2 · J to B | 1.5 L/s | 60 m | 40 / 36 mm | Upper ward needs 12 m residual |

Run the selected sizes. Read **governing terminal**, **governing path**, and **minimum pressure margin**. At B, 30 − 25 − 5.677 − 12 = **−12.677 m**. Even a loss-free pipe leaves only 5 m at that elevation. A diameter change alone cannot meet 12 m residual. Compare [a smaller-main trial](results/water-small-main.json) and [the automatic sizing trial](results/water-auto-size.json) to see how changing bore affects velocity and losses.

Open the [riser schematic](inputs/RCP-riser.pdf) to trace the two pressure paths and their elevations.

### 4. Make the design change and check the pump

Load [the pumped network](inputs/water-pumped.json). The proposed break tank sets the suction datum. The source now supplies **45 m discharge head**. The same governing terminal has **14.323 m residual**, or **+2.323 m margin**. Compare [original](results/water.json) and [pumped](results/water-pumped.json) reports. The 45 m trial describes a pump drawing from a break tank. Adding 45 m to the original 30 m supply would describe a different system.

In **Calculations → Pumps**, reproduce PMP-MIN and PMP-D from the calculation register. Sum 25 m lift, 5.677 m combined friction and fitting loss, and 12 m terminal requirement. This gives **42.677 m minimum**. The trial includes 2.323 m spare head. At 3.5 L/s, 45 m and 75% efficiency, calculated input power is **2.06 kW**. For this exercise the combined path loss goes in one loss field. The other loss fields are zero to avoid double counting. In **Engineering Modules**, run **Pump curves and system curves**, followed by **Manufacturer equipment selection**. The first intersects two curves. The second checks candidate ratings, fluid and NPSH margin at the duty point. The pump curves are synthetic.

In **Network Review → General pressure network**, use the loop, PDA and EPS input files. The loop tests parallel routes. Pressure-dependent analysis tests delivered demand at low pressure. Extended-period simulation tests time-dependent operation. Compare scenarios and check the tree comparison report. EPANET requires a configured native library. General-network input uses node demand and source total head; tree input specifies head available at the source elevation. [EPA method reference](https://www.epa.gov/water-research/epanet)

### 5. Size storage, hot-water production and return

In **Tanks**, enter 0.875 L/s average demand, four hours, and 10% allowance. Check **0.875 × 4 × 3.6 × 1.10 = 13.86 m³**. Using 3.5 L/s peak fixture demand for four continuous hours would describe a different load case.

In **Hot Water → Demand & storage**, enter eight showers and sixteen private basins. The function sums fixture hot-water draw, applies the demand factor, and passes the result to the storage factor. Check the GPH and litre units in the register. **Heater capacity** tests an independent instantaneous recovery case, 2 kg/s heated from 15 to 60 °C. The result is **376.74 kW**. **Temperature checks** runs separate discharge, return and storage comparisons. The demonstration temperatures of 43, 51 and 60 °C are inputs to the respective screens. The project needs reviewed clinical criteria for all three locations.

Run the recirculation modules in the specialist register below. A no-draw return loop replaces heat lost along pipes. A draw event changes temperatures over time. A passing heat balance alone cannot establish performance at a patient outlet.

The 51 °C return failed against the loaded 51.1 °C threshold. The 55 °C sensitivity passed that screen. Check insulation, circulation and terminal mixing separately before adopting the revised target. [Return-temperature comparison](results/return-options.json)

The eight-shower and sixteen-basin case returns **158 US gal/h** design hot-water demand and **358.9 L** storage. It is a fixture-demand storage scenario. The 376.74 kW heater figure comes from the separately stipulated recovery duty.

### 6. Check sanitary branches, slopes and vent paths

In **Drainage & Vent**, compare a fixture-list DFU takeoff with the manual branch load option. This design uses independent group loads of **20 and 28 DFU**. In **Network Review → Drainage and vents**, load [the drainage model](inputs/drainage.json). Follow F1 and F2 to D and the outlet O. The shared D0 segment carries **48 DFU**. A 1 m fall over 20 m horizontal run gives **5%**. Use horizontal branch, stack and branch-interval contexts only for the corresponding geometry. Inspect each row in [the drainage result](results/drainage.json) for required size, grade and coverage.

In **Min slope check**, compare 100 mm at 5% to the loaded dataset. In **Vent sizing (simple)**, check whether the active profile supports a DFU-only lookup. In **Vent sizing (IPC Table 906.1)**, try 4 in stack, 48 FU and 80 ft developed length. Stack diameter and developed vent length change which table rows apply. Compare the trap-arm length check with the vent arrangement and trap-pressure modules. The uploaded drainage tree contains no modelled vents. These separate exercises leave a vent-layout coordination item for the drawing checker.

On this run D0 required 100 mm. The IPC multidimensional vent exercise returned 2.5 inches. The standalone 100 mm minimum-slope lookup and 50 mm trap-arm lookup lacked matching source data. The network slope check used the explicit 1% project criterion in its JSON. Its passing slope result applies only to that criterion.

### 7. Route roof runoff and check the overflow case

In **Stormwater**, work through the four panels in order. The station lookup demonstration uses separate Riyadh data for a 10-year, 15-minute event. The pavilion instead uses a stipulated **75 mm/h** over **1,200 m²**, with runoff coefficient **0.90**. The Rational Method gives **0.90 × 75 × 1,200 ÷ 3,600 = 22.5 L/s**. In leader sizing, map catchment area to each leader. In pipe sizing, select vertical or horizontal and specify the latter's slope. See the register for table availability under IPC. Check **Storm storage** for a supplied event hydrograph and **Backwater and overflow** for a separately defined tailwater case. A single peak flow cannot define a detention volume.

A second roof exercise divides the catchment between one, two or four equal outlets. Four outlets each receive 300 m² and 5.625 L/s. The loaded IPC lookup still could not select a leader. Keep the leader schedule open. For detention, a separate 15-minute triangular hydrograph peaks at 22.5 L/s and contains 10.125 m³ of runoff. The level-pool model reaches 0.705 m against a stipulated 1.0 m limit. It still contains 6.585 m³ at the end of the event. Continue routing for a drawdown-time study. [Outlet trials](results/roof-layout-options.json) · [Event input](inputs/storm-roof-event.json) · [Routing results](results/storm-roof-event.json)

### 8. Exercise each engineering module

Go to **Calculations → Engineering Modules**, select the named function, and load its matching JSON from **inputs/modules**. Check source records, edit a named field, calculate, and inspect the checks, values, units, scope exclusions, and evidence status. Save a new exercise ID when comparing variants. The pump curve and equipment cases use the revised pavilion duty. The other specialist packages use the repository's synthetic local subsystem cases. Their loads and geometries are independent of the building riser. Each is appropriate for studying its function, with separate reconciliation required before combining results in one design.

{{MODULES}}

### 9. Carry a result into models and drawings

In **CAD / IFC Checks**, inspect **inputs/pilot.ifc** and **pilot.dxf** as small coordination specimens. Select a system or object in the viewer, check units and axes, map object roles and explicit endpoints, enter reviewer and source, run connectivity diagnostics and save a snapshot. Reopen the snapshot or compare revisions. Missing connector evidence leaves an open connection question. Intersecting centrelines alone do not establish continuity.

For **DWG**, supply an actual drawing and its matching reviewed DXF or use a configured ODA converter. For **PDF**, upload a drawing, select the page, record a review note and export its evidence. PDF pages can document shaft positions or valve access. The hydraulic tree still needs reviewed lengths, bores and endpoints. No native DWG was supplied for this project.

In **Revit Exchange**, preview and import [the synthetic P0 extract](inputs/revit-extract.json). Inspect the pipe ID, source model key and PLM handoff. The engine linked a friction calculation to P0. The [handoff](results/revit-handoff.json) uses a fictional model identity. For pump/tank attribution, import an actual reviewed equipment extract, select the matching current duty or storage record and supply reviewer plus evidence. Preserve the original result when creating that link.

| pyRevit ribbon command | Action in a disposable model | Evidence to check |
|---|---|---|
| Extract | Export supported elements from the active document and inspect model identity, units and element IDs. | Correct host, categories, connector data and pipe counts. |
| Review Results | Select the handoff built for that same model. Preview parameter changes and inspect skipped or stale elements before committing. | Compare PLM values and transaction receipt. |
| Round Trip Test | Run extraction, analysis and guarded writeback on a disposable copy, then re-extract. | Compare intended values against independently read values. |
| Native Evidence | Run the controlled detached-copy harness to examine shared-parameter bindings, linked instances, rollback, committed values and stale identities. | Inspect the suite status and native receipts; missing evidence remains outstanding. |

For this run, the installed environment lacked the IFC, DXF and PDF adapters. The **Revit Exchange** path produced a model-keyed handoff for synthetic pipe 101 with **1.1798 m** of straight-pipe friction loss. Comparing that value with total path loss would omit the branch and fittings.

### 10. Reproduce the storage arithmetic on a calculation sheet

In **Calculation Sheets**, open the installed **Flow and duration** example or import **inputs/flow-duration.plmcalc**. Enter **0.875 L/s** and **240 minutes**, then **Calculate and save**. The form gives **12,600 L** before allowance. Multiply by 1.10 to reconcile to 13.86 m³. Inspect the formula trace, export the report, export a single interactive calculation or prepare a library ZIP. Import and convert also accepts supported reference workbooks. Their cached answers can differ from fresh formula evaluations. The included package exercises the form path independently of privately held workbook libraries.

### 11. Review the evidence and issue a revision

1. Run **Code Compliance / QA-QC** on the active IPC profile. Read the reason for each outcome. An unimplemented predicate or missing parameter requires review even if the hydraulic design converged.
2. Open **QA/QC Dashboard** and trace warnings to the source. In **Issues**, inspect the outstanding source-pressure survey and upper-ward requirement. Assign the issue and record evidence before resolving it.
3. Open **Report / Export**. Inspect formulas, source, intermediate units and reviewer status. Replay HW-H. Compare the two saved revisions. The 400 kW heater proposal is a coordination comment on a possible catalogue selection. The original computed 376.74 kW remains available for comparison.
4. Build a review packet, verify its checksum and inspect the calculation, compliance and QA CSVs under **results**. A checksum identifies packet content. It does not verify the source data.
5. In **Release Readiness**, run the golden projects, remaining-system tests and public benchmarks. The numerical test cases use their own reference inputs. The files preserve which native backends ran and which external inputs were available.
6. In **Approval workflow**, inspect the designer, checker and BIM coordination training events. The approver needs a resolved source survey, applicable criteria, reconciled model geometry and independent engineering review. The demo stays open for review.

**Rebuild or repeat.** The package was built with engine commit f9feccf. To regenerate the database, open PowerShell in that engine checkout and run its virtual-environment Python with the extracted rebuild/build_demo.py and a new empty output path. Pass --tables-zip followed by the supplied v0.6.2 archive path if it is outside the engine's parent directory. The builder reads the source tables into the new demo database. Keep the original project file available for comparison.

### Execution ledger

{{LEDGER}}

### Calculation method exercises

These small reference cases exercise individual functions, including alternatives and failure paths. Each row gives the inputs, decision rule and fresh observed output. Values here belong to the reference cases. The project decisions above use the pavilion inputs.

{{METHODS}}

