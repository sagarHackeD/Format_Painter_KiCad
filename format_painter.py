"A KiCAD action plugin to move all footprints to match the schematic positions"

import os
from .format_painter_plugin_code import FormatPainterPlugin
import pcbnew

from .format_painter_dialog import FormatPainterDialog




class FormatPainter(pcbnew.ActionPlugin):
    "main class of action plugin"

    def defaults(self):
        """Set the name, category and description of the plugin"""
        self.name = "Format Painter"
        self.category = "Layout Helper"
        self.description = "Format Painter"
        self.show_toolbar_button = True
        self.icon_file_name = os.path.join(os.path.dirname(__file__), "icon.png")

    def get_selected_footprints(self, board):
        """Get the selected footprints from the board"""
        return [f for f in board.GetFootprints() if f.IsSelected()]

    def Run(self):
        """Run the plugin"""
        # Get the current board
        board = pcbnew.GetBoard()

        #select master footprint
        #read master footprint values and field names
        #for each selected footprint, copy values and field names from master footprint

        fmtp = FormatPainterPlugin()


        fmt = FormatPainterDialog(None, board, fmtp)
        fmt.ShowModal()

        