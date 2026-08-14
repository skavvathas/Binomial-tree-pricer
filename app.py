"""Binomial Tree Pricer — a visual guide to risk-neutral valuation.

A Streamlit front-end over a Cox–Ross–Rubinstein (CRR) binomial lattice.
Run with:  streamlit run app.py
"""

from __future__ import annotations

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from derivkit import black_scholes, delta, gamma, vega, theta, cox_ross_rubinstein_binomial_tree

# --------------------------------------------------------------------------- #
# Palette — dark identity, mirrors the HTML prototype's dark theme
# --------------------------------------------------------------------------- #
INK = "#eef1f8"
MUTED = "#9aa4b8"
FAINT = "#6b7688"
LINE = "#263047"
SURFACE = "#151c2a"
GROUND = "#0d121d"
ACCENT = "#7d90f5"
UP = "#35c9b2"      # up move  (× u)
DOWN = "#f0768f"    # down move (× d)


# --------------------------------------------------------------------------- #
# Page setup
# --------------------------------------------------------------------------- #
st.set_page_config(page_title="Binomial Tree Pricer",
                   page_icon="🌲", layout="wide")

st.markdown(f"""
<style>
  .stApp {{ background: {GROUND}; }}
  #MainMenu, footer {{ visibility: hidden; }}
  .masthead {{
      display: flex; align-items: baseline; gap: 16px; flex-wrap: wrap;
      padding: 6px 0 4px;
  }}
  .masthead h1 {{
      font-family: "Iowan Old Style", "Palatino Linotype", Palatino, Georgia, serif;
      font-weight: 600; font-size: 30px; letter-spacing: -0.01em;
      color: {INK}; margin: 0;
  }}
  .masthead .tagline {{
      font-family: "Iowan Old Style", Palatino, Georgia, serif;
      font-style: italic; color: {MUTED}; font-size: 15px;
      border-left: 1px solid {LINE}; padding-left: 16px;
  }}
  .masthead .credit {{
      font-size: 12.5px; color: {FAINT};
      border-left: 1px solid {LINE}; padding-left: 16px;
  }}
  .masthead .credit code {{
      font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
      font-size: 12px; color: {ACCENT}; background: none; padding: 0;
  }}
  .masthead .credit a {{ color: {ACCENT}; text-decoration: none; }}
  .masthead .credit a:hover {{ text-decoration: underline; }}
  section[data-testid="stSidebar"] {{ background: {SURFACE}; border-right: 1px solid {LINE}; }}
  section[data-testid="stSidebar"] h2 {{
      font-size: 11px; text-transform: uppercase; letter-spacing: 0.13em;
      color: {FAINT}; font-weight: 600;
  }}
  div[data-testid="stMetric"] {{
      background: {SURFACE}; border: 1px solid {LINE};
      border-radius: 12px; padding: 14px 18px;
      box-shadow: 0 1px 2px rgba(0,0,0,.3), 0 10px 30px rgba(0,0,0,.35);
  }}
  div[data-testid="stMetricValue"] {{ font-variant-numeric: tabular-nums; }}
</style>

<div class="masthead">
  <h1>Binomial Tree Pricer</h1>
  <span class="tagline">A visual guide to risk-neutral valuation</span>
  <span class="credit">Pricing and Greeks computed with
    <a href="https://github.com/skavvathas/derivkit" target="_blank" rel="noopener"><code>derivkit</code></a>
  </span>
</div>
""", unsafe_allow_html=True)

# --------------------------------------------------------------------------- #
# Sidebar — parameters
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.markdown("## Parameters")
    S0 = st.number_input("Spot price  S₀", min_value=0.01, value=100.0, step=1.0)
    K = st.number_input("Strike  K", min_value=0.01, value=105.0, step=1.0)
    r = st.number_input("Risk-free rate  r", value=0.05, step=0.005, format="%.3f")
    sigma = st.number_input("Volatility  σ", min_value=0.0001, value=0.20,
                            step=0.01, format="%.3f")
    T = st.number_input("Maturity  T (years)", min_value=0.01, value=1.0, step=0.25)
    N = st.slider("Lattice steps  N", min_value=1, max_value=12, value=5)
    col_a, col_b = st.columns(2)
    with col_a:
        option_type = st.radio("Option type", ["call", "put"],
                               horizontal=False, format_func=str.capitalize)
    with col_b:
        style = st.radio("Exercise", ["european", "american"],
                         format_func=str.capitalize)

american = style == "american"

