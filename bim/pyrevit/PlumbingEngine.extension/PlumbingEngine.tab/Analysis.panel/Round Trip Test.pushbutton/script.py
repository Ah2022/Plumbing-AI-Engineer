#! python3
# -*- coding: utf-8 -*-
"""Execute the actual extract/analyze/write/re-extract harness on a disposable model."""
import json
import plm_dialogs as forms
from Autodesk.Revit import DB
import plm_config
from bim.round_trip import run_in_revit


def main():
    if not forms.alert('Use a disposable test model copy. This command imports a fresh extraction and saves linked calculation records in the selected engine project. Continue?',yes=True,no=True):return
    path=forms.json_file(title='Select the reviewed extraction/mapping snapshot from Revit Exchange')
    if not path:return
    conn=None
    try:
        with open(path,'r',encoding='utf-8-sig') as source:reviewed=json.load(source)
        conn=plm_config.get_engine_db_connection()
        projects=conn.execute('SELECT project_id,project_name FROM projects ORDER BY project_id').fetchall()
        choices={'#{} — {}'.format(p['project_id'],p['project_name']):p['project_id'] for p in projects}
        chosen=forms.choose_project(sorted(choices),title='Choose the existing engine test project')
        if not chosen:return
        limit=forms.ask_for_string(prompt='Reviewed water velocity criterion, m/s (positive finite number)',title='Harness criterion')
        reference=forms.ask_for_string(prompt='Criterion document, revision and clause / project evidence',title='Harness source reference')
        if limit is None or reference is None:return
        output=forms.json_file('Save JSON',filename='plm-native-round-trip.json')
        if not output:return
        choice=forms.choose(['Dry run (roll back)','Commit result fields and verify'],message='Default testing rolls back. Commit writes PLM result fields only.')
        if choice is None:return
        commit=choice=='Commit result fields and verify'
        if commit and not forms.alert('Commit the mapped test pipe results to this disposable model copy and re-extract for verification? Engineering acceptance remains pending.',yes=True,no=True):return
        record=run_in_revit(__revit__.ActiveUIDocument.Document,DB,conn,choices[chosen],reviewed,plm_config.classify_system,float(limit),reference,commit=commit)
        with open(output,'w',encoding='utf-8') as target:json.dump(record,target,indent=2,allow_nan=False)
        print('Write: {}. Re-extraction comparison: {}. Upload the record in Revit Exchange for independent comparison. This command does not save the RVT file or approve the design.'.format(record['write']['status'],record['verification']['status']))
    except Exception as error:forms.alert('Round trip stopped: '+str(error))
    finally:
        if conn is not None:conn.close()


main()
