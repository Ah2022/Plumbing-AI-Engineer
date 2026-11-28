"""Build an isolated project. From engine root: python examples/riverside_hospital/build_demo.py OUTPUT"""
import argparse
import csv
import json
import shutil
import sys
import tempfile
import zipfile
from copy import deepcopy
from pathlib import Path

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("output", type=Path)
parser.add_argument("--engine", type=Path, default=Path.cwd())
parser.add_argument("--tables-zip", type=Path)
args = parser.parse_args()
root = args.engine.resolve()
out = args.output.resolve()
if not (root / "app/streamlit_app.py").is_file():
    parser.error("Pass --engine with the Plumbing-AI-Engineer source directory")
if out.exists() and any(out.iterdir()):
    parser.error("Choose an empty output directory to preserve previous work")
out.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(root))

from app.db_helpers import save_calculation
from app.engineering_page import save_module_result
from database.db import init_db
from database.load_design_tables import load_all_workbooks
from database.load_confirmed_additions import load_all_confirmed_additions
from compliance.rule_loader import load_all_rules
from compliance.rule_registry import sync_predicate_flags
from compliance.engine import run_compliance_for_project
from compliance.governance import set_basis, seed_review_inventory
from reports.project_workspace import (ensure_workspace_schema, add_member, add_evidence, save_issue,
                                      workflow_state, record_workflow, ROLES, STAGES)
from reports.review_workflow import (build_review_packet, verify_review_packet, review_readiness,
                                     save_review_revision, compare_review_revisions, propose_override)
from reports.report_generator import generate_calculation_report_markdown
from reports.release_checks import run_release_benchmarks
from reports.replay import replay_calculation
from reports.qaqc_dashboard import run_qaqc
from models import CalculationResult, MissingCodeDataError
from calculations import water, hot_water, drainage, vent, pumps, tanks, stormwater, hydraulics, network
from engineering.service import run_module, METHODS
from engineering.registry import MODULES
from solvers.service import solve_network, run_scenarios, compare_tree
from bim.exchange import import_revit_extract
from bim.revit_handoff import build_handoff
from bim.model_intake import inspect_model
from bim.mapping import revit_inventory, initial_mapping, initial_boundaries, snapshot, save_snapshot
from workbooks.demo import demo_package
from workbooks.interactive import install_project_packages, run_package, encode_package
from validation.suite import run_validation
from validation.public_benchmarks import run_case, catalogue

def read(path):
    return json.loads((root / path).read_text(encoding="utf-8"))

def write(path, data):
    target = out / path
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(data, indent=2, default=str, allow_nan=False), encoding="utf-8")
    return data

conn = init_db(out / "Riverside.db")
load_all_rules(conn)
sync_predicate_flags(conn)
archive = args.tables_zip or root.parent / "plumbing_engine_v0.6.2.zip"
with tempfile.TemporaryDirectory() as scratch:
    if archive.exists():
        with zipfile.ZipFile(archive) as z:
            for name in z.namelist():
                if "/code_design_data/" in name and name.endswith(".xlsx"):
                    (Path(scratch) / Path(name).name).write_bytes(z.read(name))
        table_state = load_all_workbooks(conn, Path(scratch))
    else:
        table_state = load_all_workbooks(conn)
write("results/table-availability.json", {k: v.get("error", v.get("tables_loaded")) for k,v in table_state.items()})
load_all_confirmed_additions(conn)
seed_review_inventory(conn)
ensure_workspace_schema(conn)
pid = conn.execute("""INSERT INTO projects(project_name,project_number,building_type,occupancy,
    num_floors,code_id,code_edition,revision) VALUES ('Riverside Clinical Pavilion','RCP-01','Hospital',
    240,7,'IPC','2024','Training R1')""").lastrowid
set_basis(conn,pid,"IPC-2024",dict(jurisdiction="Fictional training jurisdiction",authority="Unassigned",
    occupancy="Hospital",systems=["water","drainage","vent","storm"],units="SI",
    method="Explicit coincident group flows and separate fixture schedule",exclusions="Illustrative inputs and equipment"),"Demo designer")
for key,value,unit in [("Direct supply head",30,"m"),("Pumped discharge trial",45,"m"),("Roof intensity",75,"mm/h"),("Upper ward coincident demand",1.5,"L/s"),("Average storage inflow basis",.875,"L/s")]:
    conn.execute("INSERT INTO design_basis_items(project_id,item_key,item_value,unit) VALUES (?,?,?,?)",(pid,key,str(value),unit))
