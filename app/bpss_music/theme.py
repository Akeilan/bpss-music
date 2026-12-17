"""Music Player's look (C3-08): a classic desktop music-player window — brushed-grey top bar, the status
display in the middle, the blue-grey source list, striped song lists — in a light and a dark
version. Every colour is set here so the desktop theme never shows through (X2-01).
The light version is Solarpunk Dream: warm cream where it was grey, the title bar warming toward
sunlight, the top bar sun-washed (gold fading to a pale wash of magenta). Polished classic (0.10): the
status display is a backlit amber panel in both versions, the play button wears the magenta, and in
the light version the source list is warm cream and a chosen row is a pale magenta wash (with a
magenta bar in the source list) rather than a solid bar. The dark version is moonlit (1.1): the
title bar runs from magenta into moonlight blue over a deep indigo top bar with a silver line, the
display glows a cool blue-white, the source list is dusky indigo and a chosen row a lavender wash."""

LIGHT = dict(
    accent="#b8187f", accent_dark="#8f1262", accent_fg="#ffffff",
    bg="#eee7d3", fg="#1e1e1e", dim="#5f5f5f", line="#c9bd98",
    top1="#f4eedc", top2="#d9cda8", top_fg="#262626", title="#b8187f", title_fg="#ffffff", title_hover="#d23c9c", title2="#d87165",
    topbar="linear-gradient(to right, #f6e3a8 0%, #eef0cf 55%, #f5dcea 100%)", topbar_line="#c98f22",
    winbtn="alpha(#b8187f, 0.45)", winbtn_hover="alpha(#b8187f, 0.75)",
    lcd1="#2e2617", lcd2="#1f190e", lcd_fg="#ffcf6b", lcd_dim="#d8a94a", lcd_line="#c98f22",
    lcd_trough="#4a3d22", lcd_fill="#ffcf6b",
    src="#f6efd9", src_fg="#2e261a", src_head="#9a7a2a", src_sel1="#d23c9c", src_sel2="#b0177a",
    src_pick="#f1d2e4", src_pick_fg="#7a0f52",
    list="#fffdf6", stripe="#faf4e4", list_fg="#2e261a", sel="#b8187f", sel_fg="#ffffff",
    pick="#f6dce9", pick_fg="#7a0f52",
    sel_dim="#efcde3", head1="#fdf9ee", head2="#f3ead0", head_fg="#8a6a1f",
    bottom1="#ebe3cb", bottom2="#d6caa6", btn1="#fdfaf1", btn2="#e8dfc4", btn_fg="#262626",
    btn_line="#a99b74", hover="#f7e8f2", entry="#ffffff", entry_fg="#1e1e1e",
    menu="#faf6ea", menu_fg="#1e1e1e", menu_hover="#b8187f", menu_hover_fg="#ffffff",
    browse="#ffffff", grid="#f7f2e4", tip="#fffbe6", tip_fg="#1e1e1e", scroll="#9c9c9c",
    star="#4a4a4a", star_off="#c4c4c4", badge="#a0708f", badge_fg="#ffffff", vis="#000000",
)
DARK = dict(
    accent="#e04aad", accent_dark="#b52a8a", accent_fg="#ffffff",
    bg="#22232f", fg="#ececec", dim="#a6a6a6", line="#3c4058",
    top1="#2a2c3a", top2="#1f2130", top_fg="#e6e8f2", title="#a8237d", title_fg="#ffffff", title_hover="#c43a95", title2="#5b6a9a",
    topbar="linear-gradient(to right, #2b3150 0%, #2a2d3c 55%, #3a2a3a 100%)", topbar_line="#9fb0d6",
    winbtn="alpha(#a8237d, 0.45)", winbtn_hover="alpha(#a8237d, 0.75)",
    lcd1="#141a2e", lcd2="#0d1120", lcd_fg="#d6e2ff", lcd_dim="#9fb0d6", lcd_line="#6f82b8",
    lcd_trough="#2a3352", lcd_fill="#c9d6f5",
    src="#232539", src_fg="#e6e8f2", src_head="#9fb0d6", src_sel1="#c43a95", src_sel2="#97206f",
    src_pick="#3e2f52", src_pick_fg="#f3d6ec",
    list="#1c1d26", stripe="#22232f", list_fg="#e6e8f2", sel="#a8237d", sel_fg="#ffffff",
    pick="#3e2f52", pick_fg="#f3d6ec",
    sel_dim="#4e2a44", head1="#2c2e3e", head2="#24263a", head_fg="#b9c6e6",
    bottom1="#2a2c3a", bottom2="#1f2130", btn1="#3a3d4c", btn2="#2c2f3e", btn_fg="#ececec",
    btn_line="#14151d", hover="#2f2a40", entry="#171821", entry_fg="#ececec",
    menu="#262838", menu_fg="#ececec", menu_hover="#a8237d", menu_hover_fg="#ffffff",
    browse="#1c1d26", grid="#1e1f2a", tip="#3a3a32", tip_fg="#f0f0e6", scroll="#6a6a6a",
    star="#e0e0e0", star_off="#5a5a5a", badge="#7d5872", badge_fg="#ffffff", vis="#000000",
)

