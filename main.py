"""
🌸 Pomodoro Study Timer
Personal study timer with session history tracked via Google Sheets.
"""

import streamlit as st
import streamlit.components.v1 as components
from streamlit_autorefresh import st_autorefresh
import gspread
from google.oauth2.service_account import Credentials
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from datetime import datetime, timedelta
import time
import base64
import os

# ═══════════════════════════════════════════════════════════════════
#  PAGE CONFIG
# ═══════════════════════════════════════════════════════════════════

st.set_page_config(
    page_title="Study Timer 🌸",
    page_icon="🌸",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ═══════════════════════════════════════════════════════════════════
#  BACKGROUND IMAGE HELPER
# ═══════════════════════════════════════════════════════════════════

def _bg_css() -> str:
    """Return a CSS background-image rule using the local asset, or a
    dark gradient fallback if the file isn't present yet."""
    img_path = os.path.join(os.path.dirname(__file__), "assets", "background.jpg")
    if os.path.isfile(img_path):
        with open(img_path, "rb") as f:
            data = base64.b64encode(f.read()).decode()
        return f"background-image: url('data:image/jpeg;base64,{data}') !important; background-size: cover !important; background-position: center !important; background-attachment: fixed !important;"
    # fallback — deep dusk gradient
    return "background: linear-gradient(160deg, #0f0c1a 0%, #1a1030 50%, #0d1a2e 100%) !important;"


# ═══════════════════════════════════════════════════════════════════
#  GLOBAL CSS  —  dark mode + background image
# ═══════════════════════════════════════════════════════════════════

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;1,9..40,300&family=DM+Serif+Display&display=swap');

/* ── Base ── */
.stApp {{
    {_bg_css()}
    font-family: 'DM Sans', sans-serif;
}}
/* dark overlay so everything stays readable */
[data-testid="stAppViewContainer"] > .main {{
    background: rgba(5, 3, 15, 0.55) !important;
    backdrop-filter: blur(0px);
}}
[data-testid="stAppViewContainer"] {{
    background: transparent !important;
}}

/* ── Hide default chrome ── */
#MainMenu, footer, header {{ visibility: hidden; }}
[data-testid="stDecoration"] {{ display: none; }}
[data-testid="collapsedControl"] {{ display: none; }}

/* ── Global text defaults (dark mode) ── */
*, p, span, label, div {{
    color: inherit;
}}
.stMarkdown, .stMarkdown p {{ color: #e8e0ff; }}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {{
    background: rgba(10, 6, 28, 0.55);
    border-radius: 50px;
    padding: 4px 6px;
    border: 1px solid rgba(160,141,212,0.2);
    gap: 2px;
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    width: fit-content;
    margin: 0 auto 2rem auto;
}}
.stTabs [data-baseweb="tab"] {{
    border-radius: 50px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    color: rgba(200,185,255,0.65) !important;
    padding: 0.4rem 1.6rem !important;
    border: none !important;
    background: transparent !important;
}}
.stTabs [aria-selected="true"] {{
    background: linear-gradient(135deg, #a08dd4, #7c6aaa) !important;
    color: white !important;
    box-shadow: 0 4px 18px rgba(107,91,149,0.45) !important;
}}
.stTabs [data-baseweb="tab-highlight"],
.stTabs [data-baseweb="tab-border"] {{ display: none !important; }}

/* ── Buttons — secondary (inactive modes) ── */
.stButton > button {{
    border-radius: 50px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    font-size: 0.93rem !important;
    letter-spacing: 0.3px !important;
    transition: all 0.18s ease !important;
    background: rgba(20, 12, 45, 0.55) !important;
    color: rgba(210, 195, 255, 0.85) !important;
    border: 1px solid rgba(160,141,212,0.22) !important;
    backdrop-filter: blur(10px);
}}
.stButton > button:hover {{
    transform: translateY(-1px) !important;
    background: rgba(35, 20, 70, 0.7) !important;
    box-shadow: 0 6px 24px rgba(107,91,149,0.35) !important;
}}
/* Primary (active mode / start) */
.stButton > button[kind="primary"] {{
    background: linear-gradient(135deg, #a08dd4, #7c6aaa) !important;
    color: white !important;
    border: none !important;
    padding: 0.55rem 1.8rem !important;
    box-shadow: 0 4px 18px rgba(107,91,149,0.5) !important;
}}

/* ── Inputs ── */
.stNumberInput > div > div > input,
.stTextInput > div > div > input {{
    border-radius: 12px !important;
    border: 1px solid rgba(160,141,212,0.25) !important;
    background: rgba(12, 7, 30, 0.6) !important;
    font-family: 'DM Sans', sans-serif !important;
    color: #e2d8ff !important;
}}
.stNumberInput > div > div > input::placeholder,
.stTextInput > div > div > input::placeholder {{
    color: rgba(180,165,230,0.45) !important;
}}
.stNumberInput > div > div > input:focus,
.stTextInput > div > div > input:focus {{
    border-color: #a08dd4 !important;
    box-shadow: 0 0 0 2px rgba(160,141,212,0.25) !important;
    outline: none !important;
}}
/* Input labels */
.stTextInput label, .stNumberInput label {{
    color: rgba(200,185,255,0.7) !important;
    font-size: 0.82rem !important;
    letter-spacing: 0.3px !important;
}}

/* ── Expander ── */
.streamlit-expanderHeader {{
    border-radius: 12px !important;
    background: rgba(12, 7, 30, 0.55) !important;
    color: rgba(200,185,255,0.8) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 500 !important;
    border: 1px solid rgba(160,141,212,0.15) !important;
    backdrop-filter: blur(10px);
}}
.streamlit-expanderContent {{
    background: rgba(12, 7, 30, 0.45) !important;
    border: 1px solid rgba(160,141,212,0.1) !important;
    border-top: none !important;
    border-radius: 0 0 12px 12px !important;
}}

/* ── Info box ── */
[data-testid="stInfo"] {{
    background: rgba(20, 12, 45, 0.65) !important;
    border-left-color: #a08dd4 !important;
    color: #d0c4f0 !important;
    border-radius: 10px;
}}
[data-testid="stInfo"] * {{ color: #d0c4f0 !important; }}

/* ── Divider ── */
hr {{ border: none; border-top: 1px solid rgba(160,141,212,0.15); margin: 1.5rem 0; }}

/* ── Dataframe ── */
[data-testid="stDataFrame"] {{ border-radius: 14px; overflow: hidden; }}

/* ── Download button ── */
.stDownloadButton > button {{
    border-radius: 50px !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.85rem !important;
    background: rgba(20, 12, 45, 0.6) !important;
    color: #c8b4f0 !important;
    border: 1px solid rgba(160,141,212,0.2) !important;
}}

/* ── Custom HTML components ── */
.page-title {{
    font-family: 'DM Serif Display', serif;
    font-size: 2.1rem;
    color: #ffffff;
    text-align: center;
    margin: 0 0 0.1rem 0;
    letter-spacing: -0.5px;
    text-shadow: 0 2px 20px rgba(160,141,212,0.6);
}}
.page-subtitle {{
    text-align: center;
    color: rgba(210,195,255,0.55);
    font-size: 0.82rem;
    letter-spacing: 3.5px;
    text-transform: uppercase;
    margin-bottom: 2rem;
    font-weight: 300;
}}
.timer-wrap {{ text-align: center; padding: 0.8rem 0 0.4rem 0; }}
.timer-mode-label {{
    font-size: 0.78rem;
    letter-spacing: 4px;
    text-transform: uppercase;
    color: rgba(200,185,255,0.5);
    font-weight: 400;
    margin-bottom: 0.1rem;
}}
.timer-digits {{
    font-family: 'DM Serif Display', serif;
    font-size: 6.8rem;
    color: #ffffff;
    line-height: 1;
    letter-spacing: -4px;
    padding: 0.2rem 0;
    transition: color 0.3s ease;
    text-shadow: 0 0 40px rgba(160,141,212,0.4);
}}
.timer-digits.running {{ color: #d4c6ff; text-shadow: 0 0 50px rgba(160,141,212,0.7); }}
.timer-digits.done    {{ color: #a08dd4; }}

.stat-card {{
    background: rgba(10, 6, 28, 0.55);
    backdrop-filter: blur(16px);
    -webkit-backdrop-filter: blur(16px);
    border: 1px solid rgba(160,141,212,0.18);
    border-radius: 18px;
    padding: 1.15rem 0.8rem;
    text-align: center;
}}
.stat-num {{
    font-family: 'DM Serif Display', serif;
    font-size: 2rem;
    color: #ffffff;
    line-height: 1;
}}
.stat-lbl {{
    font-size: 0.68rem;
    color: rgba(200,185,255,0.5);
    text-transform: uppercase;
    letter-spacing: 1.2px;
    margin-top: 0.3rem;
}}
.section-head {{
    font-family: 'DM Serif Display', serif;
    color: #e2d8ff;
    font-size: 1.15rem;
    margin: 1.2rem 0 0.5rem 0;
}}
.done-banner {{
    background: rgba(100, 72, 180, 0.25);
    border: 1px solid rgba(160,141,212,0.4);
    backdrop-filter: blur(12px);
    border-radius: 16px;
    padding: 1.2rem;
    text-align: center;
    color: #e2d8ff;
    font-size: 1rem;
    font-weight: 500;
    margin-top: 1rem;
}}
</style>
""",
    unsafe_allow_html=True,
)


# ═══════════════════════════════════════════════════════════════════
#  SESSION STATE DEFAULTS
# ═══════════════════════════════════════════════════════════════════

_DEFAULTS: dict = {
    "mode": "Focus",
    "running": False,
    "end_time": None,          # Unix timestamp when timer expires
    "time_left": 25 * 60,      # seconds remaining
    "session_start": None,     # datetime when current session began
    "play_sound": False,
    "session_label": "",
    "completed_today": 0,
    "just_finished": False,
    "durations": {
        "Focus": 25,
        "Short Break": 5,
        "Long Break": 15,
        "Custom": 25,
    },
}

for _k, _v in _DEFAULTS.items():
    if _k not in st.session_state:
        st.session_state[_k] = _v


# ═══════════════════════════════════════════════════════════════════
#  GOOGLE SHEETS  –  helper functions
# ═══════════════════════════════════════════════════════════════════

_SCOPES = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive.readonly",
]
_HEADERS = ["Date", "Start Time", "End Time", "Mode", "Duration (min)", "Label"]


def _sheets_configured() -> bool:
    """Return True when both secrets blocks exist."""
    try:
        _ = st.secrets["gcp_service_account"]
        _ = st.secrets["sheets"]["spreadsheet_id"]
        return True
    except Exception:
        return False


@st.cache_resource(show_spinner=False)
def _get_worksheet():
    """Open the first sheet, adding a header row if blank."""
    try:
        creds = Credentials.from_service_account_info(
            dict(st.secrets["gcp_service_account"]), scopes=_SCOPES
        )
        client = gspread.authorize(creds)
        ws = client.open_by_key(st.secrets["sheets"]["spreadsheet_id"]).sheet1
        existing = ws.get_all_values()
        if not existing:
            ws.append_row(_HEADERS)
        elif existing[0] != _HEADERS:
            ws.insert_row(_HEADERS, 1)
        return ws
    except Exception:
        return None


def log_session(
    mode: str,
    start: datetime,
    end: datetime,
    duration_min: float,
    label: str = "",
) -> bool:
    if not _sheets_configured():
        return False
    ws = _get_worksheet()
    if ws is None:
        return False
    try:
        ws.append_row(
            [
                start.strftime("%Y-%m-%d"),
                start.strftime("%H:%M:%S"),
                end.strftime("%H:%M:%S"),
                mode,
                round(duration_min, 1),
                label.strip(),
            ]
        )
        return True
    except Exception:
        return False


@st.cache_data(ttl=20, show_spinner=False)
def fetch_history() -> pd.DataFrame:
    if not _sheets_configured():
        return pd.DataFrame()
    ws = _get_worksheet()
    if ws is None:
        return pd.DataFrame()
    try:
        records = ws.get_all_records()
        if not records:
            return pd.DataFrame(columns=_HEADERS)
        df = pd.DataFrame(records)
        df["Duration (min)"] = pd.to_numeric(
            df["Duration (min)"], errors="coerce"
        ).fillna(0)
        df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
        return df.dropna(subset=["Date"])
    except Exception:
        return pd.DataFrame()


# ═══════════════════════════════════════════════════════════════════
#  SOUND  —  soft bell chord via Web Audio API
# ═══════════════════════════════════════════════════════════════════

def play_bell():
    components.html(
        """
<script>
(function(){
  try {
    var ctx = new (window.AudioContext || window.webkitAudioContext)();
    var notes = [
      {f:523.25, t:0,    d:2.0},
      {f:659.25, t:0.12, d:2.0},
      {f:784.00, t:0.22, d:2.2},
      {f:1046.5, t:0.34, d:2.4}
    ];
    notes.forEach(function(n){
      var osc  = ctx.createOscillator();
      var gain = ctx.createGain();
      osc.connect(gain);
      gain.connect(ctx.destination);
      osc.type = 'sine';
      osc.frequency.value = n.f;
      gain.gain.setValueAtTime(0, ctx.currentTime + n.t);
      gain.gain.linearRampToValueAtTime(0.2, ctx.currentTime + n.t + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + n.t + n.d);
      osc.start(ctx.currentTime + n.t);
      osc.stop(ctx.currentTime + n.t + n.d + 0.1);
    });
  } catch(e){}
})();
</script>
""",
        height=0,
    )


# ═══════════════════════════════════════════════════════════════════
#  TIMER TICK  —  runs on every Streamlit rerun
# ═══════════════════════════════════════════════════════════════════

st.session_state.just_finished = False

if st.session_state.running and st.session_state.end_time:
    remaining = st.session_state.end_time - time.time()
    st.session_state.time_left = max(0.0, remaining)

    if st.session_state.time_left <= 0:
        # ── Session complete ──────────────────────────────────────
        st.session_state.running = False
        st.session_state.play_sound = True
        st.session_state.just_finished = True

        end_now = datetime.now()
        mode    = st.session_state.mode
        dur     = st.session_state.durations[mode]
        start   = st.session_state.session_start or (end_now - timedelta(minutes=dur))

        logged = log_session(mode, start, end_now, dur, st.session_state.session_label)
        if logged:
            fetch_history.clear()   # invalidate cached history

        st.session_state.completed_today += 1
        st.session_state.session_start = None
        st.session_state.end_time      = None

# ── Auto-refresh every second while running ───────────────────────
if st.session_state.running:
    st_autorefresh(interval=1_000, limit=None, key="pomodoro_tick")

# ═══════════════════════════════════════════════════════════════════
#  HEADER
# ═══════════════════════════════════════════════════════════════════

st.markdown('<p class="page-title">🌸 Study Timer</p>', unsafe_allow_html=True)
st.markdown(
    '<p class="page-subtitle">focus · rest · repeat</p>', unsafe_allow_html=True
)

# ═══════════════════════════════════════════════════════════════════
#  NAVIGATION TABS
# ═══════════════════════════════════════════════════════════════════

tab_timer, tab_history = st.tabs(["⏱  Timer", "📊  History"])

# ╔═══════════════════════════════════════════════════════════════╗
# ║  TAB 1 — TIMER                                               ║
# ╚═══════════════════════════════════════════════════════════════╝
with tab_timer:

    # ── Mode selector ────────────────────────────────────────────
    MODES = ["Focus", "Short Break", "Long Break", "Custom"]
    mode_cols = st.columns(len(MODES))
    for i, m in enumerate(MODES):
        with mode_cols[i]:
            is_active = st.session_state.mode == m
            if st.button(
                m,
                key=f"mode_{m}",
                use_container_width=True,
                type="primary" if is_active else "secondary",
                disabled=st.session_state.running,
            ):
                st.session_state.mode      = m
                st.session_state.time_left = st.session_state.durations[m] * 60
                st.session_state.end_time  = None
                st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    mode = st.session_state.mode

    # ── Duration settings ─────────────────────────────────────────
    if mode == "Custom":
        cust = st.number_input(
            "Duration (minutes)",
            min_value=1,
            max_value=300,
            value=int(st.session_state.durations["Custom"]),
            step=1,
            disabled=st.session_state.running,
            key="custom_dur_input",
        )
        if cust != st.session_state.durations["Custom"]:
            st.session_state.durations["Custom"] = cust
            if not st.session_state.running:
                st.session_state.time_left = cust * 60
    else:
        with st.expander("⚙️  Adjust durations", expanded=False):
            c1, c2, c3 = st.columns(3)
            with c1:
                f_d = st.number_input(
                    "Focus (min)", 1, 180,
                    int(st.session_state.durations["Focus"]), 1, key="f_d",
                    disabled=st.session_state.running,
                )
            with c2:
                sb_d = st.number_input(
                    "Short Break (min)", 1, 60,
                    int(st.session_state.durations["Short Break"]), 1, key="sb_d",
                    disabled=st.session_state.running,
                )
            with c3:
                lb_d = st.number_input(
                    "Long Break (min)", 1, 120,
                    int(st.session_state.durations["Long Break"]), 1, key="lb_d",
                    disabled=st.session_state.running,
                )
            if not st.session_state.running:
                changed = (
                    f_d  != st.session_state.durations["Focus"]
                    or sb_d != st.session_state.durations["Short Break"]
                    or lb_d != st.session_state.durations["Long Break"]
                )
                st.session_state.durations["Focus"]       = f_d
                st.session_state.durations["Short Break"] = sb_d
                st.session_state.durations["Long Break"]  = lb_d
                if changed:
                    st.session_state.time_left = st.session_state.durations[mode] * 60

    # ── Session label ─────────────────────────────────────────────
    label_val = st.text_input(
        "Session topic",
        value=st.session_state.session_label,
        placeholder="What are you studying?",
        key="label_input",
        disabled=st.session_state.running,
    )
    st.session_state.session_label = label_val

    st.markdown("<hr>", unsafe_allow_html=True)

    # ── Timer display ─────────────────────────────────────────────
    tl   = int(st.session_state.time_left)
    mins = tl // 60
    secs = tl % 60
    timer_str = f"{mins:02d}:{secs:02d}"
    css_cls   = "running" if st.session_state.running else ("done" if tl == 0 else "")

    st.markdown(
        f"""
        <div class="timer-wrap">
            <div class="timer-mode-label">{mode}</div>
            <div class="timer-digits {css_cls}">{timer_str}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # ── Completion banner ─────────────────────────────────────────
    if st.session_state.just_finished:
        st.markdown(
            '<div class="done-banner">✨ Session complete! Great work.</div>',
            unsafe_allow_html=True,
        )

    # ── Sound trigger ─────────────────────────────────────────────
    if st.session_state.play_sound:
        play_bell()
        st.session_state.play_sound = False

    # ── Controls ──────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    ctrl1, ctrl2, ctrl3 = st.columns([1, 1, 1])

    with ctrl1:
        if not st.session_state.running:
            if st.button("▶  Start", key="start_btn", use_container_width=True, type="primary"):
                st.session_state.running       = True
                st.session_state.session_start = datetime.now()
                st.session_state.end_time      = time.time() + st.session_state.time_left
                st.rerun()
        else:
            if st.button("⏸  Pause", key="pause_btn", use_container_width=True, type="primary"):
                # time_left already updated in the tick above
                st.session_state.running  = False
                st.session_state.end_time = None
                st.rerun()

    with ctrl2:
        if st.session_state.running:
            if st.button("⏹  Stop", key="stop_btn", use_container_width=True):
                st.session_state.running       = False
                st.session_state.end_time      = None
                st.session_state.session_start = None
                st.session_state.time_left     = st.session_state.durations[mode] * 60
                st.rerun()
        else:
            if st.button("↺  Reset", key="reset_btn", use_container_width=True):
                st.session_state.time_left     = st.session_state.durations[mode] * 60
                st.session_state.end_time      = None
                st.session_state.session_start = None
                st.rerun()

    with ctrl3:
        st.markdown(
            f"""
            <div class="stat-card" style="padding:0.65rem 0.8rem;">
                <div class="stat-num">{st.session_state.completed_today}</div>
                <div class="stat-lbl">Done today</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    # ── Sheets status note ────────────────────────────────────────
    if not _sheets_configured():
        st.markdown("<br>", unsafe_allow_html=True)
        st.info(
            "⚠️  Google Sheets not configured — sessions won't be saved to history yet.  "
            "See the **README** for setup instructions.",
            icon=None,
        )


# ╔═══════════════════════════════════════════════════════════════╗
# ║  TAB 2 — HISTORY                                             ║
# ╚═══════════════════════════════════════════════════════════════╝
with tab_history:

    if not _sheets_configured():
        st.markdown(
            """
            <div style="text-align:center;padding:3rem;color:#c4b6e0;">
                <div style="font-size:2.5rem;margin-bottom:1rem;">🔑</div>
                <div style="font-size:1.05rem;color:#8272b8;font-weight:500;">
                    Google Sheets not connected
                </div>
                <div style="font-size:0.85rem;margin-top:0.6rem;line-height:1.6;">
                    Add your credentials to <code>.streamlit/secrets.toml</code>.<br>
                    Full instructions are in the <b>README.md</b>.
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        col_ref, _ = st.columns([1, 3])
        with col_ref:
            if st.button("🔄  Refresh", key="refresh_hist"):
                fetch_history.clear()
                st.rerun()

        df = fetch_history()

        if df.empty:
            st.markdown(
                """
                <div style="text-align:center;padding:3rem;color:#c4b6e0;">
                    <div style="font-size:2.8rem;margin-bottom:1rem;">📭</div>
                    <div style="font-size:1.05rem;">No sessions logged yet.</div>
                    <div style="font-size:0.85rem;margin-top:0.5rem;">
                        Complete a timer to see your history here.
                    </div>
                </div>
                """,
                unsafe_allow_html=True,
            )
        else:
            today      = pd.Timestamp.now().normalize()
            week_start = today - pd.Timedelta(days=today.dayofweek)

            today_mins   = df[df["Date"] >= today]["Duration (min)"].sum()
            week_mins    = df[df["Date"] >= week_start]["Duration (min)"].sum()
            total_sess   = len(df)
            total_focus  = df[df["Mode"] == "Focus"]["Duration (min)"].sum()

            def fmt_time(m: float) -> str:
                h = int(m) // 60
                r = int(m) % 60
                return f"{h}h {r}m" if h > 0 else f"{r}m"

            # ── Stats cards ───────────────────────────────────────
            s1, s2, s3, s4 = st.columns(4)
            for col, (num, lbl) in zip(
                [s1, s2, s3, s4],
                [
                    (fmt_time(today_mins), "Today"),
                    (fmt_time(week_mins),  "This week"),
                    (str(total_sess),      "Sessions"),
                    (fmt_time(total_focus),"Focus time"),
                ],
            ):
                with col:
                    st.markdown(
                        f"""
                        <div class="stat-card">
                            <div class="stat-num">{num}</div>
                            <div class="stat-lbl">{lbl}</div>
                        </div>
                        """,
                        unsafe_allow_html=True,
                    )

            st.markdown("<br>", unsafe_allow_html=True)

            # ── Daily focus bar chart ─────────────────────────────
            focus_df = df[df["Mode"] == "Focus"].copy()
            if not focus_df.empty:
                daily = (
                    focus_df.groupby(focus_df["Date"].dt.date)["Duration (min)"]
                    .sum()
                    .reset_index()
                )
                daily.columns = ["Date", "Minutes"]
                daily = daily.sort_values("Date").tail(14)

                fig = go.Figure(
                    go.Bar(
                        x=daily["Date"],
                        y=daily["Minutes"],
                        marker=dict(
                            color="rgba(160,141,212,0.65)",
                            line=dict(color="rgba(124,106,170,0.85)", width=1),
                        ),
                        hovertemplate="<b>%{x}</b><br>%{y:.0f} min<extra></extra>",
                    )
                )
                fig.update_layout(
                    title=dict(
                        text="Daily Focus — last 14 days",
                        font=dict(family="DM Sans", color="#6b5b95", size=14),
                    ),
                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="rgba(255,255,255,0.35)",
                    font=dict(family="DM Sans", color="#a89bc2"),
                    xaxis=dict(showgrid=False, tickfont=dict(size=11)),
                    yaxis=dict(
                        gridcolor="rgba(107,91,149,0.08)",
                        title="Minutes",
                        zeroline=False,
                    ),
                    height=270,
                    margin=dict(l=10, r=10, t=45, b=10),
                    bargap=0.32,
                )
                st.plotly_chart(fig, use_container_width=True)

            # ── Mode breakdown donut ──────────────────────────────
            mode_totals = df.groupby("Mode")["Duration (min)"].sum().reset_index()
            if len(mode_totals) > 1:
                fig2 = px.pie(
                    mode_totals,
                    values="Duration (min)",
                    names="Mode",
                    hole=0.55,
                    color_discrete_sequence=["#a08dd4", "#c8b4f0", "#e3d8ff", "#7060a8"],
                )
                fig2.update_layout(
                    title=dict(
                        text="Time by Mode",
                        font=dict(family="DM Sans", color="#6b5b95", size=14),
                    ),
                    paper_bgcolor="rgba(0,0,0,0)",
                    font=dict(family="DM Sans", color="#a89bc2"),
                    height=270,
                    margin=dict(l=10, r=10, t=45, b=10),
                    legend=dict(font=dict(size=11)),
                )
                fig2.update_traces(textfont=dict(family="DM Sans"))
                st.plotly_chart(fig2, use_container_width=True)

            # ── Session log table ─────────────────────────────────
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown(
                '<p class="section-head">Session Log</p>', unsafe_allow_html=True
            )

            disp = df.copy()
            disp["Date"] = disp["Date"].dt.strftime("%b %d, %Y")
            if "Start Time" in disp.columns:
                disp = disp.sort_values("Start Time", ascending=False)

            cols_to_show = [c for c in ["Date", "Start Time", "Mode", "Duration (min)", "Label"] if c in disp.columns]
            st.dataframe(
                disp[cols_to_show],
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Date":           st.column_config.TextColumn("Date",     width="medium"),
                    "Start Time":     st.column_config.TextColumn("Time",     width="small"),
                    "Mode":           st.column_config.TextColumn("Mode",     width="medium"),
                    "Duration (min)": st.column_config.NumberColumn("Duration", format="%.0f min", width="small"),
                    "Label":          st.column_config.TextColumn("Label",    width="large"),
                },
            )

            # ── Export ────────────────────────────────────────────
            export = df.copy()
            export["Date"] = export["Date"].dt.strftime("%Y-%m-%d")
            st.download_button(
                "⬇️  Export CSV",
                data=export.to_csv(index=False),
                file_name=f"study_history_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
            )
