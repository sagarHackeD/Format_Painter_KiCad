"A KiCAD action plugin to move all footprints to match the schematic positions"

import os
import pcbnew

from .dialog import FormatPainterDialog
from .plugin import FormatPainterPlugin


class FormatPainter(pcbnew.ActionPlugin):
    "main class of action plugin"

    def defaults(self):
        """Set the name, category and description of the plugin"""
        self.name = "Format Painter"
        self.category = "Layout Helper"
        self.description = "Format Painter"
        self.show_toolbar_button = True
        self.icon_file_name = os.path.join(os.path.dirname(__file__), "icon.png")

    # def get_selected_footprints(self, board):
    #     """Get the selected footprints from the board"""
    #     return [f for f in board.GetFootprints() if f.IsSelected()]

    source = {
        "source_type": None,
        "source": None,
    }

    def Run(self):
        """Run the plugin"""
        board = pcbnew.GetBoard()

        fmtp = FormatPainterPlugin(board)

        fmt = FormatPainterDialog(None, board, fmtp, self.source)
        fmt.ShowModal()
        self.source = fmt.source    # save the source for next time
        fmt.Destroy()

