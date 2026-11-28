# Riverside Clinical Pavilion
[Watch the Riverside video](https://github.com/Ah2022/Plumbing-AI-Engineer/raw/refs/heads/main/docs/riverside/Riverside-Plumbing-Engine-Promo.mp4) · [Download the runnable project](https://github.com/Ah2022/Plumbing-AI-Engineer/raw/refs/heads/main/docs/riverside/Riverside-Demo.zip)

For the full visual tour, [download the illustrated walkthrough](https://github.com/Ah2022/Plumbing-AI-Engineer/raw/refs/heads/main/docs/riverside/Riverside-Visual-Walkthrough.zip), extract it, and open **START-HERE.html**. It includes 26 sections, screenshots, saved records and a chaptered recording.

The numbered steps below follow the demo from the initial water-supply check to issue review. Input and result filenames refer to the extracted project.

**Design brief.** A fictional seven-level clinical pavilion serves 240 occupants. Two simultaneous demand groups share a plant main. The clinic is at +8 m and the upper ward at +25 m. Determine whether a 30 m supply head serves both groups, revise the design, and take the decision through coordination and review. Values are training assumptions. The IPC 2024 profile is a study basis pending adoption and source review.

**Open the project.** Extract the entire ZIP. Run **Open-Demo.cmd** and select **Riverside Clinical Pavilion** in the project selector. Use **Project setup → Project** if the dashboard asks you to open a project. The launcher uses the included Riverside.db. For another installation, run Open-Demo.ps1 with the engine directory as its first argument. Open **Walkthrough.html** in a browser alongside the engine. All input and result links are relative to the extracted folder.

### 1. Establish who owns each input

![Riverside project dashboard](project-dashboard.png)

Open **Project setup → Project**, then **Code Profiles**. Inspect the edition, numeric-table verification state, supported domains, and proposed jurisdiction. In **Design Basis**, inspect the pending entries for source head, upper-ward demand, rainfall, and storage. Change a criterion only in a working copy. A basis revision can invalidate older results. In **Team & evidence**, open the design-envelope reference. Designer, checker, BIM coordinator and approver have distinct roles. The demo names identify training actions.

Open **Overview → Project dashboard**. Follow a finding to its source. An issue owner can close a coordination task while a calculation or source still requires review. Keep those two statuses visible.

In **Code Profiles**, expand a domain to inspect individual rule coverage, exceptions and verification benchmarks. A rule review records applicability and evidence. Benchmark recording attaches a software comparison. Project-adoption approval requires an actual reviewer and authority. Leave all three evidence types visible as separate records.

### 2. Build the fixture list before selecting a pipe

In **Calculations → Fixtures & Water → Fixture-unit demand**, select four public flushometer water closets and six public faucet lavatories. Compare the displayed options against the clinic schedule (`inputs/clinic-fixtures.json`). Run the cold-water total. The installed dataset returns **17 cold-water fixture units**. On **Pipe sizing from demand**, use that total with the flushometer curve. On **Velocity check**, enter 3.5 L/s and a 58 mm actual bore. Compare the computed velocity against the cited limit and record the material or missing criterion.

The clinic fixture list is a branch takeoff. Flow for the two-group riser is a separately stipulated coincident envelope. A WSFU is a loading index. Adding the value 17 to a flow in L/s would double count part of the hospital and mix units.

The clinic branch calculation returns **38.14 mm required internal diameter** under the loaded flush-valve demand curve. Select the next product bore that meets that value, then rerun losses. The main's separate velocity check returns **1.325 m/s**.

### 3. Identify the hydraulic constraint in the building

![Original domestic water network results](network-water.png)

In **Models & networks → Network Review**, choose **Domestic water → Mapped network JSON** and load the original network (`inputs/water.json`). Inspect the same topology in **Editable tables** and **Graphical editor**. S supplies J through P0. P1 serves clinic group A and P2 serves upper-ward group B. The catalogue carries separate nominal and internal diameters. The analysis accumulates flows upstream, calculates pipe friction and fitting losses, then subtracts elevation and losses from source head at each terminal.

| Segment | Duty | Length | Nominal / bore | Purpose |
|---|---:|---:|---:|---|
| P0 · S to J | 3.5 L/s | 35 m | 63 / 58 mm | Carries both groups |
| P1 · J to A | 2.0 L/s | 45 m | 50 / 46 mm | Clinic needs 10 m residual |
| P2 · J to B | 1.5 L/s | 60 m | 40 / 36 mm | Upper ward needs 12 m residual |

Run the selected sizes. Read **governing terminal**, **governing path**, and **minimum pressure margin**. At B, 30 − 25 − 5.677 − 12 = **−12.677 m**. Even a loss-free pipe leaves only 5 m at that elevation. A diameter change alone cannot meet 12 m residual. Compare a smaller-main trial (`results/water-small-main.json`) and the automatic sizing trial (`results/water-auto-size.json`) to see how changing bore affects velocity and losses.

Open the riser schematic (`inputs/RCP-riser.pdf`) to trace the two pressure paths and their elevations.

### 4. Make the design change and check the pump

![Boosted domestic water network results](network-water-pumped.png)

Load the pumped network (`inputs/water-pumped.json`). The proposed break tank sets the suction datum. The source now supplies **45 m discharge head**. The same governing terminal has **14.323 m residual**, or **+2.323 m margin**. Compare original (`results/water.json`) and pumped (`results/water-pumped.json`) reports. The 45 m trial describes a pump drawing from a break tank. Adding 45 m to the original 30 m supply would describe a different system.

In **Calculations → Pumps**, reproduce PMP-MIN and PMP-D from the calculation register. Sum 25 m lift, 5.677 m combined friction and fitting loss, and 12 m terminal requirement. This gives **42.677 m minimum**. The trial includes 2.323 m spare head. At 3.5 L/s, 45 m and 75% efficiency, calculated input power is **2.06 kW**. For this exercise the combined path loss goes in one loss field. The other loss fields are zero to avoid double counting. In **Engineering Modules**, run **Pump curves and system curves**, followed by **Manufacturer equipment selection**. The first intersects two curves. The second checks candidate ratings, fluid and NPSH margin at the duty point. The pump curves are synthetic.

In **Network Review → General pressure network**, use the loop, PDA and EPS input files. The loop tests parallel routes. Pressure-dependent analysis tests delivered demand at low pressure. Extended-period simulation tests time-dependent operation. Compare scenarios and check the tree comparison report. EPANET requires a configured native library. General-network input uses node demand and source total head; tree input specifies head available at the source elevation. [EPA method reference](https://www.epa.gov/water-research/epanet)

### 5. Size storage, hot-water production and return

In **Tanks**, enter 0.875 L/s average demand, four hours, and 10% allowance. Check **0.875 × 4 × 3.6 × 1.10 = 13.86 m³**. Using 3.5 L/s peak fixture demand for four continuous hours would describe a different load case.

In **Hot Water → Demand & storage**, enter eight showers and sixteen private basins. The function sums fixture hot-water draw, applies the demand factor, and passes the result to the storage factor. Check the GPH and litre units in the register. **Heater capacity** tests an independent instantaneous recovery case, 2 kg/s heated from 15 to 60 °C. The result is **376.74 kW**. **Temperature checks** runs separate discharge, return and storage comparisons. The demonstration temperatures of 43, 51 and 60 °C are inputs to the respective screens. The project needs reviewed clinical criteria for all three locations.

Run the recirculation modules in the specialist register below. A no-draw return loop replaces heat lost along pipes. A draw event changes temperatures over time. A passing heat balance alone cannot establish performance at a patient outlet.

The 51 °C return failed against the loaded 51.1 °C threshold. The 55 °C sensitivity passed that screen. Check insulation, circulation and terminal mixing separately before adopting the revised target. Return-temperature comparison (`results/return-options.json`)

The eight-shower and sixteen-basin case returns **158 US gal/h** design hot-water demand and **358.9 L** storage. It is a fixture-demand storage scenario. The 376.74 kW heater figure comes from the separately stipulated recovery duty.

### 6. Check sanitary branches, slopes and vent paths

In **Drainage & Vent**, compare a fixture-list DFU takeoff with the manual branch load option. This design uses independent group loads of **20 and 28 DFU**. In **Network Review → Drainage and vents**, load the drainage model (`inputs/drainage.json`). Follow F1 and F2 to D and the outlet O. The shared D0 segment carries **48 DFU**. A 1 m fall over 20 m horizontal run gives **5%**. Use horizontal branch, stack and branch-interval contexts only for the corresponding geometry. Inspect each row in the drainage result (`results/drainage.json`) for required size, grade and coverage.

In **Min slope check**, compare 100 mm at 5% to the loaded dataset. In **Vent sizing (simple)**, check whether the active profile supports a DFU-only lookup. In **Vent sizing (IPC Table 906.1)**, try 4 in stack, 48 FU and 80 ft developed length. Stack diameter and developed vent length change which table rows apply. Compare the trap-arm length check with the vent arrangement and trap-pressure modules. The uploaded drainage tree contains no modelled vents. These separate exercises leave a vent-layout coordination item for the drawing checker.

On this run D0 required 100 mm. The IPC multidimensional vent exercise returned 2.5 inches. The standalone 100 mm minimum-slope lookup and 50 mm trap-arm lookup lacked matching source data. The network slope check used the explicit 1% project criterion in its JSON. Its passing slope result applies only to that criterion.

### 7. Route roof runoff and check the overflow case

In **Stormwater**, work through the four panels in order. The station lookup demonstration uses separate Riyadh data for a 10-year, 15-minute event. The pavilion instead uses a stipulated **75 mm/h** over **1,200 m²**, with runoff coefficient **0.90**. The Rational Method gives **0.90 × 75 × 1,200 ÷ 3,600 = 22.5 L/s**. In leader sizing, map catchment area to each leader. In pipe sizing, select vertical or horizontal and specify the latter's slope. See the register for table availability under IPC. Check **Storm storage** for a supplied event hydrograph and **Backwater and overflow** for a separately defined tailwater case. A single peak flow cannot define a detention volume.

A second roof exercise divides the catchment between one, two or four equal outlets. Four outlets each receive 300 m² and 5.625 L/s. The loaded IPC lookup still could not select a leader. Keep the leader schedule open. For detention, a separate 15-minute triangular hydrograph peaks at 22.5 L/s and contains 10.125 m³ of runoff. The level-pool model reaches 0.705 m against a stipulated 1.0 m limit. It still contains 6.585 m³ at the end of the event. Continue routing for a drawdown-time study. Outlet trials (`results/roof-layout-options.json`) · Event input (`inputs/storm-roof-event.json`) · Routing results (`results/storm-roof-event.json`)

### 8. Exercise each engineering module

Go to **Calculations → Engineering Modules**, select the named function, and load its matching JSON from **inputs/modules**. Check source records, edit a named field, calculate, and inspect the checks, values, units, scope exclusions, and evidence status. Save a new exercise ID when comparing variants. The pump curve and equipment cases use the revised pavilion duty. The other specialist packages use the repository's synthetic local subsystem cases. Their loads and geometries are independent of the building riser. Each is appropriate for studying its function, with separate reconciliation required before combining results in one design.

#### Pressure-zone and demand-service engineering review

Check the highest and lowest service points separately before deciding whether a pressure-reducing zone is needed. The supplied snapshot is an exercise.

**Method.** Hash-matched hydraulic report audit for zone pressure envelopes, boundary controls, delivered demand and PDA-profile representability.

**Enter or inspect** Normalized network, converged time-stamped EPANET report and source/min-max scenarios / Explicit zone memberships, boundaries, calibrated PDA curves and service criteria.

**Observed** PASS. reviewed snapshots = 1, minimum service fraction = 1, maximum pressure m = 40. Input (`inputs/modules/pressure_zones.json`) · Full checks and exclusions (`results/modules/pressure_zones.json`)

#### Pump curves and system curves

Accept a candidate operating point only where its curve intersects the system demand inside the supplied curve range.

**Method.** Unique operating intersection of a tabular decreasing pump curve and Hstatic + R Q²; no extrapolation.

**Enter or inspect** Manufacturer H-Q points / Reviewed single-circuit static head and quadratic resistance, m/(L/s)².

**Observed** PASS. operating flow lps = 3.5, operating head m = 45, head balance residual m = 1.4211e-14. Input (`inputs/modules/pump_system.json`) · Full checks and exclusions (`results/modules/pump_system.json`)

#### Shared-pipe hot-water recirculation

Check shared-trunk effects and the governing return circuit before assigning balancing head.

**Method.** No-draw finite-volume thermal networks, mixed junctions, shared-pipe flow/losses, balancing, schedules and thermostatic hysteresis.

**Enter or inspect** Closed directed circuits, selected balanced flows, bores/factors/UA and ambient conditions / Heater boundary, initial water temperatures, control sensor/thresholds and reviewed temperature criteria.

**Observed** PASS. total circulation flow lps = 0.1, governing loop head m = 0.12915, final return temperature c = 60. Input (`inputs/modules/recirculation_network.json`) · Full checks and exclusions (`results/modules/recirculation_network.json`)

#### Hot-water recirculation

Use loop heat loss and permitted temperature drop to determine the return flow and balancing requirement.

**Method.** Steady no-draw parallel-loop heat balance, required circulation flow, return temperature, loop loss and balancing head.

**Enter or inspect** Loop lengths and reviewed W/m losses / Water density/cp at design temperature / Bores, Darcy factors, fitting K and temperature criterion.

**Observed** PASS. total heat loss w = 1500, required total flow lps = 0.075, selected total flow lps = 0.15. Input (`inputs/modules/recirculation.json`) · Full checks and exclusions (`results/modules/recirculation.json`)

#### Stratified storage, fixture draws and TMV protection

Read the coldest delivered temperature during a draw sequence before changing heater recovery or storage.

**Method.** Conservative tank/line thermal advection, inversion mixing, heater control, TMV response/cold-loss closure, water age and exposure indicators.

**Enter or inspect** Tank layers, heater/UA/conduction, cold supply, real fixture draw events and hot-line inventory / Measured TMV response/shutoff data and applicable storage/delivery/scald/hygiene criteria.

**Observed** PASS. final tank top c = 60, final tank bottom c = 59.8, minimum storage c = 59.8. Input (`inputs/modules/hot_water_draw.json`) · Full checks and exclusions (`results/modules/hot_water_draw.json`)

#### Fixture-level minimum-size checks

Check nominal connection, flow and residual pressure at the same fixture. A sufficient bore cannot compensate for an undersupplied outlet.

**Method.** Selected nominal designation, supplied design flow and available pressure compared with explicit fixture criteria.

**Enter or inspect** Adopted code/manufacturer fixture minimums and designation mapping / Selected nominal size and actual bore / Simultaneous hydraulic flow and residual pressure.

**Observed** PASS. fixtures checked = 1. Input (`inputs/modules/fixture_minimum.json`) · Full checks and exclusions (`results/modules/fixture_minimum.json`)

#### Dynamic-wave drainage network

Inspect water levels, surcharge, flooding and continuity over the event before accepting gravity capacity.

**Method.** EPA SWMM liquid network routing with hydrographs, circular pipes, backwater, reverse flow, surcharge and flooding.

**Enter or inspect** Independent discharge hydrographs, bores, inverts, junction depths/storage, roughness and free/fixed tailwater / Optional swmm-toolkit backend and reviewed initial/boundary conditions.

**Observed** UNAVAILABLE. SWMM could not complete. ModuleNotFoundError: No module named 'swmm'. Input (`inputs/modules/dynamic_drainage.json`) · Full checks and exclusions (`results/modules/dynamic_drainage.json`)

#### Gravity drainage flow

Compare normal depth and velocity at the supplied design flow with the permitted fill and transport criteria.

**Method.** Manning normal depth/capacity and velocity for a uniform circular free-surface pipe, fill ratio no greater than0.9.

**Enter or inspect** Actual bore, slope and Manning n / Independent design L/s, maximum fill and reviewed minimum-velocity criterion.

**Observed** PASS. capacity at fill limit lps = 5.049, normal depth m = 0.05, fill ratio = 0.5. Input (`inputs/modules/gravity_flow.json`) · Full checks and exclusions (`results/modules/gravity_flow.json`)

#### Coupled drainage: liquid, air and dilute solids

Check sensitivity of air pressure to displaced water volume. Treat the result as an experimental local model.

**Method.** Reduced-order conservative liquid storage/momentum, compressible air, open vents/AAVs, trap feedback and empirical solids exchange.

**Enter or inspect** Submerged liquid-link/chamber geometry, gas state and initial liquid/solids inventory / Measured vent resistance, deposition/resuspension rates, trap geometry and independent event hydrographs.

**Observed** PASS. simulated duration s = 1, maximum air gauge magnitude pa = 200.4, maximum suspended kg m3 = 1.002. Input (`inputs/modules/coupled_drainage.json`) · Full checks and exclusions (`results/modules/coupled_drainage.json`)

#### Drainage air network and trap response

Inspect positive and negative air-pressure peaks at branches under the supplied transient boundary conditions.

**Method.** Lumped small-signal air compliance, linear vent resistance, one-way AAV admission and forced equal-leg trap oscillation.

**Enter or inspect** Independently supplied air-displacement hydrographs, volumes, vent resistance and atmospheric conditions / Trap effective length/damping/seal, pressure limits and initial conditions.

**Observed** PASS. maximum gauge pa = 100, minimum gauge pa = 0, maximum trap displacement mm = 5.0986. Input (`inputs/modules/drainage_air.json`) · Full checks and exclusions (`results/modules/drainage_air.json`)

#### Trap-seal and air-pressure checks

Compare pressure peaks and evaporation exposure with available seal depth to identify vulnerable traps.

**Method.** Constant-rate seal evaporation screen and supplied air-pressure peaks against an explicit allowable budget; hydrostatic equivalence.

**Enter or inspect** Measured/validated positive and negative air-pressure peaks / Trap seal, evaporation exposure and adopted pressure/seal limits.

**Observed** PASS. estimated remaining seal mm = 45, pressure equivalent water head mm = 15.296, pressure limit margin pa = 100. Input (`inputs/modules/trap_pressure.json`) · Full checks and exclusions (`results/modules/trap_pressure.json`)

#### Wet, circuit and AAV venting

Review fixture grouping, floor, relief and arrangement eligibility before carrying a vent size to the drawing.

**Method.** Supplied arrangement applicability/count/DFU/nominal and attributed geometry/relief/listing conditions.

**Enter or inspect** Applicable adopted wet/circuit/AAV criteria / Fixture types/floors/DFU and vent sizes / Reviewed geometry, relief and AAV manufacturer listing/capacity/clearance.

**Observed** PASS. total dfu = 6, fixture count = 2. Input (`inputs/modules/vent_arrangement.json`) · Full checks and exclusions (`results/modules/vent_arrangement.json`)

#### Backwater and overflow checks

Compare flood rim with downstream hydraulic grade and independently check secondary discharge capacity.

**Method.** Static downstream HGL/flood-rim/protection screen and idealized free weir or fully wetted orifice capacity.

**Enter or inspect** Design HGL, invert/flood-rim and water/tailwater levels / Reviewed protection/device and outlet dimensions/coefficients.

**Observed** PASS. overflow capacity lps = 152.05, HGL to connection margin m = 1, flood rim margin m = 2. Input (`inputs/modules/backwater_overflow.json`) · Full checks and exclusions (`results/modules/backwater_overflow.json`)

#### Stormwater routing and storage

Route the entire inflow hydrograph against storage and outlet ratings, then compare peak water level with available freeboard.

**Method.** Single level-pool Modified Puls routing with explicit storage/outflow rating, hydrograph and mass balance.

**Enter or inspect** Independent inflow hydrograph / Monotone level/storage/outflow rating covering the entire event / Initial storage and permitted level.

**Observed** PASS. peak computed level m = 0.17277, final computed storage m3 = 1.7277, routed inflow volume m3 = 2. Input (`inputs/modules/storm_storage.json`) · Full checks and exclusions (`results/modules/storm_storage.json`)

#### Fire-flow and domestic/fire separation

Review shared storage reservations and separation paths against the supplied fire and domestic scenarios.

**Method.** Supplied simultaneous fire hydraulic margins, storage reservations and reviewed directional separation-path screening.

**Enter or inspect** Reviewed fire hydraulic scenario results/criteria / Classified layout and documented separation-device orientation / Usable tank capacity and non-overlapping reserves.

**Observed** PASS. fire flow margin lps = 5, fire pressure margin m = 5, unprotected paths = 0. Input (`inputs/modules/fire_separation.json`) · Full checks and exclusions (`results/modules/fire_separation.json`)

#### Medical gas and vacuum networks

Compare delivered flow and pressure with the stipulated clinical outlet case. Gas properties and reference conditions matter.

**Method.** Clinical-position demand, supplied diversity, isothermal low-Mach tree pressure loss, reference-flow plant N+1 and reserve duration.

**Enter or inspect** HTM 02-01 / Saudi SBC-NFPA 99 / ISO 7396-1 basis, adopted editions and precedence / Approved clinical demands, pressure limits, gas properties, real bores/factors and manufacturer plant capacity at explicit reference conditions.

**Observed** PASS. design reference flow lpm = 120, mass flow kg s = 0.0022222, minimum terminal absolute kpa = 499.95. Input (`inputs/modules/medical_gas.json`) · Full checks and exclusions (`results/modules/medical_gas.json`)

#### Relief-device catalogue checks

Match service and capacity basis to the protected equipment before comparing set pressure and ratings.

**Method.** Service/listing, set pressure/margin, matching capacity rating basis and temperature filtering of supplied certified data.

**Enter or inspect** Manufacturer/listing source, exact model and rated service/capacity basis / Required relief duty, permitted pressure, set margin and temperature.

**Observed** PASS. eligible models = ['DEMO-TP'], eligible count = 1. Input (`inputs/modules/relief_selection.json`) · Full checks and exclusions (`results/modules/relief_selection.json`)

#### Manufacturer equipment selection

Reject a candidate if its fluid, duty, pressure rating or suction margin is incompatible, even if its curve crosses the duty.

**Method.** Pump or tank candidate filtering at supplied duty, fluid, pressure/temperature ratings and supplied NPSH/usable storage.

**Enter or inspect** User-imported manufacturer catalogue with model, revision/page and source records / Published curves/ratings and duty-specific efficiency/NPSHr or usable tank volume.

**Observed** PASS. eligible models = ['DEMO-P1'], eligible count = 1. Input (`inputs/modules/equipment_selection.json`) · Full checks and exclusions (`results/modules/equipment_selection.json`)

#### AGSS plant and terminal-interface checks

Review available suction and terminal extraction flow for the theatre scavenging subsystem.

**Method.** Service-specific isothermal air-network approximation plus attributed interface flow/suction/listing and exhaust evidence.

**Enter or inspect** Explicit AGSS reference flow, plant conditions and hydraulic model / Manufacturer interface limits/listing, exhaust routing and commissioning measurements.

**Observed** PASS. design reference flow lpm = 60, mass flow kg s = 0.0011111, minimum terminal absolute kpa = 99.057. Input (`inputs/modules/agss_network.json`) · Full checks and exclusions (`results/modules/agss_network.json`)

#### Liquefied-gas inventory and vaporization

Convert usable liquid stock to reference gas volume and compare reserve duration with the stipulated withdrawal.

**Method.** Source-bound usable inventory/reference gas, boiloff energy budget, reserve duration and vaporizer N+1 capacity.

**Enter or inspect** Supplier-approved service-specific densities, latent heat, fill/reserve and demand / Condition-rated mass/heat vaporizer capacities and supplier authorization.

**Observed** PASS. usable liquid mass kg = 700, usable reference gas m3 = 350, peak mass demand kg h = 120. Input (`inputs/modules/liquid_gas_inventory.json`) · Full checks and exclusions (`results/modules/liquid_gas_inventory.json`)

#### Medical-gas commissioning evidence and quality tests

Check whether the required test and evidence fields are present before escalating an incomplete commissioning record.

**Method.** Declared test-scope audit of measurements, units/methods/locations, uncertainty, calibration validity, system revision and role signoffs.

**Enter or inspect** Adopted standard/edition, complete project test matrix and laboratory/clinical criteria / Actual identity/cross-connection/leakage/quality/plant/AGSS reports and authorized signoffs.

**Observed** PASS. required test count = 1, reported test count = 1, missing test count = 0. Input (`inputs/modules/medical_commissioning.json`) · Full checks and exclusions (`results/modules/medical_commissioning.json`)

#### Elastic network water hammer

Inspect the worst simulated pressure over time and compare it with pipe limits and the vapour-pressure boundary.

**Method.** Interpolated liquid method of characteristics with continuity junctions, fixed heads and valve flow-coefficient histories; stops at vapour pressure.

**Enter or inspect** Converged steady heads/flows, wave speed, bore, Darcy factors, elevations and valve coefficient/opening histories / Pressure ratings and atmospheric/vapour pressure.

**Observed** PASS. maximum gauge kpa = 1980.7, minimum absolute kpa = 1080.7, simulated duration s = 0.1. Input (`inputs/modules/network_transient.json`) · Full checks and exclusions (`results/modules/network_transient.json`)

#### Airborne acoustic prediction

Combine band sound powers with room and distance effects to assess an adjacent occupied room.

**Method.** Band-by-band incoherent sound-power summation with direct and diffuse room-field transfer, attenuation and supplied A weighting.

**Enter or inspect** Duty-matched measured/manufacturer sound-power spectra / Distance/directivity, room constants, band attenuation, A weighting and receiver limit.

**Observed** PASS. predicted receiver dba = 40, acoustic margin db = 10. Input (`inputs/modules/acoustic_prediction.json`) · Full checks and exclusions (`results/modules/acoustic_prediction.json`)

#### Straight-pipe pressure and thermal stress

Check pressure, restraint and thermal demand under the same load case before selecting an anchor.

**Method.** Elastic thick-cylinder pressure, closed-end axial stress, specified thermal restraint and bending; equivalent stress and anchor reaction.

**Enter or inspect** Actual diameters, pressure/load cases, modulus/expansion at temperature / Reviewed restraint, moments, intensification, allowable stress and anchor reaction.

**Observed** PASS. maximum von mises mpa = 120.13, thermal axial stress mpa = -120, thermal anchor force n = 4.1469e+05. Input (`inputs/modules/pipe_stress.json`) · Full checks and exclusions (`results/modules/pipe_stress.json`)

#### Noise risk and measured acoustics

Flag high velocity or a measurement above its matching criterion for acoustic review.

**Method.** Velocity against a reviewed acoustic-risk limit and optional like-for-like measured dB comparison.

**Enter or inspect** Flow/bore and referenced velocity criterion / Matched acoustic measurement/limit weighting and conditions if supplied.

**Observed** PASS. velocity m s = 0.5093, measured noise db = 40. Input (`inputs/modules/noise_screen.json`) · Full checks and exclusions (`results/modules/noise_screen.json`)

#### Water hammer screen

Compare closure time with wave travel time to screen for a rapid transient before checking pressure rating.

**Method.** Single-line Joukowsky envelope and stated slow linear-velocity closure approximation with pressure/cavitation checks.

**Enter or inspect** Reviewed wave speed, line length, velocity change and closure model/time / Water density, operating/allowable/atmospheric/vapour pressures.

**Observed** PASS. critical closure time s = 0.2, rapid closure surge kpa = 100, screened surge kpa = 100. Input (`inputs/modules/water_hammer.json`) · Full checks and exclusions (`results/modules/water_hammer.json`)

#### Thermal expansion and vessel screen

Check heated-water expansion and pipe elongation separately when reserving vessel space and movement clearance.

**Method.** Density-based water expansion, free pipe elongation and ideal polytropic vessel acceptance using absolute pressures.

**Enter or inspect** Reviewed cold/hot densities, system volume and material expansion coefficient / Temperatures, vessel precharge/cold fill/maximum/atmospheric pressure and gas exponent.

**Observed** PASS. water expansion l = 20.408, free pipe elongation mm = 5, ideal vessel acceptance fraction = 0.32143. Input (`inputs/modules/thermal_expansion.json`) · Full checks and exclusions (`results/modules/thermal_expansion.json`)

#### 3D pipe-frame flexibility prototype

Inspect support reactions, rotations and displacement under the specified frame restraints.

**Method.** Linear six-DOF straight-element pipe frame with axial/bending/torsion, thermal strain, loads, gravity, supports and springs.

**Enter or inspect** 3D coordinates/connectivity, actual sections and material properties at temperature / Loads, restraints/settlements, spring stiffness, temperature changes and reviewed allowables.

**Observed** PASS. maximum translation mm = 0.46007, maximum rotation rad = 0.00034505, maximum screened von mises mpa = 3.4505. Input (`inputs/modules/piping_flexibility.json`) · Full checks and exclusions (`results/modules/piping_flexibility.json`)

#### Structure-borne frame/acoustic path prototype

Evaluate the support-to-receiver path when isolation or support changes could affect occupied clinical rooms.

**Method.** Harmonic frame mobility, explicit lumped inertia/Rayleigh damping and supplied radiator coupling to airborne receiver levels.

**Enter or inspect** Measured RMS excitation phasors, support/frame model and complete nodal inertias / Calibrated damping/radiation efficiency, receiver and room/path transfer data.

**Observed** PASS. maximum normal rms velocity m s = 0.00072597, predicted receiver dba = 58.543. Input (`inputs/modules/structure_borne.json`) · Full checks and exclusions (`results/modules/structure_borne.json`)

### 9. Carry a result into models and drawings

In **CAD / IFC Checks**, inspect **inputs/pilot.ifc** and **pilot.dxf** as small coordination specimens. Select a system or object in the viewer, check units and axes, map object roles and explicit endpoints, enter reviewer and source, run connectivity diagnostics and save a snapshot. Reopen the snapshot or compare revisions. Missing connector evidence leaves an open connection question. Intersecting centrelines alone do not establish continuity.

For **DWG**, supply an actual drawing and its matching reviewed DXF or use a configured ODA converter. For **PDF**, upload a drawing, select the page, record a review note and export its evidence. PDF pages can document shaft positions or valve access. The hydraulic tree still needs reviewed lengths, bores and endpoints. No native DWG was supplied for this project.

In **Revit Exchange**, preview and import the synthetic P0 extract (`inputs/revit-extract.json`). Inspect the pipe ID, source model key and PLM handoff. The engine linked a friction calculation to P0. The handoff (`results/revit-handoff.json`) uses a fictional model identity. For pump/tank attribution, import an actual reviewed equipment extract, select the matching current duty or storage record and supply reviewer plus evidence. Preserve the original result when creating that link.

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

![Riverside review and approval workflow](approval-workflow.png)

1. Run **Code Compliance / QA-QC** on the active IPC profile. Read the reason for each outcome. An unimplemented predicate or missing parameter requires review even if the hydraulic design converged.
2. Open **QA/QC Dashboard** and trace warnings to the source. In **Issues**, inspect the outstanding source-pressure survey and upper-ward requirement. Assign the issue and record evidence before resolving it.
3. Open **Report / Export**. Inspect formulas, source, intermediate units and reviewer status. Replay HW-H. Compare the two saved revisions. The 400 kW heater proposal is a coordination comment on a possible catalogue selection. The original computed 376.74 kW remains available for comparison.
4. Build a review packet, verify its checksum and inspect the calculation, compliance and QA CSVs under **results**. A checksum identifies packet content. It does not verify the source data.
5. In **Release Readiness**, run the golden projects, remaining-system tests and public benchmarks. The numerical test cases use their own reference inputs. The files preserve which native backends ran and which external inputs were available.
6. In **Approval workflow**, inspect the designer, checker and BIM coordination training events. The approver needs a resolved source survey, applicable criteria, reconciled model geometry and independent engineering review. The demo stays open for review.

**Rebuild or repeat.** The package was built with engine commit f9feccf. To regenerate the database, open PowerShell in that engine checkout and run its virtual-environment Python with the extracted rebuild/build_demo.py and a new empty output path. Pass --tables-zip followed by the supplied v0.6.2 archive path if it is outside the engine's parent directory. The builder reads the source tables into the new demo database. Keep the original project file available for comparison.

### Execution ledger

| Workspace | Tool | Page check |
| --- | --- | --- |
| Overview | Project dashboard | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Project setup | Project | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Project setup | Code Profiles | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Project setup | Design Basis | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Project setup | Team & evidence | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Models & networks | CAD / IFC Checks | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Models & networks | Revit Exchange | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Models & networks | Network Review | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Calculations | Fixtures & Water | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Calculations | Drainage & Vent | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Calculations | Hot Water | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Calculations | Tanks | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Calculations | Pumps | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Calculations | Stormwater | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Calculations | Engineering Modules | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Calculations | Calculation Sheets | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Review & approval | Issues | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Review & approval | Approval workflow | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Review & approval | Code Compliance / QA-QC | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Review & approval | QA/QC Dashboard | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Review & approval | Release Readiness | Route verified in source. Live page check blocked by the local Windows socket restriction. |
| Reports | Report / Export | Route verified in source. Live page check blocked by the local Windows socket restriction. |

#### Project calculation register

| Record | Observed result | Status or reason |
| --- | --- | --- |
| CW-NET | -12.677 m pressure margin | FAIL |
| DR-NET | 48 DFU | WARNING |
| CW-BR | 38.14 mm (required internal diameter -- not yet a catalog nominal size) | CALCULATED_NOT_APPROVED |
| CW-V | 1.3247 m/s | PASS |
| DR-B | 100 mm | PASS |
| DR-S | — | MISSING CODE DATA: Minimum slope for 100mm pipe (code=IPC — no matching band in 6_Min_Slope) |
| DR-V | 0.2763 m/s | WARNING |
| VT-S | — | MISSING CODE DATA: Vent diameter-vs-DFU-load table (simple 1D form) (code=IPC — no simple DFU-load-to-vent-size table found. IPC only has the multi-dimensional Table 906.1 for vent sizing — use size_vent_pipe_multidim() instead (needs stack size and developed length, not just total DFU).) |
| VT-L | 2.5 in | PASS |
| VT-A | — | MISSING CODE DATA: Complete trap-arm distance table (code=IPC, nominal=50mm) |
| HW-D | 158 GPH | CALCULATED_NOT_APPROVED |
| HW-T | 358.9 L | CALCULATED_NOT_APPROVED |
| T-scald_protection_patient_areas | 43 C | PASS |
| T-legionella_recirc_minimum | 51 C | FAIL |
| T-legionella_storage_minimum | 60 C | PASS |
| HW-H | 376.74 kW | CALCULATED_NOT_APPROVED |
| TK-C | 13.86 m3 | CALCULATED_NOT_APPROVED |
| CW-R1 | 2.3227 m pressure margin | PASS |
| PMP-MIN | 1.9531 kW | CALCULATED_NOT_APPROVED |
| PMP-D | 2.0594 kW | CALCULATED_NOT_APPROVED |
| ST-Q | 22.5 L/s | CALCULATED_NOT_APPROVED |
| ST-vertical | — | MISSING CODE DATA: Storm drain pipe size for 1350.0 L/min (code=IPC:Table 1106 pipe-sizing, orientation=vertical -- or design flow exceeds every tabulated size (needs engineer judgement).) |
| ST-horizontal | — | MISSING CODE DATA: Storm drain pipe size for 1350.0 L/min (code=IPC:Table 1106 pipe-sizing, orientation=horizontal, slope_mm_per_m=10 (must be one of the table's own slopes: 5/10/20/40) -- or design flow exceeds every tabulated size (needs engineer judgement).) |
| ST-L | — | MISSING CODE DATA: Leader size for 1200 m2 roof area at 75 mm/hr (code=IPC:Table 1106 leader-sizing -- either the design rate exceeds every tabulated rate column (300 mm/hr max), or the area exceeds every leader size at that rate (needs multiple leaders -- engineer judgement, not an automatic guess).) |
| dynamic_drainage | — | SWMM could not complete. ModuleNotFoundError: No module named 'swmm' |
| TK-SHEET | — | CALCULATED_NOT_APPROVED |
| CW-P0 | 1.1798 m | CALCULATED_NOT_APPROVED |
| pdf | — | PDF parser unavailable. Install requirements-models.txt and restart the app. |
| dxf | — | DXF parser unavailable. Install requirements-models.txt and restart the app. |
| ifc | — | IFC parser unavailable. Install requirements-models.txt and restart the app. |

#### External solver and file coverage

| Exercise | Recorded outcome |
| --- | --- |
| loop | BACKEND_UNAVAILABLE |
| pda | BACKEND_UNAVAILABLE |
| eps | BACKEND_UNAVAILABLE |
| coordproof-ifc-semantic | RUN_FAILED |
| epanet-hanoi-local | MISSING_INPUT |
| gis-to-swmm-source | SOURCE_REGISTERED_ONLY |
| owa-epanet-example-source | SOURCE_REGISTERED_ONLY |
| swmm-epa-linear-links | RUN_FAILED |
| swmmcanada-dwf-fixture | RUN_FAILED |
| swmmcanada-graham-creek | SOURCE_REGISTERED_ONLY |
| Reference methods and five golden projects | PASS |
| Remaining-system arithmetic benchmarks | PASS |
| Heater replay | MATCH |
| Review readiness | REVIEW_REQUIRED |
| Calculation Sheets | One project form executed. The engine's historic inventory lists 48 converted packages and 103 forms. Source library files were unavailable for a fresh full-library run. |
| Revit / DWG | Engine exchange and model-matched handoff executed with synthetic IDs. Four native Revit commands and actual DWG conversion require host files and remain walkthrough exercises. |

### Calculation method exercises

These small reference cases exercise individual functions, including alternatives and failure paths. Each row gives the inputs, decision rule and fresh observed output. Values here belong to the reference cases. The project decisions above use the pavilion inputs.

| Function | Reference inputs | Decision / arithmetic | Observed |
| --- | --- | --- | --- |
| velocity from flow | flow_lps=1, internal_diameter_mm=50 | 4*0.001/(pi*0.05^2) | 0.5093 m/s · PASS |
| darcy weisbach head loss | flow_lps=1, internal_diameter_mm=50, length_m=10, friction_factor=0.02 | 0.02*10/0.05*V^2/(2*9.80665) | 0.0529 m · PASS |
| hazen williams head loss | flow_lps=1, internal_diameter_mm=50, length_m=10, c_factor=140 | 10.67*10*0.001^1.852/(140^1.852*0.05^4.8704) | 0.0682 m · PASS |
| total dynamic head | static_head_m=10, friction_loss_m=2, fitting_loss_m=1, equipment_loss_m=3, required_residual_head_m=4 | 10+2+1+3+4 | 20 m · PASS |
| pump power | flow_lps=5, head_m=20, efficiency=0.8 | 1000*9.80665*0.005*20/0.8/1000 | 1.2258 kW · PASS |
| rational method peak flow | runoff_coefficient=0.9, rainfall_intensity_mm_hr=60, catchment_area_m2=1000 | 0.9*60*1000/3600 | 15 L/s · PASS |
| q heat | mass_flow_kg_s=0.5, specific_heat_kj_kgc=4.186, delta_t_c=45 | 0.5*4.186*45 | 94.185 kW · PASS |
| heater capacity | mass_flow_kg_s=0.5, cold_water_temp_c=15, hot_water_temp_c=60 | 0.5*4.186*(60-15) | 94.185 kW · PASS |
| size domestic water tank | avg_daily_demand_lps=2, storage_duration_hr=4, freeboard_pct=10 | 2*4*3.6*1.10 | 31.68 m3 · PASS |
| select pump duty | design_flow_lps=5, static_head_m=10, friction_loss_m=2, fitting_loss_m=1, equipment_loss_m=3, required_residual_head_m=4, efficiency=0.8 | 5 L/s at total head20 m, eta0.8 | 1.2258 kW · PASS |
| hot water demand | fixtures=[{'fixture_name': 'Candidate fixture', 'quantity': 40}], demand_factor=0.25, storage_capacity_factor=0.6 | 40*10*0.25; fixture GPH is fictional | 100 GPH · PASS |
| size hot water storage tank from demand |  | 100 GPH * 0.6 * 3.78541 L/USgal; output rounded0.1L | 227.1 L · PASS |
| check hot water temperature | check_type=scald_protection_patient_areas, selected_temp_c=44 | 44>stipulated43 yields FAIL, not a verified IPC limit | 44 C · PASS |
| check velocity limit | project_id=1, code_id=REFERENCE, pipe_id=P, flow_lps=1, internal_diameter_mm=50 | V<stipulated2; no authenticated code limit | 0.5093 m/s · PASS |
| total fixture units | code_id=REFERENCE, fixtures=[{'fixture_name': 'Candidate fixture', 'quantity': 3}] | 3*stipulated2; no fixture FU authentication | 6 WSFU · PASS |
| size pipe from demand | code_id=REFERENCE, total_wsfu=5 | Interpolate0..10 WSFU=>0..60 L/min:5=>30L/min; sqrt(4*0.0005/(pi*2))*1000 | 17.84 mm · PASS |
| size drainage pipe | code_id=REFERENCE, total_dfu=10, context=horizontal_branch | 50 capacity6 insufficient;75 capacity24 first adequate | 75 mm · PASS |
| check min slope | code_id=REFERENCE, pipe_size_mm=75, selected_slope_pct=0.5 | 0.5<stipulated1 soFAIL | 0.5 % · PASS |
| check drainage velocity | flow_lps=1, internal_diameter_mm=50, min_self_cleansing_m_s=0.6, max_velocity_m_s=3, criteria_reference=AUTHOR-BASIS-1 | Full-bore velocity only; below stipulated0.6 remainsWARNING | 0.5093 m/s · PASS |
| size vent pipe | code_id=REFERENCE, total_dfu=10 | 40 covers4;50 covers20, first adequate | 50 mm · PASS |
| size vent pipe multidim | code_id=REFERENCE, stack_size_in=4, total_fu=10, developed_length_ft=80 | 4in stack/20FU/100ft row with2in vent covers10FU,80ft | 2 in · PASS |
| check trap arm | code_id=REFERENCE, nominal_mm=38.1, developed_length_m=1 | 3ft*0.3048=0.9144m<1=>FAIL | 1 m · PASS |
| check vent arrangement | code_id=REFERENCE, vent={'id': 'V', 'arrangement': 'wet'}, dfu_load=10 | Wet arrangement explicitly NOT_EVALUATED | NOT_EVALUATED - · PASS |
| design rainfall intensity | code_id=REFERENCE, return_period_yr=10, duration_label=15 min | 100mm*.15/.25h =60; fictional climate data | 60 mm/hr · PASS |
| size roof drain | code_id=REFERENCE, roof_area_m2=300, rainfall_intensity_mm_hr=60 | Use75mm/hr column;50mm covers100m2 insufficient,100mm covers600m2 | 100 mm · PASS |
| size storm drain pipe | code_id=REFERENCE, design_flow_lps=5 | 5*60=300L/min;50mm capacity100 insufficient,100mm1000 adequate | 100 mm · PASS |



### Original workbook library

The repository records 48 packages and 103 forms from a previous reproduction check. This index identifies the exercise each supports. Reproduction of these original forms requires their source workbooks or converted packages. The leisure and fuel scenarios belong to alternative briefs.

| Workbook | Worksheets | Engineering decision |
|---|---|---|
| Lazy River Sizing | Lazy River Sizing | Leisure annex only. Use channel section and circulation duty to check flow generation. |
| Gray Water Tank Sizing | No. Of Person Guide, Practical Plumbing Guide, ASPE, EGY.CODE (301-1), Qatar-Kahramaa | Study segregated reuse inflows, treatment throughput and non-potable draw before choosing storage. |
| Water Meter Sizing For Qatar | WM Sizing | Compare demand and allowed loss against the relevant utility meter data in a Qatar scenario. |
| Instantaneous Water Heater Sizing | Instantaneous WH | Use coincident fixture flow and design temperature rise to size instantaneous heating duty. |
| Storm Tank Sizing | Method-1, Method-2 | Compare event inflow with permitted discharge to estimate required detention. |
| Natural Gas Pipe Sizing | NG Pipe Sizing | For an optional gas-fired plant, check appliance load, route length and allowable pressure drop. |
| Storm Drainage - Tie In | Storm Tie In | Compare external storm connection level and capacity with roof/site discharge. |
| Septic Tank Sizing | Septic Tank Sizing | Study an off-sewer alternative using occupancy, retention and desludging assumptions. |
| Storm Catch Basin Sizing | Catch Basin | Check paved catchment inflow, inlet capacity and sump geometry. |
| Lake Sizing | Overflow Lake Sizing, Skimmer Lake Sizing | Landscape alternative. Balance inflow, losses and operating water volume. |
| Medical Gas Flow Rate | O2 Flow, N2O Flow, N2O-O2 Mix. Flow, MA4 Flow, SA7 Flow, MV Flow, AGSS Flow | Define terminal counts and departmental diversity independently for each clinical gas. |
| Gravity Grease Interceptor Sizing | Method-1, Method-2 | Use kitchen discharge and retention basis to assess a gravity separator. |
| Individual Storage Water Heater Sizing | Individual Storage WH | Assess point-of-use peak draw against tank volume and recovery. |
| Non Potable Water Tank Sizing | No. Of Person Guide, Practical Plumbing Guide, ASPE, EGY.CODE (301-1), Qatar-Kahramaa | Balance reuse, irrigation and other separate non-potable demands with available storage. |
| Storm Roof Gutter Sizing | Roof Gutter | Use tributary area, rainfall and gutter grade to check individual roof collection runs. |
| Soakaway Sizing | Soakaway Sizing | Test infiltration capacity and drawdown using measured site permeability. |
| Lint Interceptor Sizing | Method-1, Method-2 | Use laundry equipment and discharge rates to assess lint capture provision. |
| Storm Drainage Pipe Sizing | Storm Pipe Sizing | Compare downpipe and collector capacities for assigned area, flow and slope. |
| Jacuzzi Sizing | Jacuzzi Sizing | Hydrotherapy annex exercise. Check pool volume, turnover duty and plant allowance. |
| Hydromechanical Grease Interceptor Sizing | Method-1, Method-2, Method-3 | Match kitchen peak discharge to rated interceptor flow and storage. |
| Sand Interceptor Sizing | Sand Interceptor | Check sediment-bearing drainage load and solids retention. |
| Sanitary Drainage - Tie In | Method-01, Method-02, Method-03 | Coordinate building invert, grade and receiving sewer level before finalising the outlet. |
| Sump Pit Sizing | Sump Pit Sizing | Balance pit volume with pump cycling and incoming basement flow. |
| Medical Gas Source Sizing | O2 Source, N2O Source, N2O-O2 Mix. Source, MA Source, SA Source, MA-SA Combined Source, MV Source, AGSS Source | Check peak demand, standby capacity and autonomy for each service separately. |
| Thermal Expansion Tank Sizing | Expansion Tank Sizing | Use heated volume, temperatures and pressure acceptance to check vessel size. |
| Sanitary Drainage Pipe Sizing | DR Pipe Sizing | Map DFU load to branch or stack sizing and review slope and arrangement. |
| Hot Water Circulation Pump | HW Circulation Pump Sizing-2 | Use distribution heat loss and design temperature drop for return flow; check governing loop head. |
| Swimming Pool Sizing | Overflow Pool Sizing, Skimmer Pool Sizing | Therapy-pool alternative. Use turnover and treatment duty to assess circulation. |
| Condensate Drain Pipe Sizing | CDP Sizing | Review HVAC condensate production and gravity drain route. |
| Water Supply Filter | Filter Sizing | Check plant flow, clean/dirty pressure loss and maintenance bypass arrangement. |
| Oil Interceptor Sizing | Method-1, Method-2, Method-3, Method-4 | Assess service-yard drainage, oil retention and manufacturer capacity. |
| Central Water Heater Sizing - ASHRAE Method | Central Electric WH, Central Gas WH, Central WH With Boiler, Central Solar WH | Run the explicit occupancy/demand-factor method and compare storage and recovery with the design draw profile. |
| Petrol Station Sizing | Main Data, Fuel Type-1, Fuel Type-2, Fuel Type-3, Fuel Type-4, Fuel Type-5, Pipe Sizing | Separate off-site service-station exercise. Fueling operations need their own demand and drainage basis. |
| Neutralization Tank Sizing | NT Sizing | Identify incompatible laboratory discharges and assess treatment and residence time. |
| Central Water Heater Sizing - Dr. Steel Method | Central Electric WH, Central Gas WH, Central WH With Boiler, Central Solar WH | Use a separate empirical heater-sizing method as a sensitivity study and record its basis. |
| Fountain Sizing | Fountain Sizing | Landscape alternative. Use nozzle requirements and recirculating head for the pump duty. |
| Boiler Hot Water Circulation Pump | Boier HWCP Sizing | Use the boiler-loop thermal duty and temperature differential before calculating loop head. |
| Water Supply Booster Pump | Calculations | Compare governing terminal demand and elevation with distribution losses and suction conditions. |
| LPG Tank Sizing | LPG Tank Sizing | Optional fuel scenario. Compare plant demand, usable inventory and delivery interval. |
| Medical Gas Terminal Units | Terminal Units | Build the room-by-room terminal schedule before deriving load and diversity. |
| Central EWH Mixed Use | Central Electric WH | Keep functional areas and their peak periods explicit when combining central-heater loads. |
| LPG Pipe Sizing | LPG | Check the separate fuel distribution scenario with its fuel state, duty and pressure limits. |
| Medical Gas Pipe Sizing | O2, N2O, N2O-O2 Mix, MA, He-O2, SA7, SA11, MV, AGSS | Select the service, reference flow and path, then check velocity and pressure drop to the outlet. |
| Waterslide Sizing | Waterslide Sizing | Leisure annex only. Review attraction discharge and circulation requirements. |
| Water Supply Softener Sizing | Softener Sizing | Use measured hardness, treated demand and regeneration interval to select treatment capacity. |
| Drinking Chilled Water Sizing | Drinking CHW Sizing, Drinking CHW Pipe Sizing | Use drinking-water draw and temperature reduction to assess chiller duty and storage. |
| Water Supply Pipes Sizing | Calculations | Translate fixture loading to demand, then compare actual bore, velocity and pressure budget. |
| Fuel Equipment Sizing | Fuel Equipment Sizing, Pipe Sizing | Use generator or boiler consumption and refill arrangements to check transfer and storage duties. |
