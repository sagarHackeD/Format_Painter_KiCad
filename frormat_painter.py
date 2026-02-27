"""
Copy Footprint Properties Plugin for KiCad
This plugin copies properties from a source footprint to multiple target footprints.
"""

import pcbnew
import wx
import os
import re


class FormatPainterDialog(wx.Dialog):
    """Dialog for the copy footprint properties plugin"""

    def __init__(self, parent, board):
        super().__init__(parent, title="Copy Footprint Properties", size=(600, 500))

        self.board = board
        self.source_footprint = None
        self.target_footprints = []

        self.init_ui()
        self.load_footprints()
        self.Centre()

    def init_ui(self):
        panel = wx.Panel(self)
        main_sizer = wx.BoxSizer(wx.VERTICAL)

        # Source footprint selection
        source_box = wx.StaticBox(panel, label="Source Footprint")
        source_sizer = wx.StaticBoxSizer(source_box, wx.VERTICAL)

        self.source_combo = wx.ComboBox(panel, style=wx.CB_READONLY)
        source_sizer.Add(self.source_combo, 0, wx.EXPAND | wx.ALL, 5)

        # Properties to copy
        props_box = wx.StaticBox(panel, label="Properties to Copy")
        props_sizer = wx.StaticBoxSizer(props_box, wx.VERTICAL)

        self.copy_orientation = wx.CheckBox(panel, label="Orientation")
        self.copy_orientation.SetValue(False)
        props_sizer.Add(self.copy_orientation, 0, wx.ALL, 5)

        self.copy_layer = wx.CheckBox(panel, label="Layer")
        self.copy_layer.SetValue(False)
        props_sizer.Add(self.copy_layer, 0, wx.ALL, 5)

        self.copy_pad_props = wx.CheckBox(panel, label="Pad Properties (size, shape)")
        self.copy_pad_props.SetValue(False)
        props_sizer.Add(self.copy_pad_props, 0, wx.ALL, 5)

        self.copy_text_props = wx.CheckBox(
            panel, label="Text Properties (reference, value)"
        )
        self.copy_text_props.SetValue(False)
        props_sizer.Add(self.copy_text_props, 0, wx.ALL, 5)

        self.copy_3dmodels = wx.CheckBox(panel, label="3D Model References")
        self.copy_3dmodels.SetValue(False)
        props_sizer.Add(self.copy_3dmodels, 0, wx.ALL, 5)

        self.clear_3dmodels = wx.CheckBox(panel, label="Clear 3D Models on Target")
        self.clear_3dmodels.SetValue(False)
        props_sizer.Add(self.clear_3dmodels, 0, wx.ALL, 5)

        # Target selection
        target_box = wx.StaticBox(panel, label="Target Footprints")
        target_sizer = wx.StaticBoxSizer(target_box, wx.VERTICAL)

        # Filter
        filter_sizer = wx.BoxSizer(wx.HORIZONTAL)
        filter_label = wx.StaticText(panel, label="Filter:")
        self.filter_text = wx.TextCtrl(panel)
        self.filter_button = wx.Button(panel, label="Apply Filter")
        self.clear_filter_button = wx.Button(panel, label="Clear")

        filter_sizer.Add(filter_label, 0, wx.ALL | wx.CENTER, 5)
        filter_sizer.Add(self.filter_text, 1, wx.ALL | wx.EXPAND, 5)
        filter_sizer.Add(self.filter_button, 0, wx.ALL, 5)
        filter_sizer.Add(self.clear_filter_button, 0, wx.ALL, 5)

        target_sizer.Add(filter_sizer, 0, wx.EXPAND)

        # Target list
        self.target_list = wx.CheckListBox(panel, style=wx.LB_SORT)
        target_sizer.Add(self.target_list, 1, wx.EXPAND | wx.ALL, 5)

        # Selection buttons
        btn_sizer = wx.BoxSizer(wx.HORIZONTAL)
        select_all_btn = wx.Button(panel, label="Select All")
        select_none_btn = wx.Button(panel, label="Select None")
        select_similar_btn = wx.Button(panel, label="Select Similar")

        btn_sizer.Add(select_all_btn, 1, wx.ALL, 5)
        btn_sizer.Add(select_none_btn, 1, wx.ALL, 5)
        btn_sizer.Add(select_similar_btn, 1, wx.ALL, 5)

        target_sizer.Add(btn_sizer, 0, wx.EXPAND)

        # Main dialog buttons
        main_btn_sizer = wx.StdDialogButtonSizer()
        copy_btn = wx.Button(panel, wx.ID_OK, label="Copy Properties")
        copy_btn.SetDefault()
        cancel_btn = wx.Button(panel, wx.ID_CANCEL)

        main_btn_sizer.AddButton(copy_btn)
        main_btn_sizer.AddButton(cancel_btn)
        main_btn_sizer.Realize()

        # Add all sections to main sizer
        main_sizer.Add(source_sizer, 0, wx.EXPAND | wx.ALL, 5)
        main_sizer.Add(props_sizer, 0, wx.EXPAND | wx.ALL, 5)
        main_sizer.Add(target_sizer, 1, wx.EXPAND | wx.ALL, 5)
        main_sizer.Add(main_btn_sizer, 0, wx.ALIGN_RIGHT | wx.ALL, 5)

        panel.SetSizer(main_sizer)

        # Bind events
        self.source_combo.Bind(wx.EVT_COMBOBOX, self.on_source_selected)
        self.filter_button.Bind(wx.EVT_BUTTON, self.on_filter)
        self.clear_filter_button.Bind(wx.EVT_BUTTON, self.on_clear_filter)
        select_all_btn.Bind(wx.EVT_BUTTON, self.on_select_all)
        select_none_btn.Bind(wx.EVT_BUTTON, self.on_select_none)
        select_similar_btn.Bind(wx.EVT_BUTTON, self.on_select_similar)
        self.Bind(wx.EVT_BUTTON, self.on_copy, id=wx.ID_OK)

    def load_footprints(self):
        """Load all footprints from the board"""
        footprints = []
        for module in self.board.GetFootprints():
            ref = module.GetReference()
            value = module.GetValue()
            display = f"{ref} - {value} ({module.GetFPID().GetLibItemName()})"
            footprints.append((display, module))

        # Sort by reference
        footprints.sort(key=lambda x: x[0])

        # Populate source combo
        self.source_combo.Clear()
        self.footprint_map = {}
        for display, module in footprints:
            self.source_combo.Append(display)
            self.footprint_map[display] = module
            if module.IsSelected():
                self.source_combo.SetSelection(self.source_combo.GetCount() - 1)
                self.source_footprint = module

        # Populate target list
        self.all_footprints = footprints
        self.update_target_list()

    def update_target_list(self, filter_text=""):
        """Update the target list with optional filter"""
        self.target_list.Clear()

        for display, module in self.all_footprints:
            if not filter_text or re.search(filter_text, display, re.IGNORECASE):
                self.target_list.Append(display)

    def on_source_selected(self, event):
        """Handle source footprint selection"""
        selection = self.source_combo.GetSelection()
        if selection != wx.NOT_FOUND:
            display = self.source_combo.GetString(selection)
            self.source_footprint = self.footprint_map.get(display)

    def on_filter(self, event):
        """Apply filter to target list"""
        filter_text = self.filter_text.GetValue()
        self.update_target_list(filter_text)

    def on_clear_filter(self, event):
        """Clear filter and show all footprints"""
        self.filter_text.SetValue("")
        self.update_target_list()

    def on_select_all(self, event):
        """Select all items in target list"""
        for i in range(self.target_list.GetCount()):
            self.target_list.Check(i, True)

    def on_select_none(self, event):
        """Deselect all items in target list"""
        for i in range(self.target_list.GetCount()):
            self.target_list.Check(i, False)

    def on_select_similar(self, event):
        """Select footprints with similar reference pattern"""
        if not self.source_footprint:
            wx.MessageBox(
                "Please select a source footprint first",
                "No Source",
                wx.OK | wx.ICON_WARNING,
            )
            return

        # Get reference prefix (letters) from source
        source_ref = self.source_footprint.GetReference()
        prefix = re.match(r"^[A-Za-z]+", source_ref)
        if prefix:
            prefix = prefix.group()

            for i in range(self.target_list.GetCount()):
                display = self.target_list.GetString(i)
                if display.startswith(prefix):
                    self.target_list.Check(i, True)

    def get_selected_targets(self):
        """Get list of selected target footprints"""
        selected = []
        for i in range(self.target_list.GetCount()):
            if self.target_list.IsChecked(i):
                display = self.target_list.GetString(i)
                for d, module in self.all_footprints:
                    if d == display:
                        selected.append(module)
                        break
        return selected

    def on_copy(self, event):
        """Copy properties from source to targets"""
        if not self.source_footprint:
            wx.MessageBox(
                "Please select a source footprint", "No Source", wx.OK | wx.ICON_WARNING
            )
            return

        targets = self.get_selected_targets()
        if not targets:
            wx.MessageBox(
                "Please select at least one target footprint",
                "No Targets",
                wx.OK | wx.ICON_WARNING,
            )
            return

        # Perform the copy
        success = copy_properties(self.source_footprint, targets, self)

        if success:
            wx.MessageBox(
                f"Properties copied successfully to {len(targets)} footprint(s)",
                "Success",
                wx.OK | wx.ICON_INFORMATION,
            )
            self.EndModal(wx.ID_OK)
        else:
            wx.MessageBox("Error copying properties", "Error", wx.OK | wx.ICON_ERROR)


