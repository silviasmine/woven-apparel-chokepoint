import altair as alt
import pandas as pd
import streamlit as st

from styles import FONT_FAMILY, PALETTE, apply_styles

st.set_page_config(page_title="Woven Apparel Chokepoint Simulator", layout="wide")
apply_styles(st)

st.title("U.S. Woven Apparel Chokepoint Simulator (HS Chapter 62)")
st.caption(
    "Counterfactual stress test for both supplier concentration and maritime corridors. "
    "Swap `data/trade_flows.csv` with columns `partner,import_usd,primary_corridor,"
    "alt_corridor,extra_days_if_rerouted`."
)

# Load & normalize data
df = pd.read_csv("data/trade_flows.csv")
df["import_usd"] = pd.to_numeric(df["import_usd"], errors="coerce")
df = df.dropna(subset=["partner", "import_usd"]).copy()

if "primary_corridor" not in df.columns:
    df["primary_corridor"] = "Unspecified Corridor"
if "alt_corridor" not in df.columns:
    df["alt_corridor"] = "Direct Reroute"
if "extra_days_if_rerouted" not in df.columns:
    df["extra_days_if_rerouted"] = 0

df["primary_corridor"] = df["primary_corridor"].fillna("Unspecified Corridor").astype(str)
df["alt_corridor"] = df["alt_corridor"].fillna("Direct Reroute").astype(str)
df["extra_days_if_rerouted"] = (
    pd.to_numeric(df["extra_days_if_rerouted"], errors="coerce").fillna(0).astype(int)
)

# Sidebar controls
st.sidebar.header("Shock Scenario")
shock_mode = st.sidebar.radio(
    "Shock Type",
    ["Corridor Chokepoint", "Supplier Shock"],
    index=0,
)

corridors = sorted(df["primary_corridor"].unique().tolist())

if shock_mode == "Corridor Chokepoint":
    default_corridors = corridors[:1]
    selected_corridors = st.sidebar.multiselect(
        "Disrupted Corridors",
        corridors,
        default=default_corridors,
    )
    disrupted_mask = df["primary_corridor"].isin(selected_corridors)
    blocked_corridors = set(selected_corridors)
    shock_label = ", ".join(selected_corridors) if selected_corridors else "None Selected"
else:
    selected_partner = st.sidebar.selectbox("Disrupted Supplier", df["partner"].tolist())
    disrupted_mask = df["partner"] == selected_partner
    partner_corridor = df.loc[disrupted_mask, "primary_corridor"].iloc[0]
    block_partner_corridor = st.sidebar.checkbox(
        f"Also block reroutes into {partner_corridor}",
        value=False,
    )
    blocked_corridors = {partner_corridor} if block_partner_corridor else set()
    shock_label = selected_partner

cut_pct = st.sidebar.slider("Import Cut (%)", 0, 100, 50, step=5)
reroute_pct = st.sidebar.slider(
    "Partial Rerouting (%)",
    0,
    100,
    40,
    step=5,
    help="Share of lost imports absorbed proportionally by eligible suppliers on open corridors.",
)

# Sidebar footer (bottom-left)
st.sidebar.markdown(
    '<div class="sidebar-footer">by <a href="https://github.com/silviasmine" target="_blank">Silvia</a></div>',
    unsafe_allow_html=True,
)

# Baseline calculations
baseline_total = df["import_usd"].sum()
df["baseline_share"] = df["import_usd"] / baseline_total
baseline_hhi = (df["baseline_share"] ** 2).sum() * 10_000

# Shock + corridor-aware proportional rerouting
eligible_reroute_mask = (~disrupted_mask) & (~df["primary_corridor"].isin(blocked_corridors))
df["post_shock_usd"] = df["import_usd"].astype(float)

lost_by_partner = df.loc[disrupted_mask, "import_usd"].astype(float) * (cut_pct / 100.0)
lost_usd = lost_by_partner.sum()

eligible_baseline_total = df.loc[eligible_reroute_mask, "import_usd"].sum()
reroute_blocked_no_capacity = lost_usd > 0 and reroute_pct > 0 and eligible_baseline_total <= 0
rerouted_usd = 0.0 if reroute_blocked_no_capacity else lost_usd * (reroute_pct / 100.0)

df.loc[disrupted_mask, "post_shock_usd"] -= lost_by_partner

if eligible_baseline_total > 0 and rerouted_usd > 0:
    df.loc[eligible_reroute_mask, "post_shock_usd"] += (
        df.loc[eligible_reroute_mask, "import_usd"] / eligible_baseline_total
    ) * rerouted_usd

if shock_mode == "Corridor Chokepoint" and not selected_corridors:
    st.info("Select at least one corridor in the sidebar to simulate a multi-corridor closure.")
elif reroute_blocked_no_capacity:
    st.warning(
        "No eligible suppliers remain on open corridors to absorb rerouted volume; "
        "rerouted volume was set to $0.00B."
    )

post_total = df["post_shock_usd"].sum()
unrecovered_shortfall_pct = (1 - post_total / baseline_total) * 100 if baseline_total > 0 else 0.0

df["post_share_of_total"] = df["post_shock_usd"] / post_total if post_total > 0 else 0.0
post_hhi = (df["post_share_of_total"] ** 2).sum() * 10_000

