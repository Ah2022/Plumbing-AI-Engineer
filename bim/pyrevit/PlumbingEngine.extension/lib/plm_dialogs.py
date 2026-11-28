"""Native dialogs for the CPython ribbon commands."""
import clr

clr.AddReference("RevitAPI")
clr.AddReference("RevitAPIUI")
clr.AddReference("System.Windows.Forms")
from Autodesk.Revit.UI import TaskDialog, TaskDialogCommandLinkId, TaskDialogCommonButtons, TaskDialogResult
from System.Windows.Forms import DialogResult, Form, ComboBox, ComboBoxStyle, Button, OpenFileDialog, SaveFileDialog


def alert(message, yes=False, no=False):
    if yes:
        dialog = TaskDialog("Plumbing Engine")
        dialog.MainInstruction = message
        dialog.CommonButtons = TaskDialogCommonButtons.Yes | TaskDialogCommonButtons.No
        dialog.DefaultButton = TaskDialogResult.No
        return dialog.Show() == TaskDialogResult.Yes
    TaskDialog.Show("Plumbing Engine", message)


def choose(options, message):
    dialog = TaskDialog("Plumbing Engine")
    dialog.MainInstruction = message
    dialog.CommonButtons = TaskDialogCommonButtons.Cancel
    for index, option in enumerate(options, 1):
        dialog.AddCommandLink(getattr(TaskDialogCommandLinkId, "CommandLink" + str(index)), option)
    result = dialog.Show()
    for index, option in enumerate(options, 1):
        if result == getattr(TaskDialogResult, "CommandLink" + str(index)):
            return option


def choose_project(options, title):
    form = Form()
    try:
        form.Text = title
        form.Width, form.Height = 480, 135
        box = ComboBox()
        box.DropDownStyle = ComboBoxStyle.DropDownList
        box.Left, box.Top, box.Width = 12, 10, 430
        for option in options:
            box.Items.Add(option)
        ok = Button()
        ok.Text, ok.Top, ok.Left = "OK", 45, 360
        ok.DialogResult = DialogResult.OK
        form.Controls.Add(box)
        form.Controls.Add(ok)
        form.AcceptButton = ok
        if form.ShowDialog() == DialogResult.OK:
            return box.SelectedItem
    finally:
        form.Dispose()


def ask_for_string(prompt, title):
    clr.AddReference("Microsoft.VisualBasic.Core")
    from Microsoft.VisualBasic import Interaction
    return Interaction.InputBox(prompt, title, "") or None


def json_file(title, filename=None):
    dialog = SaveFileDialog() if filename else OpenFileDialog()
    try:
        dialog.Title = title
        dialog.Filter = "JSON files (*.json)|*.json"
        if filename:
            dialog.FileName = filename
        if dialog.ShowDialog() == DialogResult.OK:
            return dialog.FileName
    finally:
        dialog.Dispose()