def copy_properties(source, targets, dialog):
    """Copy properties from source to target footprints"""
    try:
        # Get source properties
        # source_pos = source.GetPosition()
        source_orientation = source.GetOrientation()
        source_layer = source.GetLayer()

        for target in targets:

            # Copy orientation
            if dialog.copy_orientation.GetValue():
                target.SetOrientation(source_orientation)

            # Copy layer
            if dialog.copy_layer.GetValue():
                target.SetLayer(source_layer)

            # Copy pad properties
            if dialog.copy_pad_props.GetValue():
                copy_pad_properties(source, target)

            # Copy text properties
            if dialog.copy_text_props.GetValue():
                copy_text_properties(source, target)

            # Copy 3D models
            if dialog.copy_3dmodels.GetValue():
                copy_3d_models(source, target)

            # Clear 3D models
            if dialog.clear_3dmodels.GetValue():
                clear_3d_models(target)

        # Refresh the board
        pcbnew.Refresh()
        return True

    except Exception as e:
        wx.MessageBox(f"Error: {str(e)}", "Error", wx.OK | wx.ICON_ERROR)
        return False


def copy_pad_properties(source, target):
    """Copy pad properties from source to target footprint"""
    source_pads = {pad.GetNumber(): pad for pad in source.Pads()}

    for target_pad in target.Pads():
        pad_num = target_pad.GetNumber()
        if pad_num in source_pads:
            source_pad = source_pads[pad_num]

            # Copy pad shape properties
            target_pad.SetSize(source_pad.GetSize())
            target_pad.SetShape(source_pad.GetShape())
            target_pad.SetOffset(source_pad.GetOffset())
            target_pad.SetDrillSize(source_pad.GetDrillSize())
            target_pad.SetDrillShape(source_pad.GetDrillShape())

            # Copy pad type and layer set
            target_pad.SetAttribute(source_pad.GetAttribute())
            target_pad.SetLayerSet(source_pad.GetLayerSet())


