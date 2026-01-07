import streamlit as st
import pandas as pd
import json
import os
import random
from datetime import datetime
import time
from collections import Counter

# =========================================================
# 1. PAGE CONFIG & DARK THEME STYLING
# =========================================================
st.set_page_config(page_title="EGYGRILLZ OS v5.2", layout="wide")

st.markdown("""
<style>
    /* IMPORT FONTS */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600&family=Lora:wght@500;600&display=swap');

    /* 1. GLOBAL DARK RESET */
    .stApp {
        background-color: #0E1117;
        color: #FAFAFA;
        font-family: 'Inter', sans-serif;
    }

    /* 2. TEXT COLORS */
    h1, h2, h3, h4, p, label, .stMarkdown, div[data-testid="stMarkdownContainer"] p {
        color: #FAFAFA !important;
    }
    
    /* 3. ALERTS / INFO BOXES */
    .stAlert {
        background-color: #262730 !important;
        border: 1px solid #444444 !important;
        color: #FAFAFA !important;
    }
    .stAlert [data-testid="stMarkdownContainer"] {
        color: #FAFAFA !important;
    }
    .stAlert svg {
        fill: #FAFAFA !important;
    }

    /* 4. METRICS */
    div[data-testid="metric-container"] {
        background-color: #262730 !important;
        border: 1px solid #444444 !important;
        color: #FAFAFA !important;
        border-radius: 6px;
    }
    div[data-testid="stMetricValue"] {
        color: #FAFAFA !important;
    }
    label[data-testid="stMetricLabel"] {
        color: #AAAAAA !important;
    }

    /* 5. INPUTS & DROPDOWNS */
    input, textarea, div[data-baseweb="select"] > div {
        background-color: #262730 !important;
        color: #FAFAFA !important;
        border-color: #444444 !important;
    }
    div[data-baseweb="popover"] div, div[data-baseweb="menu"] div {
        color: #FAFAFA !important;
        background-color: #262730 !important;
    }

    /* 6. BUTTONS (GENERAL) */
    div[data-testid="stButton"] button {
        background-color: #262730 !important;
        color: #FAFAFA !important;
        border: 1px solid #444444 !important;
        border-radius: 12px;
        height: 40px;
        transition: all 0.2s;
        /* PERMANENT FIX FOR NUMBERS: */
        white-space: nowrap !important; 
        padding: 0px 2px !important;
        font-size: 14px !important;
    }
    div[data-testid="stButton"] button:hover {
        border-color: #FFFFFF !important;
        color: #FFFFFF !important;
    }

    /* 7. PRIMARY BUTTONS */
    button[kind="primary"] {
        background-color: #FFFFFF !important;
        color: #000000 !important;
        border: none !important;
        font-weight: 700 !important;
    }
    button[kind="primary"]:hover {
        background-color: #E0E0E0 !important;
    }

    /* 8. SLIDER */
    div[data-testid="stSlider"] p {
        color: #FAFAFA !important; 
        font-weight: 600 !important;
    }

    /* 9. SIDEBAR */
    section[data-testid="stSidebar"] {
        background-color: #161920 !important;
        border-right: 1px solid #333333;
    }
    
    /* Branding Header */
    .branding-header {
        font-family: 'Lora', serif;
        font-size: 3rem;
        font-weight: 700;
        color: #FFFFFF;
        margin-bottom: 0px;
        text-align: center;
        margin-top: 10px;
    }
    .branding-sub {
        font-family: 'Inter', sans-serif;
        font-size: 1.1rem;
        color: #AAAAAA;
        letter-spacing: 3px;
        margin-top: -5px;
        margin-bottom: 30px;
        text-align: center;
    }
</style>
""", unsafe_allow_html=True)

# =========================================================
# 2. DATA MANAGEMENT
# =========================================================
CONFIG_FILE = "grillz_config.json"
ORDERS_FILE = "grillz_orders.json"
PRESETS_FILE = "grillz_presets.json"
USERS_FILE = "grillz_users.json"

DEFAULT_CONFIG = {
    "gold_rate": 4100.0, "silver_rate": 100.0, 
    "cost_design": 200.0, "cost_print_chrome": 40.0, "cost_print_titanium": 40.0, "cost_milling": 250.0,
    "rate_resin_gold": 600.0, "rate_labor_gold": 50.0,
    "rate_resin_silver": 150.0, "rate_labor_silver": 20.0,
    "c_enamel_1": 40.0, "p_enamel_1": 200.0, 
    "c_enamel_2": 70.0, "p_enamel_2": 350.0, 
    "c_enamel_3": 300.0, "p_enamel_3": 750.0,
    "c_laser_s": 10.0, "p_laser_s": 200.0, 
    "c_laser_m": 50.0, "p_laser_m": 450.0, 
    "c_laser_l": 80.0, "p_laser_l": 700.0,
    "c_plate_black": 60.0, "p_plate_black": 400.0, "c_plate_white": 60.0, "p_plate_white": 400.0,
    "c_plate_rose": 40.0, "p_plate_rose": 300.0, "c_plate_yellow": 40.0, "p_plate_yellow": 300.0, "c_plate_silv": 30.0, "p_plate_silv": 200.0,
    "c_anod_1": 50.0, "p_anod_1": 300.0, "c_anod_2": 70.0, "p_anod_2": 350.0, "c_anod_3": 90.0, "p_anod_3": 450.0,
    "c_flush": 5.0, "p_flush": 150.0, "c_prong": 10.0, "p_prong": 200.0, "c_bezel": 15.0, "p_bezel": 250.0,
    "c_pave": 600.0, "p_pave": 1000.0, "c_channel": 800.0, "p_channel": 1500.0,
    "cost_cz": 0.5, "price_cz": 50.0, "cost_mois": 100.0, "price_mois": 300.0, "cost_nat": 500.0, "price_nat": 1500.0,
    "p_rush": 1000.0, "p_impression": 200.0, "p_consult": 1000.0
}

