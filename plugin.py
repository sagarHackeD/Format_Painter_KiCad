"""
Docstring for plugin
"""

import wx


class FormatPainterPlugin:
    def __init__(self, board):
        self.source = None
        # self.source = self.get_source(board)

    def GetSelectedFootprints(self, board):
        return [f for f in board.GetFootprints() if f.IsSelected()]

    def get_source(self, board):
        sel = self.GetSelectedFootprints(board)

        if len(sel) != 1:
            wx.MessageBox("Select exactly one footprint", "Format Painter")
            return

        self.source = sel[0]

        return self.source.GetReference()

    def get_targets(self, board):
        fps = board.GetFootprints()
        src = self.source
        out = []

        for fp in fps:
            if fp == src:
                continue

            if self.rb_selected.GetValue():
                if not fp.IsSelected():
                    continue

            if self.rb_name.GetValue():
                if fp.GetFPID().GetLibItemName() != src.GetFPID().GetLibItemName():
                    continue

            if self.rb_prefix.GetValue():
                if fp.GetReference()[0] != src.GetReference()[0]:
                    continue

            if self.rb_padcount.GetValue():
                if fp.GetPadCount() != src.GetPadCount():
                    continue

            out.append(fp)

        return out

    def on_preview(self, event):
        if not self.source:
            wx.MessageBox("Pick a source first")
            return

        targets = self.get_targets()
        wx.MessageBox(f"{len(targets)} footprints will be affected", "Preview")

    def on_apply(self, event, board, source, cb_rot, cb_pos, targets):
        if not self.source:
            wx.MessageBox("Pick a source first this should not happen")
            return

        format = self.capture_format(source["source"])

        for target in targets:
            self.apply_format(format, target)

    def apply_format(self, format, target):
        if not format:
            return

        if "ref_size" in format and format["ref_size"]:
            target.Reference().SetTextSize(format["ref_size"])

        if "ref_thick" in format and format["ref_thick"]:
            target.Reference().SetTextThickness(format["ref_thick"])

        # if "ref_pos" in format and format["ref_pos"]:
        #     target.Reference().SetPosition(format["ref_pos"])

        if "ref_orient" in format and format["ref_orient"]:
            target.Reference().SetTextAngle(format["ref_orient"])

        if "knockout" in format and format["knockout"]:
            target.SetAttribute("Knockout", format["knockout"])

    def capture_format(self, source):

        data = {
            "ref": source.GetReference() if source.GetReference() else None,
            "ref_size": source.Reference().GetTextSize()
            if source.Reference()
            else None,
            "ref_thick": source.Reference().GetTextThickness()
            if source.Reference()
            else None,
            "ref_pos": source.Reference().GetPosition() if source.Reference() else None,
            "ref_orient": source.Reference().GetTextAngle()
            if source.Reference()
            else None,
            "knockout": source.GetAttribute("Knockout")
            if source.GetAttribute("Knockout")
            else None,
        }

        return data