def copy_text_properties(source, target):
    """Copy text properties from source to target footprint"""
    # Copy reference text
    source_ref = source.Reference()
    target_ref = target.Reference()

    source_ref_pos = source_ref.GetPosition()
    source_pos = source.GetPosition()
    offset = target.GetPosition() + (source_ref_pos - source_pos) # Calculate offset from footprint position to reference position
    target_ref.SetPosition(offset) # Set reference position relative to footprint position
    target_ref.SetTextSize(source_ref.GetTextSize())
    target_ref.SetTextThickness(source_ref.GetTextThickness())
    target_ref.SetItalic(source_ref.IsItalic())
    target_ref.SetBold(source_ref.IsBold())
    target_ref.SetVisible(source_ref.IsVisible())

    target_ref.SetIsKnockout(source_ref.IsKnockout())

    # # Copy value text
    source_value = source.Value()
    target_value = target.Value()

    # target_value.SetText(source_value.GetText())
    source_value_pos = source_value.GetPosition()
    source_pos = source.GetPosition()
    offset = target.GetPosition() + (source_value_pos - source_pos) # Calculate offset from footprint position to value position
    target_value.SetPosition(offset) # Set value position relative to footprint position
    target_value.SetTextSize(source_value.GetTextSize())
    target_value.SetTextThickness(source_value.GetTextThickness())
    target_value.SetItalic(source_value.IsItalic())
    target_value.SetBold(source_value.IsBold())
    target_value.SetVisible(source_value.IsVisible())
    target_value.SetIsKnockout(source_value.IsKnockout())


def copy_3d_models(source, target):
    """Copy 3D model references from source to target footprint"""
    # Clear existing 3D models
    # while target.Models().getCount() > 0:
    #     target.Models().pop_back()
    if source == target:
        return
    
    target.Models().clear()

    # Copy models from source
    # for model in source.Models():
    #     target.Models().push_back(model)
    for model in source.Models():
        target.Models().append(model)




def clear_3d_models(footprint):
    """Remove all 3D model references from a footprint"""
    footprint.Models().clear()


class FormatPainter(pcbnew.ActionPlugin):
    """Main plugin class"""

    def defaults(self):
        self.name = "Format Painter - Copy Footprint Properties"
        self.category = "Modify PCB"
        self.description = (
            "Copy properties from one footprint to other similar footprints"
        )
        self.show_toolbar_button = True
        self.icon_file_name = os.path.join(os.path.dirname(__file__), "icon.png")

    def Run(self):
        # Get the current board
        board = pcbnew.GetBoard()

        if board is None:
            wx.MessageBox("No board loaded", "Error", wx.OK | wx.ICON_ERROR)
            return

        # Check if there are footprints on the board
        if len(board.GetFootprints()) == 0:
            wx.MessageBox(
                "No footprints found on the board", "Error", wx.OK | wx.ICON_ERROR
            )
            return

        # Create and show the dialog
        dialog = FormatPainterDialog(None, board)
        dialog.ShowModal()
        dialog.Destroy()