DEFAULT_USERS = {
    "admin": {"password": "admin", "role": "admin"},
    "staff": {"password": "staff", "role": "staff"}
}

COUNTRY_CODES = ["+20 (Egypt)", "+1 (USA)", "+44 (UK)", "+971 (UAE)", "+966 (KSA)", "+965 (Kuwait)", "+974 (Qatar)"]

def load_json(file, default):
    if os.path.exists(file):
        try:
            with open(file, "r") as f:
                data = json.load(f)
                if file == CONFIG_FILE:
                    merged = default.copy()
                    merged.update(data)
                    return merged
                return data
        except: return default
    return default

def save_json(file, data):
    with open(file, "w") as f: json.dump(data, f, indent=4)

if 'config' not in st.session_state: st.session_state['config'] = load_json(CONFIG_FILE, DEFAULT_CONFIG)
if 'orders' not in st.session_state: st.session_state['orders'] = load_json(ORDERS_FILE, [])
if 'presets' not in st.session_state: st.session_state['presets'] = load_json(PRESETS_FILE, {})
if 'users_db' not in st.session_state: st.session_state['users_db'] = load_json(USERS_FILE, DEFAULT_USERS)

if 'cart' not in st.session_state: st.session_state['cart'] = []
if 'auth_status' not in st.session_state: st.session_state['auth_status'] = None
if 'username' not in st.session_state: st.session_state['username'] = None
if 'user_role' not in st.session_state: st.session_state['user_role'] = None
if 'selected_teeth' not in st.session_state: st.session_state['selected_teeth'] = []

# --- WIDGET DEFAULTS ---
defaults = {
    'w_mat': "Silver 925", 'w_des': "Basic (Solid)",
    'w_enamel': False, 'w_e_lvl': "Basic Design",
    'w_plate': False, 'w_p_col': "Yellow",
    'w_laser': False, 'w_l_sz': "Compact Design",
    'w_anod': False, 'w_a_col': "1 Color",
    'w_d_style': "None", 
    'w_d_set': "Flush", 'w_d_gem': "CZ", 'w_d_cnt': 1,
    'w_io_style': "Pave", 'w_io_gem': "CZ",
    'preset_target_qty': None
}
for k, v in defaults.items():
    if k not in st.session_state: st.session_state[k] = v

C = st.session_state['config']

# =========================================================
# 3. HELPER: LOGO RENDERER
# =========================================================
def render_logo():
    c1, c2, c3 = st.columns([4, 1, 4]) 
    with c2:
        if os.path.exists("logo_white.png"):
            st.image("logo_white.png", use_container_width=True)
        elif os.path.exists("logo_white.jpg"):
            st.image("logo_white.jpg", use_container_width=True)
        else:
            st.warning("logo_white.png not found")

# =========================================================
# 4. INVOICE GEN
# =========================================================
def generate_invoice(client, phone, items, total, order_id, notes="", is_internal=False, total_cost=0, profit=0):
    date_str = datetime.now().strftime("%Y-%m-%d %H:%M")
    L_W = 35; R_W = 12; FULL_W = L_W + R_W + 3
    
    lines = []
    lines.append("=" * FULL_W)
    if is_internal:
        lines.append(f"{'ADMIN PROFIT REPORT':^{FULL_W}}")
    else:
        lines.append(f"{'EGYGRILLZ STUDIO':^{FULL_W}}")
        lines.append(f"{'BEYOND JEWELRY':^{FULL_W}}")
    lines.append("=" * FULL_W)
    lines.append(f"Order: {order_id}")
    lines.append(f"Date:  {date_str}")
    lines.append(f"Name:  {client}")
    lines.append(f"Phone: {phone}")
    lines.append("-" * FULL_W)
    lines.append(f"{'ITEM SPECIFICATION':<{L_W}} | {'PRICE':>{R_W}}")
    lines.append("-" * FULL_W)
    
    for item in items:
        name = item['Item']; price_fmt = f"{item['Price']:,}"
        lines.append(f"{name:<{L_W}} | {price_fmt:>{R_W}}")
        mat = item.get('Material', '')
        if mat != "Service":
            lines.append(f" > Mat: {mat}")
            lines.append(f" > Des: {item.get('Design', '-')}")
        if item.get('Details'):
            for d in item['Details']: lines.append(f"   + {d}")
        
        if is_internal:
            lines.append("." * FULL_W)
            lines.append(" [COST ANALYSIS]")
            lines.append(f" Total Cost: {item['Cost']:,.2f}")
            lines.append(f" Net Profit: {item['Price']-item['Cost']:,.2f}")
            log_str = item.get('Math_Log', '')
            for chunk in log_str.split(' | '): lines.append(f" > {chunk}")
            lines.append("." * FULL_W)
        lines.append("-" * FULL_W)

    total_fmt = f"{total:,} EGP"
    lines.append(f"{'ORDER TOTAL':<{L_W}} | {total_fmt:>{R_W}}")
    
    if notes:
        lines.append("=" * FULL_W)
        lines.append("NOTES:")
        import textwrap
        wrapped = textwrap.wrap(notes, width=FULL_W)
        for w_line in wrapped: lines.append(f" {w_line}")
    
    if is_internal:
        lines.append("=" * FULL_W)
        lines.append("PROFITABILITY SUMMARY")
        lines.append(f"{'Revenue':<{L_W}} : {total:,.2f}")
        lines.append(f"{'Cost':<{L_W}}    : {total_cost:,.2f}")
        lines.append(f"{'NET PROFIT':<{L_W}} : {profit:,.2f}")
        margin = (profit/total*100) if total > 0 else 0
        lines.append(f"{'MARGIN':<{L_W}} : {margin:.1f}%")
        
    lines.append("=" * FULL_W)
    return "\n".join(lines)