# Volume-weighted transit delay across disrupted suppliers (proxy for reroute friction)
if lost_usd > 0 and rerouted_usd > 0:
    weighted_extra_days = (
        (lost_by_partner * df.loc[disrupted_mask, "extra_days_if_rerouted"]).sum() / lost_usd
    ) * (reroute_pct / 100.0)
else:
    weighted_extra_days = 0.0

exposed_share_pct = df.loc[disrupted_mask, "baseline_share"].sum() * 100

# Top KPI row
col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Exposed Share", f"{exposed_share_pct:.1f}%")
col2.metric("Baseline HHI", f"{baseline_hhi:,.0f}")
col3.metric(
    "Post-Shock HHI",
    f"{post_hhi:,.0f}",
    delta=f"{post_hhi - baseline_hhi:+,.0f}",
    delta_color="inverse",
)
col4.metric("Unrecovered Shortfall", f"{unrecovered_shortfall_pct:.1f}%")
col5.metric("Est. Transit Delay", f"+{weighted_extra_days:.1f} d")

# Chart heading outside the card, chart itself styled as a #F7F2EB rectangle
st.subheader(f"Market Share Comparison — {shock_label}")

long_df = df.melt(
    id_vars=["partner", "primary_corridor"],
    value_vars=["baseline_share", "post_share_of_total"],
    var_name="Scenario",
    value_name="Share",
)
long_df["Scenario"] = long_df["Scenario"].map(
    {
        "baseline_share": "Baseline Share",
        "post_share_of_total": "Post-Shock Share",
    }
)
long_df["Share_Pct"] = long_df["Share"] * 100

chart = (
    alt.Chart(long_df)
    .mark_bar()
    .encode(
        x=alt.X(
            "partner:N",
            sort=df["partner"].tolist(),
            title=None,
            axis=alt.Axis(
                labelAngle=-35,
                labelOverlap=False,
                labelLimit=180,
                labelPadding=6,
                labelColor=PALETTE["accent"],
            ),
        ),
        y=alt.Y(
            "Share_Pct:Q",
            title="Market Share (%)",
            axis=alt.Axis(labelColor=PALETTE["accent"], titleColor=PALETTE["accent"]),
        ),
        color=alt.Color(
            "Scenario:N",
            scale=alt.Scale(
                domain=["Baseline Share", "Post-Shock Share"],
                range=[PALETTE["chart_baseline"], PALETTE["chart_post_shock"]],
            ),
            legend=alt.Legend(title=None, orient="top", labelColor=PALETTE["accent"]),
        ),
        xOffset="Scenario:N",
        tooltip=[
            alt.Tooltip("partner:N", title="Partner"),
            alt.Tooltip("primary_corridor:N", title="Primary Corridor"),
            alt.Tooltip("Scenario:N", title="Scenario"),
            alt.Tooltip("Share_Pct:Q", title="Share (%)", format=".1f"),
        ],
    )
    .properties(
        width="container",
        height=450,
        autosize={"type": "fit-x", "contains": "padding"},
    )
    .configure_view(stroke=None, fill=PALETTE["bg_surface"])
    .configure(
        background=PALETTE["bg_surface"],
        font=FONT_FAMILY,
        axis=alt.AxisConfig(domainColor=PALETTE["border_soft"], tickColor=PALETTE["border_soft"]),
    )
)

st.altair_chart(chart, use_container_width=True)

# Clean fixed-width table with corridor routing context
st.subheader("Supplier & Corridor Breakdown")
status_col = [
    "Disrupted"
    if d
    else ("Blocked" if c in blocked_corridors else "Eligible Reroute")
    for d, c in zip(disrupted_mask, df["primary_corridor"])
]

table_df = pd.DataFrame(
    {
        "Partner": df["partner"],
        "Corridor": df["primary_corridor"],
        "Status": status_col,
        "Baseline ($B)": (df["import_usd"] / 1e9).map("${:,.2f}".format),
        "Post-Shock ($B)": (df["post_shock_usd"] / 1e9).map("${:,.2f}".format),
        "Share Change": ((df["post_share_of_total"] - df["baseline_share"]) * 100).map(
            "{:+.1f} pp".format
        ),
    }
)

rows_html = [
    "<tr>"
    f"<td>{row['Partner']}</td>"
    f"<td>{row['Corridor']}</td>"
    f"<td>{row['Status']}</td>"
    f"<td class='num'>{row['Baseline ($B)']}</td>"
    f"<td class='num'>{row['Post-Shock ($B)']}</td>"
    f"<td class='num'>{row['Share Change']}</td>"
    "</tr>"
    for _, row in table_df.iterrows()
]

table_html = (
    "<table class='fixed-trade-table'>"
    "<colgroup>"
    "<col style='width:18%'>"
    "<col style='width:24%'>"
    "<col style='width:16%'>"
    "<col style='width:14%'>"
    "<col style='width:14%'>"
    "<col style='width:14%'>"
    "</colgroup>"
    "<thead><tr>"
    "<th>Partner</th>"
    "<th>Corridor</th>"
    "<th>Status</th>"
    "<th class='num'>Baseline ($B)</th>"
    "<th class='num'>Post-Shock ($B)</th>"
    "<th class='num'>Share Change</th>"
    "</tr></thead>"
    f"<tbody>{''.join(rows_html)}</tbody>"
    "</table>"
)
st.markdown(table_html, unsafe_allow_html=True)