conn.commit()
team = [add_member(conn,pid,"Demo "+role,role) for role in ROLES]
ref = add_evidence(conn,pid,"Hydraulic design envelope","inputs/water.json and drainage.json","R1","Project")
register = []
def calc(result,target="system",identity="RCP"):
    save_calculation(conn,pid,result,target_type=target,target_id=identity)
    register.append(dict(id=result.calc_id, status=result.status, value=result.result_value, unit=result.result_unit,
                         formula=result.formula, inputs=result.inputs, reference=result.reference))
    return result

def evaluate(identity,operation):
    try:
        return operation()
    except (MissingCodeDataError, ValueError, ImportError, FileNotFoundError) as exc:
        register.append(dict(id=identity,status="UNAVAILABLE",reason=str(exc)))
        return None

hospital = read("validation/phase1a/projects/hospital/input.json")
w = hospital["water_model"]
w["basis_reference"] = "RCP-01 R1: S plant, J riser, A clinic, B upper ward. Explicit coincident group flows."
d = hospital["drainage_model"]
d["basis_reference"] = "RCP-01 R1: F1 and F2 are grouped branches with stipulated drainage fixture units."
for label,data in [("water",w),("drainage",d)]:
    write("inputs/"+label+".json",data)
extract=dict(schema_version="1.0",units="SI",revit_model_id="SYNTHETIC-RCP",revit_model_name="RCP training exchange",
    extracted_at="2026-11-27T00:00:00Z",pipes=[dict(revit_element_id="101",revit_unique_id="SYNTHETIC-P0",
    system="cold_water",length_m=w["pipes"][0]["length_m"],nominal_diameter_mm=63)],fixtures=[],pumps=[],tanks=[])
write("inputs/revit-extract.json",extract)
import_revit_extract(conn,pid,extract)
pipe=conn.execute("SELECT pipe_id,revit_model_key FROM pipes WHERE project_id=?",(pid,)).fetchone()
inv=revit_inventory(extract)
packet=snapshot(inv,initial_mapping(inv),initial_boundaries(inv),"Demo coordinator","Synthetic P0 exchange")
save_snapshot(conn,pid,packet)
r = network.analyze_water_network(w)
write("results/water.json",r)
trial = deepcopy(w)
trial["pipes"][0]["selected_size_id"]="R40"
write("inputs/water-small-main.json",trial)
write("results/water-small-main.json",network.analyze_water_network(trial))
write("results/water-auto-size.json",network.analyze_water_network(w,select_sizes=True))
dr = network.analyze_drainage_network(conn,"IPC",d)
write("results/drainage.json",dr)
for id,typ,model,report,metric,unit in [
    ("CW-NET","water_network_check",w,r,"minimum_pressure_margin_m","m pressure margin"),
    ("DR-NET","drainage_network_check",d,dr,"total_drainage_dfu","DFU")]:
    calc(CalculationResult(id,typ,model["basis_reference"],{"network":model},report,report[metric],unit,
         status=report["technical_status"],reference=model["basis_reference"]),"network",id)

fixtures=[dict(fixture_name="Water closet",occupancy="Public",control="Flushometer",quantity=4),
          dict(fixture_name="Lavatory",occupancy="Public",control="Faucet",quantity=6)]
write("inputs/clinic-fixtures.json",fixtures)
fu=evaluate("CW-FU",lambda:water.total_fixture_units(conn,"IPC",fixtures))
write("results/clinic-fu.json",fu)
if fu:
    evaluate("CW-BR",lambda:calc(water.size_pipe_from_demand(conn,"IPC",fu["total_cold_fu"],"CW-BR",control_type="flush_valve")))
