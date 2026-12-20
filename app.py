from pathlib import Path
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from data_loader import load_workbook, filter_data
from visualizations import (
    make_year_chart, make_staff_chart, make_cluster_bubble,
    make_cluster_distribution, make_elbow_chart, make_silhouette_chart,
    make_yearly_staff_chart, make_cluster_profile_chart
)

st.set_page_config(
    page_title="Health Intelligence | Bandung",
    page_icon="✚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -------------------- DESIGN SYSTEM --------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Manrope:wght@500;600;700;800&display=swap');

:root {
  --ink:#183D35; --muted:#71837B; --green:#286B5A; --green2:#4E907D;
  --line:#E3EBE6; --canvas:#F4F7F5; --white:#FFFFFF;
}
html, body, [class*="css"] {font-family:'Plus Jakarta Sans',sans-serif;}
.stApp {background:var(--canvas);}
.block-container {padding-top:1.45rem;padding-bottom:2.4rem;max-width:1500px;}
h1,h2,h3,h4 {font-family:'Manrope',sans-serif;color:var(--ink);}
[data-testid="stSidebar"] {background:linear-gradient(180deg,#173F38 0%,#1D5146 100%);}
[data-testid="stSidebar"] * {color:#F4F8F5;}
[data-testid="stSidebar"] [data-baseweb="select"] * {color:#1E443B;}
[data-testid="stSidebar"] input {color:#1E443B !important;}
.sidebar-section-label {
  font-size:10px;font-weight:800;letter-spacing:1.5px;
  color:#B8D5DE;margin:5px 0 10px;
}
[data-testid="stSidebar"] .stButton > button {
  min-height:44px;border-radius:10px;text-align:left;
  justify-content:flex-start;padding:0.55rem 0.85rem;
  font-size:14px;font-weight:600;border:1px solid transparent;
  transition:background .15s ease,border-color .15s ease;
}
[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
  background:transparent;color:#E7F0F5;
}
[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
  background:rgba(255,255,255,.09);border-color:rgba(255,255,255,.12);
  color:#FFFFFF;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
  background:#DDF2EF;color:#173F50;border-color:#DDF2EF;
  box-shadow:0 3px 10px rgba(0,0,0,.10);
}

[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] {background:#DDECE5;}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] * {color:#214B40 !important;}
[data-testid="stSidebar"] hr {border-color:rgba(255,255,255,.18);}
[data-testid="stSidebar"] .stCaption {color:#C2D7CE !important;}
div[data-testid="stMetric"] {
  background:#fff;border:1px solid var(--line);padding:17px 18px;
  border-radius:15px;box-shadow:0 4px 15px rgba(25,65,53,.035);
}
div[data-testid="stMetric"] label {color:#74847D;font-size:12px;font-weight:600;}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
  color:#1D5146;font-family:'Manrope',sans-serif;font-weight:800;
}
div[data-testid="stMetric"] [data-testid="stMetricDelta"] {font-size:11px;}
.hero {
  background:linear-gradient(112deg,#E3EFE9 0%,#F9FBF9 74%);
  border:1px solid #DCE8E1;border-radius:20px;padding:25px 28px;
  margin-bottom:18px;position:relative;overflow:hidden;
}
.hero:after {
  content:"";position:absolute;width:210px;height:210px;border-radius:50%;
  right:-65px;top:-95px;background:rgba(78,144,125,.10);
}
.kicker {font-size:11px;font-weight:800;letter-spacing:1.7px;color:#568273;text-transform:uppercase;}
.hero-title {font-family:'Manrope',sans-serif;color:#173F38;font-size:29px;font-weight:800;line-height:1.2;margin:6px 0;}
.hero-sub {color:#657970;font-size:14px;margin:0;max-width:850px;}
.section-head {display:flex;align-items:center;justify-content:space-between;margin:12px 0 10px;}
.section-title {font-family:'Manrope',sans-serif;color:#21483F;font-size:18px;font-weight:800;}
.section-note {color:#83928B;font-size:12px;}
.panel {
  background:#fff;border:1px solid var(--line);border-radius:17px;
  padding:17px 18px 9px;margin-bottom:15px;
  box-shadow:0 4px 16px rgba(25,65,53,.025);
}
.panel-title {font-family:'Manrope',sans-serif;color:#21483F;font-size:15px;font-weight:800;margin-bottom:3px;}
.panel-caption {color:#84938C;font-size:11px;margin-bottom:8px;}
.pill {
  display:inline-block;background:#E8F1EC;color:#326B5B;padding:5px 10px;
  border-radius:30px;font-size:11px;font-weight:700;
}
.info-strip {
  border:1px solid #DCE9E1;background:#F0F6F2;border-radius:12px;
  padding:11px 14px;color:#587067;font-size:12px;margin:8px 0 15px;
}
div[data-testid="stDataFrame"] {border:1px solid var(--line);border-radius:12px;overflow:hidden;}
.stTabs [data-baseweb="tab-list"] {gap:7px;}
.stTabs [data-baseweb="tab"] {background:#E9F0EC;border-radius:9px 9px 0 0;padding:8px 15px;}
.stTabs [aria-selected="true"] {background:#fff !important;color:#246451 !important;}
.stButton>button,.stDownloadButton>button {border-radius:10px;font-weight:700;}
hr {border-color:#E5ECE8;}
.footer {text-align:center;color:#9AA8A1;font-size:10px;letter-spacing:.7px;padding:12px 0 0;}
</style>
""", unsafe_allow_html=True)

st.markdown(r"""
<style>
:root{--navy:#14283F;--navy2:#1D3854;--teal:#159A91;--ink:#203247;--muted:#66788A;--line:#E3EAF0;--canvas:#F3F6FA}
html,body,[class*="css"]{font-family:'Plus Jakarta Sans',sans-serif;color:var(--ink)}
.stApp,[data-testid="stAppViewContainer"]{background:var(--canvas)}
[data-testid="stHeader"]{background:rgba(243,246,250,.96)!important;height:2.75rem}
[data-testid="stDecoration"]{display:none}
[data-testid="stToolbar"]{right:1rem}
.block-container{width:100%;max-width:100%;padding:2.2rem clamp(1rem,2.5vw,2.6rem) 2.6rem!important}
h1,h2,h3,h4{color:var(--navy);font-family:'Manrope',sans-serif}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#14283F 0%,#1D3B56 100%);border-right:1px solid rgba(255,255,255,.08)}
[data-testid="stSidebar"] *{color:#F4F8FC}
[data-testid="stSidebar"] [data-baseweb="select"] *,[data-testid="stSidebar"] input{color:#203247!important}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"]{background:#DDF2EF}
[data-testid="stSidebar"] [data-testid="stMultiSelect"] [data-baseweb="tag"] *{color:#176B67!important}
[data-testid="stSidebar"] hr{border-color:rgba(255,255,255,.17)}
[data-testid="stSidebar"] .stCaption{color:#B8C9D8!important}
[data-testid="stSidebar"] [data-testid="stRadio"] label{padding:.48rem .55rem;border-radius:9px}
[data-testid="stSidebar"] [data-testid="stRadio"] label:hover{background:rgba(255,255,255,.09)}
div[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:16px;padding:17px 18px;min-height:112px;box-shadow:0 5px 18px rgba(20,40,63,.045)}
div[data-testid="stMetric"] label{color:#718296;font-size:clamp(11px,.9vw,13px);font-weight:600}
div[data-testid="stMetric"] [data-testid="stMetricValue"]{color:var(--navy);font-family:'Manrope',sans-serif;font-weight:800;font-size:clamp(1.35rem,2vw,1.9rem)}
.hero{background:linear-gradient(112deg,#14283F 0%,#1E4960 66%,#167F7C 100%);border:1px solid rgba(255,255,255,.12);border-radius:22px;padding:clamp(22px,3vw,34px);margin:0 0 20px;position:relative;overflow:hidden;box-shadow:0 12px 28px rgba(20,40,63,.12)}
.hero:after{content:"";position:absolute;width:250px;height:250px;border-radius:50%;right:-80px;top:-125px;border:36px solid rgba(255,255,255,.08);pointer-events:none}
.kicker{font-size:11px;font-weight:800;letter-spacing:1.7px;color:#9DE2D9;text-transform:uppercase}
.hero-title{font-family:'Manrope',sans-serif;color:#fff;font-size:clamp(23px,2.5vw,34px);font-weight:800;line-height:1.2;margin:8px 0 9px;overflow-wrap:anywhere}
.hero-sub{color:#D7E7EF;font-size:clamp(12px,1vw,14px);line-height:1.65;margin:0;max-width:900px}
.section-head{display:flex;align-items:flex-end;justify-content:space-between;flex-wrap:wrap;gap:6px;margin:18px 0 11px}
.section-title{font-family:'Manrope',sans-serif;color:var(--navy);font-size:clamp(16px,1.3vw,19px);font-weight:800}
.section-note{color:#7A8998;font-size:12px}
.panel{background:#fff;border:1px solid var(--line);border-radius:17px;padding:17px 18px 10px;margin-bottom:16px;box-shadow:0 5px 18px rgba(20,40,63,.035);min-width:0;overflow:hidden}
.panel-title{font-family:'Manrope',sans-serif;color:var(--navy);font-size:15px;font-weight:800;margin-bottom:4px}
.panel-caption{color:#7A8998;font-size:11px;line-height:1.5;margin-bottom:8px}
.pill{display:inline-block;background:#DFF3EF;color:#176F69;padding:6px 11px;border-radius:30px;font-size:11px;font-weight:800}
.info-strip{border:1px solid #CFE8E4;background:#EAF6F4;border-radius:12px;padding:12px 15px;color:#426A70;font-size:12px;line-height:1.6;margin:10px 0 16px}
div[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
.stTabs [data-baseweb="tab-list"]{gap:7px;flex-wrap:wrap}
.stTabs [data-baseweb="tab"]{background:#E8EEF4;border-radius:9px 9px 0 0;padding:8px 15px}
.stTabs [aria-selected="true"]{background:#fff!important;color:#147F79!important}
.stButton>button,.stDownloadButton>button{border-radius:10px;font-weight:700;border:1px solid #C9D9E5}
.stDownloadButton>button{background:#167F7C;color:#fff;border-color:#167F7C}
hr{border-color:var(--line)}
.footer{text-align:center;color:#8796A5;font-size:10px;letter-spacing:.7px;padding:18px 0 0}
@media(max-width:900px){.block-container{padding-top:1.8rem!important}.hero{border-radius:16px}.panel{padding:14px 13px 8px}}
@media(max-width:600px){.block-container{padding-left:.8rem!important;padding-right:.8rem!important}.hero-title{font-size:22px}.section-head{align-items:flex-start}}

/* ===== TYPOGRAPHY REFINEMENT ===== */
html, body, [class*="css"] { font-size:16px !important; }
[data-testid="stAppViewContainer"] p,
[data-testid="stAppViewContainer"] li,
[data-testid="stAppViewContainer"] label,
[data-testid="stAppViewContainer"] .stCaption {
  font-size:15px; line-height:1.6;
}
.block-container { max-width:100% !important; padding-top:2rem !important; padding-bottom:3rem !important; }
[data-testid="stSidebar"] .sidebar-section-label {
  font-size:12px !important; letter-spacing:1.8px !important; margin:8px 0 14px !important;
}
[data-testid="stSidebar"] .stButton > button {
  min-height:58px !important; padding:.8rem 1rem !important; border-radius:12px !important;
  font-size:18px !important; font-weight:700 !important; line-height:1.35 !important;
  justify-content:flex-start !important; text-align:left !important;
}
[data-testid="stSidebar"] .stButton > button p {
  font-size:18px !important; font-weight:700 !important;
}
[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p,
[data-testid="stSidebar"] .stMultiSelect label,
[data-testid="stSidebar"] .stSelectbox label { font-size:14px !important; font-weight:700 !important; }
.hero { padding:clamp(26px,3.2vw,40px) !important; }
.kicker { font-size:13px !important; letter-spacing:1.9px !important; }
.hero-title { font-size:clamp(30px,3vw,40px) !important; }
.hero-sub { font-size:clamp(15px,1.15vw,17px) !important; line-height:1.7 !important; }
.section-title { font-size:clamp(20px,1.55vw,23px) !important; }
.section-note { font-size:14px !important; }
.panel { padding:21px 22px 13px !important; border-radius:18px !important; }
.panel-title { font-size:18px !important; }
.panel-caption { font-size:14px !important; line-height:1.55 !important; }
.pill { font-size:13px !important; padding:7px 13px !important; }
.info-strip { font-size:14px !important; line-height:1.7 !important; padding:14px 17px !important; }
div[data-testid="stMetric"] { padding:21px 22px !important; min-height:126px !important; }
div[data-testid="stMetric"] label, div[data-testid="stMetric"] label p { font-size:14px !important; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
  font-size:clamp(1.7rem,2.3vw,2.2rem) !important;
}
div[data-testid="stMetric"] [data-testid="stMetricDelta"] { font-size:13px !important; }
[data-testid="stDataFrame"] { font-size:14px !important; }
.stTabs [data-baseweb="tab"] { font-size:15px !important; padding:10px 17px !important; }
.stTextInput input, .stSelectbox [data-baseweb="select"],
.stMultiSelect [data-baseweb="select"] { font-size:15px !important; }
.stButton > button, .stDownloadButton > button { font-size:15px !important; min-height:42px; }
.footer { font-size:12px !important; }
@media(max-width:900px) {
  [data-testid="stSidebar"] .stButton > button,
  [data-testid="stSidebar"] .stButton > button p { font-size:16px !important; }
  .hero-title { font-size:29px !important; }
  .panel-title { font-size:17px !important; }
}
@media(max-width:600px) {
  .hero-title { font-size:25px !important; }
  .section-title { font-size:19px !important; }
  .panel { padding:15px 14px 9px !important; }
}


/* ===== SIDEBAR ACTIVE STATE: NAVY & TEAL CONTRAST FIX ===== */
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
  background: #BFE8E2 !important;
  border: 1px solid #8FD2C9 !important;
  color: #14283F !important;
  box-shadow: 0 4px 12px rgba(5, 20, 35, .16) !important;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"] *,
[data-testid="stSidebar"] .stButton > button[kind="primary"] p,
[data-testid="stSidebar"] .stButton > button[kind="primary"] span,
[data-testid="stSidebar"] .stButton > button[kind="primary"] div {
  color: #14283F !important;
  -webkit-text-fill-color: #14283F !important;
  opacity: 1 !important;
}
[data-testid="stSidebar"] .stButton > button[kind="secondary"] {
  background: transparent !important;
  border: 1px solid transparent !important;
  color: #F4F8FC !important;
}
[data-testid="stSidebar"] .stButton > button[kind="secondary"] *,
[data-testid="stSidebar"] .stButton > button[kind="secondary"] p,
[data-testid="stSidebar"] .stButton > button[kind="secondary"] span,
[data-testid="stSidebar"] .stButton > button[kind="secondary"] div {
  color: #F4F8FC !important;
  -webkit-text-fill-color: #F4F8FC !important;
  opacity: 1 !important;
}
[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover {
  background: rgba(191, 232, 226, .13) !important;
  border-color: rgba(191, 232, 226, .32) !important;
}
[data-testid="stSidebar"] .stButton > button:focus {
  outline: 2px solid #71C8BE !important;
  outline-offset: 2px !important;
}

</style>
""", unsafe_allow_html=True)

DATA_PATH = Path(__file__).parent / "Dataset_Final_Kesehatan_Bandung.xlsx"

@st.cache_data(show_spinner="Memuat dataset...")
def get_data(path):
    return load_workbook(path)

try:
    wb = get_data(DATA_PATH)
except Exception as exc:
    st.error("Dataset belum dapat dibaca. Pastikan file Excel berada satu folder dengan app.py.")
    st.code("Dataset_Final_Kesehatan_Bandung.xlsx")
    st.exception(exc)
    st.stop()

master = wb["Data_Master"].copy()
eval_df = wb["Evaluasi_K"].copy()
eval_df.columns = [str(c).strip() for c in eval_df.columns]

# -------------------- SIDEBAR --------------------
with st.sidebar:
    st.markdown("""
    <div style="padding:12px 3px 24px">
      <div style="display:flex;align-items:center;gap:14px">
        <div style="background:#DDF2EF;color:#176F69;border-radius:16px;width:58px;height:58px;flex:0 0 58px;display:flex;align-items:center;justify-content:center;font-size:31px;font-weight:800">✚</div>
        <div style="min-width:0">
          <div style="font-family:'Manrope',sans-serif;font-size:18px;font-weight:800;letter-spacing:.65px;line-height:1.25">HEALTH INTELLIGENCE</div>
          <div style="font-family:'Plus Jakarta Sans',sans-serif;font-size:11px;font-weight:700;color:#B8D5DE;letter-spacing:1.15px;line-height:1.5;margin-top:4px">BANDUNG • WORKFORCE ANALYTICS</div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("<div class='sidebar-section-label'>MENU UTAMA</div>", unsafe_allow_html=True)

    # Menu berbasis tombol: tanpa radio button/titik, tetap interaktif.
    pages = {
        "Ringkasan": ("▦", "Ringkasan Analitik"),
        "Profil Tenaga Medis": ("◉", "Profil Tenaga Medis"),
        "Eksplorasi Cluster": ("✣", "Eksplorasi Klaster"),
        "Evaluasi Model": ("⌁", "Evaluasi K-Means"),
        "Data Observasi": ("▤", "Data Observasi")
    }
    if "active_page" not in st.session_state:
        st.session_state["active_page"] = "Ringkasan"

    for page_key, (page_icon, page_label) in pages.items():
        is_active = st.session_state["active_page"] == page_key
        if st.button(
            f"{page_icon}     {page_label}",
            key=f"nav_{page_key.lower().replace(' ', '_')}",
            type="primary" if is_active else "secondary",
            use_container_width=True
        ):
            st.session_state["active_page"] = page_key

    page = st.session_state["active_page"]
    st.markdown("---")
    st.markdown("<div style='font-size:10px;font-weight:800;letter-spacing:1.5px;color:#B8D5DE;margin:5px 0 8px'>FILTER DATA</div>", unsafe_allow_html=True)

    years = sorted(master["tahun"].dropna().astype(int).unique().tolist())
    kinds = sorted(master["jenis_fasilitas"].dropna().astype(str).unique().tolist())
    selected_years = st.multiselect("Periode pengamatan", years, default=years)
    selected_kinds = st.multiselect("Jenis fasilitas", kinds, default=kinds)

    k_choice = st.selectbox("Model pengelompokan", [3, 4], index=0, format_func=lambda x: f"K-Means • K={x}")
    cluster_sheet = wb[f"Hasil_K{k_choice}"]
    cluster_options = sorted(cluster_sheet["cluster"].dropna().astype(int).unique().tolist())
    selected_clusters = st.multiselect(
        "Kelompok cluster", cluster_options, default=cluster_options,
        format_func=lambda x: f"Cluster {x}"
    )
    st.markdown("---")
    st.caption("Sumber: Profil Kesehatan Kota Bandung, 2023–2025")

if not selected_years or not selected_kinds or not selected_clusters:
    st.warning("Pilih minimal satu periode, jenis fasilitas, dan cluster pada panel filter.")
    st.stop()

df = filter_data(wb[f"Hasil_K{k_choice}"], selected_years, selected_kinds, selected_clusters)
df_all = filter_data(master, selected_years, selected_kinds, None)

# -------------------- HEADER --------------------
st.markdown("""
<div class="hero">
  <div class="kicker">PUSAT INFORMASI ANALITIK • KOTA BANDUNG</div>
  <div class="hero-title">Health Intelligence Dashboard</div>
""", unsafe_allow_html=True)

st.markdown(
    f"<span class='pill'>{pages[page][1]}</span> &nbsp; <span class='section-note'>Model aktif: K={k_choice} &nbsp; • &nbsp; "
    f"Periode: {', '.join(map(str, selected_years))}</span>",
    unsafe_allow_html=True
)
st.write("")

FEATURES = ["dokter_spesialis","dokter","dokter_gigi","dokter_gigi_spesialis"]

# -------------------- PAGE: OVERVIEW --------------------
if page == "Ringkasan":
    obs = len(df)
    facilities = df["nama_fasilitas"].nunique()
    staff_total = int(df[FEATURES].sum().sum())
    clusters_count = df["cluster"].nunique()

    st.markdown("<div class='section-head'><div class='section-title'>Ringkasan Analitik</div><div class='section-note'>Ringkasan berdasarkan filter aktif</div></div>", unsafe_allow_html=True)
    m1,m2,m3,m4 = st.columns(4)
    m1.metric("Observasi terpilih", f"{obs:,}", help="Satu observasi merepresentasikan satu fasilitas pada satu tahun.")
    m2.metric("Fasilitas terwakili", f"{facilities:,}")
    m3.metric("Jumlah tenaga medis", f"{staff_total:,}", help="Penjumlahan empat kategori tenaga medis pada observasi terpilih.")
    m4.metric("Cluster ditampilkan", f"{clusters_count}", f"Model K={k_choice}")

    st.markdown("<div class='section-head'><div class='section-title'>Sorotan data</div><div class='section-note'>Pola data menurut periode dan kategori</div></div>", unsafe_allow_html=True)
    c1,c2 = st.columns([1.08,1])
    with c1:
        st.markdown("<div class='panel'><div class='panel-title'>Jumlah observasi per tahun</div><div class='panel-caption'>Banyaknya catatan fasilitas-tahun pada setiap periode</div>", unsafe_allow_html=True)
        st.plotly_chart(make_year_chart(df), use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)
    with c2:
        st.markdown("<div class='panel'><div class='panel-title'>Komposisi cluster</div><div class='panel-caption'>Proporsi observasi pada kelompok yang terbentuk</div>", unsafe_allow_html=True)
        st.plotly_chart(make_cluster_distribution(df), use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='panel'><div class='panel-title'>Komposisi tenaga medis</div><div class='panel-caption'>Akumulasi empat kategori tenaga medis pada data terpilih</div>", unsafe_allow_html=True)
    st.plotly_chart(make_staff_chart(df), use_container_width=True, config={"displayModeBar":False})
    st.markdown("</div>", unsafe_allow_html=True)

# -------------------- PAGE: STAFF --------------------
elif page == "Profil Tenaga Medis":
    st.markdown("<div class='section-head'><div class='section-title'>Profil tenaga medis</div><div class='section-note'>Komposisi dan perubahan antarperiode</div></div>", unsafe_allow_html=True)
    labels = {
        "dokter_spesialis":"Dokter spesialis",
        "dokter":"Dokter umum",
        "dokter_gigi":"Dokter gigi",
        "dokter_gigi_spesialis":"Dokter gigi spesialis"
    }
    totals = df[FEATURES].sum()
    cols = st.columns(4)
    for c, feature in zip(cols, FEATURES):
        c.metric(labels[feature], f"{int(totals[feature]):,}")
    left,right = st.columns([1,1.1])
    with left:
        st.markdown("<div class='panel'><div class='panel-title'>Perbandingan kategori</div><div class='panel-caption'>Total jumlah tenaga medis menurut jenis profesi</div>", unsafe_allow_html=True)
        st.plotly_chart(make_staff_chart(df), use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)
    with right:
        st.markdown("<div class='panel'><div class='panel-title'>Tren jumlah tenaga medis</div><div class='panel-caption'>Perubahan akumulasi empat kategori pada setiap tahun</div>", unsafe_allow_html=True)
        st.plotly_chart(make_yearly_staff_chart(df), use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='panel'><div class='panel-title'>Ringkasan statistik</div><div class='panel-caption'>Ukuran statistik variabel tenaga medis pada data terfilter</div>", unsafe_allow_html=True)
    summary = df[FEATURES].describe().T.rename(index=labels)
    st.dataframe(summary.round(2), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# -------------------- PAGE: CLUSTERS --------------------
elif page == "Eksplorasi Cluster":
    st.markdown("<div class='panel'><div class='panel-title'>Peta sebaran karakteristik cluster</div><div class='panel-caption'>Arahkan kursor ke titik untuk melihat nama fasilitas, tahun, dan jumlah tenaga medis</div>", unsafe_allow_html=True)
    st.plotly_chart(make_cluster_bubble(df), use_container_width=True, config={"displayModeBar":True,"displaylogo":False})
    st.markdown("</div>", unsafe_allow_html=True)

    a,b = st.columns([.9,1.1])
    with a:
        st.markdown("<div class='panel'><div class='panel-title'>Distribusi anggota cluster</div><div class='panel-caption'>Jumlah observasi pada setiap kelompok</div>", unsafe_allow_html=True)
        st.plotly_chart(make_cluster_distribution(df), use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)
    with b:
        st.markdown("<div class='panel'><div class='panel-title'>Profil rata-rata cluster</div><div class='panel-caption'>Perbandingan rata-rata empat kategori tenaga medis</div>", unsafe_allow_html=True)
        profile = wb[f"Profil_K{k_choice}"].copy()
        profile = profile[profile["cluster"].isin(selected_clusters)]
        st.plotly_chart(make_cluster_profile_chart(profile), use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div class='section-head'><div class='section-title'>Tabel profil cluster</div><div class='section-note'>Nilai rata-rata setiap variabel</div></div>", unsafe_allow_html=True)
    profile = wb[f"Profil_K{k_choice}"].copy()
    mean_cols = [c for c in profile.columns if c.endswith("_mean")]
    prof = profile[profile["cluster"].isin(selected_clusters)][["cluster"]+mean_cols].copy()
    prof = prof.rename(columns={c:c.replace("_mean","").replace("_"," ").title() for c in mean_cols})
    st.dataframe(prof.round(2), use_container_width=True, hide_index=True)

# -------------------- PAGE: EVALUATION --------------------
elif page == "Evaluasi Model":
    st.markdown("<div class='section-head'><div class='section-title'>Evaluasi model clustering</div><div class='section-note'>Perbandingan kandidat jumlah cluster</div></div>", unsafe_allow_html=True)
    e1,e2 = st.columns(2)
    with e1:
        st.markdown("<div class='panel'><div class='panel-title'>Elbow Method</div><div class='panel-caption'>Perubahan inertia (WCSS) untuk setiap nilai K</div>", unsafe_allow_html=True)
        st.plotly_chart(make_elbow_chart(eval_df), use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)
    with e2:
        st.markdown("<div class='panel'><div class='panel-title'>Silhouette Score</div><div class='panel-caption'>Kualitas pemisahan anggota antarcluster</div>", unsafe_allow_html=True)
        st.plotly_chart(make_silhouette_chart(eval_df), use_container_width=True, config={"displayModeBar":False})
        st.markdown("</div>", unsafe_allow_html=True)

    compare = eval_df[eval_df["K"].isin([3,4])].copy()
    compare = compare.rename(columns={"K":"Jumlah Cluster","Inertia":"Inertia (WCSS)"})
    st.markdown("<div class='section-head'><div class='section-title'>Perbandingan K=3 dan K=4</div><div class='section-note'>Nilai evaluasi dari dataset penelitian</div></div>", unsafe_allow_html=True)
    st.dataframe(compare.round(4), use_container_width=True, hide_index=True)

# -------------------- PAGE: DATA --------------------
elif page == "Data Observasi":
    st.markdown("<div class='section-head'><div class='section-title'>Data observasi hasil clustering</div><div class='section-note'>Unit analisis: fasilitas-tahun</div></div>", unsafe_allow_html=True)
    q1,q2 = st.columns([1.3,1])
    with q1:
        search = st.text_input("Cari nama fasilitas", placeholder="Contoh: Puskesmas ...")
    with q2:
        sort_by = st.selectbox("Urutkan berdasarkan", ["Tahun","Nama fasilitas","Cluster","Jumlah tenaga medis"])
    view = df.copy()
    if search:
        view = view[view["nama_fasilitas"].astype(str).str.contains(search, case=False, na=False)]
    view["jumlah_tenaga_medis"] = view[FEATURES].sum(axis=1)
    if sort_by == "Tahun":
        view = view.sort_values(["tahun","nama_fasilitas"])
    elif sort_by == "Nama fasilitas":
        view = view.sort_values("nama_fasilitas")
    elif sort_by == "Cluster":
        view = view.sort_values(["cluster","nama_fasilitas"])
    else:
        view = view.sort_values("jumlah_tenaga_medis", ascending=False)
    order = ["nama_fasilitas","tahun","jenis_fasilitas","dokter_spesialis","dokter","dokter_gigi","dokter_gigi_spesialis","jumlah_tenaga_medis","cluster"]
    view = view[order].rename(columns={
        "nama_fasilitas":"Nama fasilitas","tahun":"Tahun","jenis_fasilitas":"Jenis fasilitas",
        "dokter_spesialis":"Dokter spesialis","dokter":"Dokter umum",
        "dokter_gigi":"Dokter gigi","dokter_gigi_spesialis":"Dokter gigi spesialis",
        "jumlah_tenaga_medis":"Total tenaga medis","cluster":"Cluster"
    })
    st.caption(f"Menampilkan {len(view):,} dari {len(df):,} observasi sesuai filter.")
    st.dataframe(view, use_container_width=True, hide_index=True, height=520)
    st.download_button(
        "Unduh data terfilter (CSV)",
        data=view.to_csv(index=False).encode("utf-8-sig"),
        file_name=f"data_observasi_K{k_choice}_bandung.csv",
        mime="text/csv"
    )

st.markdown("<div class='footer'>HEALTH INTELLIGENCE DASHBOARD &nbsp; • &nbsp; KOTA BANDUNG &nbsp; • &nbsp; 2023–2025</div>", unsafe_allow_html=True)