# derivkit raises when d < e^{rΔt} < u fails, so p could not be a probability
try:
    tree = cox_ross_rubinstein_binomial_tree(S0, K, T, r, sigma, N, option_type, style)
except ValueError as exc:
    st.error(f"{exc}  —  the lattice admits arbitrage for these parameters. "
             "Raise σ, lower r, or shorten T.")
    st.stop()

# p is not returned by the library; recover it from the factors it does return
p = (1.0 / tree["disc"] - tree["d"]) / (tree["u"] - tree["d"])

# --------------------------------------------------------------------------- #
# Result tiles
# --------------------------------------------------------------------------- #
bs = black_scholes(S0, K, T, r, sigma, option_type) if not american else None

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric(f"{style.capitalize()} {option_type}", f"${tree['price0']:.2f}",
          help="Present value of the option under risk-neutral pricing.")
c2.metric("Up factor  u", f"{tree['u']:.4f}")
c3.metric("Down factor  d", f"{tree['d']:.4f}")
c4.metric("Risk-neutral  p", f"{p:.4f}",
          help="Probability of an up-move in the risk-neutral measure.")
if bs is not None:
    delta_bs = tree["price0"] - bs
    c5.metric("Black–Scholes", f"${bs:.2f}", f"{delta_bs:+.3f} vs tree")
else:
    c5.metric("Exercise", "American", help="Early exercise allowed at every node.")

# --- Greeks (analytic Black–Scholes, via derivkit) ---------------------------
g_delta = delta(S0, K, T, r, sigma, option_type)
g_gamma = gamma(S0, K, T, r, sigma)            # same for call & put
g_vega = vega(S0, K, T, r, sigma)              # same for call & put
g_theta = theta(S0, K, T, r, sigma, option_type)

st.markdown(f"<div style='color:{FAINT};font-size:11px;text-transform:uppercase;"
            f"letter-spacing:.13em;font-weight:600;margin:6px 0 2px'>"
            f"Greeks · Black–Scholes ({option_type})</div>", unsafe_allow_html=True)
gk1, gk2, gk3, gk4 = st.columns(4)
gk1.metric("Delta  Δ", f"{g_delta:.4f}",
           help="∂V/∂S — option value change per $1 move in the spot. From derivkit.delta().")
gk2.metric("Gamma  Γ", f"{g_gamma:.4f}",
           help="∂²V/∂S² — how fast delta itself moves, per $1 in spot. From derivkit.gamma().")
gk3.metric("Vega  ν", f"{g_vega / 100:.4f}",
           help=f"Per 1% change in volatility. Library value {g_vega:.2f} is per 1.00 (100%) vol; "
                f"shown ÷100. From derivkit.vega().")
gk4.metric("Theta  Θ", f"{g_theta / 365:.4f}",
           help=f"Time decay per calendar day. Library value {g_theta:.2f} is per year; "
                f"shown ÷365. From derivkit.theta().")
if american:
    st.caption("Greeks are the analytic Black–Scholes (European) sensitivities — "
               "an approximation for the American price shown above.")

