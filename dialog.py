import wx
import pcbnew


class FormatPainterDialog(wx.Dialog):
    def __init__(self, parent, board, fmtp):
        super().__init__(parent, title="Format Painter", size=(360, 420))

        panel = wx.Panel(self)
        vbox = wx.BoxSizer(wx.VERTICAL)

        # Source
        self.pick_btn = wx.Button(panel, label="Pick Selected")
        self.source_lbl = wx.StaticText(panel, label="Source: None")

        vbox.Add(self.pick_btn, 0, wx.EXPAND | wx.ALL, 5)
        vbox.Add(self.source_lbl, 0, wx.ALL, 5)

        # Options
        self.cb_pads = wx.CheckBox(panel, label="Pads")
        self.cb_text = wx.CheckBox(panel, label="Text")
        self.cb_graphics = wx.CheckBox(panel, label="Graphics")
        self.cb_fp = wx.CheckBox(panel, label="Footprint Properties")
        self.cb_rot = wx.CheckBox(panel, label="Rotation")
        self.cb_pos = wx.CheckBox(panel, label="Position")

        for cb in (self.cb_pads, self.cb_text, self.cb_graphics,
                   self.cb_fp, self.cb_rot, self.cb_pos):
            cb.SetValue(True)
            vbox.Add(cb, 0, wx.ALL, 4)

        # Filter
        self.rb_selected = wx.RadioButton(panel, label="Selected only", style=wx.RB_GROUP)
        self.rb_name = wx.RadioButton(panel, label="Same footprint name")
        self.rb_prefix = wx.RadioButton(panel, label="Same ref prefix")
        self.rb_padcount = wx.RadioButton(panel, label="Same pad count")

        for rb in (self.rb_selected, self.rb_name, self.rb_prefix, self.rb_padcount):
            vbox.Add(rb, 0, wx.ALL, 4)

        # Buttons
        hbox = wx.BoxSizer(wx.HORIZONTAL)
        self.preview_btn = wx.Button(panel, label="Preview")
        self.apply_btn = wx.Button(panel, label="Apply")
        self.close_btn = wx.Button(panel, label="Close")

        hbox.Add(self.preview_btn, 1, wx.EXPAND | wx.ALL, 5)
        hbox.Add(self.apply_btn, 1, wx.EXPAND | wx.ALL, 5)
        hbox.Add(self.close_btn, 1, wx.EXPAND | wx.ALL, 5)

        vbox.Add(hbox, 0, wx.EXPAND)

        panel.SetSizer(vbox)

        # Events
        self.pick_btn.Bind(wx.EVT_BUTTON, lambda e: fmtp.on_pick(e, board, self.source_lbl))
        self.preview_btn.Bind(wx.EVT_BUTTON, lambda e: fmtp.on_preview(e))
        self.apply_btn.Bind(wx.EVT_BUTTON, lambda e: fmtp.on_apply(e, board))
        self.close_btn.Bind(wx.EVT_BUTTON, lambda e: self.Destroy())

        self.source = None

