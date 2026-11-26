import streamlit as st
import os
import sys
import json
import subprocess
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config

# ──────────────────────────────────────────────
# Page Config & Theme
# ──────────────────────────────────────────────
st.set_page_config(
    page_title="OptiPriceRL | Dynamic Pricing with RL",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Each product gets its own colour identity, used across the whole app
COMMODITY_COLORS = {
    "electronics": {"main": "#22d3ee", "alt": "#3b82f6"},
    "grocery":     {"main": "#4ade80", "alt": "#a3e635"},
    "fashion":     {"main": "#f472b6", "alt": "#c084fc"},
    "furniture":   {"main": "#fb923c", "alt": "#facc15"},
}


def commodity_color(name: str, key: str = "main") -> str:
    return COMMODITY_COLORS.get(name, {"main": "#a78bfa", "alt": "#60a5fa"})[key]


st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@500;600;700;800&family=DM+Sans:wght@400;500;600&display=swap');

    :root {
        --violet: #8b5cf6;
        --pink: #ec4899;
        --cyan: #22d3ee;
        --lime: #a3e635;
        --amber: #fbbf24;
        --bg-1: #0b0720;
        --bg-2: #160f3a;
        --card: rgba(255, 255, 255, 0.05);
        --card-border: rgba(255, 255, 255, 0.12);
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    /* ---------- Background with soft colour glows ---------- */
    .stApp {
        background:
            radial-gradient(circle at 12% 8%, rgba(139, 92, 246, 0.35) 0%, transparent 40%),
            radial-gradient(circle at 88% 14%, rgba(236, 72, 153, 0.28) 0%, transparent 38%),
            radial-gradient(circle at 70% 85%, rgba(34, 211, 238, 0.22) 0%, transparent 40%),
            radial-gradient(circle at 10% 90%, rgba(163, 230, 53, 0.12) 0%, transparent 35%),
            linear-gradient(180deg, var(--bg-1) 0%, var(--bg-2) 100%);
        background-attachment: fixed;
    }
    .main { background: transparent; }

    /* ---------- Type ---------- */
    h1, h2, h3, h4 {
        font-family: 'Outfit', sans-serif !important;
        color: #ffffff !important;
        font-weight: 700 !important;
        letter-spacing: -0.01em;
    }
    p, li, span, label { color: #d9d4f5 !important; }
    .stMarkdown { color: #d9d4f5; }
    strong, b { color: #ffffff; }

    /* ---------- Hero ---------- */
    .hero-title {
        font-family: 'Outfit', sans-serif;
        font-size: 4.2rem;
        font-weight: 800;
        text-align: center;
        line-height: 1.05;
        margin: 0.5rem 0 0.4rem 0;
        background: linear-gradient(90deg, #22d3ee, #8b5cf6, #ec4899, #fbbf24, #22d3ee);
        background-size: 300% auto;
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: shimmer 8s linear infinite;
    }
    @keyframes shimmer {
        to { background-position: 300% center; }
    }
    .hero-sub {
        text-align: center;
        font-size: 1.3rem;
        color: #c4b5fd !important;
        margin-bottom: 2rem;
    }
    @media (prefers-reduced-motion: reduce) {
        .hero-title { animation: none; }
    }

    /* ---------- Metric cards (each with its own colour) ---------- */
    .metric-card {
        position: relative;
        overflow: hidden;
        background: var(--card);
        backdrop-filter: blur(10px);
        border: 1px solid var(--card-border);
        border-radius: 20px;
        padding: 1.5rem 1.2rem;
        text-align: center;
        box-shadow: 0 10px 30px rgba(0,0,0,0.35);
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .metric-card::before {
        content: "";
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 5px;
        background: var(--accent, linear-gradient(90deg, #22d3ee, #8b5cf6));
    }
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 16px 40px rgba(139, 92, 246, 0.35);
    }
    .metric-value {
        font-family: 'Outfit', sans-serif;
        font-size: 2.6rem;
        font-weight: 800;
        margin: 0.3rem 0;
        background: var(--accent, linear-gradient(90deg, #22d3ee, #8b5cf6));
        -webkit-background-clip: text;
        background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-label {
        font-size: 0.85rem;
        font-weight: 600;
        color: #c4b5fd !important;
        letter-spacing: 0.04em;
    }
    .metric-note { color: #9a93c9 !important; font-size: 0.8rem; }

    /* ---------- Callout boxes ---------- */
    .info-box, .success-box, .warning-box {
        padding: 1.2rem 1.5rem;
        border-radius: 0 16px 16px 0;
        margin: 1rem 0;
        border-left: 5px solid;
    }
    .info-box {
        background: linear-gradient(90deg, rgba(34, 211, 238, 0.16), rgba(139, 92, 246, 0.08));
        border-color: #22d3ee;
    }
    .success-box {
        background: linear-gradient(90deg, rgba(74, 222, 128, 0.16), rgba(163, 230, 53, 0.06));
        border-color: #4ade80;
    }
    .warning-box {
        background: linear-gradient(90deg, rgba(251, 191, 36, 0.18), rgba(236, 72, 153, 0.07));
        border-color: #fbbf24;
    }

    /* ---------- Commodity cards ---------- */
    .commodity-card {
        position: relative;
        background: var(--card);
        backdrop-filter: blur(10px);
        border: 1px solid var(--card-border);
        border-radius: 22px;
        padding: 1.6rem;
        height: 100%;
        transition: all 0.25s ease;
    }
    .commodity-card:hover {
        transform: translateY(-5px);
        border-color: var(--c, #a78bfa);
        box-shadow: 0 0 32px var(--glow, rgba(167, 139, 250, 0.35));
    }
    .icon-bubble {
        width: 62px; height: 62px;
        display: flex; align-items: center; justify-content: center;
        border-radius: 18px;
        font-size: 2rem;
        margin-bottom: 0.8rem;
        background: var(--grad, linear-gradient(135deg, #8b5cf6, #ec4899));
        box-shadow: 0 8px 20px rgba(0,0,0,0.35);
    }
    .chip {
        display: inline-block;
        padding: 0.18rem 0.7rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        color: #0b0720 !important;
        background: var(--c, #a78bfa);
    }

    /* ---------- Section header ---------- */
    .section-header {
        font-family: 'Outfit', sans-serif;
        font-size: 1.9rem;
        font-weight: 700;
        color: #ffffff;
        margin-bottom: 0.5rem;
        padding-bottom: 0.45rem;
        display: inline-block;
        border-bottom: 4px solid transparent;
        border-image: linear-gradient(90deg, #22d3ee, #8b5cf6, #ec4899) 1;
    }

    /* ---------- Sidebar ---------- */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1a0f4a 0%, #0b0720 100%);
        border-right: 1px solid rgba(139, 92, 246, 0.35);
    }
    section[data-testid="stSidebar"] .stRadio label {
        padding: 0.55rem 0.8rem;
        border-radius: 12px;
        transition: background 0.2s;
    }
    section[data-testid="stSidebar"] .stRadio label:hover {
        background: rgba(139, 92, 246, 0.22);
    }

    /* ---------- Buttons ---------- */
    .stButton > button {
        background: linear-gradient(90deg, #8b5cf6, #ec4899);
        color: white;
        border: none;
        border-radius: 14px;
        font-weight: 700;
        padding: 0.7rem 1.5rem;
        transition: all 0.2s;
    }
    .stButton > button:hover {
        background: linear-gradient(90deg, #7c3aed, #db2777);
        box-shadow: 0 8px 24px rgba(236, 72, 153, 0.45);
        transform: translateY(-2px);
        color: white;
    }

    /* ---------- Tabs ---------- */
    .stTabs [data-baseweb="tab-list"] { gap: 10px; }
    .stTabs [data-baseweb="tab"] {
        background: rgba(255, 255, 255, 0.07);
        border-radius: 12px;
        color: #c4b5fd;
        padding: 0.65rem 1.3rem;
        font-weight: 600;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #22d3ee, #8b5cf6) !important;
        color: white !important;
    }
    .stTabs [data-baseweb="tab-highlight"] { display: none; }

    /* ---------- Sliders / metrics / misc ---------- */
    div[data-testid="stMetric"] {
        background: var(--card);
        border: 1px solid var(--card-border);
        border-radius: 16px;
        padding: 1rem 1.2rem;
    }
    div[data-testid="stMetricValue"] {
        color: #22d3ee !important;
        font-family: 'Outfit', sans-serif;
    }

    code {
        background: rgba(139, 92, 246, 0.2) !important;
        color: #f0abfc !important;
        border-radius: 6px;
        padding: 0.15rem 0.4rem;
    }

    .feature-card {
        background: var(--card);
        border: 1px solid var(--card-border);
        border-radius: 20px;
        padding: 1.4rem 1.5rem;
        height: 100%;
        border-top: 5px solid var(--c, #8b5cf6);
    }
    /* ---------- Single-page navigation ---------- */
    html { scroll-behavior: smooth; }
    .nav-links { display: flex; flex-direction: column; gap: 0.35rem; }
    .nav-links a {
        text-decoration: none;
        color: #e9e5ff !important;
        padding: 0.55rem 0.8rem;
        border-radius: 12px;
        font-weight: 500;
        transition: background 0.2s;
    }
    .nav-links a:hover { background: rgba(139, 92, 246, 0.28); }
    .section-divider {
        height: 4px;
        border: none;
        border-radius: 4px;
        margin: 3.5rem 0 2.5rem 0;
        background: linear-gradient(90deg, transparent, #22d3ee, #8b5cf6, #ec4899, transparent);
        opacity: 0.7;
    }
    @media (prefers-reduced-motion: reduce) { html { scroll-behavior: auto; } }
</style>
""", unsafe_allow_html=True)


# ──────────────────────────────────────────────
# Helper Functions
# ──────────────────────────────────────────────
def load_qtable(commodity: str):
    path = Path(f"qtable_{commodity}.json")
    if path.exists():
        with open(path) as f:
            return json.load(f)
    return None


def get_commodity_icon(name: str) -> str:
    icons = {
        "electronics": "💻",
        "grocery": "🛒",
        "fashion": "👗",
        "furniture": "🛋️"
    }
    return icons.get(name, "📦")


def hex_to_rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return f"rgba({r},{g},{b},{alpha})"


# ──────────────────────────────────────────────
# Sidebar Navigation
# ──────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📈 OptiPriceRL")
    st.caption("Reinforcement Learning · Dynamic Pricing")
    st.markdown("---")
    st.markdown("### Jump to")
    st.markdown(
        """
        <div class="nav-links">
            <a href="#overview">🏠 Overview</a>
            <a href="#how-it-works">🧠 How It Works</a>
            <a href="#training">⚙️ Training Center</a>
            <a href="#results">📊 Results & Analytics</a>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown("### Project Status")
    st.success("4 Q-tables pre-trained")
    st.info("Ready for interactive use")
    st.markdown("---")
    st.caption("Built with Q-Learning + Streamlit")
    st.caption("© 2026 OptiPriceRL")


# ──────────────────────────────────────────────
# PAGE 1: Home & Overview
# ──────────────────────────────────────────────
def section_overview():
    st.markdown("<div id='overview'></div>", unsafe_allow_html=True)
    st.markdown("<div class='hero-title'>📈 OptiPriceRL</div>", unsafe_allow_html=True)
    st.markdown("<p class='hero-sub'>Reinforcement Learning for Intelligent Dynamic Pricing</p>", unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
        <strong>What is this project?</strong><br>
        OptiPriceRL is a complete tabular <b>Q-Learning</b> system that learns optimal pricing strategies 
        for e-commerce products by interacting with a realistic simulated market. 
        The agent observes inventory, competitor prices, demand signals and seasonality — 
        then decides the best price to maximise long-term profit.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""
        <div class="metric-card" style="--accent: linear-gradient(90deg,#22d3ee,#3b82f6);">
            <div class="metric-label">Commodities</div>
            <div class="metric-value">4</div>
            <div class="metric-note">Electronics · Grocery · Fashion · Furniture</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("""
        <div class="metric-card" style="--accent: linear-gradient(90deg,#4ade80,#a3e635);">
            <div class="metric-label">State Dimensions</div>
            <div class="metric-value">5</div>
            <div class="metric-note">Inventory · Demand · Competitor · Day · Price</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        st.markdown("""
        <div class="metric-card" style="--accent: linear-gradient(90deg,#f472b6,#c084fc);">
            <div class="metric-label">Action Space</div>
            <div class="metric-value">10</div>
            <div class="metric-note">Discrete price levels per product</div>
        </div>
        """, unsafe_allow_html=True)
    with col4:
        st.markdown("""
        <div class="metric-card" style="--accent: linear-gradient(90deg,#fb923c,#facc15);">
            <div class="metric-label">Training Episodes</div>
            <div class="metric-value">500</div>
            <div class="metric-note">Per commodity (pre-trained)</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown("<div class='section-header'>Supported Product Categories</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    cols = st.columns(4)
    for idx, (key, com) in enumerate(config.COMMODITIES.items()):
        with cols[idx]:
            elasticity = com["elasticity"]
            behavior = "High volume, thin margins" if elasticity < -2 else \
                       "Balanced pricing" if elasticity < -1.5 else \
                       "Premium positioning"
            c1 = commodity_color(key, "main")
            c2 = commodity_color(key, "alt")
            st.markdown(f"""
            <div class="commodity-card" style="--c:{c1}; --glow:{hex_to_rgba(c1, 0.4)}; --grad:linear-gradient(135deg,{c1},{c2});">
                <div class="icon-bubble">{get_commodity_icon(key)}</div>
                <h3 style="margin:0; color:#ffffff;">{com['name']}</h3>
                <p style="margin:0.4rem 0 1rem 0;"><span class="chip">{behavior}</span></p>
                <div style="font-size:0.85rem; color:#9a93c9; line-height:1.8;">
                    Base Cost: <b style="color:#ffffff;">${com['base_cost']}</b><br>
                    Price Range: <b style="color:#ffffff;">${com['price_min']} – ${com['price_max']}</b><br>
                    Elasticity: <b style="color:{c1};">{elasticity}</b>
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br><br>", unsafe_allow_html=True)

    st.markdown("<div class='section-header'>Key Features</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    f1, f2, f3 = st.columns(3)
    with f1:
        st.markdown("""
        <div class="feature-card" style="--c:#22d3ee;">
            <h4>🎯 Realistic Market Simulation</h4>
            <p>Demand is driven by price elasticity curves, competitor effects,
            day-of-week seasonality and random noise — creating a challenging environment.</p>
        </div>
        """, unsafe_allow_html=True)
    with f2:
        st.markdown("""
        <div class="feature-card" style="--c:#ec4899;">
            <h4>🧠 Experience Replay</h4>
            <p>The agent stores transitions in a circular buffer and learns from
            random minibatches, improving sample efficiency and stability.</p>
        </div>
        """, unsafe_allow_html=True)
    with f3:
        st.markdown("""
        <div class="feature-card" style="--c:#a3e635;">
            <h4>📉 Smart Exploration</h4>
            <p>Epsilon-greedy with exponential decay starts fully exploratory and
            gradually becomes a greedy profit-maximising policy.</p>
        </div>
        """, unsafe_allow_html=True)


# ──────────────────────────────────────────────
# PAGE 2: How It Works
# ──────────────────────────────────────────────
def section_how():
    st.markdown("<div id='how-it-works'></div>", unsafe_allow_html=True)
    st.markdown("<div class='section-header'>How OptiPriceRL Works</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
        The system models pricing as a <b>Markov Decision Process</b>. 
        At every timestep the agent observes the current market state, 
        chooses a price, receives a reward, and updates its Q-table using the Bellman equation.
    </div>
    """, unsafe_allow_html=True)

    tab1, tab2, tab3, tab4 = st.tabs(["State Space", "Action Space", "Reward Design", "Learning Algorithm"])

    with tab1:
        st.subheader("State Representation")
        st.write("The continuous market situation is discretised into a compact state key that the Q-table can index.")

        st.markdown("""
        | Dimension              | Buckets | Description                                      |
        |------------------------|---------|--------------------------------------------------|
        | **Inventory Level**    | 5       | How full the warehouse is (0 → max capacity)      |
        | **Demand Estimate**    | 5       | Current estimated demand intensity               |
        | **Competitor Price**   | 5       | Where the competitor is currently pricing        |
        | **Day of Week**        | 7       | Captures weekly seasonality patterns             |
        | **Current Price**      | 10      | The price the agent is currently offering        |
        """)

        st.markdown("""
        <div class="success-box">
            <b>Resulting state key example:</b> <code>3_2_4_5_7</code><br>
            This means: medium-high inventory, moderate demand, high competitor price, 
            Friday, and a relatively high current price.
        </div>
        """, unsafe_allow_html=True)

    with tab2:
        st.subheader("Action Space")
        st.write("For each commodity the agent can choose among **10 discrete price levels** evenly spaced between the product’s minimum and maximum allowed price.")

        for key, com in config.COMMODITIES.items():
            prices = [round(com["price_min"] + i * (com["price_max"] - com["price_min"]) / 9, 2) for i in range(10)]
            st.markdown(f"**{get_commodity_icon(key)} {com['name']}**  →  `{prices}`")

        st.markdown("""
        <div class="warning-box">
            Discrete actions keep the Q-table manageable while still giving the agent 
            enough flexibility to find profitable pricing strategies.
        </div>
        """, unsafe_allow_html=True)

    with tab3:
        st.subheader("Reward Function")
        st.write("The reward is carefully designed to balance short-term profit with long-term inventory health and competitive positioning.")

        st.latex(r"""
        R = (P - C) \times U \;\; + \;\; \underbrace{(-50)}_{\text{stockout}} \;\; + \;\; \underbrace{(-10)}_{\text{overstock}} \;\; + \;\; \underbrace{(+5)}_{\text{undercut}}
        """)

        st.markdown("""
        - **(P − C) × U** — Core profit (Price minus Cost times Units sold)
        - **−50** — Heavy penalty when inventory hits zero (stockout)
        - **−10** — Soft penalty when inventory exceeds 90 % of capacity
        - **+5**  — Small bonus for pricing below the competitor (encourages competitive aggression)
        """)

        st.markdown("""
        <div class="info-box">
            This multi-objective reward forces the agent to learn nuanced strategies: 
            hold high prices when demand is inelastic, discount when inventory is high, 
            and react intelligently to competitor moves.
        </div>
        """, unsafe_allow_html=True)

    with tab4:
        st.subheader("Q-Learning Update Rule")
        st.write("The agent maintains a table of expected future rewards for every (state, action) pair and updates it using the classic Bellman equation with experience replay.")

        st.latex(r"""
        Q(s,a) \leftarrow Q(s,a) + \alpha \Big[ r + \gamma \max_{a'} Q(s',a') - Q(s,a) \Big]
        """)

        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Learning Rate (α)", "0.10")
        with c2:
            st.metric("Discount Factor (γ)", "0.95")
        with c3:
            st.metric("Final ε", "0.05")

        st.markdown("""
        **Training loop (simplified):**
        1. Observe state → encode to key  
        2. Select action with ε-greedy policy  
        3. Apply price → environment returns next state + reward  
        4. Store transition in replay buffer  
        5. Sample minibatch and update Q-values  
        6. Decay ε after each episode  
        """)

        st.success("After ~500 episodes the agent converges to a stable, high-profit pricing policy for each commodity.")


# ──────────────────────────────────────────────
# PAGE 4: Training Center
# ──────────────────────────────────────────────
def section_training():
    st.markdown("<div id='training'></div>", unsafe_allow_html=True)
    st.markdown("<div class='section-header'>Training & Evaluation Center</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
        Train a fresh Q-learning agent from scratch or evaluate an existing Q-table. 
        Training runs the full environment loop with experience replay and epsilon decay.
    </div>
    """, unsafe_allow_html=True)

    train_col, eval_col = st.columns(2)

    with train_col:
        st.subheader("🚀 Train New Agent")
        commodity_train = st.selectbox(
            "Commodity to train",
            list(config.COMMODITIES.keys()),
            format_func=lambda x: f"{get_commodity_icon(x)} {config.COMMODITIES[x]['name']}",
            key="train_com"
        )
        episodes = st.slider("Number of Episodes", 50, 500, 200, 50)

        if st.button("Start Training", use_container_width=True):
            with st.spinner(f"Training agent on {commodity_train} for {episodes} episodes… this may take a minute"):
                result = subprocess.run(
                    [
                        sys.executable, "train.py",
                        "--commodity", commodity_train,
                        "--episodes", str(episodes),
                        "--output", f"qtable_{commodity_train}.json"
                    ],
                    capture_output=True,
                    text=True,
                    cwd="."
                )
                if result.returncode == 0:
                    st.success(f"✅ Training completed successfully for **{commodity_train}**!")
                    st.balloons()
                    if result.stdout:
                        st.code(result.stdout[-1500:], language="text")
                else:
                    st.error("Training failed")
                    st.code(result.stderr or result.stdout)

    with eval_col:
        st.subheader("🧪 Evaluate Trained Model")
        commodity_eval = st.selectbox(
            "Commodity to evaluate",
            list(config.COMMODITIES.keys()),
            format_func=lambda x: f"{get_commodity_icon(x)} {config.COMMODITIES[x]['name']}",
            key="eval_com"
        )

        q_path = f"qtable_{commodity_eval}.json"
        if Path(q_path).exists():
            st.success(f"Q-table found: `{q_path}`")
        else:
            st.warning("No Q-table found for this commodity. Train first.")

        if st.button("Run Evaluation", use_container_width=True):
            if not Path(q_path).exists():
                st.error("Please train the model first.")
            else:
                with st.spinner("Running evaluation episodes…"):
                    result = subprocess.run(
                        [
                            sys.executable, "evaluate.py",
                            "--commodity", commodity_eval,
                            "--qtable", q_path
                        ],
                        capture_output=True,
                        text=True,
                        cwd="."
                    )
                    if result.returncode == 0:
                        st.success("Evaluation finished")
                        st.code(result.stdout, language="text")
                    else:
                        st.error("Evaluation failed")
                        st.code(result.stderr or result.stdout)


# ──────────────────────────────────────────────
# PAGE 5: Results & Analytics
# ──────────────────────────────────────────────
def section_results():
    st.markdown("<div id='results'></div>", unsafe_allow_html=True)
    st.markdown("<div class='section-header'>Results & Analytics</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown("""
    <div class="info-box">
        The project ships with pre-trained Q-tables for all four commodities and a comprehensive 
        performance report generated by <code>plot.py</code>.
    </div>
    """, unsafe_allow_html=True)

    if Path("pricing_report.png").exists():
        st.subheader("📈 Performance Report")
        st.image("pricing_report.png", caption="Full training curves, price distributions, margin analysis & epsilon decay", use_container_width=True)
    else:
        st.warning("Report image not found. Click the button below to generate it.")

    if st.button("🔄 Regenerate Analytics Report"):
        with st.spinner("Running plot.py … generating full analytics report"):
            result = subprocess.run([sys.executable, "plot.py"], capture_output=True, text=True, cwd=".")
            if result.returncode == 0 and Path("pricing_report.png").exists():
                st.success("Report generated successfully!")
                st.image("pricing_report.png", use_container_width=True)
            else:
                st.error("Failed to generate report")
                st.code(result.stderr or result.stdout)

    st.markdown("---")
    st.subheader("Pre-trained Q-Tables")

    qcols = st.columns(4)
    for i, key in enumerate(config.COMMODITIES.keys()):
        with qcols[i]:
            path = f"qtable_{key}.json"
            exists = Path(path).exists()
            size = Path(path).stat().st_size // 1024 if exists else 0
            c1 = commodity_color(key, "main")
            c2 = commodity_color(key, "alt")
            st.markdown(f"""
            <div class="commodity-card" style="text-align:center; --c:{c1}; --glow:{hex_to_rgba(c1, 0.4)}; --grad:linear-gradient(135deg,{c1},{c2});">
                <div class="icon-bubble" style="margin:0 auto 0.8rem auto;">{get_commodity_icon(key)}</div>
                <h4 style="margin:0.3rem 0;">{config.COMMODITIES[key]['name']}</h4>
                <p style="color:{'#4ade80' if exists else '#f87171'}; font-size:0.95rem; font-weight:600;">
                    {'✅ Ready' if exists else '❌ Missing'}
                </p>
                <p style="color:#9a93c9; font-size:0.8rem;">{size} KB</p>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("""
    <div class="success-box">
        <b>What the agent typically learns</b><br><br>
        • <b>Furniture</b> (low elasticity) → prefers high prices and protects margin<br>
        • <b>Grocery</b> (high elasticity) → pushes volume with aggressive pricing<br>
        • <b>Electronics & Fashion</b> → balanced strategies that react strongly to competitor moves and inventory levels
    </div>
    """, unsafe_allow_html=True)



# ──────────────────────────────────────────────
# Render all sections on one page
# ──────────────────────────────────────────────
DIVIDER = "<hr class='section-divider'>"

section_overview()
st.markdown(DIVIDER, unsafe_allow_html=True)
section_how()
st.markdown(DIVIDER, unsafe_allow_html=True)
section_training()
st.markdown(DIVIDER, unsafe_allow_html=True)
section_results()
