#! python3
# -*- coding: utf-8 -*-
"""Read-only SI object/connector extraction; no family-name classification guesses."""
import json
import plm_dialogs as forms
from Autodesk.Revit import DB
import plm_config
from bim.revit_extract import extract_document


def main():
    scope=forms.choose(['Entire model','Current selection'],message='Choose explicit extract scope')
    if not scope:return
    selected={str(i.Value if hasattr(i,'Value') else i.IntegerValue) for i in __revit__.ActiveUIDocument.Selection.GetElementIds()} if scope=='Current selection' else None
    if selected is not None and not selected:
        forms.alert('Select the intended model partition before extracting.');return
    try:
        payload=extract_document(__revit__.ActiveUIDocument.Document,DB,plm_config.classify_system,selected)
        path=forms.json_file('Save JSON',filename=__revit__.ActiveUIDocument.Document.Title+'_plm_extract.json')
        if path:
            with open(path,'w',encoding='utf-8') as target:json.dump(payload,target,indent=2,allow_nan=False)
            print('Read-only extraction: {} source objects, {} physical links, {} skipped. Review mappings, partition completeness and equipment classifications in Revit Exchange.'.format(
                len(payload['inventory']['objects']),len(payload['inventory']['connections']),len(payload['skipped'])))
    except (ValueError,TypeError,OverflowError) as error:forms.alert('Extraction stopped: '+str(error))


main()
