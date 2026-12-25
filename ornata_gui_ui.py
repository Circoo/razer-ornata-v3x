#!/usr/bin/env python3
"""Unified UI drawing, widget, popup, status, and window-group management module."""

from ornata_gui_theme import (
    BASE_HEIGHT,
    COMPACT_FACTORS,
    COMPACT_TIER,
    MACROS_BASE_WIDTH,
    MAIN_BASE_WIDTH,
    UNIFORM_LAYOUT,
    SegmentedBar,
    apply_dynamic_scale_factor,
    apply_even_padding,
    apply_main_window_layout,
    apply_ui_scale_fonts,
    create_action_button,
    create_button_row,
    create_right_checkbox,
    create_section_frame,
    create_segmented_section,
    create_toggle_bar,
    create_warning_label,
    get_toggle_bar_font,
    get_uniform_layout,
    is_compact_mode,
    pack_section_control,
    pack_section_frame,
    populate_button_row,
    style_labelframe,
    style_push_button,
)
from ornata_gui_window_manager import (
    attach_dockable_window,
    attach_normal_resize_grip,
    bind_proportional_resize,
    bring_window_to_front,
    get_window_size,
    load_gui_window_state,
    save_gui_window_state,
    setup_uniform_window,
)
from ornata_gui_status import (
    register_status_root,
    set_status,
)


from ornata_gui_footer import apply_footer_layout, create_window_footer


def bring_app_group_to_front(root):
    """Raise all docked child windows and the main window together as one cohesive group."""
    if root is None:
        return
    try:
        if not root.winfo_exists():
            return
    except Exception:
        return
    for w in list(getattr(root, "_docked_children", [])):
        bring_window_to_front(w)
    bring_window_to_front(root)
from ornata_gui_utils import get_scaled_window_size
from ornata_gui_tooltips import GUIDES, attach_info_link, attach_section_guide, get_guide, show_uniform_info_popup
from ornata_gui_windows import (
    open_custom_effects_window,
    open_macros_window,
    present_main_window,
    reveal_child_window,
)
