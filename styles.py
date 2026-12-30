"""
Centralized design tokens for the Chokepoint Simulator.
Edit values here to customize colors, fonts, or chart styling later.
"""

FONT_FAMILY = "'Lora', Georgia, serif"
SIDEBAR_WIDTH = "320px"

PALETTE = {
    "bg_main": "#FFF9F0",          # Main canvas (replaces white)
    "bg_surface": "#F7F2EB",       # Sidebar, chart box, table header (replaces light gray)
    "accent": "#081F5C",           # Primary navy (replaces bright red + inline code green)
    "border_soft": "#E5DDD0",      # Subtle dividers
    "chart_baseline": "#D0E3FF",   # Light blue bar
    "chart_post_shock": "#7096D1", # Darker blue bar
    "delta_better": "#2E7D32",     # Lower HHI (safer)
    "delta_worse": "#B23A48",      # Higher HHI (riskier)
}

CUSTOM_CSS = f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Lora:ital,wght@0,400;0,500;0,600;0,700;1,400&display=swap');

    /* Sharp corners across the app */
    *, *::before, *::after {{
        border-radius: 0px !important;
        box-sizing: border-box;
    }}

    /* Lora throughout text, headings, metrics, and inputs */
    html, body, .stApp, .stMarkdown, .stText, p, label,
    h1, h2, h3, h4, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {{
        font-family: {FONT_FAMILY} !important;
    }}

    /* Preserve Streamlit icon fonts so ligatures render as icons */
    [data-testid="stIconMaterial"],
    .material-symbols-rounded,
    .material-symbols-outlined {{
        font-family: "Material Symbols Rounded", "Material Icons" !important;
    }}

    /* Main background */
    .stApp, [data-testid="stAppViewContainer"] {{
        background-color: {PALETTE["bg_main"]} !important;
        color: {PALETTE["accent"]} !important;
    }}

    /* Hide floating toolbars & Vega/Altair action menus */
    [data-testid="stElementToolbar"],
    .stElementToolbar,
    div[data-testid="stDecoration"],
    details[data-testid="stVegaLiteChart"] summary,
    [data-testid="stVegaLiteChart"] .vega-embed summary,
    .vega-actions {{
        display: none !important;
    }}

    /* Keep sidebar permanently open (hide collapse/expand buttons & drag handle) */
    [data-testid="stSidebarCollapseButton"],
    [data-testid="collapsedControl"],
    [data-testid="stSidebarResizeHandle"],
    section[data-testid="stSidebar"] > div:last-child[role="separator"] {{
        display: none !important;
    }}

    /* Sidebar: fixed width, #F7F2EB surface, unclipped controls */
    section[data-testid="stSidebar"] {{
        transform: none !important;
        visibility: visible !important;
        width: {SIDEBAR_WIDTH} !important;
        min-width: {SIDEBAR_WIDTH} !important;
        max-width: {SIDEBAR_WIDTH} !important;
        background-color: {PALETTE["bg_surface"]} !important;
        border-right: 1px solid {PALETTE["border_soft"]} !important;
    }}
    section[data-testid="stSidebar"] > div,
    [data-testid="stSidebarContent"] {{
        width: 100% !important;
        min-width: 100% !important;
        max-width: 100% !important;
        background-color: {PALETTE["bg_surface"]} !important;
        color: {PALETTE["accent"]} !important;
        overflow-x: hidden !important;
    }}
    [data-testid="stSidebarUserContent"] {{
        width: 100% !important;
        padding-bottom: 4.5rem !important;
    }}

    /* Pin author credit to very bottom-left of the sidebar */
    .sidebar-footer {{
        position: fixed;
        bottom: 1rem;
        left: 1.5rem;
        width: calc({SIDEBAR_WIDTH} - 3rem);
        text-align: left;
        font-family: {FONT_FAMILY} !important;
        font-size: 0.82rem;
        color: {PALETTE["accent"]};
        opacity: 0.88;
        pointer-events: auto;
    }}
    .sidebar-footer a {{
        color: {PALETTE["accent"]} !important;
        font-weight: 700;
        text-decoration: underline;
        text-underline-offset: 3px;
    }}
    .sidebar-footer a:hover {{
        opacity: 0.7;
    }}

    /* Inline code (file names in backticks) — overrides green */
    code {{
        font-family: {FONT_FAMILY} !important;
        color: {PALETTE["accent"]} !important;
        background-color: {PALETTE["bg_surface"]} !important;
        border: 1px solid {PALETTE["border_soft"]} !important;
        padding: 0.1rem 0.35rem;
    }}

    /* Selectbox & inputs: sharp edges + soft border */
    [data-baseweb="select"] > div,
    input, textarea {{
        border-color: {PALETTE["border_soft"]} !important;
    }}

    /* Sliders: track, active fill, and thumb/knob in navy (overrides red) */
    [data-testid="stSlider"] [data-baseweb="slider"] > div > div {{
        background-color: {PALETTE["border_soft"]} !important;
    }}
    [data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {{
        background-color: {PALETTE["accent"]} !important;
        border-color: {PALETTE["accent"]} !important;
        box-shadow: 0 0 0 2px {PALETTE["bg_surface"]} !important;
    }}
    [data-testid="stSlider"] div[data-testid="stTickBar"] + div > div > div {{
        background-color: {PALETTE["accent"]} !important;
    }}
    div[data-baseweb="slider"] div[style*="background-color: rgb(255, 75, 75)"],
    div[data-baseweb="slider"] div[style*="background: rgb(255, 75, 75)"] {{
        background-color: {PALETTE["accent"]} !important;
    }}

    /* Chart container: sharp #F7F2EB rectangle without clipping right edge */
    [data-testid="stVegaLiteChart"] {{
        width: 100% !important;
        background-color: {PALETTE["bg_surface"]} !important;
        border: 1px solid {PALETTE["border_soft"]} !important;
        padding: 1rem 1.15rem 0.75rem 1.15rem;
        margin-bottom: 1.25rem;
    }}
    [data-testid="stVegaLiteChart"] .marks,
    [data-testid="stVegaLiteChart"] svg {{
        max-width: 100% !important;
        height: auto;
    }}

    /* Clean fixed-width HTML table (non-resizable) */
    .fixed-trade-table {{
        width: 100%;
        border-collapse: collapse;
        table-layout: fixed;
        background-color: {PALETTE["bg_main"]};
        color: {PALETTE["accent"]};
        font-family: {FONT_FAMILY};
        font-size: 0.92rem;
    }}
    .fixed-trade-table th {{
        background-color: {PALETTE["bg_surface"]};
        color: {PALETTE["accent"]};
        text-align: left;
        padding: 0.65rem 0.75rem;
        border-bottom: 2px solid {PALETTE["accent"]};
        font-weight: 600;
    }}
    .fixed-trade-table td {{
        padding: 0.55rem 0.75rem;
        border-bottom: 1px solid {PALETTE["border_soft"]};
    }}
    .fixed-trade-table th.num,
    .fixed-trade-table td.num {{
        text-align: right;
    }}
    .fixed-trade-table tr:hover td {{
        background-color: {PALETTE["bg_surface"]};
    }}
</style>
"""


def apply_styles(st_module) -> None:
    """Inject custom CSS into the Streamlit app."""
    st_module.markdown(CUSTOM_CSS, unsafe_allow_html=True)
