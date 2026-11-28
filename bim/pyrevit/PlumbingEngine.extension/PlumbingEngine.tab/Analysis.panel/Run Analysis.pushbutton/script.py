#! python3
# -*- coding: utf-8 -*-
"""Preview a model-matched engine handoff; dry run rolls back, commit needs an explicit choice."""
import json
import plm_dialogs as forms
from Autodesk.Revit import DB
import plm_config
from bim.revit_handoff import preflight_handoff, apply_handoff


def main():
    path = forms.json_file(title='Select engine Revit handoff JSON')
    if not path:
        return
    with open(path, 'r', encoding='utf-8') as source:
        packet = json.load(source)
    try:
        plan = preflight_handoff(__revit__.ActiveUIDocument.Document, DB, packet)

        print('## Revit handoff preflight')
        print('Elements: {}. Problems: {}.'.format(plan['element_count'], len(plan['errors'])))
        for error in plan['errors']:
            print('- ' + error)
        if not plan['can_write']:
            forms.alert('Handoff blocked. Resolve identity, source geometry and PLM binding/type issues, then re-extract and recalculate.')
            return
        choice = forms.choose(['Preview only', 'Dry run (roll back)', 'Commit PLM result fields'], message='Choose handoff action')
        if choice in (None, 'Preview only'):
            return
        commit = choice == 'Commit PLM result fields'
        if commit and not forms.alert('Write the previewed PLM result fields to this model? Geometry and pipe sizes will not be changed. Engineering review status remains explicit.', yes=True, no=True):
            return
        print(str(apply_handoff(__revit__.ActiveUIDocument.Document, DB, packet, commit=commit)))
    except (ValueError, TypeError, KeyError) as error:
        forms.alert('Handoff was not applied: ' + str(error))


main()
