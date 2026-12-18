# Shared UI theme, fonts, scaling, and window docking are centralized in ornata_gui_theme.py.
from ornata_gui_theme import *  # noqa: F401,F403
from ornata_gui_theme import (
    _apply_uniform_white_inputs,
    _is_low_res_display,
    _pick_ui_font_family,
    _scale_widget_tree_fonts,
    _style_and_scale_popup_editor,
)
