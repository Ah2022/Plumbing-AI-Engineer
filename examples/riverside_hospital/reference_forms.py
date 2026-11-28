"""Inventory the original converted forms and explain when each workbook is applicable."""
import json

def appendix(engine):
    cases=json.loads((engine/"docs/INTERACTIVE_FORM_CHECK.json").read_text(encoding="utf-8"))
    decisions={
        "Lazy River Sizing":"Leisure annex only. Use channel section and circulation duty to check flow generation.",
        "Gray Water Tank Sizing":"Study segregated reuse inflows, treatment throughput and non-potable draw before choosing storage.",
        "Water Meter Sizing For Qatar":"Compare demand and allowed loss against the relevant utility meter data in a Qatar scenario.",
        "Instantaneous Water Heater Sizing":"Use coincident fixture flow and design temperature rise to size instantaneous heating duty.",
        "Storm Tank Sizing":"Compare event inflow with permitted discharge to estimate required detention.",
        "Natural Gas Pipe Sizing":"For an optional gas-fired plant, check appliance load, route length and allowable pressure drop.",
        "Storm Drainage - Tie In":"Compare external storm connection level and capacity with roof/site discharge.",
        "Septic Tank Sizing":"Study an off-sewer alternative using occupancy, retention and desludging assumptions.",
        "Storm Catch Basin Sizing":"Check paved catchment inflow, inlet capacity and sump geometry.",
        "Lake Sizing":"Landscape alternative. Balance inflow, losses and operating water volume.",
        "Medical Gas Flow Rate":"Define terminal counts and departmental diversity independently for each clinical gas.",
        "Gravity Grease Interceptor Sizing":"Use kitchen discharge and retention basis to assess a gravity separator.",
        "Individual Storage Water Heater Sizing":"Assess point-of-use peak draw against tank volume and recovery.",
        "Non Potable Water Tank Sizing":"Balance reuse, irrigation and other separate non-potable demands with available storage.",
        "Storm Roof Gutter Sizing":"Use tributary area, rainfall and gutter grade to check individual roof collection runs.",
        "Soakaway Sizing":"Test infiltration capacity and drawdown using measured site permeability.",
        "Lint Interceptor Sizing":"Use laundry equipment and discharge rates to assess lint capture provision.",
        "Storm Drainage Pipe Sizing":"Compare downpipe and collector capacities for assigned area, flow and slope.",
        "Jacuzzi Sizing":"Hydrotherapy annex exercise. Check pool volume, turnover duty and plant allowance.",
        "Hydromechanical Grease Interceptor Sizing":"Match kitchen peak discharge to rated interceptor flow and storage.",
        "Sand Interceptor Sizing":"Check sediment-bearing drainage load and solids retention.",
        "Sanitary Drainage - Tie In":"Coordinate building invert, grade and receiving sewer level before finalising the outlet.",
        "Sump Pit Sizing":"Balance pit volume with pump cycling and incoming basement flow.",
        "Medical Gas Source Sizing":"Check peak demand, standby capacity and autonomy for each service separately.",
        "Thermal Expansion Tank Sizing":"Use heated volume, temperatures and pressure acceptance to check vessel size.",
        "Sanitary Drainage Pipe Sizing":"Map DFU load to branch or stack sizing and review slope and arrangement.",
        "Hot Water Circulation Pump":"Use distribution heat loss and design temperature drop for return flow; check governing loop head.",
        "Swimming Pool Sizing":"Therapy-pool alternative. Use turnover and treatment duty to assess circulation.",
        "Condensate Drain Pipe Sizing":"Review HVAC condensate production and gravity drain route.",
        "Water Supply Filter":"Check plant flow, clean/dirty pressure loss and maintenance bypass arrangement.",
        "Oil Interceptor Sizing":"Assess service-yard drainage, oil retention and manufacturer capacity.",
        "Central Water Heater Sizing - ASHRAE Method":"Run the explicit occupancy/demand-factor method and compare storage and recovery with the design draw profile.",
        "Petrol Station Sizing":"Separate off-site service-station exercise. Fueling operations need their own demand and drainage basis.",
        "Neutralization Tank Sizing":"Identify incompatible laboratory discharges and assess treatment and residence time.",
        "Central Water Heater Sizing - Dr. Steel Method":"Use a separate empirical heater-sizing method as a sensitivity study and record its basis.",
        "Fountain Sizing":"Landscape alternative. Use nozzle requirements and recirculating head for the pump duty.",
        "Boiler Hot Water Circulation Pump":"Use the boiler-loop thermal duty and temperature differential before calculating loop head.",
        "Water Supply Booster Pump":"Compare governing terminal demand and elevation with distribution losses and suction conditions.",
        "LPG Tank Sizing":"Optional fuel scenario. Compare plant demand, usable inventory and delivery interval.",
        "Medical Gas Terminal Units":"Build the room-by-room terminal schedule before deriving load and diversity.",
        "Central EWH Mixed Use":"Keep functional areas and their peak periods explicit when combining central-heater loads.",
        "LPG Pipe Sizing":"Check the separate fuel distribution scenario with its fuel state, duty and pressure limits.",
        "Medical Gas Pipe Sizing":"Select the service, reference flow and path, then check velocity and pressure drop to the outlet.",
        "Waterslide Sizing":"Leisure annex only. Review attraction discharge and circulation requirements.",
        "Water Supply Softener Sizing":"Use measured hardness, treated demand and regeneration interval to select treatment capacity.",
        "Drinking Chilled Water Sizing":"Use drinking-water draw and temperature reduction to assess chiller duty and storage.",
        "Water Supply Pipes Sizing":"Translate fixture loading to demand, then compare actual bore, velocity and pressure budget.",
        "Fuel Equipment Sizing":"Use generator or boiler consumption and refill arrangements to check transfer and storage duties."}
    rows=["### Original workbook library","The repository records 48 packages and 103 forms from a previous reproduction check. This index identifies the exercise each supports. Reproduction of these original forms requires their source workbooks or converted packages. The leisure and fuel scenarios belong to alternative briefs.","| Workbook | Worksheets | Engineering decision |","|---|---|---|"]
    for row in cases["calculations"]:
        title=row["title"]
        sheets=", ".join(f["worksheet"].replace("|","/") for f in row["forms"])
        rows.append("| "+title+" | "+sheets+" | "+decisions[title]+" |")
    return "\n\n".join(rows[:2])+"\n\n"+"\n".join(rows[2:])

