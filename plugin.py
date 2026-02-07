

import wx


class FormatPainterPlugin():

    def __init__(self,):
        self.source = None

    def GetSelectedFootprints(self,board):
        return [f for f in board.GetFootprints() if f.IsSelected()]


    def on_pick(self, event,board, source_lbl):
        sel = self.GetSelectedFootprints(board)

        if len(sel) != 1:
            wx.MessageBox("Select exactly one footprint", "Format Painter")
            return

        self.source = sel[0]
        source_lbl.SetLabel(
            f"Source: {self.source.GetReference()} ({self.source.GetFPID().GetLibItemName()})"
        )

    def get_targets(self,board):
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

    def on_apply(self, event,board):
        if not self.source:
            wx.MessageBox("Pick a source first")
            return

        # board = pcbnew.GetBoard()
        # board.SaveCopyInUndoList()

        fmt = capture_format(self.source, self)

        for fp in self.get_targets(board):
            apply_format(fmt, fp, self)