evaluate("CW-V",lambda:calc(water.check_velocity_limit(conn,pid,"IPC","P0",3.5,58,"CW-V")))
for name,fn in [
    ("DR-B",lambda:drainage.size_drainage_pipe(conn,"IPC",48,"horizontal_branch","DR-B")),
    ("DR-S",lambda:drainage.check_min_slope(conn,"IPC",100,5,"DR-S")),
    ("DR-V",lambda:drainage.check_drainage_velocity(2,96,"DR-V",0.6,3,criteria_reference="Fictional sensitivity envelope")),
    ("VT-S",lambda:vent.size_vent_pipe(conn,"IPC",48,"VT-S")),
    ("VT-L",lambda:vent.size_vent_pipe_multidim(conn,"IPC",4,48,80,"VT-L")),
    ("VT-A",lambda:vent.check_trap_arm(conn,"IPC",50,1.5,"VT-A")),
    ("HW-D",lambda:hot_water.hot_water_demand(conn,[dict(fixture_name="Showers",quantity=8),dict(fixture_name="Basins, private lavatory",quantity=16)],"HW-D")),
]:
    item=evaluate(name,lambda:calc(fn()))
    if name=="HW-D" and item:
        calc(tanks.size_hot_water_storage_tank_from_demand(item,"HW-T"))
for name,t in zip(hot_water.TEMPERATURE_CHECKS,[43,51,60]):
    evaluate(name,lambda:calc(hot_water.check_hot_water_temperature(conn,name,t,"T-"+name)))
calc(hot_water.heater_capacity(2,15,60,"HW-H"))
calc(tanks.size_domestic_water_tank(.875,4,"TK-C",10))
# Size duty at the governing terminal from the evaluated network.
term=next(t for t in r["terminals"] if t["terminal_id"]==r["governing_terminal"])
needed=w["available_head_m"]-r["minimum_pressure_margin_m"]
node=next(n for n in w["nodes"] if n["id"]==term["terminal_id"])
static=node["elevation_m"]-w["nodes"][0]["elevation_m"]
residual=node["required_residual_head_m"]
dynamic=needed-static-residual
boosted=deepcopy(w)
boosted["available_head_m"]=45
boosted["basis_reference"]="RCP pumped option: break tank at source datum, 45 m discharge head."
br=network.analyze_water_network(boosted)
write("inputs/water-pumped.json",boosted)
write("results/water-pumped.json",br)
calc(CalculationResult("CW-R1","water_network_check","Pumped source trial",{"network":boosted},br,
     br["minimum_pressure_margin_m"],"m pressure margin",status=br["technical_status"],reference=boosted["basis_reference"]),"network","CW-R1")
calc(pumps.select_pump_duty(3.5,static,dynamic,0,0,residual,.75,"PMP-MIN"))
reserve=45-needed
calc(pumps.select_pump_duty(3.5,static,dynamic,0,0,residual+reserve,.75,"PMP-D"))
needed=45
dynamic=45-static-residual-reserve
roof=calc(hydraulics.rational_method_peak_flow(.9,75,1200,"ST-Q"))
for orientation,slope in [("vertical",None),("horizontal",10)]:
    evaluate("ST-"+orientation,lambda:calc(stormwater.size_storm_drain_pipe(conn,"IPC",roof.result_value,
             "ST-"+orientation,orientation=orientation,slope_mm_per_m=slope)))
evaluate("ST-L",lambda:calc(stormwater.size_roof_drain(conn,"IPC",1200,75,"ST-L")))
# Station-specific lookup kept separate from the hospital design weather.
evaluate("ST-IDF",lambda:write("results/station-sensitivity.json",vars(stormwater.design_rainfall_intensity(conn,"SAUDI_SBC_701",10,"15 min","ST-IDF"))))

for p in sorted((root/"examples/engineering").glob("*.json")):
    package=read(p)
    key=package["module"]
    package["basis_reference"]="RCP-01 / "+key+" / synthetic subsystem exercise"
    if key=="pump_system":
        package["data"].update(static_head_m=static+residual+reserve,resistance_m_per_lps2=dynamic/3.5**2,

            pump_curve=[dict(flow_lps=q,head_m=h) for q,h in [(0,needed+8),(3.5,needed),(6,needed-10)]],
            sample_flows_lps=[0,2,3.5,5,6])
    if key=="equipment_selection":
        package["data"].update(duty_flow_lps=3.5,duty_head_m=needed)
        for row in package["data"]["catalogue"]:
            row["pump_curve"]=[dict(flow_lps=q,head_m=h) for q,h in [(0,needed+8),(3.5,needed),(6,needed-10)]]
    write("inputs/modules/"+p.name,package)
    result=evaluate(key,lambda:run_module(package))
    if result is None:
        result=dict(module=key,technical_status="UNAVAILABLE",reason=register[-1]["reason"])
    else:
        save_module_result(conn,pid,key,"Demo designer",result)
    write("results/modules/"+p.name,result)
