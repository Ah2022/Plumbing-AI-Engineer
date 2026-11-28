"""Render run-specific evidence into the guide and check every workspace route."""
import json
import os
import sqlite3
import sys
import tempfile
from pathlib import Path

root=Path.cwd()
sys.path.insert(0,str(root))
from app.workspace import WORKSPACES
from streamlit.testing.v1 import AppTest
from engineering.registry import MODULES
folder=Path(sys.argv[1]).resolve()
def read(rel):
    return json.loads((folder/rel).read_text(encoding="utf-8"))
def cell(value):
    return str(value).replace("|","/").replace("\n"," ")
def table(headers, rows):
    return "\n".join("| "+" | ".join(cell(x) for x in row)+" |" for row in [headers,["---"]*len(headers),*rows])
def fmt(x):
    return f"{x:.5g}" if isinstance(x,float) else str(x)
def link(path,label):
    return f"[{label}]({path})"
guide=(Path(__file__).parent/"walkthrough.md").read_text(encoding="utf-8")
decisions={
"pressure_zones":"Check the highest and lowest service points separately before deciding whether a pressure-reducing zone is needed. The supplied snapshot is an exercise.",
"pump_system":"Accept a candidate operating point only where its curve intersects the system demand inside the supplied curve range.",
"equipment_selection":"Reject a candidate if its fluid, duty, pressure rating or suction margin is incompatible, even if its curve crosses the duty.",
"fixture_minimum":"Check nominal connection, flow and residual pressure at the same fixture. A sufficient bore cannot compensate for an undersupplied outlet.",
"recirculation":"Use loop heat loss and permitted temperature drop to determine the return flow and balancing requirement.",
"recirculation_network":"Check shared-trunk effects and the governing return circuit before assigning balancing head.",
"hot_water_draw":"Read the coldest delivered temperature during a draw sequence before changing heater recovery or storage.",
"thermal_expansion":"Check heated-water expansion and pipe elongation separately when reserving vessel space and movement clearance.",
"relief_selection":"Match service and capacity basis to the protected equipment before comparing set pressure and ratings.",
"gravity_flow":"Compare normal depth and velocity at the supplied design flow with the permitted fill and transport criteria.",
"dynamic_drainage":"Inspect water levels, surcharge, flooding and continuity over the event before accepting gravity capacity.",
"drainage_air":"Inspect positive and negative air-pressure peaks at branches under the supplied transient boundary conditions.",
"coupled_drainage":"Check sensitivity of air pressure to displaced water volume. Treat the result as an experimental local model.",
"trap_pressure":"Compare pressure peaks and evaporation exposure with available seal depth to identify vulnerable traps.",
"vent_arrangement":"Review fixture grouping, floor, relief and arrangement eligibility before carrying a vent size to the drawing.",
"backwater_overflow":"Compare flood rim with downstream hydraulic grade and independently check secondary discharge capacity.",
"storm_storage":"Route the entire inflow hydrograph against storage and outlet ratings, then compare peak water level with available freeboard.",
"fire_separation":"Review shared storage reservations and separation paths against the supplied fire and domestic scenarios.",
"noise_screen":"Flag high velocity or a measurement above its matching criterion for acoustic review.",
"acoustic_prediction":"Combine band sound powers with room and distance effects to assess an adjacent occupied room.",
"structure_borne":"Evaluate the support-to-receiver path when isolation or support changes could affect occupied clinical rooms.",
"water_hammer":"Compare closure time with wave travel time to screen for a rapid transient before checking pressure rating.",
"network_transient":"Inspect the worst simulated pressure over time and compare it with pipe limits and the vapour-pressure boundary.",
"pipe_stress":"Check pressure, restraint and thermal demand under the same load case before selecting an anchor.",
"piping_flexibility":"Inspect support reactions, rotations and displacement under the specified frame restraints.",
"medical_gas":"Compare delivered flow and pressure with the stipulated clinical outlet case. Gas properties and reference conditions matter.",
"agss_network":"Review available suction and terminal extraction flow for the theatre scavenging subsystem.",
"liquid_gas_inventory":"Convert usable liquid stock to reference gas volume and compare reserve duration with the stipulated withdrawal.",
"medical_commissioning":"Check whether the required test and evidence fields are present before escalating an incomplete commissioning record."}
parts=[]
for m in MODULES:
    key=m["id"]
    if key=="general_pressure":
        continue
    rep=read("results/modules/"+key+".json")
    vals=rep.get("values",{})
    sample=", ".join(f"{k.replace('_',' ')} = {fmt(v)}" for k,v in list(vals.items())[:3])
    parts.append("#### "+m["title"]+"\n\n"+decisions[key]+"\n\n"+
                 "**Method.** "+m["scope"]+"\n\n**Enter or inspect** "+" / ".join(m["required_source_data"])+
                 ".\n\n**Observed** "+rep["technical_status"]+". "+(sample or rep.get("reason",""))+
                 ". "+link("inputs/modules/"+key+".json","Input")+" · "+link("results/modules/"+key+".json","Full checks and exclusions"))
