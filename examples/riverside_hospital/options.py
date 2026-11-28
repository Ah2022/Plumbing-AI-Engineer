"""Study the roof outlet and hot-water return changes as separate what-if cases."""
import json
from pathlib import Path
from calculations import stormwater, hot_water
from engineering.service import run_module
from models import MissingCodeDataError

def options(conn, folder):
    def emit(name,obj):
        (folder/name).write_text(json.dumps(obj,indent=2),encoding="utf-8")
    def result(operation):
        try:
            return vars(operation())
        except (ValueError,MissingCodeDataError) as exc:
            return dict(status="MISSING_DATA",reason=str(exc))
    alternatives={}
    for count in (1,2,4):
        area=1200/count
        q=.9*75*area/3600
        alternatives[str(count)]=dict(area_per_drain_m2=area,flow_per_drain_lps=q,
            leader=result(lambda:stormwater.size_roof_drain(conn,"IPC",area,75,"ST-L")),
            vertical=result(lambda:stormwater.size_storm_drain_pipe(conn,"IPC",q,"ST-V",orientation="vertical")))
    emit("results/roof-layout-options.json",alternatives)
    emit("results/return-options.json",{str(t):result(lambda:hot_water.check_hot_water_temperature(
        conn,"legionella_recirc_minimum",t,"HW-RETURN")) for t in (51,55,58)})
    case=json.loads((folder/"inputs/modules/storm_storage.json").read_text())
    case["basis_reference"]="RCP-01 illustrative 15 minute triangular event, roof peak 22.5 L/s, 10 m2 storage plan"
    case["data"]["hydrograph"]=[dict(time_s=t,inflow_lps=q) for t,q in
        [(0,0),(150,7.5),(300,15),(450,22.5),(600,15),(750,7.5),(900,0)]]
    emit("inputs/storm-roof-event.json",case)
    emit("results/storm-roof-event.json",run_module(case))

if __name__=="__main__":
    import sqlite3,sys
    folder=Path(sys.argv[1]).resolve()
    conn=sqlite3.connect((folder/"Riverside.db").as_uri()+"?mode=ro",uri=True)
    conn.row_factory=sqlite3.Row
    options(conn,folder)
    conn.close()