# =========================================================
# 5. AUTH SCREEN
# =========================================================
if not st.session_state['auth_status']:
    render_logo()
    st.markdown("<h2 style='text-align: center;'>STUDIO ACCESS</h2>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns([1, 2, 1])
    with c2:
        user = st.text_input("Username")
        pw = st.text_input("Password", type="password")
        if st.button("Login", type="primary", use_container_width=True):
            users_db = st.session_state['users_db']
            if user in users_db and users_db[user]['password'] == pw:
                st.session_state['auth_status'] = True
                st.session_state['username'] = user
                st.session_state['user_role'] = users_db[user]['role']
                st.rerun()
            else: st.error("Access Denied")
    st.stop()

# =========================================================
# 6. SIDEBAR
# =========================================================
with st.sidebar:
    st.caption(f"User: {st.session_state['username']}")
    
    if st.session_state['presets']:
        with st.expander("Saved Designs"):
            to_del = st.selectbox("Delete Preset", ["Select..."] + list(st.session_state['presets'].keys()))
            if to_del != "Select...":
                if st.button(f"Delete '{to_del}'"):
                    del st.session_state['presets'][to_del]
                    save_json(PRESETS_FILE, st.session_state['presets'])
                    st.success("Deleted!")
                    st.rerun()

    if st.session_state['user_role'] == 'admin':
        st.markdown("---")
        with st.expander("Admin Configuration"):
            st.info("Config v5.2")
            if st.button("Force Save Config"):
                save_json(CONFIG_FILE, C)
                st.toast("Saved")
        
        # --- ADMIN CONTROLS ---
        with st.expander("Base Costs"):
            C["cost_design"] = st.number_input("Design", value=C["cost_design"])
            C["cost_print_chrome"] = st.number_input("Print Chrome", value=C["cost_print_chrome"])
            C["cost_print_titanium"] = st.number_input("Print Ti", value=C["cost_print_titanium"])
            C["cost_milling"] = st.number_input("Milling", value=C["cost_milling"])
            st.markdown("**Casting**")
            C["rate_resin_gold"] = st.number_input("Resin (Gold)", value=C["rate_resin_gold"])
            C["rate_labor_gold"] = st.number_input("Labor (Gold)", value=C["rate_labor_gold"])
            C["rate_resin_silver"] = st.number_input("Resin (Silver)", value=C["rate_resin_silver"])
            C["rate_labor_silver"] = st.number_input("Labor (Silver)", value=C["rate_labor_silver"])

        with st.expander("Plating"):
            C["c_plate_black"] = st.number_input("Cost Black", value=C["c_plate_black"])
            C["p_plate_black"] = st.number_input("Price Black", value=C["p_plate_black"])
            C["c_plate_white"] = st.number_input("Cost White", value=C["c_plate_white"])
            C["p_plate_white"] = st.number_input("Price White", value=C["p_plate_white"])
            C["c_plate_rose"] = st.number_input("Cost Rose", value=C["c_plate_rose"])
            C["p_plate_rose"] = st.number_input("Price Rose", value=C["p_plate_rose"])
            C["c_plate_yellow"] = st.number_input("Cost Yellow", value=C["c_plate_yellow"])
            C["p_plate_yellow"] = st.number_input("Price Yellow", value=C["p_plate_yellow"])
            C["c_plate_silv"] = st.number_input("Cost Silver", value=C["c_plate_silv"])
            C["p_plate_silv"] = st.number_input("Price Silver", value=C["p_plate_silv"])

        with st.expander("Stones"):
            C["c_flush"] = st.number_input("Flush C", value=C["c_flush"])
            C["p_flush"] = st.number_input("Flush P", value=C["p_flush"])
            C["c_prong"] = st.number_input("Prong C", value=C["c_prong"])
            C["p_prong"] = st.number_input("Prong P", value=C["p_prong"])
            C["c_bezel"] = st.number_input("Bezel C", value=C["c_bezel"])
            C["p_bezel"] = st.number_input("Bezel P", value=C["p_bezel"])
            C["c_pave"] = st.number_input("Pave C", value=C["c_pave"])
            C["p_pave"] = st.number_input("Pave P", value=C["p_pave"])
            C["c_channel"] = st.number_input("Channel C", value=C["c_channel"])
            C["p_channel"] = st.number_input("Channel P", value=C["p_channel"])
            C["cost_cz"] = st.number_input("CZ C", value=C["cost_cz"])
            C["price_cz"] = st.number_input("CZ P", value=C["price_cz"])
            C["cost_mois"] = st.number_input("Mois C", value=C["cost_mois"])
            C["price_mois"] = st.number_input("Mois P", value=C["price_mois"])
            C["cost_nat"] = st.number_input("Nat C", value=C["cost_nat"])
            C["price_nat"] = st.number_input("Nat P", value=C["price_nat"])

        with st.expander("Enamel & Laser"):
            C["c_enamel_1"] = st.number_input("Basic C", value=C["c_enamel_1"])
            C["p_enamel_1"] = st.number_input("Basic P", value=C["p_enamel_1"])
            C["c_enamel_2"] = st.number_input("Soph. C", value=C["c_enamel_2"])
            C["p_enamel_2"] = st.number_input("Soph. P", value=C["p_enamel_2"])
            C["c_enamel_3"] = st.number_input("Exq. C", value=C["c_enamel_3"])
            C["p_enamel_3"] = st.number_input("Exq. P", value=C["p_enamel_3"])
            C["c_laser_s"] = st.number_input("Compact C", value=C["c_laser_s"])
            C["p_laser_s"] = st.number_input("Compact P", value=C["p_laser_s"])
            C["c_laser_m"] = st.number_input("Refined C", value=C["c_laser_m"])
            C["p_laser_m"] = st.number_input("Refined P", value=C["p_laser_m"])
            C["c_laser_l"] = st.number_input("Premium C", value=C["c_laser_l"])
            C["p_laser_l"] = st.number_input("Premium P", value=C["p_laser_l"])

        with st.expander("Anodize & Services"):
            C["c_anod_1"] = st.number_input("Anod 1 C", value=C["c_anod_1"])
            C["p_anod_1"] = st.number_input("Anod 1 P", value=C["p_anod_1"])
            C["c_anod_2"] = st.number_input("Anod 2 C", value=C["c_anod_2"])
            C["p_anod_2"] = st.number_input("Anod 2 P", value=C["p_anod_2"])
            C["c_anod_3"] = st.number_input("Anod 3 C", value=C["c_anod_3"])
            C["p_anod_3"] = st.number_input("Anod 3 P", value=C["p_anod_3"])
            C["p_rush"] = st.number_input("Rush Fee", value=C["p_rush"])
            C["p_impression"] = st.number_input("Impression Fee", value=C["p_impression"])
            C["p_consult"] = st.number_input("Consult Fee (Hr)", value=C["p_consult"])

        if st.button("SAVE ALL CONFIG"):
            save_json(CONFIG_FILE, C)
            st.success("Configuration Saved!")
            st.rerun()

    st.divider()
    if st.button("Logout"):
        st.session_state['auth_status'] = None
        st.rerun()

# =========================================================
# 7. MAIN APP LAYOUT
# =========================================================
render_logo()
st.markdown('<p class="branding-header">EGYGRILLZ STUDIO</p>', unsafe_allow_html=True)
st.markdown('<p class="branding-sub">BEYOND JEWELRY</p>', unsafe_allow_html=True)
st.divider()

tabs = ["New Order", "Order History", "Previous Designs"]
if st.session_state['user_role'] == 'admin': tabs.append("Dashboard")
active_tab = st.tabs(tabs)

# --- TAB 1: NEW ORDER ---
with active_tab[0]:
    st.subheader("1. Customer Information")
    c1, c2, c3 = st.columns([2, 1, 2])
    with c1: client_name = st.text_input("Client Name")
    with c2: country_code = st.selectbox("Code", COUNTRY_CODES)
    with c3: phone_num = st.text_input("Phone Number")
    
    st.markdown("---")
    uploaded_file = st.file_uploader("Submit Reference Files (Scan/STL/Image/PDF/ZIP)", type=None) 
    file_path = None; file_name = None
    if uploaded_file:
        if not os.path.exists("order_files"): os.makedirs("order_files")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        file_name = uploaded_file.name
        safe_name = f"{timestamp}_{file_name}".replace(" ", "_")
        file_path = os.path.join("order_files", safe_name)
        with open(file_path, "wb") as f: f.write(uploaded_file.getbuffer())
        st.success(f"File Attached: {file_name}")

    st.divider()
    
    col_build, col_cart = st.columns([1.4, 1])
    
    with col_build:
        st.subheader("2. Configure Grillz")
        
        # PRESET LOADER
        preset_names = ["-- Custom --"] + list(st.session_state['presets'].keys())
        sel_preset = st.selectbox("Load Saved Design", preset_names)
        
        if sel_preset != "-- Custom --":
            data = st.session_state['presets'][sel_preset]
            if st.session_state.get('last_preset') != sel_preset:
                st.session_state['w_mat'] = data.get('mat', "Silver 925")
                st.session_state['w_des'] = data.get('des', "Basic (Solid)")
                st.session_state['w_d_style'] = data.get('d_style', "None")
                st.session_state['w_d_set'] = data.get('d_set', "Flush")
                st.session_state['w_d_gem'] = data.get('d_gem', "CZ")
                st.session_state['w_d_cnt'] = data.get('d_cnt', 1)
                st.session_state['w_io_style'] = data.get('io_style', "Pave")
                st.session_state['w_io_gem'] = data.get('io_gem', "CZ")
                st.session_state['w_enamel'] = data.get('enamel', False)
                st.session_state['w_e_lvl'] = data.get('e_lvl', "Basic Design")
                st.session_state['w_plate'] = data.get('plate', False)
                st.session_state['w_p_col'] = data.get('p_col', "Yellow")
                st.session_state['w_laser'] = data.get('laser', False)
                st.session_state['w_l_sz'] = data.get('l_sz', "Compact Design")
                st.session_state['w_anod'] = data.get('anod', False)
                st.session_state['w_a_col'] = data.get('a_col', "1 Color")
                st.session_state['preset_target_qty'] = data.get('qty_req', None)
                st.session_state['last_preset'] = sel_preset
                st.rerun()
        else:
             if st.session_state.get('last_preset') != "-- Custom --":
                st.session_state['preset_target_qty'] = None
                st.session_state['last_preset'] = "-- Custom --"
                st.rerun()

        # TEETH SELECTOR
        def toggle_tooth(t_num):
            if t_num in st.session_state['selected_teeth']: st.session_state['selected_teeth'].remove(t_num)
            else: st.session_state['selected_teeth'].append(t_num)
        
        req_qty = st.session_state.get('preset_target_qty', None)
        if req_qty: st.info(f"Target: Select exactly {req_qty} teeth for this design.")
        else: st.caption("Kindly Choose Teeth (ISO/FDI System 11-48)")

        u_cols = st.columns(16)
        upper_order = [18,17,16,15,14,13,12,11,21,22,23,24,25,26,27,28]
        for i, col in enumerate(u_cols):
            t = upper_order[i]
            label = f"{str(t)[0]} {str(t)[1]}"
            is_sel = t in st.session_state['selected_teeth']
            bt = "primary" if is_sel else "secondary"
            col.button(label, key=f"u_{t}", type=bt, on_click=toggle_tooth, args=(t,), use_container_width=True)

        l_cols = st.columns(16)
        lower_order = [48,47,46,45,44,43,42,41,31,32,33,34,35,36,37,38]
        for i, col in enumerate(l_cols):
            t = lower_order[i]
            label = f"{str(t)[0]} {str(t)[1]}"
            is_sel = t in st.session_state['selected_teeth']
            bt = "primary" if is_sel else "secondary"
            col.button(label, key=f"l_{t}", type=bt, on_click=toggle_tooth, args=(t,), use_container_width=True)
        
        qty = len(st.session_state['selected_teeth'])
        if qty == 0: st.warning("Kindly Choose Teeth")
        else:
            sorted_teeth = sorted(st.session_state['selected_teeth'])
            teeth_str = ", ".join(str(t) for t in sorted_teeth)
            if req_qty and qty != req_qty: st.error(f"Mismatch: Preset requires {req_qty} teeth. You selected {qty}.")
            else: st.success(f"Teeth Chosen: {qty} Units ({teeth_str})")

        st.markdown("---")

        m1, m2 = st.columns([1, 1.5]) 
        mat = m1.selectbox("Select Material", ["Cobalt Chrome", "Titanium", "Aluminum", "Silver 925", "Gold 18K"], key='w_mat')
        complexity_options = ["Basic (Solid)", "Simple (Window)", "Medium (Drip)", "Hard (Flower)", "Complex (Snake)", "Master (Mermaid)"]
        des = m2.select_slider("Choose Design", options=complexity_options, key='w_des')
        
        if mat == "Gold 18K":
            st.markdown("### Daily Gold Rate")
            C['gold_rate'] = st.number_input("Price per gram", value=C['gold_rate'])
        elif mat == "Silver 925":
            st.markdown("### Daily Silver Rate")
            C['silver_rate'] = st.number_input("Price per gram", value=C['silver_rate']) 

        des_mult = {"Basic (Solid)": 1.0, "Simple (Window)": 1.05, "Medium (Drip)": 1.10, "Hard (Flower)": 1.15, "Complex (Snake)": 1.25, "Master (Mermaid)": 1.40}
        mult = des_mult[des]

        base_c = 0.0; base_p = 0.0
        math_logs = []
        
        if mat == "Cobalt Chrome": base_c = C["cost_design"] + C["cost_print_chrome"]; base_p = base_c * 4.2
        elif mat == "Titanium": base_c = C["cost_design"] + C["cost_print_titanium"]; base_p = base_c * 8.4
        elif mat == "Aluminum": base_c = C["cost_design"] + C["cost_milling"]; base_p = base_c * 3.5
        elif mat == "Silver 925": base_c = C["cost_design"] + C["rate_resin_silver"]*0.25 + C["rate_labor_silver"]*2.3 + C["silver_rate"]*2.3; base_p = base_c * 2.8
        elif mat == "Gold 18K": base_c = C["cost_design"] + C["rate_resin_gold"]*0.1 + C["rate_labor_gold"]*1.0 + C["gold_rate"]*1.0; base_p = base_c * 2.8
        
        base_p = base_p * mult
        math_logs.append(f"Base: {mat} | Base C: {base_c:.1f} | Base P: {base_p:.1f}")

        xtra_c = 0.0; xtra_p = 0.0 
        flat_c = 0.0; flat_p = 0.0 
        details = []

        if mat in ["Silver 925", "Gold 18K"]:
            with st.expander("Stones & Diamonds"):
                d_type = st.radio("Style", ["None", "Single Stone", "Iced Out"], horizontal=True, key='w_d_style')
                
                if d_type == "Single Stone":
                    ss_set = st.selectbox("Setting", ["Flush", "Prong", "Bezel"], key='w_d_set')
                    ss_gem = st.selectbox("Gem", ["CZ", "Moissanite", "Natural"], key='w_d_gem')
                    ss_cnt = st.number_input("Total Stones (Whole Design)", 1, 100, 1, key='w_d_cnt')
                    
                    s_cost_gem = C["cost_cz"] if ss_gem=="CZ" else (C["cost_mois"] if ss_gem=="Moissanite" else C["cost_nat"])
                    s_price_gem = C["price_cz"] if ss_gem=="CZ" else (C["price_mois"] if ss_gem=="Moissanite" else C["price_nat"])
                    s_cost_set = C["c_flush"] if ss_set=="Flush" else (C["c_prong"] if ss_set=="Prong" else C["c_bezel"])
                    s_price_set = C["p_flush"] if ss_set=="Flush" else (C["p_prong"] if ss_set=="Prong" else C["p_bezel"])
                    
                    flat_c += ss_cnt * (s_cost_gem + s_cost_set)
                    flat_p += ss_cnt * (s_price_gem + s_price_set)
                    
                    details.append(f"{ss_cnt}x {ss_gem} {ss_set} (+{flat_p:,} EGP)")
                    math_logs.append(f"Flat Addon: {ss_cnt}x {ss_gem} | C: {flat_c} | P: {flat_p}")
                    
                elif d_type == "Iced Out":
                    io_sty = st.selectbox("Style", ["Pave", "Channel"], key='w_io_style')
                    io_gem = st.selectbox("Gem", ["CZ", "Moissanite", "Natural"], key='w_io_gem')
                    io_cost_set = C["c_pave"] if io_sty=="Pave" else C["c_channel"]
                    io_price_set = C["p_pave"] if io_sty=="Pave" else C["p_channel"]
                    est_stones = 30
                    s_cost_gem = C["cost_cz"] if io_gem=="CZ" else (C["cost_mois"] if io_gem=="Moissanite" else C["cost_nat"])
                    s_price_gem = s_cost_gem * 2.5 
                    line_c = io_cost_set + (est_stones * s_cost_gem); line_p = io_price_set + (est_stones * s_price_gem)
                    xtra_c += line_c; xtra_p += line_p
                    details.append(f"Iced Out {io_sty}/{io_gem} (+{line_p:,} EGP)")
                    math_logs.append(f"Addon: Iced | C: {line_c} | P: {line_p}")

        with st.expander("Final Touch"):
            use_enamel = st.checkbox("Enamel", key='w_enamel')
            if use_enamel:
                e_lvl = st.selectbox("Level", ["Basic Design", "Sophisticated Design", "Exquisite Design"], key='w_e_lvl')
                if e_lvl == "Basic Design": ec, ep = C["c_enamel_1"], C["p_enamel_1"]
                elif e_lvl == "Sophisticated Design": ec, ep = C["c_enamel_2"], C["p_enamel_2"]
                else: ec, ep = C["c_enamel_3"], C["p_enamel_3"]
                xtra_c += ec; xtra_p += ep
                details.append(f"Enamel: {e_lvl} (+{ep:,} EGP)")
                math_logs.append(f"Addon: Enamel | C: {ec} | P: {ep}")

            use_plate = st.checkbox("Plating", key='w_plate')
            if use_plate:
                p_col = st.selectbox("Color", ["Black", "White", "Rose", "Yellow", "Silver"], key='w_p_col')
                if p_col == "Black": pc, pp = C["c_plate_black"], C["p_plate_black"]
                elif p_col == "White": pc, pp = C["c_plate_white"], C["p_plate_white"]
                elif p_col == "Rose": pc, pp = C["c_plate_rose"], C["p_plate_rose"]
                elif p_col == "Yellow": pc, pp = C["c_plate_yellow"], C["p_plate_yellow"]
                else: pc, pp = C["c_plate_silv"], C["p_plate_silv"]
                xtra_c += pc; xtra_p += pp
                details.append(f"Plate {p_col} (+{pp:,} EGP)")
                math_logs.append(f"Addon: Plate | C: {pc} | P: {pp}")

            use_laser = st.checkbox("Laser Engraving", key='w_laser')
            if use_laser:
                l_sz = st.selectbox("Size", ["Compact Design", "Refined Design", "Premium Design"], key='w_l_sz')
                if l_sz == "Compact Design": lc, lp = C["c_laser_s"], C["p_laser_s"]
                elif l_sz == "Refined Design": lc, lp = C["c_laser_m"], C["p_laser_m"]
                else: lc, lp = C["c_laser_l"], C["p_laser_l"]
                xtra_c += lc; xtra_p += lp
                details.append(f"Laser: {l_sz} (+{lp:,} EGP)")
                math_logs.append(f"Addon: Laser | C: {lc} | P: {lp}")

            if mat in ["Titanium", "Aluminum"]:
                use_anod = st.checkbox("Anodize", key='w_anod')
                if use_anod:
                    a_col = st.selectbox("Anodize Type", ["1 Color", "2 Colors", "Multi"], key='w_a_col')
                    if "1" in a_col: ac, ap = C["c_anod_1"], C["p_anod_1"]
                    elif "2" in a_col: ac, ap = C["c_anod_2"], C["p_anod_2"]
                    else: ac, ap = C["c_anod_3"], C["p_anod_3"]
                    xtra_c += ac; xtra_p += ap
                    details.append(f"Anodize {a_col} (+{ap:,} EGP)")
                    math_logs.append(f"Addon: Anodize | C: {ac} | P: {ap}")

        unit_cost = base_c + xtra_c
        unit_price_raw = base_p + xtra_p
        unit_price_final = 50 * round(unit_price_raw / 50)
        if unit_price_final == 0 and unit_price_raw > 0: unit_price_final = 50
        
        total_line_cost = (unit_cost * qty) + flat_c
        total_line_price = (unit_price_final * qty) + flat_p
        
        st.info(f"Price Per Piece: {unit_price_final:,} | Number of Pieces: {qty} | Add-ons (Flat): {flat_p:,} | TOTAL: {total_line_price:,} EGP")
        
        c_add, c_save = st.columns(2)
        if c_add.button("Add to Cart", type="primary", use_container_width=True):
            if qty == 0: st.error("Kindly Choose Teeth!")
            elif req_qty and qty != req_qty: st.error(f"Cannot Add: Preset requires exactly {req_qty} teeth. You selected {qty}.")
            else:
                if qty == 1: desc = f"Tooth #{teeth_str} (Single)"
                else: desc = f"Teeth: {teeth_str} ({qty} units)"
                
                full_log = " | ".join(math_logs)
                item = {
                    "Item": desc, "Material": mat, "Design": des, "Details": details,
                    "Cost": total_line_cost, "Price": total_line_price, "Math_Log": full_log
                }
                st.session_state['cart'].append(item)
                st.session_state['selected_teeth'] = [] 
                st.session_state['preset_target_qty'] = None
                st.toast("Item Added!")
                st.rerun()

        with c_save.expander("Save Design"):
            new_preset_name = st.text_input("Name (e.g. Gold Drip)")
            if st.button("Save Preset"):
                if new_preset_name:
                    preset_data = {
                        "mat": mat, "des": des,
                        "qty_req": qty,
                        "d_style": st.session_state['w_d_style'],
                        "d_set": st.session_state['w_d_set'],
                        "d_gem": st.session_state['w_d_gem'],
                        "d_cnt": st.session_state['w_d_cnt'],
                        "io_style": st.session_state['w_io_style'],
                        "io_gem": st.session_state['w_io_gem'],
                        "enamel": st.session_state['w_enamel'],
                        "e_lvl": st.session_state['w_e_lvl'],
                        "plate": st.session_state['w_plate'],
                        "p_col": st.session_state['w_p_col'],
                        "laser": st.session_state['w_laser'],
                        "l_sz": st.session_state['w_l_sz'],
                        "anod": st.session_state.get('w_anod', False),
                        "a_col": st.session_state.get('w_a_col', "1 Color")
                    }
                    st.session_state['presets'][new_preset_name] = preset_data
                    save_json(PRESETS_FILE, st.session_state['presets'])
                    st.success(f"Saved: {new_preset_name}")
                    time.sleep(1)
                    st.rerun()

        st.markdown("---")
        srv_map = {
            "Golden Rush Service": "Golden Rush Service",
            "Impression Service": "Impression Service",
            "Consultation Fee": "Consultation Fee"
        }
        srv_name_key = st.selectbox("Service", list(srv_map.keys()))
        
        if st.button("Add Service"):
            sc, sp = 0, 0
            if srv_name_key == "Golden Rush Service": sp = C["p_rush"]
            elif srv_name_key == "Impression Service": sp = C["p_impression"]
            elif srv_name_key == "Consultation Fee": sp = C["p_consult"]
            
            s_item = {
                "Item": srv_name_key, "Material": "Service", "Design": "-", "Details": ["Service Fee"],
                "Cost": 0, "Price": sp, "Math_Log": "Service Fee"
            }
            st.session_state['cart'].append(s_item)
            st.rerun()

    with col_cart:
        st.subheader("3. Order Overview")
        if not st.session_state['cart']: st.info("Your Order Summary is Currently Empty")
        else:
            cart_df = pd.DataFrame(st.session_state['cart'])
            for i, row in cart_df.iterrows():
                with st.container():
                    c_a, c_b, c_c = st.columns([3, 1.5, 0.5])
                    c_a.write(f"**{row['Item']}**")
                    c_a.caption(f"{row['Material']}")
                    c_b.write(f"{row['Price']:,}")
                    if c_c.button("x", key=f"del_{i}"):
                        st.session_state['cart'].pop(i)
                        st.rerun()
                    if row['Details']: st.caption(", ".join(row['Details']))
                    st.divider()

            grand_total = cart_df["Price"].sum()
            total_prod_cost = cart_df["Cost"].sum()
            net_profit = grand_total - total_prod_cost
            st.metric("Order Total", f"{grand_total:,.0f} EGP")
            
            order_notes = st.text_area("Notes / Instructions")

            if st.session_state['username'] == 'admin':
                with st.expander("Live Profit Margin (Admin Only)"):
                    live_margin = (net_profit / grand_total * 100) if grand_total > 0 else 0
                    st.write(f"Prod. Cost: {total_prod_cost:,.2f} EGP")
                    st.write(f"Net Profit: {net_profit:,.2f} EGP")
                    if live_margin < 30: st.error(f"Margin: {live_margin:.1f}% (Low)")
                    elif live_margin < 50: st.warning(f"Margin: {live_margin:.1f}% (OK)")
                    else: st.success(f"Margin: {live_margin:.1f}% (Great)")

            if st.button("Complete Your Order", type="primary", use_container_width=True):
                if not client_name: st.error("Enter Client Name!")
                else:
                    oid = str(random.randint(10000000, 99999999))
                    full_phone = f"{country_code.split(' ')[0]} {phone_num}"
                    
                    order_obj = {
                        "id": oid, "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                        "client": client_name, "phone": full_phone,
                        "file_path": file_path, "file_name": file_name,
                        "items": st.session_state['cart'], "total": int(grand_total),
                        "cost": float(total_prod_cost), "profit": float(net_profit), "notes": order_notes
                    }
                    st.session_state['orders'].append(order_obj)
                    save_json(ORDERS_FILE, st.session_state['orders'])
                    
                    receipt = generate_invoice(client_name, full_phone, st.session_state['cart'], grand_total, oid, order_notes)
                    st.session_state['cart'] = [] 
                    st.success(f"Order #{oid} Saved!")
                    st.download_button("Download Receipt", data=receipt, file_name=f"Invoice_{oid}.txt")
                    
            if st.button("Clear Cart"):
                st.session_state['cart'] = []; st.rerun()

# --- TAB 2: HISTORY ---
with active_tab[1]:
    st.subheader("Order Archive")
    if not st.session_state['orders']: st.info("No orders found.")
    else:
        q = st.text_input("Search Client")
        orders_rev = sorted(st.session_state['orders'], key=lambda x: x.get('date', '0000-00-00'), reverse=True)
        for o in orders_rev:
            c_name = o.get('client', 'Unknown')
            if q.lower() in c_name.lower():
                with st.expander(f"{o.get('date')} | {c_name} | {o.get('total'):,} EGP"):
                    col_a, col_b = st.columns(2)
                    col_a.write(f"**Phone:** {o.get('phone')}")
                    if o.get('notes'): col_a.info(f"Note: {o.get('notes')}")
                    
                    f_path = o.get('file_path') or o.get('image')
                    if f_path and os.path.exists(f_path):
                         col_b.download_button("Download File", open(f_path, "rb"), file_name=o.get('file_name', 'file'))
                    
                    st.dataframe(pd.DataFrame(o.get('items'))[["Item", "Material", "Price"]])
                    
                    if st.session_state['user_role'] == 'admin':
                        with st.form(key=f"edit_{o['id']}"):
                            new_name = st.text_input("Edit Name", o.get('client'), key=f"nm_{o['id']}")
                            new_phone = st.text_input("Edit Phone", o.get('phone'), key=f"ph_{o['id']}")
                            new_notes = st.text_area("Edit Notes", o.get('notes'), key=f"nt_{o['id']}")
                            new_total = st.number_input("Edit Total", value=float(o.get('total', 0)), key=f"tt_{o['id']}")
                            
                            if st.form_submit_button("Update Order"):
                                o['client'] = new_name
                                o['phone'] = new_phone
                                o['notes'] = new_notes
                                o['total'] = int(new_total)
                                save_json(ORDERS_FILE, st.session_state['orders'])
                                st.success("Updated!")
                                time.sleep(0.5)
                                st.rerun()
                        
                        if st.button("DELETE ORDER", key=f"del_{o['id']}", type="primary"):
                            st.session_state['orders'].remove(o)
                            save_json(ORDERS_FILE, st.session_state['orders'])
                            st.error("Order Deleted")
                            time.sleep(0.5)
                            st.rerun()

                    c_d1, c_d2 = st.columns(2)
                    with c_d1:
                        inv_txt = generate_invoice(c_name, o.get('phone'), o.get('items'), o.get('total'), o.get('id'), o.get('notes'))
                        st.download_button("Download Receipt", inv_txt, file_name=f"R_{o.get('id')}.txt", key=f"d_{o.get('id')}")
                    
                    if st.session_state['user_role'] == 'admin':
                        with c_d2:
                            admin_rep = generate_invoice(c_name, o.get('phone'), o.get('items'), o.get('total'), o.get('id'), o.get('notes'), True, o.get('cost', 0), o.get('profit', 0))
                            st.download_button("Download Admin Report", admin_rep, file_name=f"Admin_{o.get('id')}.txt", key=f"ad_{o.get('id')}")

# --- TAB 3: PREVIOUS DESIGNS ---
with active_tab[2]:
    st.subheader("Saved Designs Manager")
    
    if not st.session_state['presets']:
        st.info("No saved designs yet.")
    else:
        preset_items = list(st.session_state['presets'].items())
        
        for p_name, p_data in preset_items:
            with st.container():
                c1, c2, c3 = st.columns([1, 2, 1])
                c1.write(f"**{p_name}**")
                
                details_str = f"{p_data.get('mat', '-')} | {p_data.get('des', '-')}"
                if p_data.get('qty_req'): details_str += f" | **{p_data['qty_req']} Teeth**"
                c2.caption(details_str)
                
                if c3.button(f"Delete", key=f"del_p_{p_name}"):
                    del st.session_state['presets'][p_name]
                    save_json(PRESETS_FILE, st.session_state['presets'])
                    st.toast(f"Deleted {p_name}")
                    time.sleep(0.5)
                    st.rerun()
            st.divider()

# --- TAB 4: DASHBOARD (ADMIN ONLY) ---
if len(active_tab) > 3:
    with active_tab[3]:
        st.subheader("Business Intelligence")
        
        # --- NEW: USER MANAGEMENT ---
        with st.expander("👥 User Management (Create/Delete Accounts)"):
            c_u1, c_u2 = st.columns(2)
            with c_u1:
                st.markdown("### Create New User")
                new_u_name = st.text_input("New Username")
                new_u_pass = st.text_input("New Password", type="password")
                new_u_role = st.selectbox("Role", ["staff", "admin"])
                if st.button("Create User"):
                    if new_u_name and new_u_pass:
                        if new_u_name in st.session_state['users_db']:
                            st.error("User already exists!")
                        else:
                            st.session_state['users_db'][new_u_name] = {"password": new_u_pass, "role": new_u_role}
                            save_json(USERS_FILE, st.session_state['users_db'])
                            st.success(f"User {new_u_name} created!")
                            time.sleep(1)
                            st.rerun()
                    else: st.error("Fill all fields")
            
            with c_u2:
                st.markdown("### Existing Users")
                for u_key, u_val in st.session_state['users_db'].items():
                    c_x, c_y = st.columns([3, 1])
                    c_x.write(f"**{u_key}** ({u_val['role']})")
                    if u_key != "admin": # Prevent deleting main admin
                        if c_y.button("Del", key=f"del_u_{u_key}"):
                            del st.session_state['users_db'][u_key]
                            save_json(USERS_FILE, st.session_state['users_db'])
                            st.rerun()
                    else:
                        c_y.write("(Main)")
        
        st.divider()

        df_orders = pd.DataFrame(st.session_state['orders'])
        if df_orders.empty:
            st.warning("No data available yet.")
        else:
            total_rev = df_orders['total'].sum()
            total_profit = df_orders.get('profit', pd.Series([0]*len(df_orders))).sum()
            count = len(df_orders)
            avg_order = total_rev / count if count > 0 else 0
            
            k1, k2, k3, k4 = st.columns(4)
            k1.metric("Total Revenue", f"{total_rev:,.0f} EGP")
            k2.metric("Total Profit", f"{total_profit:,.0f} EGP")
            k3.metric("Avg Order Value", f"{avg_order:,.0f} EGP")
            k4.metric("Total Orders", count)
            st.divider()
            
            c1, c2 = st.columns(2)
            if 'date' in df_orders.columns:
                df_orders['parsed_date'] = pd.to_datetime(df_orders['date'])
                daily_rev = df_orders.groupby(df_orders['parsed_date'].dt.date)['total'].sum()
                c1.subheader("Revenue Trend")
                c1.area_chart(daily_rev)
            
            all_mats = []
            for o in st.session_state['orders']:
                for i in o['items']:
                    if i.get('Material') != 'Service':
                        all_mats.append(i.get('Material'))
            
            if all_mats:
                c2.subheader("Popular Materials")
                mat_counts = pd.Series(all_mats).value_counts()
                c2.bar_chart(mat_counts)
            
            st.subheader("Profit Analysis (Cost vs Profit)")
            if 'cost' in df_orders.columns and 'profit' in df_orders.columns:
                st.scatter_chart(df_orders, x='cost', y='profit')