guide=guide.replace("{{MODULES}}","\n\n".join(parts))
def verify_pages():
    with tempfile.TemporaryDirectory() as temp:
        test_db=Path(temp)/"test.db"
        with sqlite3.connect(folder/"Riverside.db") as original, sqlite3.connect(test_db) as duplicate:
            original.backup(duplicate)
        original.close()
        duplicate.close()
        os.environ["PLUMBING_ENGINE_DB_PATH"]=str(test_db)
        app=AppTest.from_file(str(root/"app/streamlit_app.py"),default_timeout=90).run(timeout=90)
        picker=next(s for s in app.sidebar.selectbox if s.label=="Active project")
        picker.set_value(1).run(timeout=90)
        pages=[]
        for group,names in WORKSPACES.items():
            for name in names:
                app.session_state["workspace"]=group
                app.session_state["tool_"+group]=name
                app.run(timeout=240)
                errors=[str(exc.value) for exc in app.exception]+[str(exc.value) for exc in app.error if "support reference" in str(exc.value)]
                pages.append(dict(workspace=group,tool=name,page_render=" / ".join(errors) if errors else "Opened"))
        app.session_state["conn"].close()
    (folder/"results/ui-pages.json").write_text(json.dumps(pages,indent=2),encoding="utf-8")
    return pages

pages=read("results/ui-pages.json") if "--use-page-checks" in sys.argv else verify_pages()
ledger=[table(["Workspace","Tool","Page check"],[[p["workspace"],p["tool"],p["page_render"]] for p in pages])]
reg=read("results/calculation-register.json")
ledger+=["#### Project calculation register",table(["Record","Observed result","Status or reason"],[
    [x["id"],fmt(x["value"])+" "+str(x["unit"]) if x.get("value") is not None else "—",x.get("reason",x["status"])] for x in reg])]
ledger+=["#### External solver and file coverage",table(["Exercise","Recorded outcome"],[
    *[[name,read("results/pressure-"+name+".json")["solver_status"]] for name in ["loop","pda","eps"]],
    *[[x.stem,json.loads(x.read_text())["software_status"]] for x in sorted((folder/"results/public").glob("*.json"))],
    ["Reference methods and five golden projects",read("results/reference-validation.json")["software_status"]],
    ["Remaining-system arithmetic benchmarks",read("results/release-checks.json")["software_status"]],
    ["Heater replay",read("results/replay-heater.json")["status"]],
    ["Review readiness",read("results/readiness.json")["review_status"]],
    ["Calculation Sheets","One project form executed. The engine's historic inventory lists 48 converted packages and 103 forms. Source library files were unavailable for a fresh full-library run."],
    ["Revit / DWG","Engine exchange and model-matched handoff executed with synthetic IDs. Four native Revit commands and actual DWG conversion require host files and remain walkthrough exercises."],
    ])]
guide=guide.replace("{{LEDGER}}","\n\n".join(ledger))
observed={x["case"]:x for x in read("results/reference-validation.json")["methods"]}
cases=json.loads((root/"validation/phase1a/method-cases.json").read_text())
guide=guide.replace("{{METHODS}}",table(["Function","Reference inputs","Decision / arithmetic","Observed"],[
    [x["id"].replace("_"," "),", ".join(k+"="+str(v) for k,v in x["inputs"].items()),x["derivation"],
     fmt(observed[x["id"]]["actual"])+" "+x["unit"]+" · "+observed[x["id"]]["software_status"]] for x in cases]))
from reference_forms import appendix
(folder/"Walkthrough.md").write_text(guide+"\n\n"+appendix(root)+"\n",encoding="utf-8")
print("Workspace pages checked:",len(pages))

