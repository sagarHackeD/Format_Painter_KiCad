"""
Docstring for plugin
"""

import wx


class FormatPainterPlugin:
    def __init__(self):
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

    def get_targets(self, board, dialog=None):
        fps = board.GetFootprints()
        src = self.source
        out = []

        if not src:
            return out

        for fp in fps:
            if fp == src:
                continue

            if dialog and dialog.rb_selected.GetValue():
                if not fp.IsSelected():
                    continue

            if dialog and dialog.rb_name.GetValue():
                if fp.GetFPID().GetLibItemName() != src.GetFPID().GetLibItemName():
                    continue

            if dialog and dialog.rb_prefix.GetValue():
                if fp.GetReference()[0] != src.GetReference()[0]:
                    continue

            if dialog and dialog.rb_padcount.GetValue():
                if fp.GetPadCount() != src.GetPadCount():
                    continue

            out.append(fp)

        return out

    def on_preview(self, _event, board, dialog):
        if not self.source:
            wx.MessageBox("Pick a source first", "Format Painter")
            return

        targets = self.get_targets(board, dialog)
        wx.MessageBox(f"{len(targets)} footprints will be affected", "Preview")

    def on_apply(self, _event, _board, source, _cb_rot, _cb_pos, targets):
        if not self.source:
            wx.MessageBox("Pick a source first this should not happen", "Format Painter")
            return

        fmt_data = self.capture_format(source["source"])

        for target in targets:
            self.apply_format(fmt_data, target)

    def apply_format(self, fmt_data, target):
        if not fmt_data:
            return

        if "ref_size" in fmt_data and fmt_data["ref_size"]:
            target.Reference().SetTextSize(fmt_data["ref_size"])

        if "ref_thick" in fmt_data and fmt_data["ref_thick"]:
            target.Reference().SetTextThickness(fmt_data["ref_thick"])

        # if "ref_pos" in fmt_data and fmt_data["ref_pos"]:
        #     target.Reference().SetPosition(fmt_data["ref_pos"])

        if "ref_orient" in fmt_data and fmt_data["ref_orient"]:
            target.Reference().SetTextAngle(fmt_data["ref_orient"])

        if "knockout" in fmt_data and fmt_data["knockout"]:
            target.SetAttribute("Knockout", fmt_data["knockout"])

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