FONT = '"Lucida Grande", "Segoe UI", "Noto Sans", "Open Sans", "Ubuntu", sans-serif'

CSS = """
.chord-video, .chord-video > * { background-color: #000; }
.chord-video-bar { background-color: rgba(20, 20, 20, 0.82); border-radius: 8px; padding: 4px 8px; color: #eee; }
.chord-own, .chord-own.background, .chord-dialog, .chord-dialog.background, .chord-dialog .dialog-vbox,
.chord-dialog notebook stack, .chord-dialog viewport, .chord-dialog box.chord-page {
  background-color: %(bg)s; background-image: none; color: %(fg)s; }
.chord-own, .chord-dialog, .chord-own menu, menubar.chord-menubar, tooltip, popover.chord-pop {
  font-family: %(font)s; font-size: 9pt; }
.chord-own label, .chord-dialog label { color: %(fg)s; }
.chord-own .dim-label, .chord-dialog .dim-label, .chord-dim { color: %(dim)s; }
.chord-own label:disabled, .chord-dialog label:disabled { color: %(dim)s; }
.chord-own separator, .chord-dialog separator { background-color: %(line)s; }
.chord-own .chord-video-bar label, .chord-video-bar label, .chord-own .chord-video-bar button label { color: #eee; }
.chord-video-bar button { color: #eee; }

/* menu bar and menus */
menubar.chord-menubar { background-color: %(top1)s; background-image: none; border-bottom: 1px solid %(line)s;
  padding: 0; box-shadow: none; }
menubar.chord-menubar > menuitem { padding: 3px 9px; color: %(top_fg)s; background-color: %(top1)s; background-image: none; }
menubar.chord-menubar > menuitem > label { color: %(top_fg)s; }
menubar.chord-menubar > menuitem:hover { background-color: %(menu_hover)s; }
/* only the menu bar's own label: a plain descendant rule also reached every item of the open
   menu (white on light grey, C8-38) */
menubar.chord-menubar > menuitem:hover > label { color: %(menu_hover_fg)s; }
.chord-own menu, menu.chord-menu, .chord-own .menu, .chord-own .context-menu, window.popup menu {
  background-color: %(menu)s; background-image: none; color: %(menu_fg)s; border: 1px solid %(line)s; padding: 3px 0; }
menu.chord-menu menuitem, .chord-own menu menuitem { padding: 4px 18px 4px 10px; color: %(menu_fg)s; }
menu.chord-menu menuitem label, .chord-own menu menuitem label, menu.chord-menu accelerator, .chord-own menu accelerator { color: %(menu_fg)s; }
menu.chord-menu accelerator, .chord-own menu accelerator { color: %(dim)s; }
menu.chord-menu menuitem:hover, .chord-own menu menuitem:hover { background-color: %(menu_hover)s; }
menu.chord-menu menuitem:hover label, .chord-own menu menuitem:hover label, menu.chord-menu menuitem:hover accelerator { color: %(menu_hover_fg)s; }
menu.chord-menu menuitem:disabled label, .chord-own menu menuitem:disabled label { color: %(dim)s; }
menu.chord-menu separator, .chord-own menu separator { background-color: %(line)s; margin: 3px 0; min-height: 1px; }
menu.chord-menu check, menu.chord-menu radio, .chord-own menu check, .chord-own menu radio {
  background-color: transparent; background-image: none; border: none; color: %(menu_fg)s; }
menu.chord-menu menuitem:hover check, menu.chord-menu menuitem:hover radio { color: %(menu_hover_fg)s; }
menu.chord-menu arrow { color: %(menu_fg)s; }

/* the top bar: transport, volume, status display, view buttons, search */
.chord-topbar { background-image: %(topbar)s; border-bottom: 2px solid %(topbar_line)s;
  padding: 6px 10px; }
.chord-topbar label { color: %(top_fg)s; }
button.chord-round { border-radius: 99px; min-width: 30px; min-height: 30px; padding: 2px;
  background-image: linear-gradient(to bottom, %(btn1)s, %(btn2)s); background-color: %(btn2)s; color: %(btn_fg)s;
  border: 1px solid %(btn_line)s; box-shadow: none; text-shadow: none; }
button.chord-round.big { min-width: 38px; min-height: 38px; background-image: none; background-color: %(accent)s;
  border-color: %(accent_dark)s; }
button.chord-round.big:hover { background-image: none; background-color: %(src_sel1)s; }
button.chord-round.big:active { background-image: none; background-color: %(accent_dark)s; }
button.chord-round.big image { color: %(accent_fg)s; }
button.chord-round:hover { background-image: linear-gradient(to bottom, %(btn1)s, %(btn1)s); }
button.chord-round:active { background-image: linear-gradient(to bottom, %(btn2)s, %(btn1)s); }
button.chord-round image, button.chord-flat image, button.chord-seg image { color: %(btn_fg)s; }
button.chord-seg { border-radius: 3px; padding: 2px 6px; min-height: 22px; min-width: 22px;
  background-image: linear-gradient(to bottom, %(btn1)s, %(btn2)s); background-color: %(btn2)s; color: %(btn_fg)s;
  border: 1px solid %(btn_line)s; box-shadow: none; text-shadow: none; }
button.chord-seg:checked, button.chord-seg.on { background-image: linear-gradient(to bottom, %(btn2)s, %(btn1)s);
  box-shadow: inset 0 1px 3px alpha(black, 0.35); }
button.chord-seg:checked image, button.chord-seg.on image { color: %(accent)s; }
button.chord-seg label { color: %(btn_fg)s; }
button.chord-flat { background: transparent; border: none; box-shadow: none; padding: 2px 4px; min-height: 20px; min-width: 20px; color: %(fg)s; }
button.chord-flat:hover { background-color: alpha(%(fg)s, 0.10); }
button.chord-flat label { color: %(fg)s; }
.chord-topbar scale trough, .chord-own scale trough { background-color: %(btn2)s; background-image: none; border: 1px solid %(btn_line)s;
  min-height: 4px; border-radius: 3px; }
.chord-topbar scale highlight, .chord-own scale highlight { background-color: %(accent)s; background-image: none; border: none; }
.chord-own scale slider { background-image: linear-gradient(to bottom, %(btn1)s, %(btn2)s); background-color: %(btn1)s;
  border: 1px solid %(btn_line)s; min-width: 13px; min-height: 13px; border-radius: 99px; margin: -6px; box-shadow: none; }
.chord-own scale marks, .chord-own scale value, .chord-own scale label { color: %(dim)s; }
.chord-lcd { background-image: linear-gradient(to bottom, %(lcd1)s, %(lcd2)s); background-color: %(lcd2)s;
  border: 1px solid %(lcd_line)s; border-radius: 5px; padding: 3px 10px; min-height: 46px;
  box-shadow: inset 0 1px 3px alpha(black, 0.55), inset 0 0 10px alpha(#ffb000, 0.12); }
.chord-lcd label { color: %(lcd_fg)s; font-family: "DejaVu Sans Mono", "Liberation Mono", monospace; }
.chord-lcd label.chord-lcd-sub, .chord-lcd label.chord-lcd-time { color: %(lcd_dim)s; font-size: 8.5pt; }
.chord-lcd label.chord-lcd-title { font-weight: bold; letter-spacing: 1px; }
.chord-lcd label.chord-lcd-logo { font-size: 14pt; font-weight: bold; color: %(lcd_dim)s; }
.chord-lcd scale trough { background-color: %(lcd_trough)s; border: none; min-height: 4px; border-radius: 2px; }
.chord-lcd scale highlight { background-color: %(lcd_fill)s; border: none; border-radius: 2px; }
.chord-lcd scale slider { background-image: none; background-color: %(lcd_fg)s; border: none; min-width: 7px; min-height: 9px;
  border-radius: 1px; margin: -3px; }
.chord-lcd button.chord-flat image { color: %(lcd_fg)s; }
.chord-own .chord-lcd button.chord-flat label { color: %(lcd_dim)s; }
.chord-lcd button.chord-flat:hover { background-color: alpha(%(lcd_fg)s, 0.12); }

/* entries everywhere */
.chord-own entry, .chord-dialog entry, .chord-own spinbutton, .chord-dialog spinbutton, .chord-own textview, .chord-own textview text,
.chord-dialog textview, .chord-dialog textview text, .chord-dialog spinbutton entry {
  background-color: %(entry)s; background-image: none; color: %(entry_fg)s; caret-color: %(entry_fg)s;
  border: 1px solid %(btn_line)s; box-shadow: none; text-shadow: none; }
.chord-own entry.chord-search { border-radius: 99px; padding: 0 8px; min-height: 22px; }
.chord-own entry image, .chord-dialog entry image { color: %(dim)s; }
.chord-own entry selection, .chord-dialog entry selection, .chord-own textview text selection, .chord-dialog textview text selection {
  background-color: %(accent)s; color: %(accent_fg)s; }
.chord-own entry:disabled, .chord-dialog entry:disabled { color: %(dim)s; }
.chord-dialog spinbutton button, .chord-own spinbutton button { background-color: %(btn1)s; background-image: none; color: %(btn_fg)s;
  border: none; border-left: 1px solid %(btn_line)s; box-shadow: none; }

/* source list */
.chord-source, .chord-source.view { background-color: %(src)s; color: %(src_fg)s; }
.chord-source.view:selected, .chord-source.view:selected:focus {
  background-image: linear-gradient(to right, %(accent)s 3px, %(src_pick)s 3px); background-color: %(src_pick)s; color: %(src_pick_fg)s; }
.chord-art-pane { background-color: %(src)s; border-top: 1px solid %(line)s; }
.chord-art-pane label { color: %(src_head)s; }

/* song lists, browser, grids */
.chord-own treeview.view, .chord-dialog treeview.view, popover.chord-pop treeview.view { background-color: %(list)s; color: %(list_fg)s; }
.chord-own treeview.view:selected, .chord-own treeview.view:selected:focus,
.chord-dialog treeview.view:selected, .chord-dialog treeview.view:selected:focus { background-color: %(pick)s; color: %(pick_fg)s; }
.chord-dialog treeview.view header button { background-image: none; background-color: %(head2)s; color: %(head_fg)s; border: none;
  border-bottom: 1px solid %(line)s; box-shadow: none; }
.chord-dialog treeview.view header button label { color: %(head_fg)s; }
.chord-own treeview.view.chord-source:selected { background-color: %(src_pick)s; color: %(src_pick_fg)s; }
.chord-own treeview.view header button { background-image: linear-gradient(to bottom, %(head1)s, %(head2)s);
  background-color: %(head2)s; color: %(head_fg)s; border: none; border-right: 1px solid %(line)s; border-bottom: 1px solid %(line)s;
  box-shadow: none; padding: 1px 6px; text-shadow: none; }
.chord-own treeview.view header button label { color: %(head_fg)s; }
.chord-own treeview.view header button arrow { color: %(head_fg)s; }
.chord-own treeview.view header button:hover { background-image: linear-gradient(to bottom, %(head1)s, %(head1)s); }
.chord-own treeview.view check, .chord-own treeview.view radio, .chord-own check, .chord-own radio, .chord-dialog check, .chord-dialog radio {
  background-color: %(entry)s; background-image: none; border: 1px solid %(btn_line)s; color: %(fg)s; border-radius: 2px; }
.chord-own treeview.view check:checked, .chord-own check:checked, .chord-dialog check:checked, .chord-own radio:checked, .chord-dialog radio:checked {
  background-color: %(accent)s; border-color: %(accent_dark)s; color: %(accent_fg)s; }
.chord-own checkbutton label, .chord-dialog checkbutton label, .chord-own radiobutton label, .chord-dialog radiobutton label { color: %(fg)s; }
.chord-own treeview.view.chord-browse:not(:selected) { background-color: %(browse)s; }
.chord-own iconview { background-color: %(grid)s; color: %(list_fg)s; }
.chord-own iconview:selected { background-color: %(sel)s; color: %(sel_fg)s; }
.chord-own .chord-browser { border-bottom: 1px solid %(line)s; }
.chord-own .chord-sectionbar { background-image: linear-gradient(to bottom, %(head1)s, %(head2)s); border-bottom: 1px solid %(line)s; padding: 3px 8px; }
.chord-own .chord-sectionbar label { color: %(head_fg)s; }
.chord-own .chord-heading { font-size: 13pt; font-weight: bold; color: %(fg)s; }
.chord-own .chord-card { background-color: %(list)s; border: 1px solid %(line)s; border-radius: 4px; padding: 6px; }
.chord-own .chord-card label { color: %(list_fg)s; }
.chord-own .chord-badge { background-color: %(badge)s; color: %(badge_fg)s; border-radius: 99px; padding: 0 6px; font-size: 8pt; font-weight: bold; }
.chord-own .chord-notes, .chord-own .chord-notes text { background-color: %(list)s; color: %(list_fg)s; }
.chord-own list, .chord-own list row, .chord-dialog list, .chord-dialog list row { background-color: %(list)s; color: %(list_fg)s; }
.chord-own list row:selected, .chord-dialog list row:selected { background-color: %(sel)s; color: %(sel_fg)s; }
.chord-own list row:selected label, .chord-dialog list row:selected label { color: %(sel_fg)s; }
.chord-own list row:hover:not(:selected) { background-color: %(hover)s; }
.chord-own flowbox, .chord-own flowboxchild { background-color: transparent; }
.chord-own flowboxchild:selected { background-color: %(sel_dim)s; }
.chord-own scrolledwindow, .chord-own viewport { background-color: transparent; border-color: %(line)s; }
.chord-own scrollbar, .chord-dialog scrollbar { background-color: transparent; border-color: transparent; }
.chord-own scrollbar slider, .chord-dialog scrollbar slider { background-color: %(scroll)s; border: none; min-width: 7px; min-height: 7px; }
.chord-own paned > separator { background-color: %(line)s; background-image: none; min-width: 1px; min-height: 1px; }

/* bottom bar */
.chord-bottombar { background-image: linear-gradient(to bottom, %(bottom1)s, %(bottom2)s); border-top: 1px solid %(line)s; padding: 3px 8px; }
.chord-bottombar label { color: %(top_fg)s; }

/* buttons in dialogs and panes */
.chord-dialog button:not(.chord-default):not(.chord-flat):not(.chord-seg):not(.chord-round),
.chord-own button.chord-button {
  background-image: linear-gradient(to bottom, %(btn1)s, %(btn2)s); background-color: %(btn2)s; color: %(btn_fg)s;
  border: 1px solid %(btn_line)s; box-shadow: none; text-shadow: none; border-radius: 4px; padding: 2px 12px; min-height: 22px; }
.chord-dialog button:not(.chord-default):not(.chord-flat):not(.chord-seg):not(.chord-round) label, .chord-own button.chord-button label { color: %(btn_fg)s; }
.chord-dialog button image, .chord-own button.chord-button image { color: %(btn_fg)s; }
button.chord-default, .chord-dialog button.suggested-action { background-image: linear-gradient(to bottom, %(src_sel1)s, %(src_sel2)s);
  background-color: %(accent)s; color: %(accent_fg)s; border: 1px solid %(accent_dark)s; border-radius: 4px; padding: 2px 14px; box-shadow: none; text-shadow: none; }
button.chord-default label, .chord-dialog button.suggested-action label { color: %(accent_fg)s; }
.chord-dialog button:disabled label, .chord-own button:disabled label { color: %(dim)s; }
.chord-own combobox button, .chord-dialog combobox button { background-image: linear-gradient(to bottom, %(btn1)s, %(btn2)s);
  background-color: %(btn2)s; color: %(btn_fg)s; border: 1px solid %(btn_line)s; box-shadow: none; text-shadow: none; padding: 1px 8px; }
.chord-own combobox button cellview, .chord-dialog combobox button cellview, .chord-own combobox button label, .chord-dialog combobox button label { color: %(btn_fg)s; }
.chord-own combobox arrow, .chord-dialog combobox arrow { color: %(btn_fg)s; }
.chord-dialog notebook, .chord-dialog notebook header { background-color: %(bg)s; border-color: %(line)s; }
.chord-dialog notebook tab { background-color: transparent; padding: 4px 12px; }
.chord-dialog notebook tab label { color: %(fg)s; }
.chord-dialog notebook tab:checked { box-shadow: inset 0 -2px %(accent)s; }
.chord-dialog frame > border, .chord-own frame > border { border-color: %(line)s; }
.chord-dialog headerbar, .chord-dialog .titlebar { background-color: %(title)s; background-image: none; color: %(title_fg)s; border-color: %(title)s; box-shadow: none; }
.chord-dialog headerbar label { color: %(title_fg)s; }
.chord-dialog .chord-art { background-color: %(list)s; border: 1px solid %(line)s; }
.chord-dialog .chord-eq-scale trough { background-color: %(btn2)s; border: 1px solid %(btn_line)s; min-width: 4px; }
.chord-dialog .chord-eq-scale highlight { background-color: %(accent)s; }
.chord-dialog scale slider { background-image: linear-gradient(to bottom, %(btn1)s, %(btn2)s); background-color: %(btn1)s;
  border: 1px solid %(btn_line)s; min-width: 13px; min-height: 13px; border-radius: 99px; margin: -6px; box-shadow: none; }
.chord-dialog scale marks, .chord-dialog scale value { color: %(dim)s; }
.chord-dialog scale trough { background-color: %(btn2)s; background-image: none; border: 1px solid %(btn_line)s; }
.chord-dialog scale highlight { background-color: %(accent)s; background-image: none; }

/* pop-ups and tooltips */
popover.chord-pop, popover.chord-pop.background { background-color: %(menu)s; background-image: none; color: %(menu_fg)s; border-color: %(line)s; }
popover.chord-pop > contents { background-color: %(menu)s; }
popover.chord-pop label { color: %(menu_fg)s; }
popover.chord-pop list, popover.chord-pop list row, popover.chord-pop treeview.view { background-color: %(menu)s; color: %(menu_fg)s; }
popover.chord-pop list row:selected { background-color: %(sel)s; }
popover.chord-pop button { background-image: none; background-color: transparent; color: %(menu_fg)s; border: 1px solid transparent; box-shadow: none; text-shadow: none; }
popover.chord-pop button label, popover.chord-pop button image { color: %(menu_fg)s; }
popover.chord-pop button:hover { background-color: %(hover)s; }
tooltip, tooltip.background { background-color: %(tip)s; color: %(tip_fg)s; border: 1px solid %(line)s; border-radius: 0; box-shadow: none; }
tooltip label { color: %(tip_fg)s; padding: 2px 3px; }
tooltip * { background-color: transparent; }

/* the title bar (the app's own, in the suite's way: the app's colour) */
headerbar.chord-titlebar { min-height: 30px; padding: 0 4px; border-radius: 0; }
headerbar.chord-titlebar label.title { font-weight: normal; }
headerbar.chord-titlebar button.titlebutton.close:hover { background-color: #e81123; }
.chord-own > .titlebar, .chord-own headerbar.titlebar, .chord-own > headerbar {
  background-image: linear-gradient(to right, %(title)s 0%%, %(title)s 45%%, %(title2)s 100%%); background-color: %(title)s; color: %(title_fg)s;
  border-color: %(title)s; box-shadow: none; }
.chord-own > .titlebar label, .chord-own headerbar.titlebar label, .chord-own headerbar label.title { color: %(title_fg)s; }
.chord-own headerbar button.titlebutton, .chord-own .titlebar button.titlebutton { background-image: none; background-color: %(winbtn)s;
  border: none; box-shadow: none; color: %(title_fg)s; border-radius: 6px; margin: 4px 1px;
  -gtk-icon-shadow: 0 1px 2px alpha(#000000, 0.35); }
.chord-own headerbar button.titlebutton:hover { background-color: %(winbtn_hover)s; }
.chord-own headerbar button.titlebutton image { color: %(title_fg)s; }
.chord-dialog > .titlebar, .chord-dialog headerbar.titlebar { background-image: none; background-color: %(title)s; color: %(title_fg)s; }
.chord-dialog headerbar.titlebar label, .chord-dialog headerbar button.titlebutton image { color: %(title_fg)s; }
.chord-dialog headerbar button.titlebutton { background-image: none; background-color: transparent; border: none; box-shadow: none; }
.chord-own > .titlebar:backdrop, .chord-own headerbar.titlebar:backdrop, .chord-dialog headerbar.titlebar:backdrop {
  background-image: none; background-color: %(title)s; color: alpha(%(title_fg)s, 0.8); }
.chord-mini { background-image: linear-gradient(to bottom, %(top1)s, %(top2)s); }
.chord-mini label { color: %(top_fg)s; }
.chord-vis, .chord-vis.background { background-color: %(vis)s; }
.chord-vis label { color: #e8e8e8; }
.chord-banner { background-color: %(sel_dim)s; padding: 4px 10px; border-bottom: 1px solid %(line)s; }
.chord-banner label { color: %(fg)s; }
"""


def css(dark):
    p = dict(DARK if dark else LIGHT)
    p["font"] = FONT
    return CSS % p


def colours(dark):
    return DARK if dark else LIGHT
