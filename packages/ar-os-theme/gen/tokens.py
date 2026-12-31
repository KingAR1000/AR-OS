# SPDX-License-Identifier: GPL-3.0-or-later
"""Design tokens: the single source of truth for every colour and radius in AR OS.

Neutral greys and one blue. Colour is kept for what is active or needs attention.
"""

ACCENT = "#0B69E3"
RADIUS_WINDOW = 11
RADIUS_POPUP = 14
RADIUS_DOCK = 15  # Plasma's thinnest panel is twice this, so it also allows the 30 px menu bar

LIGHT = dict(
    name="ARLight", title="AR Light", dark=False,
    window="#F3F3F4", window_alt="#E9E9EB", view="#FFFFFF", view_alt="#F7F7F8",
    button="#FFFFFF", header="#EDEDEE", header_inactive="#F5F5F6",
    text="#1C1D20", text_dim="#66686E", accent=ACCENT, accent_text="#FFFFFF",
    link="#0B5FCC", visited="#7A4FA8", good="#1B7F45", warn="#B25B00", bad="#D0344B",
    tooltip="#FFFFFF", border="#000000", border_opacity=0.14,
)
DARK = dict(
    name="ARDark", title="AR Dark", dark=True,
    window="#212224", window_alt="#2A2B2E", view="#1A1B1D", view_alt="#1F2022",
    button="#323337", header="#2A2B2D", header_inactive="#232426",
    text="#F2F2F4", text_dim="#A3A5AB", accent="#2C7BEA", accent_text="#FFFFFF",
    link="#7DB4FF", visited="#C3A3E6", good="#4CC380", warn="#F2A54A", bad="#FF6B7E",
    tooltip="#2D2E31", border="#FFFFFF", border_opacity=0.13,
)


def rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def css(h):
    return ",".join(str(c) for c in rgb(h))