# --------------------------------------------------------------------------- #
# Lattice visualization
# --------------------------------------------------------------------------- #
def lattice_figure(tree, N, show_labels):
    fig = go.Figure()

    def xy(i, j):
        # x = step, y = net up-moves so the tree fans symmetrically
        # derivkit indexes j as the number of UP moves, so j rises with y
        return i, (2 * j - i)

    # edges
    for i in range(N):
        for j in range(i + 1):
            x0, y0 = xy(i, j)
            xu, yu = xy(i + 1, j + 1)  # up move increments j
            xd, yd = xy(i + 1, j)      # down move keeps j
            fig.add_trace(go.Scatter(x=[x0, xu], y=[y0, yu], mode="lines",
                                     line=dict(color=UP, width=1.5),
                                     opacity=0.5, hoverinfo="skip",
                                     showlegend=False))
            fig.add_trace(go.Scatter(x=[x0, xd], y=[y0, yd], mode="lines",
                                     line=dict(color=DOWN, width=1.5),
                                     opacity=0.5, hoverinfo="skip",
                                     showlegend=False))

    # nodes
    xs, ys, texts, hovers, colors = [], [], [], [], []
    for i in range(N + 1):
        for j in range(i + 1):
            x, y = xy(i, j)
            S = tree["price"][i][j]
            V = tree["value"][i][j]
            xs.append(x); ys.append(y)
            colors.append(ACCENT if i == 0 else SURFACE)
            texts.append(f"${S:.1f}<br>{V:.2f}" if show_labels else "")
            hovers.append(f"Step {i} · {j} up-move(s)<br>"
                          f"Underlying  ${S:.2f}<br>Option  ${V:.2f}")

    fig.add_trace(go.Scatter(
        x=xs, y=ys, mode="markers+text" if show_labels else "markers",
        marker=dict(size=13 if N <= 6 else 9, color=colors,
                    line=dict(color=ACCENT, width=1.4)),
        text=texts, textposition="middle right",
        textfont=dict(family="monospace", size=11, color=INK),
        hovertext=hovers, hoverinfo="text", showlegend=False))

    fig.update_layout(
        height=120 + N * 62,
        margin=dict(l=20, r=90, t=10, b=30),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(title="Step", tickmode="array",
                   tickvals=list(range(N + 1)),
                   ticktext=[f"t{i}" for i in range(N + 1)],
                   showgrid=False, zeroline=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        font=dict(color=MUTED),
    )
    return fig


st.markdown("")
head_l, head_r = st.columns([3, 2])
with head_l:
    st.markdown(f"#### Price lattice")
with head_r:
    st.markdown(
        f"<div style='text-align:right;color:{MUTED};font-size:13px;padding-top:10px'>"
        f"<span style='color:{UP}'>●</span> up move (× u) &nbsp;&nbsp;"
        f"<span style='color:{DOWN}'>●</span> down move (× d)</div>",
        unsafe_allow_html=True)

st.plotly_chart(lattice_figure(tree, N, show_labels=N <= 8),
                width="stretch", config={"displayModeBar": False})

st.caption("Each node shows the underlying price and, below it, the discounted "
           "option value. Hover any node for detail. Values propagate backward "
           "as the risk-neutral expectation discounted one step at a time.")


# --------------------------------------------------------------------------- #
# The mathematics
# --------------------------------------------------------------------------- #
st.divider()
st.markdown("#### The formulas")

math_l, math_r = st.columns(2, gap="large")

with math_l:
    st.markdown(f"<span style='color:{ACCENT};font-weight:600'>Binomial (Cox–Ross–Rubinstein)</span>",
                unsafe_allow_html=True)
    st.caption("Time step, up/down factors, and the risk-neutral probability")
    st.latex(r"\Delta t = \frac{T}{N}, \qquad "
             r"u = e^{\sigma\sqrt{\Delta t}}, \qquad "
             r"d = \frac{1}{u} = e^{-\sigma\sqrt{\Delta t}}")
    st.latex(r"p = \frac{e^{r\,\Delta t} - d}{u - d}")

    st.caption("Underlying and terminal payoff at node $j$ of step $i$ "
               "($j$ counts up-moves)")
    st.latex(r"S_{i,j} = S_0\, u^{\,j}\, d^{\,i-j}")
    st.latex(r"V_{N,j} = \max\!\big(S_{N,j}-K,\;0\big)\ \text{(call)},\quad "
             r"\max\!\big(K-S_{N,j},\;0\big)\ \text{(put)}")

    st.caption("Backward induction — discount the risk-neutral expectation one step")
    st.latex(r"V_{i,j} = e^{-r\,\Delta t}\big[\,p\,V_{i+1,j+1} + (1-p)\,V_{i+1,j}\,\big]")

    st.caption("American exercise — take the better of holding or exercising now")
    st.latex(r"V_{i,j} = \max\!\Big(\underbrace{e^{-r\Delta t}\big[pV_{i+1,j+1}+(1-p)V_{i+1,j}\big]}_{\text{continuation}},\ "
             r"\underbrace{\text{intrinsic}(S_{i,j})}_{\text{exercise}}\Big)")

with math_r:
    st.markdown(f"<span style='color:{ACCENT};font-weight:600'>Black–Scholes (continuous limit)</span>",
                unsafe_allow_html=True)
    st.caption("The binomial price converges to this as $N \\to \\infty$")
    st.latex(r"d_1 = \frac{\ln(S_0/K) + \left(r + \tfrac{1}{2}\sigma^2\right)T}{\sigma\sqrt{T}}")
    st.latex(r"d_2 = d_1 - \sigma\sqrt{T}")

    st.caption("Call and put values, with $N(\\cdot)$ the standard normal CDF")
    st.latex(r"C = S_0\,N(d_1) - K\,e^{-rT}\,N(d_2)")
    st.latex(r"P = K\,e^{-rT}\,N(-d_2) - S_0\,N(-d_1)")

    st.caption("Put–call parity ties the two together")
    st.latex(r"C - P = S_0 - K\,e^{-rT}")