assert {p.stem for p in (out/"results/modules").glob("*.json")}==set(METHODS)
write("results/module-registry.json",MODULES)
for label in ["loop","pda","eps"]:
    g=write("inputs/pressure-"+label+".json",read("examples/pressure_"+label+".json"))
    write("results/pressure-"+label+".json",solve_network(g))
    if label=="eps":
        write("results/pressure-scenarios.json",run_scenarios(g))
write("results/pressure-comparison.json",compare_tree(w))

package=demo_package()
(out/"inputs/flow-duration.plmcalc").write_bytes(encode_package(package))
install_project_packages(conn,pid,[package])
sheet_inputs={"G10":.875,"G11":240}
sheet=write("results/duration-sheet.json",run_package(package,"Flow and duration",sheet_inputs))
calc(CalculationResult("TK-SHEET","reference_workbook_scenario","Volume = flow x duration",
    {"package_sha256":package["package_sha256"],"worksheet":"Flow and duration","values":sheet_inputs},
    sheet,None,"Source form units",status=sheet["technical_status"],reference=package["title"]),"reference_workbook",package["package_sha256"]+"/Flow and duration")


calc(hydraulics.hazen_williams_head_loss(3.5,58,35,140,"CW-P0"),"pipe",pipe["pipe_id"])

write("results/revit-handoff.json",build_handoff(conn,pid,pipe["revit_model_key"]))
from drawing import draw_riser
draw_riser(out/"inputs/RCP-riser.pdf", w, br)
evaluate("pdf",lambda:write("results/model-pdf.json",inspect_model((out/"inputs/RCP-riser.pdf").read_bytes(),"RCP-riser.pdf")))
for ext in ["dxf","ifc"]:
    src=root/("examples/model_pilot."+ext)
    shutil.copyfile(src,out/("inputs/pilot."+ext))
    evaluate(ext,lambda:write("results/model-"+ext+".json",inspect_model(src.read_bytes(),src.name)))
write("results/compliance.json",run_compliance_for_project(conn,pid,"IPC"))
write("results/qa.json",run_qaqc(conn,pid))
save_issue(conn,pid,title="Confirm source survey and upper-ward residual requirement",owner_id=team[1],
           priority="High",due_date=None,location="B / upper ward",actor_id=team[0])
rev1=save_review_revision(conn,pid,"Before coordination comment","Demo designer")
propose_override(conn,pid,"HW-H","selected_value",400,"kW","Demo checker","Study next catalogue duty; vendor evidence pending")
rev2=save_review_revision(conn,pid,"Heater proposal recorded","Demo designer")
write("results/revision-change.json",compare_review_revisions(conn,pid,rev1,rev2))
write("results/replay-heater.json",replay_calculation(conn,pid,"HW-H"))
for index in range(3):
    record_workflow(conn,pid,STAGES[index],team[index],ref,"Training routing exercise; open items retained",workflow_state(conn,pid)["fingerprint"])
write("results/readiness.json",review_readiness(conn,pid))
review=write("results/review-packet.json",build_review_packet(conn,pid))
write("results/packet-verification.json",verify_review_packet(review))
write("results/release-checks.json",run_release_benchmarks())
write("results/reference-validation.json",run_validation())
for c in catalogue()["cases"]:
    identity=c["id"]
    evaluate(identity,lambda:write("results/public/"+identity+".json",run_case(identity)))
from benchmark_retry import retry
retry(out)
from options import options
options(conn,out)
write("results/calculation-register.json",register)
(out/"Calculation-report.md").write_text(generate_calculation_report_markdown(conn,pid),encoding="utf-8")
for table in ["calculations","compliance_checks","qaqc_results"]:
    cursor=conn.execute("SELECT * FROM "+table+" WHERE project_id=?",(pid,))
    with (out/"results"/(table+".csv")).open("w",newline="",encoding="utf-8-sig") as f:
        writer=csv.writer(f)
        writer.writerow([x[0] for x in cursor.description])
        writer.writerows(cursor)
assert conn.execute("pragma integrity_check").fetchone()[0]=="ok"
conn.commit()
conn.close()
print(out)

