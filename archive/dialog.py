import wx
import pcbnew


class FormatPainterDialog(wx.Dialog):
    def __init__(self, parent, board, fmtp, source):
        super().__init__(parent, title="Format Painter", size=(360, 420))
        self.source = source


        source_available = bool(self.source["source"])


        self.lab = f"Source: {self.source['source'].GetReference() if source_available else 'None'}"

        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        # wx.MessageBox(str(self.source), "Format Painter", wx.OK | wx.ICON_INFORMATION)

        # Source
        self.pick_btn = wx.Button(panel, label="Pick Selected")
        self.source_label = wx.StaticText(panel, label=self.lab)

        hbox = wx.BoxSizer(wx.HORIZONTAL)
        hbox.Add(self.source_label, 0, wx.ALL, 5)
        hbox.Add(self.pick_btn, 0, wx.ALL, 5)

        vbox.Add(hbox, 0, wx.ALL, 5)

        # Options
        self.cb_pads = wx.CheckBox(panel, label="Pads")
        self.cb_text = wx.CheckBox(panel, label="Text")
        self.cb_graphics = wx.CheckBox(panel, label="Graphics")
        self.cb_fp = wx.CheckBox(panel, label="Footprint Properties")
        self.cb_rot = wx.CheckBox(panel, label="Rotation")
        self.cb_pos = wx.CheckBox(panel, label="Position")

        for cb in (self.cb_rot, self.cb_pos, self.cb_pads, self.cb_text, self.cb_graphics, self.cb_fp):
            cb.SetValue(True)
            vbox.Add(cb, 0, wx.ALL, 4)

        # Filter
        self.rb_selected = wx.RadioButton(panel, label="Selected only")
        self.rb_name = wx.RadioButton(panel, label="Same footprint name")
        self.rb_prefix = wx.RadioButton(
            panel, label="Same ref prefix", style=wx.RB_GROUP
        )
        self.rb_padcount = wx.RadioButton(panel, label="Same pad count")

        for rb in (self.rb_selected, self.rb_name, self.rb_prefix, self.rb_padcount):
            vbox.Add(rb, 0, wx.ALL, 4)

        # Buttons
        hbox = wx.BoxSizer(wx.HORIZONTAL)
        self.apply_btn = wx.Button(panel, label="Apply")
        self.close_btn = wx.Button(panel, label="Close")

        hbox.Add(self.apply_btn, 1, wx.EXPAND | wx.ALL, 5)
        hbox.Add(self.close_btn, 1, wx.EXPAND | wx.ALL, 5)

        vbox.Add(hbox, 0, wx.EXPAND)

        panel.SetSizer(vbox)

        for w in (self.cb_rot, self.cb_pos, self.cb_pads, self.cb_text, self.cb_graphics, self.cb_fp,
                  self.rb_selected, self.rb_name, self.rb_prefix, self.rb_padcount,):
            w.Enable(source_available)

        

        # Events
        self.pick_btn.Bind(wx.EVT_BUTTON, lambda e: self.on_pick(board))
        self.apply_btn.Bind(
            wx.EVT_BUTTON,
            lambda e: fmtp.on_apply(
                e,
                board,
                self.source,
                self.cb_rot.GetValue(),
                self.cb_pos.GetValue(),
                self.get_targets(board),
            ),
        )
        self.close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Destroy())

        self.source = source

    def get_targets(self, board):
        fps = board.GetFootprints()
        src = self.source["source"]
        return [target for target in fps if target != src]

    def on_pick(self, board):
        sel = [f for f in board.GetFootprints() if f.IsSelected()]

        if len(sel) != 1:
            wx.MessageBox("Select exactly one footprint", "Format Painter")
            return

        self.source = {"source_type": sel[0].Type(), "source": sel[0]}

        self.source_label.SetLabel(f"Source: {self.source['source'].GetReference()}")

        return self.source["source"].GetReference()
