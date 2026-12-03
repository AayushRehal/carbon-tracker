import time
import math
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go

# ══════════════════════════════════════════════════════════════
# PAGE CONFIG
# ══════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="CARBON-X | Live Emission Monitor",
    page_icon="⚛️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ══════════════════════════════════════════════════════════════
# FUTURISTIC GLOBAL CSS
# ══════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;600;800&family=Share+Tech+Mono&family=Inter:wght@300;400;600&display=swap');

/* ── Root ── */
html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
    background: #020408 !important;
    color: #c8d8e8 !important;
}
.stApp { background: #020408 !important; }

/* ── Hide default streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding: 1rem 2rem 2rem 2rem !important; max-width: 1400px !important; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 4px; }
::-webkit-scrollbar-track { background: #0a0e14; }
::-webkit-scrollbar-thumb { background: #00ff88; border-radius: 2px; }

/* ── HUD Header ── */
.hud-header {
    text-align: center;
    padding: 2rem 0 1rem 0;
    position: relative;
}
.hud-title {
    font-family: 'Orbitron', monospace;
    font-size: 3rem;
    font-weight: 800;
    letter-spacing: 0.15em;
    background: linear-gradient(90deg, #00ff88, #00d4ff, #7c3aed);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    text-shadow: none;
    margin: 0;
    line-height: 1.1;
}
.hud-sub {
    font-family: 'Share Tech Mono', monospace;
    color: #4a7a6a;
    font-size: 0.85rem;
    letter-spacing: 0.25em;
    margin-top: 0.4rem;
    text-transform: uppercase;
}
.hud-line {
    height: 1px;
    background: linear-gradient(90deg, transparent, #00ff88, #00d4ff, transparent);
    margin: 1rem auto;
    max-width: 600px;
}

/* ── Scan-line overlay ── */
.scanlines {
    position: fixed; top: 0; left: 0; width: 100%; height: 100%;
    background: repeating-linear-gradient(
        0deg, transparent, transparent 2px,
        rgba(0,255,136,0.015) 2px, rgba(0,255,136,0.015) 4px
    );
    pointer-events: none; z-index: 9999;
}

/* ── Device Badge ── */
.device-badge {
    display: inline-flex; align-items: center; gap: 0.6rem;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.9rem; letter-spacing: 0.08em;
    padding: 0.45rem 1.4rem;
    border-radius: 4px;
    border: 1px solid;
    position: relative; overflow: hidden;
}
.device-badge::before {
    content: ''; position: absolute;
    top: 0; left: -100%; width: 100%; height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.05), transparent);
    animation: shimmer 3s infinite;
}
@keyframes shimmer { 100% { left: 100%; } }

/* ── Metric Cards (HUD Panels) ── */
.hud-card {
    background: linear-gradient(135deg, #060d14 0%, #0a1520 100%);
    border: 1px solid rgba(0,255,136,0.2);
    border-radius: 8px;
    padding: 1.4rem 1.2rem;
    position: relative;
    overflow: hidden;
    text-align: center;
    clip-path: polygon(0 0, calc(100% - 12px) 0, 100% 12px, 100% 100%, 12px 100%, 0 calc(100% - 12px));
}
.hud-card::before {
    content: ''; position: absolute;
    top: 0; left: 0; right: 0; height: 1px;
    background: linear-gradient(90deg, transparent, #00ff88, transparent);
}
.hud-card::after {
    content: ''; position: absolute;
    top: 0; left: 0; bottom: 0; width: 1px;
    background: linear-gradient(180deg, #00ff88, transparent);
}
.hud-card-icon { font-size: 1.5rem; margin-bottom: 0.4rem; }
.hud-card-value {
    font-family: 'Orbitron', monospace;
    font-size: 1.5rem;
    font-weight: 700;
    color: #00ff88;
    line-height: 1;
    margin: 0.3rem 0;
    text-shadow: 0 0 20px rgba(0,255,136,0.5);
}
.hud-card-label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.72rem;
    color: #4a7a6a;
    letter-spacing: 0.12em;
    text-transform: uppercase;
}
.hud-card-accent { color: #00d4ff; }
.hud-card-warn   { color: #ff6b35; text-shadow: 0 0 20px rgba(255,107,53,0.5); }
.hud-card-purple { color: #a78bfa; text-shadow: 0 0 20px rgba(167,139,250,0.5); }

/* ── Status Bar ── */
.status-bar {
    display: flex; justify-content: space-between; align-items: center;
    background: #060d14;
    border: 1px solid rgba(0,212,255,0.15);
    border-radius: 4px;
    padding: 0.5rem 1.2rem;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.75rem;
    color: #4a7a6a;
    letter-spacing: 0.1em;
    margin-bottom: 1rem;
}
.status-dot {
    display: inline-block; width: 7px; height: 7px;
    border-radius: 50%; background: #00ff88;
    box-shadow: 0 0 8px #00ff88;
    animation: pulse 2s infinite;
    margin-right: 0.5rem;
}
@keyframes pulse {
    0%, 100% { opacity: 1; transform: scale(1); }
    50%       { opacity: 0.6; transform: scale(0.85); }
}

/* ── Section Headers ── */
.section-header {
    font-family: 'Orbitron', monospace;
    font-size: 0.85rem;
    font-weight: 600;
    color: #00d4ff;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    border-left: 3px solid #00d4ff;
    padding-left: 0.8rem;
    margin: 1.5rem 0 1rem 0;
}

/* ── Consequence Cards ── */
.cons-card {
    background: #060d14;
    border: 1px solid rgba(0,212,255,0.15);
    border-radius: 6px;
    padding: 1.2rem;
    text-align: center;
    clip-path: polygon(0 0, calc(100% - 10px) 0, 100% 10px, 100% 100%, 0 100%);
}
.cons-value {
    font-family: 'Orbitron', monospace;
    font-size: 1.4rem;
    font-weight: 700;
    margin: 0.3rem 0;
}
.cons-label {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.72rem;
    color: #4a7a6a;
    letter-spacing: 0.1em;
    text-transform: uppercase;
}

/* ── CO₂ Level Gauge ── */
.gauge-wrap {
    background: #060d14;
    border: 1px solid rgba(0,255,136,0.15);
    border-radius: 8px;
    padding: 1rem;
}

/* ── Tips Panel ── */
.tip-item {
    display: flex; gap: 0.8rem; align-items: flex-start;
    background: #060d14;
    border: 1px solid rgba(0,255,136,0.08);
    border-radius: 6px;
    padding: 0.8rem 1rem;
    margin-bottom: 0.5rem;
    font-size: 0.88rem;
    line-height: 1.5;
}
.tip-icon { font-size: 1.1rem; margin-top: 0.05rem; flex-shrink: 0; }
.tip-text { color: #94a3b8; }
.tip-text strong { color: #c8d8e8; }

/* ── Eco Score Ring ── */
.score-ring-wrap { text-align: center; padding: 0.5rem; }
.score-label {
    font-family: 'Orbitron', monospace;
    font-size: 0.75rem;
    color: #4a7a6a;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    margin-top: 0.4rem;
}

/* ── Progress Bar ── */
.prog-wrap { margin: 0.4rem 0; }
.prog-label {
    display: flex; justify-content: space-between;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.72rem; color: #4a7a6a;
    margin-bottom: 0.2rem;
}
.prog-track {
    height: 5px; background: #0d1a1f; border-radius: 2px; overflow: hidden;
}
.prog-fill {
    height: 100%; border-radius: 2px;
    background: linear-gradient(90deg, #00ff88, #00d4ff);
    transition: width 1s ease;
}

/* ── Divider ── */
.hud-divider {
    height: 1px;
    background: linear-gradient(90deg, transparent, rgba(0,255,136,0.2), transparent);
    margin: 1.5rem 0;
}

/* ── Footer ── */
.hud-footer {
    text-align: center;
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.72rem;
    color: #2a4a3a;
    letter-spacing: 0.08em;
    border-top: 1px solid rgba(0,255,136,0.08);
    padding-top: 1rem;
    margin-top: 2rem;
}

/* ── Streamlit overrides ── */
div[data-testid="stMetric"] { background: transparent !important; }
div[data-testid="stExpander"] {
    background: #060d14 !important;
    border: 1px solid rgba(0,212,255,0.15) !important;
    border-radius: 6px !important;
}
</style>
<div class="scanlines"></div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# DEVICE DETECTION
# ── Device detection via st.components bi-directional value passing ──
# JS runs inside the iframe but uses Streamlit.setComponentValue to
# send UA + screen width back to Python. Python then classifies device.

UA_DETECT_HTML = """
<script>
(function() {
    var ua = navigator.userAgent;
    var w  = screen.width;
    var h  = screen.height;

    var dtype = 'desktop';
    if (/Android.*Mobile|iPhone|iPod|Windows Phone|BlackBerry|Opera Mini|IEMobile/i.test(ua)) {
        dtype = 'mobile';
    } else if (/iPad|Android(?!.*Mobile)|Tablet|PlayBook|Silk|Kindle/i.test(ua)) {
        dtype = 'tablet';
    } else if (/Laptop|MacBook/i.test(ua)) {
        dtype = 'laptop';
    }
    // Screen-size fallback (most reliable on mobile browsers)
    if (dtype === 'desktop' && w > 0 && w <= 480)              dtype = 'mobile';
    else if (dtype === 'desktop' && w > 480 && w <= 1024)      dtype = 'tablet';

    // Send value back to Python via Streamlit component protocol
    window.addEventListener('load', function() {
        try {
            Streamlit.setComponentValue(dtype);
        } catch(e) {
            // setComponentValue not available — fall back to query param on parent
            try {
                var p = new URLSearchParams(window.parent.location.search);
                if (!p.has('device')) {
                    p.set('device', dtype);
                    window.parent.location.search = p.toString();
                }
            } catch(e2) {}
        }
    });
    Streamlit.setFrameHeight(0);
})();
</script>
"""

detected_raw = components.html(UA_DETECT_HTML, height=0)

def classify_device(raw) -> str:
    """Accept value from JS component or fall back to query param."""
    if isinstance(raw, str) and raw in {"desktop", "laptop", "mobile", "tablet"}:
        return raw
    q = st.query_params.get("device", "")
    if q in {"desktop", "laptop", "mobile", "tablet"}:
        return q
    return "desktop"

device = classify_device(detected_raw)

# Cache device in session so it survives reruns without re-detecting
if "device_locked" not in st.session_state:
    st.session_state.device_locked = device
elif device != "desktop":
    # Only update if JS returned a real non-default value
    st.session_state.device_locked = device

device = st.session_state.device_locked

# ══════════════════════════════════════════════════════════════
# EMISSION ENGINE
# ══════════════════════════════════════════════════════════════
DEVICE_WATTS  = {"desktop": 150, "laptop": 45, "mobile": 3, "tablet": 6}
DEVICE_ICONS  = {"desktop": "🖥️", "laptop": "💻", "mobile": "📱", "tablet": "📟"}
DEVICE_LABELS = {"desktop": "Desktop", "laptop": "Laptop", "mobile": "Mobile", "tablet": "Tablet"}
DEVICE_COLOR  = {"desktop": "#ff6b35", "laptop": "#f59e0b", "mobile": "#00ff88", "tablet": "#00d4ff"}
# India grid intensity — CEA 2023 report: 0.716 kg CO₂/kWh
# World average (IEA 2023): 0.475 kg CO₂/kWh
GRID_CO2       = 0.716   # kg CO₂/kWh  — India CEA 2023 (coal-heavy grid)
GRID_CO2_WORLD = 0.475   # kg CO₂/kWh  — IEA world average
INDIA_CONTEXT = True     # flag to show India-specific panels

# Eco score: inverse of emission rate, normalised 0-100
ECO_SCORE_MAP = {"mobile": 95, "tablet": 85, "laptop": 60, "desktop": 20}

def emission_rate(dev: str) -> float:
    w = DEVICE_WATTS.get(dev, 150)
    return (w / 1000 / 3600) * GRID_CO2 * 1000   # g CO₂/s

def session_emission(rate: float, secs: float) -> float:
    return rate * secs

def yearly_kg(rate: float) -> float:
    return (rate * 8 * 3600 * 365) / 1000         # 8 hr/day, → kg

def trees_needed(kg: float) -> float:
    return kg / 21                                  # 21 kg/tree/yr

def car_km(kg: float) -> float:
    return kg / 0.21                                # 0.21 kg/km

def flights(kg: float) -> float:
    return kg / 255                                 # London-NYC ≈ 255 kg CO₂

def smartphone_charges(kg: float) -> float:
    return kg / 0.00822                             # 8.22 g CO₂ per charge

def co2_level_pct(rate: float) -> float:
    """Normalise emission rate to 0-100 danger gauge."""
    max_rate = emission_rate("desktop")
    return min(100, (rate / max_rate) * 100)

# ══════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════
if "start_time" not in st.session_state:
    st.session_state.start_time = time.time()
    st.session_state.history    = []
    st.session_state.alerts     = []

st.session_state.device = device

rate    = emission_rate(device)
elapsed = time.time() - st.session_state.start_time
co2_now = session_emission(rate, elapsed)

st.session_state.history.append({"t": round(elapsed, 1), "co2": co2_now})
if len(st.session_state.history) > 3600:
    st.session_state.history = st.session_state.history[-3600:]

yr_kg        = yearly_kg(rate)
t_needed     = trees_needed(yr_kg)
car_distance = car_km(yr_kg)
n_flights    = flights(yr_kg)
n_charges    = smartphone_charges(yr_kg)
eco_score    = ECO_SCORE_MAP.get(device, 50)
danger_pct   = co2_level_pct(rate)
dev_color    = DEVICE_COLOR.get(device, "#00ff88")

# Alert: milestone every 10g
milestones = [10, 50, 100, 500, 1000]
for m in milestones:
    key = f"alert_{m}"
    if co2_now >= m and key not in st.session_state.alerts:
        st.session_state.alerts.append(key)
        st.toast(f"⚠️ Session CO₂ crossed {m}g!", icon="🌿")

# ══════════════════════════════════════════════════════════════
# ── HUD HEADER ──
# ══════════════════════════════════════════════════════════════
st.markdown("""
<div class="hud-header">
    <div class="hud-title">CARBON-X</div>
    <div class="hud-sub">◈ Live Device Emission Monitor ◈ Real-Time CO₂ Intelligence ◈</div>
    <div class="hud-line"></div>
</div>
""", unsafe_allow_html=True)

# Status bar
import datetime as dt
now_str = dt.datetime.now().strftime("%Y-%m-%d  %H:%M:%S")
st.markdown(f"""
<div class="status-bar">
    <span><span class="status-dot"></span>SYSTEM ONLINE</span>
    <span>🇮🇳 INDIA GRID: CEA 2023 · 0.716 kg CO₂/kWh</span>
    <span>SESSION: {int(elapsed)}s</span>
    <span>⏱ {now_str}</span>
</div>
""", unsafe_allow_html=True)

# Device badge
st.markdown(f"""
<div style="text-align:center; margin-bottom:1.5rem;">
    <span class="device-badge" style="color:{dev_color}; border-color:{dev_color}44;
          background:{dev_color}0d;">
        {DEVICE_ICONS.get(device,'')} &nbsp; DETECTED: {DEVICE_LABELS.get(device,'').upper()}
        &nbsp;|&nbsp; ⚡ {DEVICE_WATTS.get(device,0)} W
        &nbsp;|&nbsp; ECO SCORE: {eco_score}/100
    </span>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# ── ROW 1: HUD METRIC CARDS ──
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">◈ Live Telemetry</div>', unsafe_allow_html=True)
c1, c2, c3, c4, c5 = st.columns(5)

cards = [
    (c1, "⚡", f"{rate:.5f}", "g CO₂ / sec", "hud-card-value", "Emission Rate"),
    (c2, "📊", f"{co2_now:.3f}", "g CO₂ this session", "hud-card-accent", "Session Total"),
    (c3, "📅", f"{yr_kg:.1f} kg", "CO₂ per year", "hud-card-warn", "Yearly Forecast"),
    (c4, "🌳", f"{t_needed:.1f}", "trees to offset/yr", "hud-card-purple", "Forest Offset"),
    (c5, "✈️", f"{n_flights:.2f}", "transatlantic flights/yr", "hud-card-accent", "Flight Equiv."),
]
for col, icon, val, sub, cls, lbl in cards:
    col.markdown(f"""
    <div class="hud-card">
        <div class="hud-card-icon">{icon}</div>
        <div class="{cls}">{val}</div>
        <div class="hud-card-label">{sub}</div>
        <div style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;
                    color:#2a4a3a;letter-spacing:0.1em;margin-top:0.5rem;">{lbl}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="hud-divider"></div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# ── ROW 2: LIVE CHART + ECO GAUGE ──
# ══════════════════════════════════════════════════════════════
chart_col, gauge_col = st.columns([3, 1])

with chart_col:
    st.markdown('<div class="section-header">◈ Real-Time CO₂ Accumulation</div>', unsafe_allow_html=True)
    times = [h["t"] for h in st.session_state.history]
    co2s  = [h["co2"] for h in st.session_state.history]

    fig_live = go.Figure()
    # Gradient fill
    fig_live.add_trace(go.Scatter(
        x=times, y=co2s, mode="lines",
        name="CO₂ (g)",
        line=dict(color="#00ff88", width=2, shape="spline"),
        fill="tozeroy",
        fillcolor="rgba(0,255,136,0.07)",
    ))
    # Neon glow overlay
    fig_live.add_trace(go.Scatter(
        x=times, y=co2s, mode="lines",
        line=dict(color="rgba(0,255,136,0.3)", width=8, shape="spline"),
        showlegend=False, hoverinfo="skip",
    ))
    fig_live.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#4a7a6a", family="Share Tech Mono", size=11),
        xaxis=dict(title="seconds", gridcolor="rgba(0,255,136,0.05)",
                   zeroline=False, tickfont=dict(color="#2a4a3a")),
        yaxis=dict(title="grams CO₂", gridcolor="rgba(0,255,136,0.05)",
                   zeroline=False, tickfont=dict(color="#2a4a3a")),
        margin=dict(l=50, r=10, t=10, b=40), height=280,
        showlegend=False,
        hovermode="x unified",
    )
    st.plotly_chart(fig_live, use_container_width=True, key="live_chart")

with gauge_col:
    st.markdown('<div class="section-header">◈ Danger Level</div>', unsafe_allow_html=True)

    # Gauge colour based on danger %
    if danger_pct < 30:
        g_color = "#00ff88"
    elif danger_pct < 70:
        g_color = "#f59e0b"
    else:
        g_color = "#ff6b35"

    fig_gauge = go.Figure(go.Indicator(
        mode="gauge+number",
        value=round(danger_pct, 1),
        number=dict(suffix="%", font=dict(family="Orbitron", size=22, color=g_color)),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor="#2a4a3a",
                      tickfont=dict(color="#2a4a3a", size=9)),
            bar=dict(color=g_color, thickness=0.25),
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(0,0,0,0)",
            steps=[
                dict(range=[0, 30], color="rgba(0,255,136,0.08)"),
                dict(range=[30, 70], color="rgba(245,158,11,0.08)"),
                dict(range=[70, 100], color="rgba(255,107,53,0.08)"),
            ],
            threshold=dict(line=dict(color=g_color, width=2), value=danger_pct),
        ),
        domain=dict(x=[0, 1], y=[0, 1]),
    ))
    fig_gauge.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#4a7a6a", family="Orbitron"),
        margin=dict(l=20, r=20, t=20, b=20), height=220,
    )
    st.plotly_chart(fig_gauge, use_container_width=True, key="gauge")

    # Progress bars per device
    st.markdown('<div style="margin-top:0.5rem;">', unsafe_allow_html=True)
    for d in ["mobile", "tablet", "laptop", "desktop"]:
        pct = int(co2_level_pct(emission_rate(d)))
        active = "→ " if d == device else ""
        col_bar = DEVICE_COLOR[d]
        st.markdown(f"""
        <div class="prog-wrap">
            <div class="prog-label">
                <span style="color:{'#c8d8e8' if d==device else '#4a7a6a'}">{active}{DEVICE_ICONS[d]} {DEVICE_LABELS[d]}</span>
                <span style="color:{col_bar}">{pct}%</span>
            </div>
            <div class="prog-track">
                <div class="prog-fill" style="width:{pct}%;background:{col_bar};"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)

st.markdown('<div class="hud-divider"></div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# ── ROW 3: DEVICE COMPARISON RADAR + BAR ──
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">◈ Device Intelligence — Yearly CO₂ Comparison</div>', unsafe_allow_html=True)
bar_col, radar_col = st.columns([2, 1])

devices_all  = ["mobile", "tablet", "laptop", "desktop"]
yearly_vals  = [yearly_kg(emission_rate(d)) for d in devices_all]
labels_all   = [f"{DEVICE_ICONS[d]} {DEVICE_LABELS[d]}" for d in devices_all]
bar_colors   = [DEVICE_COLOR[d] if d == device else f"{DEVICE_COLOR[d]}55" for d in devices_all]

with bar_col:
    fig_bar = go.Figure(go.Bar(
        x=labels_all, y=yearly_vals,
        marker=dict(
            color=bar_colors,
            line=dict(color=[DEVICE_COLOR[d] for d in devices_all], width=1),
        ),
        text=[f"{v:.1f} kg" for v in yearly_vals],
        textposition="outside",
        textfont=dict(color="#c8d8e8", family="Share Tech Mono", size=11),
    ))
    fig_bar.update_layout(
        yaxis_title="kg CO₂ / year",
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#4a7a6a", family="Share Tech Mono"),
        xaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(color="#94a3b8")),
        yaxis=dict(gridcolor="rgba(0,255,136,0.05)", tickfont=dict(color="#2a4a3a")),
        margin=dict(l=50, r=10, t=10, b=40), height=280,
        showlegend=False,
    )
    st.plotly_chart(fig_bar, use_container_width=True, key="bar_chart")

with radar_col:
    # Radar: multi-dimension eco profile
    categories = ["CO₂ Rate", "Energy Use", "Eco Score", "Portability", "Repair-ability"]
    radar_data = {
        "desktop": [100, 100, 20, 10, 50],
        "laptop":  [30,  30,  60, 80, 65],
        "tablet":  [4,   4,   85, 90, 55],
        "mobile":  [2,   2,   95, 100, 70],
    }
    fig_radar = go.Figure()
    for d in devices_all:
        vals = radar_data[d] + [radar_data[d][0]]
        cats = categories + [categories[0]]
        opacity = 1.0 if d == device else 0.3
        fig_radar.add_trace(go.Scatterpolar(
            r=vals, theta=cats,
            fill="toself",
            name=DEVICE_LABELS[d],
            line=dict(color=DEVICE_COLOR[d], width=2 if d==device else 1),
            fillcolor=f"{DEVICE_COLOR[d]}{'22' if d==device else '08'}",
            opacity=opacity,
        ))
    fig_radar.update_layout(
        polar=dict(
            bgcolor="rgba(0,0,0,0)",
            radialaxis=dict(visible=True, range=[0, 100],
                            gridcolor="rgba(0,255,136,0.08)",
                            tickfont=dict(color="#2a4a3a", size=8)),
            angularaxis=dict(gridcolor="rgba(0,255,136,0.08)",
                             tickfont=dict(color="#94a3b8", size=9)),
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94a3b8", family="Share Tech Mono"),
        legend=dict(font=dict(color="#4a7a6a", size=9), bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=20, r=20, t=20, b=20), height=280,
    )
    st.plotly_chart(fig_radar, use_container_width=True, key="radar_chart")

st.markdown('<div class="hud-divider"></div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# ── ROW 4: CONSEQUENCE EQUIVALENTS ──
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="section-header">◈ Impact Intelligence — What Does Your CO₂ Equal?</div>', unsafe_allow_html=True)

eq_cols = st.columns(5)
equivalents = [
    ("🌿", f"{yr_kg:.1f} kg", "CO₂ / year", "#00ff88"),
    ("🌳", f"{t_needed:.1f}", "Trees to offset", "#22d3ee"),
    ("🚗", f"{car_distance:.0f} km", "Car equivalent", "#f59e0b"),
    ("✈️", f"{n_flights:.2f}", "Transatlantic flights", "#ff6b35"),
    ("📱", f"{n_charges:,.0f}", "Phone charges", "#a78bfa"),
]
for col, (icon, val, lbl, color) in zip(eq_cols, equivalents):
    col.markdown(f"""
    <div class="cons-card">
        <div style="font-size:1.6rem;">{icon}</div>
        <div class="cons-value" style="color:{color};">{val}</div>
        <div class="cons-label">{lbl}</div>
    </div>
    """, unsafe_allow_html=True)

st.markdown('<div class="hud-divider"></div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# ── ROW 5: ECO SCORE RING + TIPS ──
# ══════════════════════════════════════════════════════════════
score_col, tips_col = st.columns([1, 2])

with score_col:
    st.markdown('<div class="section-header">◈ Device Eco Score</div>', unsafe_allow_html=True)
    score_color = "#00ff88" if eco_score >= 80 else "#f59e0b" if eco_score >= 50 else "#ff6b35"
    fig_score = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=eco_score,
        delta=dict(reference=50, valueformat=".0f",
                   increasing=dict(color="#00ff88"),
                   decreasing=dict(color="#ff6b35")),
        number=dict(font=dict(family="Orbitron", size=36, color=score_color), suffix="/100"),
        gauge=dict(
            axis=dict(range=[0, 100], tickcolor="#2a4a3a",
                      tickfont=dict(color="#2a4a3a", size=9)),
            bar=dict(color=score_color, thickness=0.3),
            bgcolor="rgba(0,0,0,0)",
            bordercolor="rgba(0,0,0,0)",
            steps=[
                dict(range=[0, 40],  color="rgba(255,107,53,0.08)"),
                dict(range=[40, 70], color="rgba(245,158,11,0.08)"),
                dict(range=[70, 100],color="rgba(0,255,136,0.08)"),
            ],
        ),
        domain=dict(x=[0, 1], y=[0, 1]),
        title=dict(text=f"<b>{DEVICE_LABELS.get(device,'').upper()}</b>",
                   font=dict(family="Orbitron", color="#4a7a6a", size=12)),
    ))
    fig_score.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Orbitron", color="#4a7a6a"),
        margin=dict(l=20, r=20, t=30, b=10), height=260,
    )
    st.plotly_chart(fig_score, use_container_width=True, key="eco_score")

    grade = "A+" if eco_score>=90 else "A" if eco_score>=80 else "B" if eco_score>=65 else "C" if eco_score>=50 else "D"
    st.markdown(f"""
    <div style="text-align:center; font-family:'Orbitron',monospace;
                font-size:0.78rem; color:#4a7a6a; letter-spacing:0.1em; margin-top:-0.5rem;">
        CARBON GRADE: <span style="color:{score_color}; font-size:1.1rem;">{grade}</span>
    </div>
    """, unsafe_allow_html=True)

with tips_col:
    st.markdown('<div class="section-header">◈ Reduction Protocol</div>', unsafe_allow_html=True)
    tips = [
        ("🔅", "Lower screen brightness", "One of the highest power draws — reduce to 50% to cut up to 20% device energy."),
        ("💤", "Enable aggressive sleep mode", "Set auto-lock to 2–5 min; idle screens waste 30–60% of active power."),
        ("📱", "Switch to mobile/tablet", f"Your current device uses {DEVICE_WATTS.get(device,0)}W — a phone uses only 3W (up to 50× less)."),
        ("☀️", "Switch to renewable energy", "Choosing a green energy tariff reduces your grid CO₂ factor from 0.475 to near zero."),
        ("🔌", "Unplug idle chargers", "Idle power bricks draw 1–5W continuously — unplug when not charging."),
        ("♻️", "Extend device lifespan", "Manufacturing = ~80% of lifetime emissions. Each extra year of use matters enormously."),
        ("🌙", "Use dark mode on OLED", "OLED dark pixels consume near-zero power — full-black pixels save up to 40% screen energy."),
        ("🌐", "Choose green cloud providers", "Pick data centres running on 100% renewables for streaming, storage, and compute."),
    ]
    for icon, title, desc in tips:
        st.markdown(f"""
        <div class="tip-item">
            <div class="tip-icon">{icon}</div>
            <div class="tip-text"><strong>{title}</strong><br>{desc}</div>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# ── ROW 6: GLOBAL CO₂ CONTEXT ──
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="hud-divider"></div>', unsafe_allow_html=True)
st.markdown('<div class="section-header">◈ Global Context — Annual CO₂ Benchmarks (India-Adjusted)</div>', unsafe_allow_html=True)

benchmarks = {
    "India avg person": 1900,
    "World average person": 4800,
    "EU average person": 7500,
    "US average person": 15900,
    "Your device — India grid (yearly)": yr_kg,
    "India ICT sector avg (per user)": 290,
}
bm_colors = ["#334155","#334155","#334155","#334155", dev_color,"#334155"]
bm_edge   = ["#475569","#475569","#475569","#475569", dev_color,"#475569"]
bm_fig = go.Figure(go.Bar(
    x=list(benchmarks.values()),
    y=list(benchmarks.keys()),
    orientation="h",
    marker=dict(color=bm_colors, line=dict(color=bm_edge, width=1)),
    text=[f"{v:,.0f} kg" for v in benchmarks.values()],
    textposition="outside",
    textfont=dict(color="#c8d8e8", family="Share Tech Mono", size=11),
))
bm_fig.update_layout(
    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
    font=dict(color="#4a7a6a", family="Share Tech Mono"),
    xaxis=dict(title="kg CO₂ per year", gridcolor="rgba(0,255,136,0.05)",
               tickfont=dict(color="#2a4a3a")),
    yaxis=dict(gridcolor="rgba(0,0,0,0)", tickfont=dict(color="#94a3b8")),
    margin=dict(l=10, r=80, t=10, b=40), height=260,
    showlegend=False,
)
st.plotly_chart(bm_fig, use_container_width=True, key="benchmark_chart")

# ══════════════════════════════════════════════════════════════
# ── INDIA CONTEXT PANEL ──
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="hud-divider"></div>', unsafe_allow_html=True)
st.markdown('<div class="section-header">🇮🇳 India Carbon Intelligence — Context, Grid & Digital Footprint</div>', unsafe_allow_html=True)

india_left, india_right = st.columns([1, 1])

with india_left:
    # India grid composition donut
    grid_labels = ["Coal & Lignite", "Renewables (Solar+Wind)", "Large Hydro", "Nuclear", "Gas & Oil"]
    grid_vals   = [49.3, 32.1, 11.2, 3.2, 4.2]   # CEA installed capacity mix 2024
    grid_colors = ["#ff6b35", "#00ff88", "#00d4ff", "#a78bfa", "#f59e0b"]

    fig_grid = go.Figure(go.Pie(
        labels=grid_labels, values=grid_vals,
        hole=0.6,
        marker=dict(colors=grid_colors, line=dict(color="#020408", width=2)),
        textinfo="label+percent",
        textfont=dict(color="#c8d8e8", family="Share Tech Mono", size=10),
        hovertemplate="%{label}: %{value}%<extra></extra>",
    ))
    fig_grid.add_annotation(
        text="🇮🇳<br><span style='font-size:10px'>India Grid<br>Mix 2024</span>",
        x=0.5, y=0.5, showarrow=False,
        font=dict(family="Orbitron", color="#c8d8e8", size=12),
    )
    fig_grid.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#94a3b8", family="Share Tech Mono"),
        legend=dict(font=dict(color="#4a7a6a", size=9), bgcolor="rgba(0,0,0,0)",
                    orientation="v", x=1.0),
        margin=dict(l=0, r=10, t=10, b=10), height=270,
        showlegend=True,
    )
    st.markdown('<div style="color:#00d4ff;font-family:\'Share Tech Mono\',monospace;font-size:0.78rem;'
                'letter-spacing:0.15em;text-transform:uppercase;margin-bottom:0.5rem;">'
                '◈ India Electricity Grid Composition (CEA 2024)</div>', unsafe_allow_html=True)
    st.plotly_chart(fig_grid, use_container_width=True, key="india_grid")

with india_right:
    # India-specific stats cards
    india_yr_kg = (emission_rate(device) * 8 * 3600 * 365) / 1000  # already uses India grid
    india_world_ratio = round(GRID_CO2 / GRID_CO2_WORLD, 2)
    india_stats = [
        ("🏭", "India Grid Intensity", "0.716 kg CO₂/kWh", "CEA 2023 — 51% higher than world avg", "#ff6b35"),
        ("🌞", "India Solar Target", "500 GW by 2030", "National Solar Mission — world's largest clean energy plan", "#f59e0b"),
        ("📱", "Internet Users in India", "900M+", "World's 2nd largest — ~36B device-hours/day collectively", "#00d4ff"),
        ("🌿", "India per-capita CO₂", "~1.9 t/yr", "Far below world avg (4.8 t) — but growing fast with digitalisation", "#00ff88"),
        ("⚡", "Your device on India grid", f"{india_yr_kg:.1f} kg/yr", f"{india_world_ratio}× more than world avg grid — due to coal dependency", "#a78bfa"),
        ("🏙️", "Urban Device Density", "3.2 devices/household", "Urban India — energy burden doubling every 7 years (CEEW 2023)", "#22d3ee"),
    ]
    st.markdown('<div style="color:#00d4ff;font-family:\'Share Tech Mono\',monospace;font-size:0.78rem;'
                'letter-spacing:0.15em;text-transform:uppercase;margin-bottom:0.5rem;">'
                '◈ India Digital Carbon Intelligence</div>', unsafe_allow_html=True)
    for icon, title, val, desc, color in india_stats:
        st.markdown(f"""
        <div style="display:flex; gap:0.8rem; align-items:flex-start; margin-bottom:0.6rem;
                    padding:0.65rem 0.9rem; background:#060d14;
                    border:1px solid rgba(0,212,255,0.08); border-radius:5px;">
            <span style="font-size:1.1rem; flex-shrink:0;">{icon}</span>
            <div>
                <div style="display:flex; justify-content:space-between; align-items:baseline;">
                    <span style="color:#c8d8e8; font-size:0.84rem; font-weight:600;
                                 font-family:'Share Tech Mono',monospace;">{title}</span>
                    <span style="color:{color}; font-family:'Orbitron',monospace;
                                 font-size:0.82rem; font-weight:700; margin-left:0.8rem;">{val}</span>
                </div>
                <div style="color:#4a7a6a; font-size:0.74rem; margin-top:0.1rem; line-height:1.4;">{desc}</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# ── INDIA POLICY PANEL ──
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="hud-divider"></div>', unsafe_allow_html=True)
st.markdown('<div class="section-header">🏛️ Indian Climate Policy — Laws, Targets & Your Role</div>', unsafe_allow_html=True)

pol_col1, pol_col2, pol_col3 = st.columns(3)

policies = [
    (pol_col1, "📜 Active Policies & Laws", "#00d4ff", [
        ("Energy Conservation Act 2022",
         "Mandates Bureau of Energy Efficiency (BEE) star ratings for appliances. "
         "Devices with higher star ratings emit less CO₂ per hour of use. "
         "Choosing 5-star rated devices directly reduces your emission rate.",
         "https://beeindia.gov.in"),
        ("National Action Plan on Climate Change (NAPCC)",
         "8 national missions including National Solar Mission & National Mission for Enhanced Energy Efficiency (NMEEE). "
         "NMEEE targets 23 Mtoe energy savings annually across industrial & commercial sectors.",
         "https://moef.gov.in"),
        ("Perform Achieve & Trade (PAT) Scheme",
         "Market-based compliance mechanism for 13 energy-intensive sectors. "
         "Sets Specific Energy Consumption targets — excess savings converted to tradeable Energy Saving Certificates (ESCerts).",
         "https://beeindia.gov.in"),
        ("E-Waste (Management) Rules 2022",
         "Mandates Extended Producer Responsibility (EPR) for all electronics. "
         "Manufacturers must take back old devices — reducing embodied carbon from new device manufacturing.",
         ""),
    ]),
    (pol_col2, "🎯 India's Climate Targets (NDC 2022)", "#00ff88", [
        ("Net Zero by 2070",
         "India's long-term climate target submitted to UNFCCC COP26. "
         "Requires phasing out coal power, scaling renewables to 500 GW, and electrifying transport by 2030.",
         ""),
        ("45% Emission Intensity Reduction by 2030",
         "Target to reduce GDP emission intensity 45% below 2005 levels by 2030. "
         "Current trajectory: 33% reduction already achieved (2016 data).",
         ""),
        ("50% Non-Fossil Electricity by 2030",
         "50% of cumulative installed capacity from non-fossil sources. "
         "India is at ~44% today — renewable addition accelerating at 15 GW/year.",
         ""),
        ("500 GW Renewable Capacity by 2030",
         "World's largest clean energy expansion programme. "
         "Currently at ~195 GW renewable installed — requires tripling in 6 years.",
         ""),
    ]),
    (pol_col3, "💡 Policy Ideas — What India Should Do Next", "#a78bfa", [
        ("Carbon Tax on High-Wattage Consumer Electronics",
         "A tiered GST structure where desktop PCs and gaming systems (>100W idle) attract higher indirect tax, "
         "incentivising consumers to shift to laptops and mobile devices. Revenue funds rural solar.",
         ""),
        ("Digital Carbon Disclosure for Tech Companies",
         "SEBI should mandate Scope 3 digital emissions disclosure for listed tech companies — "
         "data centres, employee device fleets, and cloud usage. Similar to EU CSRD directive.",
         ""),
        ("BEE Star Rating for Software & Cloud Services",
         "Extend BEE-style ratings to digital services — energy per GB streamed, "
         "per API call, per AI inference. Pushes platforms to optimise for efficiency.",
         ""),
        ("Green Device Subsidy via PM-KUSUM Extension",
         "Extend PM-KUSUM solar scheme to cover home solar micro-grids that power personal devices. "
         "A ₹5,000 subsidy on a solar phone charger eliminates 100% of mobile device emissions.",
         ""),
    ]),
]

for col, title, color, items in policies:
    with col:
        st.markdown(f"""
        <div style="background:#060d14; border:1px solid {color}22;
                    border-radius:8px; padding:1.2rem; height:100%;">
            <div style="font-family:'Orbitron',monospace; font-size:0.78rem; font-weight:600;
                        color:{color}; letter-spacing:0.15em; text-transform:uppercase;
                        margin-bottom:1rem; padding-bottom:0.5rem;
                        border-bottom:1px solid {color}22;">{title}</div>
        """, unsafe_allow_html=True)
        for pol_title, pol_desc, pol_link in items:
            link_html = (f' <a href="{pol_link}" style="color:#4a7a6a; font-size:0.7rem;">↗ source</a>'
                         if pol_link else "")
            st.markdown(f"""
            <div style="margin-bottom:0.9rem; padding:0.7rem 0.9rem;
                        background:rgba(0,0,0,0.3); border:1px solid {color}18;
                        border-radius:5px;">
                <div style="color:#c8d8e8; font-size:0.83rem; font-weight:600;
                            font-family:'Share Tech Mono',monospace; margin-bottom:0.3rem;">
                    {pol_title}{link_html}
                </div>
                <div style="color:#4a7a6a; font-size:0.76rem; line-height:1.5;">{pol_desc}</div>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

# India personal action bar
st.markdown(f"""
<div style="background:linear-gradient(90deg,rgba(0,255,136,0.05),rgba(0,212,255,0.05));
            border:1px solid rgba(0,255,136,0.15); border-radius:8px;
            padding:1rem 1.5rem; margin-top:1rem;
            font-family:'Share Tech Mono',monospace; font-size:0.8rem; color:#94a3b8;">
    <span style="color:#00ff88; font-weight:700; letter-spacing:0.1em;">🇮🇳 YOUR INDIA IMPACT</span>
    &nbsp;—&nbsp;
    On India's coal-heavy grid, your <span style="color:{dev_color};">{DEVICE_LABELS.get(device,'')} emits
    <span style="color:#ff6b35; font-family:'Orbitron',monospace;">{yr_kg:.1f} kg CO₂/yr</span></span>
    &nbsp;·&nbsp;
    That's <span style="color:#f59e0b; font-family:'Orbitron',monospace;">{yr_kg/1.9:.1f}×</span>
    India's avg per-capita carbon budget from device use alone
    &nbsp;·&nbsp;
    Switching to a 5-star rated laptop + solar charging would cut this to
    <span style="color:#00ff88; font-family:'Orbitron',monospace;">~{yr_kg * 0.08:.1f} kg/yr</span>
    (92% reduction)
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# ── ROW 7: HOW YOUR DATA IS CALCULATED ──
# ══════════════════════════════════════════════════════════════
st.markdown('<div class="hud-divider"></div>', unsafe_allow_html=True)
st.markdown("""
<div style="display:flex; align-items:center; gap:0.7rem; margin:1.5rem 0 1rem 0;">
    <span style="font-size:1.3rem;">🔬</span>
    <span style="font-family:'Orbitron',monospace; font-size:0.85rem; font-weight:600;
                 color:#22c55e; letter-spacing:0.2em; text-transform:uppercase;
                 border-left:3px solid #22c55e; padding-left:0.8rem;">
        Calculation Methodology — How Your Data Is Computed
    </span>
</div>
""", unsafe_allow_html=True)

# Pre-compute all live values
watts_now     = DEVICE_WATTS.get(device, 150)
kwh_per_sec   = watts_now / 1000 / 3600
kg_per_sec    = kwh_per_sec * GRID_CO2
g_per_sec_val = kg_per_sec * 1000

formula_col, pipeline_col = st.columns([1, 1])

# ── LEFT: Step-by-step live formula ──
with formula_col:
    dev_label = DEVICE_LABELS.get(device, '')
    steps_data = [
        ("01", "⚡", "Device Power",
         "Power = <b style='color:#22c55e'>" + str(watts_now) + " W</b> &nbsp;(industry avg for " + dev_label + ")",
         "#22c55e"),
        ("02", "🔋", "Energy per Second",
         str(watts_now) + " W &divide; 1,000 &divide; 3,600 = <b style='color:#4ade80'>" + f"{kwh_per_sec:.8f}" + " kWh/s</b>",
         "#4ade80"),
        ("03", "🇮🇳", "India Grid Carbon Intensity",
         f"{kwh_per_sec:.8f}" + " kWh/s &times; <b style='color:#86efac'>" + str(GRID_CO2) + " kg CO&#8322;/kWh</b> (CEA 2023) = <b style='color:#86efac'>" + f"{kg_per_sec:.10f}" + " kg CO&#8322;/s</b>",
         "#86efac"),
        ("04", "⚖️", "Convert to Grams",
         f"{kg_per_sec:.10f}" + " &times; 1,000 = <b style='color:#22c55e'>" + f"{g_per_sec_val:.6f}" + " g CO&#8322;/s</b>",
         "#22c55e"),
        ("05", "⏱️", "Session Total",
         f"{g_per_sec_val:.6f}" + " g/s &times; <b style='color:#4ade80'>" + f"{elapsed:.1f}" + " s</b> = <b style='color:#4ade80'>" + f"{co2_now:.4f}" + " g CO&#8322;</b> emitted this session",
         "#4ade80"),
        ("06", "📅", "Yearly Forecast",
         f"{g_per_sec_val:.6f}" + " &times; 8 hr/day &times; 365 days &divide; 1,000 = <b style='color:#bbf7d0'>" + f"{yr_kg:.2f}" + " kg CO&#8322;/yr</b>",
         "#bbf7d0"),
    ]

    steps_html = (
        "<div style='background:#0a1a0f;border:1px solid #22c55e33;"
        "border-radius:10px;padding:1.4rem 1.6rem;'>"
        "<div style='display:flex;align-items:center;gap:0.6rem;margin-bottom:1.2rem;"
        "padding-bottom:0.7rem;border-bottom:1px solid #22c55e22;'>"
        "<span style='font-size:1.1rem;'>📐</span>"
        "<span style='color:#22c55e;font-family:Orbitron,monospace;font-size:0.78rem;"
        "letter-spacing:0.18em;text-transform:uppercase;font-weight:600;'>"
        "Live Formula &mdash; " + dev_label.upper() + " on India Grid"
        "</span></div>"
    )
    for num, icon, title, body, col in steps_data:
        steps_html += (
            "<div style='display:flex;gap:0.9rem;align-items:flex-start;margin-bottom:0.9rem;'>"
            "<div style='flex-shrink:0;width:28px;height:28px;border-radius:50%;"
            "background:" + col + "22;border:1.5px solid " + col + ";"
            "display:flex;align-items:center;justify-content:center;"
            "font-family:Orbitron,monospace;font-size:0.6rem;"
            "color:" + col + ";font-weight:700;'>" + num + "</div>"
            "<div style='flex:1;background:#ffffff08;border:1px solid " + col + "22;"
            "border-left:3px solid " + col + ";border-radius:0 6px 6px 0;padding:0.55rem 0.9rem;'>"
            "<div style='display:flex;gap:0.5rem;align-items:center;margin-bottom:0.2rem;'>"
            "<span style='font-size:0.95rem;'>" + icon + "</span>"
            "<span style='color:#ffffff;font-size:0.78rem;font-weight:600;"
            "font-family:Inter,sans-serif;letter-spacing:0.03em;'>" + title + "</span>"
            "</div>"
            "<div style='color:#d1fae5;font-size:0.84rem;font-family:Share Tech Mono,monospace;"
            "line-height:1.6;'>" + body + "</div>"
            "</div></div>"
        )
    steps_html += "</div>"
    st.markdown(steps_html, unsafe_allow_html=True)

# ── RIGHT: Data sources ──
with pipeline_col:
    sources_data = [
        ("⚡", "Device Wattage", "Industry-standard average power draw at typical load",
         [("🖥️ Desktop", "150 W"), ("💻 Laptop", "45 W"), ("📟 Tablet", "6 W"), ("📱 Mobile", "3 W")]),
        ("🇮🇳", "India Grid Intensity", "Central Electricity Authority (CEA) Annual Report 2023",
         [("India", "0.716 kg CO&#8322;/kWh"), ("World avg", "0.475 kg CO&#8322;/kWh")]),
        ("🌳", "Tree CO&#8322; Absorption", "US Forest Service — mature tree sequestration per year",
         [("1 tree/yr", "21 kg CO&#8322;")]),
        ("🚗", "Car Emissions", "UK Dept. for Transport — avg petrol car tailpipe per km",
         [("Per km", "0.21 kg CO&#8322;")]),
        ("✈️", "Flight Emissions", "Atmosfair calculator — economy seat LHR to JFK",
         [("LHR-JFK", "255 kg CO&#8322;")]),
        ("📱", "Phone Charge", "Carbon Trust — full smartphone charge on average grid",
         [("1 full charge", "8.22 g CO&#8322;")]),
        ("🕗", "Usage Assumption", "IEA Digital Economy Report — avg daily active device use",
         [("Daily active use", "8 hr/day")]),
    ]

    src_html = (
        "<div style='background:#0a1a0f;border:1px solid #22c55e33;"
        "border-radius:10px;padding:1.4rem 1.6rem;'>"
        "<div style='display:flex;align-items:center;gap:0.6rem;margin-bottom:1.2rem;"
        "padding-bottom:0.7rem;border-bottom:1px solid #22c55e22;'>"
        "<span style='font-size:1.1rem;'>📚</span>"
        "<span style='color:#22c55e;font-family:Orbitron,monospace;font-size:0.78rem;"
        "letter-spacing:0.18em;text-transform:uppercase;font-weight:600;'>"
        "Data Sources &amp; Constants</span></div>"
    )
    for icon, title, desc, vals in sources_data:
        tags = "".join(
            "<span style='display:inline-block;background:#22c55e14;"
            "border:1px solid #22c55e33;color:#4ade80;border-radius:4px;"
            "padding:0.1rem 0.5rem;margin:0.15rem 0.2rem 0 0;"
            "font-size:0.72rem;font-family:Share Tech Mono,monospace;'>"
            + k + ": " + v + "</span>"
            for k, v in vals
        )
        src_html += (
            "<div style='display:flex;gap:0.75rem;align-items:flex-start;"
            "margin-bottom:0.75rem;padding:0.75rem 0.9rem;background:#ffffff06;"
            "border:1px solid #22c55e18;border-radius:7px;'>"
            "<span style='font-size:1.2rem;flex-shrink:0;margin-top:0.1rem;'>" + icon + "</span>"
            "<div>"
            "<div style='color:#ffffff;font-size:0.84rem;font-weight:600;"
            "font-family:Inter,sans-serif;margin-bottom:0.15rem;'>" + title + "</div>"
            "<div style='color:#6b7280;font-size:0.74rem;line-height:1.4;"
            "margin-bottom:0.35rem;'>" + desc + "</div>"
            "<div>" + tags + "</div>"
            "</div></div>"
        )
    src_html += "</div>"
    st.markdown(src_html, unsafe_allow_html=True)

# ── Detection note ──
det_html = (
    "<div style='display:flex;gap:1rem;align-items:flex-start;"
    "background:#0a1a0f;border:1px solid #22c55e22;"
    "border-radius:8px;padding:1rem 1.4rem;margin-top:1rem;'>"
    "<span style='font-size:1.3rem;flex-shrink:0;'>🔍</span>"
    "<div style='font-family:Share Tech Mono,monospace;font-size:0.78rem;line-height:1.6;'>"
    "<span style='color:#22c55e;font-weight:700;letter-spacing:0.1em;'>DEVICE DETECTION PROTOCOL</span>"
    "<span style='color:#6b7280;'> &mdash; Browser navigator.userAgent read by zero-tracking JS snippet. "
    "Matched: </span>"
    "<span style='color:#4ade80;'>Mobi/Android/iPhone</span><span style='color:#6b7280;'> &rarr; mobile &nbsp;&middot;&nbsp; </span>"
    "<span style='color:#4ade80;'>iPad/Tablet/Silk</span><span style='color:#6b7280;'> &rarr; tablet &nbsp;&middot;&nbsp; </span>"
    "<span style='color:#4ade80;'>Laptop/MacBook</span><span style='color:#6b7280;'> &rarr; laptop &nbsp;&middot;&nbsp; </span>"
    "<span style='color:#6b7280;'>else &rarr; desktop. &nbsp;Result via </span>"
    "<span style='color:#ffffff;'>st.query_params</span>"
    "<span style='color:#6b7280;'>. Detected: </span>"
    "<span style='color:" + dev_color + ";font-weight:700;'>"
    + DEVICE_ICONS.get(device, '') + " " + DEVICE_LABELS.get(device, '').upper() +
    "</span></div></div>"
)
st.markdown(det_html, unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# ── FOOTER ──
# ══════════════════════════════════════════════════════════════
st.markdown(f"""
<div class="hud-footer">
    🇮🇳 &nbsp; INDIA GRID INTENSITY: 0.716 kg CO₂/kWh (CEA 2023)
    &nbsp; ◈ &nbsp; WORLD AVG: 0.475 kg CO₂/kWh (IEA 2023)
    &nbsp; ◈ &nbsp; DEVICE WATTAGE: INDUSTRY AVERAGES
    &nbsp; ◈ &nbsp; INDIA NDC: NET ZERO BY 2070
    <br>
    NAPCC · PAT SCHEME · BEE · E-WASTE RULES 2022 · PM-KUSUM · NATIONAL SOLAR MISSION
    <br><br>⚛️ &nbsp; CARBON-X &nbsp; · &nbsp; Built with Streamlit &amp; Plotly
    &nbsp; · &nbsp; Session: {int(elapsed)}s
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════
# LIVE REFRESH — 1-second loop
# ══════════════════════════════════════════════════════════════
time.sleep(1)
st.rerun()
