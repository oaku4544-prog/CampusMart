import streamlit as st
import sqlite3
import os
import base64
import uuid
from urllib.parse import quote
from datetime import datetime

from database import (
    buat_tabel,
    buat_akun,
    verifikasi_login,
    pindahkan_produk_lama
)

st.set_page_config(
    page_title="CampusMart",
    page_icon="🛍️",
    layout="wide"
)

buat_tabel()

DB_NAME = "campusmart.db"
MAX_HARGA = 100_000_000


def gambar_aset(nama_file, lebar=180, tinggi=165, posisi="center"):
    """Tampilkan ilustrasi PNG langsung agar transparansi dan rasio gambar terjaga."""
    path = os.path.join("campusmart_assets", nama_file)
    if not os.path.exists(path):
        return
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    st.markdown(
        f"""<div style='width:100%;display:flex;justify-content:{posisi};align-items:center;overflow:visible;'>
        <img src='data:image/png;base64,{encoded}' alt='{nama_file}'
        style='display:block;width:{lebar}px;height:{tinggi}px;max-width:100%;object-fit:contain;
        background:transparent;border:0;box-shadow:none;margin:0 auto;' />
        </div>""",
        unsafe_allow_html=True
    )


def gambar_aset_panel(nama_file, lebar=150, tinggi=112):
    """Ilustrasi transparan di atas panel gradasi, khusus branding halaman autentikasi."""
    path = os.path.join("campusmart_assets", nama_file)
    if not os.path.exists(path):
        return
    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode("ascii")
    st.markdown(
        f"""
        <div class="auth-store-panel">
          <img src="data:image/png;base64,{encoded}" alt="Ilustrasi toko CampusMart"
               style="width:{lebar}px;height:{tinggi}px;object-fit:contain;background:transparent;border:0;display:block;margin:0 auto;" />
          <div class="auth-market-title">MARKET</div>
        </div>
        """,
        unsafe_allow_html=True
    )

# ==============================
# DESAIN CAMPUSMART
# ==============================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Bree+Serif&display=swap');

:root {
    --rose: #9D174D;
    --rose-dark: #78123D;
    --pink: #FCE7F3;
    --lavender: #EEE8FA;
    --blue: #E6F0FF;
    --ink: #292536;
    --muted: #51475B;
    --border: #E9E1EA;
}
html, body, [class*="css"], .stMarkdown, p, label, input, textarea, select {
    font-family: 'Plus Jakarta Sans', sans-serif !important;
}
span.material-symbols-rounded, span.material-symbols-outlined,
span.material-icons, [data-testid="stIconMaterial"] {
    font-family: "Material Symbols Rounded", "Material Icons" !important;
    font-feature-settings: "liga";
}
.stApp { background: #FFFCFE; color: var(--ink); }
header[data-testid="stHeader"] { background: rgba(255,252,254,.97); }
.block-container {
    padding-top: 2.3rem !important;
    padding-bottom: 3rem !important;
    max-width: 1240px;
}
h1, h2, h3, h4 {
    color: var(--ink) !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 800 !important;
    letter-spacing: -.45px;
}
p, .stCaption { color: var(--muted) !important; }

/* Branding: warna dipaksa kontras agar tidak pudar/putih */
.brand-name, .sidebar-brand {
    font-family: 'Apercu', 'Colophon Foundry', 'Bree Serif', 'Plus Jakarta Sans', sans-serif !important;
    color: #9D174D !important;
    -webkit-text-fill-color: #9D174D !important;
    opacity: 1 !important;
    font-weight: 800 !important;
    letter-spacing: -1.25px !important;
    line-height: 1.05 !important;
    white-space: nowrap;
    text-shadow: 0 1px 0 rgba(255,255,255,.6);
}
.brand-name { font-size: 43px !important; margin: 0 0 5px 0; }
.sidebar-brand { font-size: 34px !important; margin: 0 0 7px 0; }
.brand-tagline {
    color: #7B5268 !important;
    -webkit-text-fill-color: #7B5268 !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    letter-spacing: .1px;
    margin-bottom: 12px;
}
.sidebar-tagline {
    color: #8E174C !important;
    -webkit-text-fill-color: #8E174C !important;
    font-family: 'Bree Serif', 'Plus Jakarta Sans', sans-serif !important;
    font-size: 16px !important;
    font-weight: 700 !important;
    line-height: 1.35 !important;
    margin: 4px 0 10px;
}

/* Login / daftar: dua panel terpisah, hero tidak bisa menimpa form */
.auth-layout { gap: 26px; align-items: stretch; }
.auth-hero {
    position: relative;
    min-height: 465px;
    height: 100%;
    overflow: hidden;
    box-sizing: border-box;
    border: 1px solid #EAD8E9;
    border-radius: 24px;
    padding: 34px 30px;
    background: linear-gradient(135deg, #FCE7F3 0%, #F9E0EC 58%, #FCEAF2 100%);
}
.auth-kicker, .hero-eyebrow {
    color: #9D174D !important;
    -webkit-text-fill-color: #9D174D !important;
    font-size: 11px !important;
    font-weight: 800 !important;
    letter-spacing: 1.35px;
    opacity: 1 !important;
}
.auth-title {
    color: #292536 !important;
    font-size: 32px;
    line-height: 1.22;
    font-weight: 800;
    margin: 12px 0;
    max-width: 500px;
}
.auth-copy {
    color: #514B5B !important;
    font-size: 14px;
    line-height: 1.8;
    max-width: 470px;
}
.auth-art {
    position: absolute;
    right: 16px;
    bottom: 10px;
    width: min(90%, 350px);
    height: 205px;
    pointer-events: none;
}
.auth-card {
    background: #FFFFFF;
    border: 1px solid #E9E1EA;
    border-radius: 22px;
    padding: 23px 22px;
    box-shadow: 0 10px 28px rgba(71,34,63,.06);
}
.auth-card h2 { margin-top: 0 !important; }
div[data-testid="stTabs"] {
    background: #FFFFFF;
    border: 1px solid #E9E1EA;
    border-radius: 22px;
    padding: 20px 20px 23px;
    box-shadow: 0 10px 28px rgba(71,34,63,.06);
}
div[data-testid="stTabs"] button[role="tab"] {
    color: #7B5268 !important;
    font-weight: 700 !important;
}
div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #9D174D !important;
}

/* Main page hero */
.hero {
    position: relative;
    overflow: hidden;
    box-sizing: border-box;
    background: linear-gradient(110deg, #FCE7F3 0%, #EEE8FA 52%, #E6F0FF 100%);
    border: 1px solid #EADDEB;
    border-radius: 20px;
    padding: 30px;
    margin: 4px 0 24px;
}
.hero-eyebrow {
    margin-bottom: 10px;
    display: block;
}
.hero-title {
    color: #292536 !important;
    font-size: 30px;
    line-height: 1.25;
    font-weight: 800;
    margin-bottom: 10px;
    max-width: 760px;
}
.hero-subtitle {
    color: #4B5563 !important;
    font-size: 14px;
    line-height: 1.8;
    max-width: 820px;
}
div[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 17px 18px;
    border: 1px solid var(--border);
    border-left: 5px solid #C05A86;
    border-radius: 15px;
    box-shadow: 0 4px 14px rgba(0,0,0,.03);
}
div[data-testid="stMetric"] label {
    color: #4B5563 !important;
    font-weight: 700;
}
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: var(--rose) !important;
    font-weight: 800;
}
div[data-testid="stForm"] {
    background: #FFFFFF;
    border: 1px solid var(--border);
    padding: 23px;
    border-radius: 16px;
    box-shadow: 0 5px 18px rgba(55,35,65,.045);
}
div[data-testid="stVerticalBlockBorderWrapper"] {
    border: 1px solid var(--border) !important;
    border-radius: 16px !important;
    background: #FFFFFF !important;
    box-shadow: 0 5px 18px rgba(55,35,65,.045);
    padding: 9px !important;
    height: 100% !important;
    min-height: 485px !important;
}
div[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stVerticalBlock"] {
    height: 100% !important;
}
.stTextInput input, .stTextArea textarea, .stNumberInput input,
.stSelectbox div[data-baseweb="select"] {
    border-radius: 10px;
    border-color: #D9D2E1;
    background: #FFFFFF;
}
.stTextInput label, .stTextArea label, .stNumberInput label,
.stSelectbox label, .stFileUploader label {
    color: #374151 !important;
    font-weight: 700;
}

/* Foto produk: ukuran frame dan crop sama untuk semua produk */
div[data-testid="stImage"] {
    width: 100% !important;
    height: 185px !important;
    min-height: 185px !important;
    overflow: hidden !important;
    border-radius: 12px;
    background: #F4F0F5;
}
div[data-testid="stImage"] img {
    display: block !important;
    width: 100% !important;
    height: 185px !important;
    min-height: 185px !important;
    max-height: 185px !important;
    object-fit: contain !important;
    padding: 10px !important;
    background: linear-gradient(145deg, #FBF6FA 0%, #F1ECF8 100%) !important;
    border-radius: 12px;
}
.product-category { color: #76518D; font-size: 12px; font-weight: 700; }
.product-name {
    color: var(--ink);
    font-size: 17px;
    font-weight: 800;
    min-height: 48px;
    overflow-wrap: anywhere;
}
.product-price { color: var(--rose); font-size: 19px; font-weight: 800; }
.product-info { color: var(--muted); font-size: 13px; line-height: 1.65; }
.product-card-time-placeholder { height: 22px; }

.status-available {
    display: inline-block; background: #DCFCE7; color: #166534;
    padding: 4px 9px; border-radius: 20px; font-size: 11px; font-weight: 800;
}
.status-other {
    display: inline-block; background: #E5E7EB; color: #374151;
    padding: 4px 9px; border-radius: 20px; font-size: 11px; font-weight: 800;
}
a.wa-button {
    display: block; background: #16A34A; color: #FFFFFF !important;
    text-align: center; text-decoration: none; padding: 12px 16px;
    border-radius: 11px; font-weight: 800; margin-top: 12px;
}
a.wa-button:hover { background: #15803D; }

/* Tombol utama */
div.stButton > button, div.stFormSubmitButton > button, .stLinkButton a {
    background: #9D174D !important;
    color: #FFFFFF !important;
    border: 1px solid #9D174D !important;
    border-radius: 11px !important;
    font-family: 'Plus Jakarta Sans', sans-serif !important;
    font-weight: 800 !important;
    min-height: 44px;
    box-shadow: none;
    opacity: 1 !important;
}
div.stButton > button *, div.stFormSubmitButton > button * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    opacity: 1 !important;
}
div.stButton > button:hover, div.stFormSubmitButton > button:hover {
    background: #78123D !important;
    border-color: #78123D !important;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #FCEAF2 0%, #F0EAFB 100%);
    border-right: 1px solid #E8DCEB;
    min-width: 235px;
}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {
    padding: 1.2rem .9rem 1.5rem;
}
section[data-testid="stSidebar"] * {
    font-family: 'Plus Jakarta Sans', sans-serif;
}
.dashboard-heading {
    color: #6F1741 !important;
    font-size: 18px;
    font-weight: 800;
    letter-spacing: -.3px;
    padding: 12px 10px 2px;
}
.dashboard-subtitle {
    color: #665467 !important;
    font-size: 11px;
    font-weight: 600;
    padding: 0 10px 12px;
}
section[data-testid="stSidebar"] div.stButton > button {
    width: 100%;
    min-height: 46px;
    justify-content: flex-start;
    text-align: left;
    border-radius: 12px !important;
    padding: 10px 13px !important;
    margin: 4px 0 !important;
    font-size: 13px !important;
    font-weight: 750 !important;
    display:flex !important;
    align-items:center !important;
    justify-content:flex-start !important;
    text-align:left !important;
}
/* Streamlit versi baru menggunakan data-testid, versi lama kadang memakai kind */
section[data-testid="stSidebar"] div.stButton > button[data-testid="stBaseButton-primary"],
section[data-testid="stSidebar"] div.stButton > button[kind="primary"] {
    background: #9D174D !important;
    border: 1px solid #9D174D !important;
}
section[data-testid="stSidebar"] div.stButton > button[data-testid="stBaseButton-primary"] *,
section[data-testid="stSidebar"] div.stButton > button[kind="primary"] * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
}
section[data-testid="stSidebar"] div.stButton > button[data-testid="stBaseButton-secondary"],
section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] {
    background: #FFFFFF !important;
    border: 1px solid #E5CBD8 !important;
}
section[data-testid="stSidebar"] div.stButton > button[data-testid="stBaseButton-secondary"] *,
section[data-testid="stSidebar"] div.stButton > button[kind="secondary"] * {
    color: #9D174D !important;
    -webkit-text-fill-color: #9D174D !important;
    opacity: 1 !important;
}
section[data-testid="stSidebar"] div.stButton > button[data-testid="stBaseButton-secondary"]:hover,
section[data-testid="stSidebar"] div.stButton > button[kind="secondary"]:hover {
    background: #FDF2F6 !important;
    border-color: #9D174D !important;
}
section[data-testid="stSidebar"] div.stButton > button > div,
section[data-testid="stSidebar"] div.stButton > button [data-testid="stMarkdownContainer"] {
    width:100% !important;
    justify-content:flex-start !important;
    text-align:left !important;
}
section[data-testid="stSidebar"] div.stButton > button p {
    width:100% !important;
    text-align:left !important;
    margin:0 !important;
}

.home-hero-banner, .sell-page-banner {
    display:flex; align-items:center; justify-content:space-between; gap:22px;
    width:100%; min-height:190px; box-sizing:border-box; padding:22px 28px;
    border:1px solid #EADDEB; border-radius:20px;
    background:linear-gradient(110deg,#FCE7F3 0%,#EEE8FA 52%,#E6F0FF 100%);
    overflow:visible; margin:4px 0 24px;
}
.home-hero-copy, .sell-page-copy { flex:1 1 auto; min-width:0; }
.home-hero-art, .sell-page-art {
    flex:0 0 230px; height:158px; display:flex; align-items:center;
    justify-content:center; overflow:visible;
}
.home-hero-art img, .sell-page-art img {
    display:block; width:100%; height:100%; max-height:none;
    object-fit:contain; background:transparent;
}
.sell-page-copy h1 {
    color:#292536 !important; font-family:'Plus Jakarta Sans',sans-serif !important;
    font-size:30px; font-weight:800; line-height:1.2; margin:0 0 10px;
}
.sell-page-copy p {
    color:#51475B !important; font-size:14px; line-height:1.7; margin:0;
}
@media (max-width:700px) {
    .home-hero-banner, .sell-page-banner, .dashboard-welcome-banner {
        min-height:155px; padding:16px; gap:8px;
    }
    .home-hero-art, .sell-page-art, .dashboard-welcome-art {
        flex-basis:115px; height:120px;
    }
    .home-hero-copy .hero-title { font-size:22px; }
    .home-hero-copy .hero-subtitle, .sell-page-copy p { font-size:11px; }
    .sell-page-copy h1 { font-size:22px; }
}

.sell-promo-title {
    color:#8F174D !important; font-size:17px; font-weight:800;
    line-height:1.35; margin-bottom:5px;
}
.sell-promo-text {
    color:#55485C !important; font-size:13px; line-height:1.6;
}
div[data-testid="stHorizontalBlock"] 
.home-hero-banner, .sell-page-banner {
    display:flex; align-items:center; justify-content:space-between; gap:22px;
    width:100%; min-height:190px; box-sizing:border-box; padding:22px 28px;
    border:1px solid #EADDEB; border-radius:20px;
    background:linear-gradient(110deg,#FCE7F3 0%,#EEE8FA 52%,#E6F0FF 100%);
    overflow:visible; margin:4px 0 24px;
}
.home-hero-copy, .sell-page-copy { flex:1 1 auto; min-width:0; }
.home-hero-art, .sell-page-art {
    flex:0 0 230px; height:158px; display:flex; align-items:center;
    justify-content:center; overflow:visible;
}
.home-hero-art img, .sell-page-art img {
    display:block; width:100%; height:100%; max-height:none;
    object-fit:contain; background:transparent;
}
.sell-page-copy h1 {
    color:#292536 !important; font-family:'Plus Jakarta Sans',sans-serif !important;
    font-size:30px; font-weight:800; line-height:1.2; margin:0 0 10px;
}
.sell-page-copy p {
    color:#51475B !important; font-size:14px; line-height:1.7; margin:0;
}
@media (max-width:700px) {
    .home-hero-banner, .sell-page-banner, .dashboard-welcome-banner {
        min-height:155px; padding:16px; gap:8px;
    }
    .home-hero-art, .sell-page-art, .dashboard-welcome-art {
        flex-basis:115px; height:120px;
    }
    .home-hero-copy .hero-title { font-size:22px; }
    .home-hero-copy .hero-subtitle, .sell-page-copy p { font-size:11px; }
    .sell-page-copy h1 { font-size:22px; }
}

.sell-promo-title { letter-spacing:-.2px; }
hr { border-color: transparent; margin: .5rem 0; }
@media (max-width: 850px) {
    .auth-hero { min-height: 380px; }
    .auth-title { font-size: 27px; }
}
@media (max-width: 700px) {
    .block-container { padding-top: 1.2rem !important; }
    .hero { padding: 22px; }
    .hero-title { font-size: 24px; }
    .brand-name { font-size: 36px !important; }
}

/* ===== CampusMart brand system: shared CM monogram ===== */
.cm-brand-lockup {
    display:flex; align-items:center; justify-content:center; gap:12px;
    margin: 4px auto 10px; width:fit-content;
}
.cm-brand-mark { width:88px; height:88px; flex:0 0 88px; }
.cm-brand-copy { display:flex; flex-direction:column; line-height:1; }
.cm-brand-copy .cm-market-label {
    color:#9D174D !important; font-family:'Plus Jakarta Sans',sans-serif !important;
    font-size:9px; font-weight:800; letter-spacing:3px; margin-bottom:5px;
}
.cm-brand-copy .cm-brand-name {
    display:flex; gap:0; font-family:'Bree Serif','Plus Jakarta Sans',serif !important;
    font-size:32px; font-weight:700; letter-spacing:-1px; white-space:nowrap;
}
.brand-campus { color:#94164F !important; -webkit-text-fill-color:#94164F !important; }
.brand-mart { color:#D63384 !important; -webkit-text-fill-color:#D63384 !important; }
.auth-page { max-width:610px; margin:0 auto; padding:10px 0 28px; text-align:center; }
.auth-market-title {
    color:#A51D61 !important; font-family:'Bree Serif','Plus Jakarta Sans',serif !important;
    font-size:29px; font-weight:700; letter-spacing:1.5px;
    line-height:1.1; margin:10px 0 0; text-align:center;
}
.auth-store-image {
    display:block; width:230px; height:190px; object-fit:contain;
    margin:-2px auto 3px; background:transparent !important;
}
.auth-form-wrap { max-width:520px; margin:0 auto; }
.auth-form-wrap div[data-testid="stTabs"] {
    background:#FFFFFF; border:1px solid #E9E1EA; border-radius:20px;
    padding:18px 22px 22px; box-shadow:0 10px 28px rgba(71,34,63,.06);
}
.auth-form-wrap h2 { color:#292536 !important; font-size:25px !important; }
.auth-form-wrap .stCaption { color:#716777 !important; }
.cm-sidebar-lockup { display:flex; align-items:center; gap:8px; margin:0 0 5px; }
.cm-sidebar-mark { width:48px; height:48px; flex:0 0 48px; }
.cm-sidebar-name {
    display:flex; gap:0; font-family:'Bree Serif','Plus Jakarta Sans',serif !important;
    font-size:25px; font-weight:700; letter-spacing:-.8px; white-space:nowrap;
}
.dashboard-heading {
    font-family:'Plus Jakarta Sans',sans-serif !important;
    font-size:15px !important; font-weight:800 !important;
    letter-spacing:.7px !important; color:#6F1741 !important;
}
.home-hero-wrap {
    display:flex; align-items:center; justify-content:center; height:100%;
    min-height:176px; border-radius:20px;
    background:linear-gradient(115deg,#FCE7F3 0%,#EEE8FA 52%,#E6F0FF 100%);
    border:1px solid #EADDEB; overflow:hidden;
}
.home-basket-image {
    width:100%; max-width:270px; height:175px; object-fit:contain;
    background:transparent !important;
}
.explore-intro {
    background:linear-gradient(110deg,#FCE7F3 0%,#EEE8FA 52%,#E6F0FF 100%);
    border:1px solid #EADDEB; border-radius:18px;
    padding:18px 22px; min-height:112px;
}
.explore-intro h2 {
    font-family:'Bree Serif','Plus Jakarta Sans',serif !important;
    color:#6F1741 !important; font-size:25px !important; margin:0 0 5px !important;
}
.explore-intro p { margin:0; color:#62566D !important; font-size:13px; }
.explore-banner {
    min-height:174px; display:flex; align-items:center; justify-content:space-between;
    gap:18px; padding:18px 24px; box-sizing:border-box; overflow:visible;
}
.explore-banner-copy { flex:1 1 auto; min-width:0; }
.explore-banner-art { flex:0 0 220px; height:150px; display:flex; align-items:center; justify-content:center; overflow:visible; }
.explore-banner-art img { display:block; width:100%; height:100%; max-height:none; object-fit:contain; background:transparent; overflow:visible; }
@media (max-width:700px) {
    .explore-banner { min-height:150px; padding:15px 17px; gap:8px; }
    .explore-banner-art { flex-basis:125px; height:125px; }
    .explore-intro h2 { font-size:21px !important; }
    .explore-intro p { font-size:11px; }
}

.explore-art {
    width:100%; height:118px; object-fit:contain; background:transparent !important;
}
.home-hero-wrap div[data-testid="stImage"] {
    height:176px !important; min-height:176px !important; background:transparent !important;
}
.home-hero-wrap div[data-testid="stImage"] img {
    height:176px !important; min-height:176px !important; max-height:176px !important;
    object-fit:contain !important;
}
.product-name { min-height:48px; max-height:48px; overflow:hidden; }
div[class*='st-key-kembali_ke_katalog'] button {
    width:auto !important; min-width:205px !important; padding:0 20px !important;
    border-radius:999px !important; min-height:43px !important;
    background:linear-gradient(100deg,#A51D61,#86134D) !important;
    box-shadow:0 5px 14px rgba(157,23,77,.16) !important;
}
.detail-description-title { color:#6F1741 !important; font-weight:800 !important; }
.owner-product-note {
    border:1px solid #E8C5D5; background:#FFF2F7; color:#78123D;
    border-radius:13px; padding:13px 16px; font-weight:700;
}

.product-card-time-placeholder { height:22px; }
div[data-testid="stVerticalBlockBorderWrapper"] {
    min-height:500px !important;
}
div[data-testid="stImage"] img { background:transparent !important; }
@media (max-width:700px) {
    .cm-brand-mark { width:54px; height:54px; flex-basis:54px; }
    .cm-brand-copy .cm-brand-name { font-size:27px; }
    .auth-market-title { font-size:25px; }
    .auth-store-image { width:195px; height:165px; }
}


/* Revisi jarak dan panel ilustrasi halaman masuk */
.auth-page { max-width:720px; margin:0 auto; padding:2px 0 8px; text-align:center; }
.cm-brand-lockup { margin:0 auto 5px; }
.auth-store-panel {
    width:min(100%,440px); margin:0 auto 10px; padding:5px 16px 12px;
    border:1px solid #EADDEB; border-radius:20px;
    background:linear-gradient(115deg,#FCE7F3 0%,#EEE8FA 52%,#E6F0FF 100%);
    box-sizing:border-box; display:flex; flex-direction:column;
    align-items:center; justify-content:center; gap:0;
}
.auth-store-panel img { max-width:100%; }
.auth-market-title {
    color:#A51D61 !important; font-family:'Bree Serif','Plus Jakarta Sans',serif !important;
    font-size:25px; font-weight:700; letter-spacing:1.5px;
    line-height:1.05; margin:0; text-align:center;
}
.auth-form-wrap { max-width:820px; margin:0 auto; }
.auth-form-wrap div[data-testid="stTabs"] { padding:15px 18px 18px; }
.block-container { padding-top:1.05rem !important; }

/* Dashboard: informasi lebih lengkap, tetap berdasarkan data akun yang login */
.dashboard-welcome {
    background:linear-gradient(115deg,#FCE7F3 0%,#EEE8FA 52%,#E6F0FF 100%);
    border:1px solid #EADDEB; border-radius:18px; padding:22px 24px;
    min-height:150px; box-sizing:border-box;
}
.dashboard-welcome .eyebrow {
    color:#9D174D; font-size:10px; font-weight:800; letter-spacing:1.2px;
    margin-bottom:8px;
}
.dashboard-welcome h2 {
    color:#292536 !important; font-size:25px !important; margin:0 0 7px !important;
}
.dashboard-welcome p { color:#51475B !important; font-size:13px; margin:0; line-height:1.65; }
.dashboard-welcome-banner {
    display:flex; align-items:center; justify-content:space-between; gap:18px;
    min-height:178px; overflow:visible; padding:20px 24px;
}
.dashboard-welcome-copy { flex:1 1 auto; min-width:0; }
.dashboard-welcome-art {
    flex:0 0 205px; height:150px; display:flex; align-items:center;
    justify-content:center; overflow:visible;
}
.dashboard-welcome-art img {
    display:block; width:100%; height:100%; object-fit:contain;
    max-height:none; background:transparent;
}

.dashboard-section-title {
    color:#292536; font-size:19px; font-weight:800; margin:22px 0 12px;
}
.dashboard-category {
    background:#FFFFFF; border:1px solid #E9E1EA; border-radius:13px;
    padding:12px 14px; margin-bottom:9px;
}
.dashboard-category-head {
    display:flex; justify-content:space-between; gap:12px;
    color:#51475B; font-size:12px; font-weight:700; margin-bottom:8px;
}
.dashboard-bar { height:8px; border-radius:99px; background:#F2EAF1; overflow:hidden; }
.dashboard-bar-fill { height:8px; border-radius:99px; background:linear-gradient(90deg,#C04C83,#D63384); }
.dashboard-product {
    display:flex; align-items:center; justify-content:space-between; gap:14px;
    padding:12px 14px; border:1px solid #E9E1EA; border-radius:13px;
    background:#FFFFFF; margin-bottom:9px;
}
.dashboard-product-name { color:#292536; font-size:13px; font-weight:800; }
.dashboard-product-meta { color:#716777; font-size:11px; margin-top:3px; }
.dashboard-product-price { color:#9D174D; font-size:13px; font-weight:800; white-space:nowrap; }
.dashboard-tip {
    background:#FFF6FA; border:1px solid #EED5E1; border-radius:15px;
    padding:15px 17px; color:#60485A; font-size:12px; line-height:1.7;
}


/* ===== PATCH TAMPILAN: jarak, ilustrasi utuh, dan halaman autentikasi ===== */
.block-container {
    padding-top: 2.1rem !important;
    padding-bottom: 3.5rem !important;
}
.home-hero-banner, .sell-page-banner {
    gap: 28px !important;
    min-height: 205px !important;
    padding: 26px 32px !important;
    margin: 12px 0 30px !important;
    box-sizing: border-box !important;
}
.home-hero-copy, .sell-page-copy, .explore-banner-copy,
.dashboard-welcome-copy {
    min-width: 0 !important;
    padding: 5px 0 !important;
}
.home-hero-art, .sell-page-art, .explore-banner-art {
    flex: 0 0 220px !important;
    height: 170px !important;
    min-width: 0 !important;
    padding: 8px !important;
    box-sizing: border-box !important;
    overflow: visible !important;
}
.home-hero-art img, .sell-page-art img, .explore-banner-art img {
    display: block !important;
    width: auto !important;
    max-width: 100% !important;
    height: 100% !important;
    max-height: 100% !important;
    object-fit: contain !important;
    object-position: center center !important;
    background: transparent !important;
}
.dashboard-welcome-banner {
    min-height: 190px !important;
    padding: 22px 28px !important;
    gap: 24px !important;
    margin: 14px 0 22px !important;
    box-sizing: border-box !important;
    overflow: visible !important;
}
.dashboard-welcome-art {
    flex: 0 0 190px !important;
    height: 150px !important;
    min-width: 0 !important;
    padding: 10px 12px !important;
    box-sizing: border-box !important;
    overflow: visible !important;
}
.dashboard-welcome-art img {
    display: block !important;
    width: auto !important;
    max-width: 100% !important;
    height: 100% !important;
    max-height: 100% !important;
    object-fit: contain !important;
    object-position: center center !important;
    transform: scale(.88);
    transform-origin: center center;
    background: transparent !important;
}
.explore-intro.explore-banner {
    min-height: 150px !important;
    margin: 10px 0 22px !important;
    padding: 18px 28px !important;
    gap: 24px !important;
    box-sizing: border-box !important;
    overflow: visible !important;
}
.explore-banner-art {
    flex-basis: 190px !important;
    height: 128px !important;
}

/* Login/Daftar: panel toko tanpa kotak gradasi di belakang ilustrasi */
.auth-page {
    max-width: 760px !important;
    margin: 0 auto !important;
    padding: 24px 12px 24px !important;
    text-align: center !important;
    box-sizing: border-box !important;
}
.cm-brand-lockup {
    margin: 0 auto 18px !important;
    gap: 14px !important;
}
.cm-brand-mark {
    width: 78px !important;
    height: 78px !important;
    flex-basis: 78px !important;
}
.auth-store-panel {
    width: min(100%, 360px) !important;
    margin: 0 auto 28px !important;
    padding: 0 !important;
    border: 0 !important;
    border-radius: 0 !important;
    background: transparent !important;
    box-shadow: none !important;
    gap: 5px !important;
    overflow: visible !important;
}
.auth-store-panel img {
    width: 150px !important;
    height: 130px !important;
    max-width: 100% !important;
    object-fit: contain !important;
    background: transparent !important;
}
.auth-market-title {
    margin: 4px 0 0 !important;
    line-height: 1.2 !important;
    font-size: 25px !important;
}
.auth-form-wrap {
    width: 100% !important;
    max-width: 760px !important;
    margin: 0 auto 20px !important;
    overflow: visible !important;
}
.auth-form-wrap div[data-testid="stTabs"] {
    width: 100% !important;
    min-height: 0 !important;
    height: auto !important;
    overflow: visible !important;
    box-sizing: border-box !important;
    padding: 20px 24px 24px !important;
    margin: 0 auto !important;
}
.auth-form-wrap [data-testid="stForm"] {
    min-height: 0 !important;
    height: auto !important;
    overflow: visible !important;
    padding: 20px !important;
}
.auth-form-wrap [data-testid="stVerticalBlock"],
.auth-form-wrap [data-testid="stVerticalBlockBorderWrapper"] {
    min-height: 0 !important;
    height: auto !important;
    overflow: visible !important;
}
.auth-form-wrap h2, .auth-form-wrap h3 {
    margin-top: 8px !important;
    margin-bottom: 8px !important;
}
.auth-form-wrap [data-testid="stTextInput"] {
    margin-bottom: 10px !important;
}
.auth-form-wrap div[data-testid="stFormSubmitButton"] {
    margin-top: 14px !important;
}
@media (max-width: 700px) {
    .block-container {
        padding: 1.4rem 1rem 2.5rem !important;
    }
    .home-hero-banner, .sell-page-banner, .dashboard-welcome-banner {
        min-height: 160px !important;
        padding: 16px !important;
        gap: 10px !important;
    }
    .home-hero-art, .sell-page-art, .dashboard-welcome-art {
        flex: 0 0 112px !important;
        height: 122px !important;
        padding: 3px !important;
    }
    .dashboard-welcome-art img {
        transform: scale(.82);
    }
    .explore-intro.explore-banner {
        min-height: 132px !important;
        padding: 14px 16px !important;
        gap: 8px !important;
    }
    .explore-banner-art {
        flex-basis: 112px !important;
        height: 112px !important;
    }
    .auth-page {
        padding: 18px 8px 20px !important;
    }
    .cm-brand-mark {
        width: 58px !important;
        height: 58px !important;
        flex-basis: 58px !important;
    }
    .cm-brand-copy .cm-brand-name {
        font-size: 25px !important;
    }
    .auth-store-panel {
        margin-bottom: 20px !important;
    }
    .auth-form-wrap div[data-testid="stTabs"] {
        padding: 14px 12px 18px !important;
    }
}

</style>
""", unsafe_allow_html=True)


def format_rupiah(harga):
    return "Rp " + format(int(harga), ",").replace(",", ".")


def waktu_lalu(waktu_upload):
    if not waktu_upload:
        return None
    try:
        waktu = datetime.strptime(waktu_upload, "%Y-%m-%d %H:%M:%S")
        selisih = max(0, int((datetime.now() - waktu).total_seconds()))
        if selisih < 60:
            return "Baru saja"
        if selisih < 3600:
            return f"{selisih // 60} menit yang lalu"
        if selisih < 86400:
            return f"{selisih // 3600} jam yang lalu"
        if selisih < 2592000:
            return f"{selisih // 86400} hari yang lalu"
        if selisih < 31536000:
            return f"{selisih // 2592000} bulan yang lalu"
        return f"{selisih // 31536000} tahun yang lalu"
    except (ValueError, TypeError):
        return None


def ambil_produk():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM produk ORDER BY id DESC")
    data = cursor.fetchall()
    conn.close()
    return data


def status_badge(status):
    status = str(status or "Tersedia")
    if status.lower() == "tersedia":
        return f"<span class='status-available'>{status}</span>"
    return f"<span class='status-other'>{status}</span>"


def buka_detail(id_produk):
    st.session_state.produk_dipilih = id_produk
    st.session_state.campusmart_page = "Eksplor Barang"


# ==============================
# LOGIN DAN REGISTER
# ==============================

if "user_id" not in st.session_state:
    st.session_state.user_id = None
if "nama_user" not in st.session_state:
    st.session_state.nama_user = None
if "email_user" not in st.session_state:
    st.session_state.email_user = None

if st.session_state.user_id is None:
    st.markdown("""
    <div class="auth-page">
      <div class="cm-brand-lockup">
        <svg class="cm-brand-mark" viewBox="0 0 100 100" role="img" aria-label="Logo CM CampusMart">
          <defs>
            <linearGradient id="cmBrandGradient" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stop-color="#F3A2C5"/>
              <stop offset="52%" stop-color="#A51D61"/>
              <stop offset="100%" stop-color="#D63384"/>
            </linearGradient>
          </defs>
          <path d="M78 17H49C27 17 13 32 13 51s14 33 36 33h29"
            fill="none" stroke="url(#cmBrandGradient)" stroke-width="13"
            stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M32 70V31l18 23 18-23v39"
            fill="none" stroke="url(#cmBrandGradient)" stroke-width="8"
            stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <div class="cm-brand-copy">
          <div class="cm-market-label">MARKETPLACE</div>
          <div class="cm-brand-name"><span class="brand-campus">Campus</span><span class="brand-mart">Mart</span></div>
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Gambar toko dan tulisan MARKET berada dalam satu panel gradasi agar menyatu.
    gambar_aset_panel("toko_pink.png", lebar=145, tinggi=108)

    st.markdown("<div class='auth-form-wrap'>", unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Masuk", "Buat Akun"])
    with tab1:
        st.subheader("Senang melihatmu lagi!")
        st.caption("Masuk untuk mulai menjelajahi barang anak kampus.")
        with st.form("form_login"):
            email = st.text_input("Email")
            password = st.text_input("Password", type="password")
            masuk = st.form_submit_button("Masuk ke CampusMart", use_container_width=True)
            if masuk:
                akun = verifikasi_login(email, password)
                if akun:
                    st.session_state.user_id = akun[0]
                    pindahkan_produk_lama(st.session_state.user_id)
                    st.session_state.nama_user = akun[1]
                    st.session_state.email_user = akun[2]
                    st.success("Login berhasil!")
                    st.rerun()
                else:
                    st.error("Email atau password belum cocok.")
    with tab2:
        st.subheader("Yuk, buat akun dulu!")
        st.caption("Daftar sebentar, lalu mulai cari atau jual barang.")
        with st.form("form_register"):
            nama = st.text_input("Nama Lengkap")
            email_baru = st.text_input("Email")
            password_baru = st.text_input("Password", type="password")
            konfirmasi = st.text_input("Ulangi Password", type="password")
            daftar = st.form_submit_button("Daftar Sekarang", use_container_width=True)
            if daftar:
                if not nama or not email_baru or not password_baru or not konfirmasi:
                    st.warning("Semua kolom wajib diisi.")
                elif "@" not in email_baru:
                    st.warning("Format email belum valid.")
                elif len(password_baru) < 8:
                    st.warning("Password minimal 8 karakter.")
                elif password_baru != konfirmasi:
                    st.error("Password belum sama.")
                else:
                    berhasil, hasil = buat_akun(nama.strip(), email_baru, password_baru)
                    if berhasil:
                        st.session_state.user_id = hasil[0]
                        st.session_state.nama_user = hasil[1]
                        st.session_state.email_user = hasil[2]
                        st.success("Akun berhasil dibuat!")
                        st.rerun()
                    else:
                        st.error(hasil)
    st.markdown("</div>", unsafe_allow_html=True)
    st.stop()

# ==============================
# DATA DAN KATEGORI
# ==============================

produk = ambil_produk()
kategori_list = [
    "Perlengkapan Kuliah",
    "Elektronik",
    "Fashion",
    "Kebutuhan Harian",
    "Lainnya"
]


def kartu_produk(item):
    with st.container(border=True):
        foto = item[9]
        if foto and os.path.exists(foto):
            st.image(foto, use_container_width=True)
        else:
            st.markdown(
                "<div style='aspect-ratio:4/3;background:#F1ECF7;border-radius:11px;"
                "display:flex;align-items:center;justify-content:center;color:#62566D;"
                "font-weight:700'>Foto belum tersedia</div>",
                unsafe_allow_html=True
            )
        st.markdown(f"<div class='product-category'>{item[2]}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='product-name'>{item[1]}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='product-price'>{format_rupiah(item[3])}</div>", unsafe_allow_html=True)
        st.markdown(status_badge(item[8]), unsafe_allow_html=True)
        st.caption(f"Kondisi: {item[4]}")
        st.caption(f"Penjual: {item[6]}")
        waktu = waktu_lalu(item[10])
        if waktu:
            st.caption(f"🕒 {waktu}")
        else:
            st.markdown("<div class='product-card-time-placeholder'></div>", unsafe_allow_html=True)
        st.button(
            "Lihat Detail",
            key=f"detail_{item[0]}",
            use_container_width=True,
            on_click=buka_detail,
            args=(item[0],)
        )


# ==============================
# SIDEBAR NAVIGASI
# ==============================

st.sidebar.markdown("""
<div class="cm-sidebar-lockup">
  <svg class="cm-sidebar-mark" viewBox="0 0 100 100" role="img" aria-label="Logo CM CampusMart">
    <defs><linearGradient id="cmSideGradient" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#F3A2C5"/><stop offset="52%" stop-color="#A51D61"/>
      <stop offset="100%" stop-color="#D63384"/>
    </linearGradient></defs>
    <path d="M78 17H49C27 17 13 32 13 51s14 33 36 33h29" fill="none"
      stroke="url(#cmSideGradient)" stroke-width="13" stroke-linecap="round" stroke-linejoin="round"/>
    <path d="M32 70V31l18 23 18-23v39" fill="none"
      stroke="url(#cmSideGradient)" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>
  </svg>
  <span class="cm-sidebar-name"><span class="brand-campus">Campus</span><span class="brand-mart">Mart</span></span>
</div>
<div class='sidebar-tagline'>MARKETPLACE KAMPUS</div>
""", unsafe_allow_html=True)
st.sidebar.caption("Titip Jual & Cari Barang Anak Kampus")
st.sidebar.markdown("---")

menu_items = [
    ("🏠  Beranda", "Beranda"),
    ("🔍  Katalog Produk", "Eksplor Barang"),
    ("🏪  Jual Produk", "Mulai Jualan"),
    ("📊  Dashboard Penjualan", "Dashboard"),
]
if "campusmart_page" not in st.session_state:
    st.session_state.campusmart_page = "Beranda"

def pilih_menu(nama_menu):
    st.session_state.campusmart_page = nama_menu

st.sidebar.markdown(
    "<div class='dashboard-heading'>MENU UTAMA</div>"
    "<div class='dashboard-subtitle'>CampusMart</div>",
    unsafe_allow_html=True
)
for label_menu, nama_menu in menu_items:
    st.sidebar.button(
        label_menu,
        key=f"nav_{nama_menu.lower().replace(' ', '_')}",
        type="primary" if st.session_state.campusmart_page == nama_menu else "secondary",
        use_container_width=True,
        on_click=pilih_menu,
        args=(nama_menu,)
    )

menu = st.session_state.campusmart_page
st.sidebar.markdown("---")
st.sidebar.caption(f"Hai, {st.session_state.nama_user or 'Teman Kampus'}!")
if st.sidebar.button("🚪↗  Keluar", use_container_width=True, type="secondary"):
    st.session_state.user_id = None
    st.session_state.nama_user = None
    st.session_state.email_user = None
    st.session_state.produk_dipilih = None
    st.rerun()


# ==============================
# DASHBOARD
# ==============================

if menu == "Dashboard":
    st.title("Dashboard Penjualan")

    produk_saya = [p for p in produk if p[11] == st.session_state.user_id]
    total_dashboard = len(produk_saya)
    tersedia_dashboard = sum(1 for p in produk_saya if str(p[8]).lower() == "tersedia")
    tidak_tersedia_dashboard = total_dashboard - tersedia_dashboard
    total_nilai_iklan = sum(int(p[3] or 0) for p in produk_saya if str(p[8]).lower() == "tersedia")

    met1, met2, met3 = st.columns(3)
    met1.metric("Produk Saya", total_dashboard)
    met2.metric("Produk Tersedia", tersedia_dashboard)
    met3.metric("Tidak Tersedia", tidak_tersedia_dashboard)

    scooter_file = os.path.join("campusmart_assets", "scooter.png")
    scooter_b64 = ""
    if os.path.exists(scooter_file):
        with open(scooter_file, "rb") as f_scooter:
            scooter_b64 = base64.b64encode(f_scooter.read()).decode("ascii")
    st.markdown(
        f"""<div class="dashboard-welcome dashboard-welcome-banner">
          <div class="dashboard-welcome-copy">
            <div class="eyebrow">DARI MAHASISWA, UNTUK MAHASISWA</div>
            <h2>Halo, {st.session_state.nama_user or 'Teman Kampus'}!</h2>
            <p>Kelola barang yang kamu tawarkan, pantau ketersediaannya, dan temukan pembeli dari lingkungan kampus.</p>
          </div>
          <div class="dashboard-welcome-art">
            <img src="data:image/png;base64,{scooter_b64}" alt="Ilustrasi motor pengiriman CampusMart" />
          </div>
        </div>""",
        unsafe_allow_html=True
    )

    info1, info2 = st.columns(2)
    with info1:
        st.markdown(
            f"""<div class="dashboard-category">
              <div class="dashboard-category-head"><span>Nilai total harga produk tersedia</span><strong>{format_rupiah(total_nilai_iklan)}</strong></div>
              <div style="font-size:11px;color:#716777">Jumlah harga dari produkmu yang masih berstatus tersedia, bukan total penjualan.</div>
            </div>""",
            unsafe_allow_html=True
        )
    with info2:
        rasio = int((tersedia_dashboard / total_dashboard) * 100) if total_dashboard else 0
        st.markdown(
            f"""<div class="dashboard-category">
              <div class="dashboard-category-head"><span>Ketersediaan produk</span><strong>{rasio}%</strong></div>
              <div class="dashboard-bar"><div class="dashboard-bar-fill" style="width:{rasio}%"></div></div>
              <div style="font-size:11px;color:#716777;margin-top:7px">{tersedia_dashboard} dari {total_dashboard} produk tersedia</div>
            </div>""",
            unsafe_allow_html=True
        )

    st.markdown("<div class='dashboard-section-title'>Kategori Produk Saya</div>", unsafe_allow_html=True)
    if produk_saya:
        jumlah_kategori = {}
        for item in produk_saya:
            jumlah_kategori[item[2]] = jumlah_kategori.get(item[2], 0) + 1
        kategori_cols = st.columns(2)
        for idx, (nama_kategori, jumlah) in enumerate(sorted(jumlah_kategori.items())):
            persen = int(jumlah / total_dashboard * 100) if total_dashboard else 0
            with kategori_cols[idx % 2]:
                st.markdown(
                    f"""<div class="dashboard-category">
                      <div class="dashboard-category-head"><span>{nama_kategori}</span><strong>{jumlah} produk</strong></div>
                      <div class="dashboard-bar"><div class="dashboard-bar-fill" style="width:{persen}%"></div></div>
                    </div>""",
                    unsafe_allow_html=True
                )
    else:
        st.info("Kamu belum memasang produk. Mulai tambahkan barang pertamamu!")

    st.markdown("<div class='dashboard-section-title'>Produk Terbaru Saya</div>", unsafe_allow_html=True)
    if produk_saya:
        urut_produk = sorted(produk_saya, key=lambda x: x[10] or "", reverse=True)
        for item in urut_produk[:4]:
            st.markdown(
                f"""<div class="dashboard-product">
                  <div>
                    <div class="dashboard-product-name">{item[1]}</div>
                    <div class="dashboard-product-meta">{item[2]} · {item[4]} · {item[8]}</div>
                  </div>
                  <div class="dashboard-product-price">{format_rupiah(item[3])}</div>
                </div>""",
                unsafe_allow_html=True
            )
    else:
        st.markdown(
            "<div class='dashboard-tip'>Belum ada produk di tokomu. Kamu bisa mulai dengan memasang buku, alat tulis, perlengkapan kos, atau barang layak pakai lainnya.</div>",
            unsafe_allow_html=True
        )

    st.markdown("<div class='dashboard-section-title'>Mulai dari sini</div>", unsafe_allow_html=True)
    quick1, quick2 = st.columns(2)
    with quick1:
        st.markdown("<div style='font-size:30px;margin:4px 0 8px'>🔎 📚</div>", unsafe_allow_html=True)
        st.markdown("**Cari barang kebutuhanmu**")
        st.caption("Jelajahi buku, elektronik, fashion, dan kebutuhan harian.")
        st.button(
            "Buka Katalog Produk",
            key="dashboard_to_catalog",
            use_container_width=True,
            on_click=pilih_menu,
            args=("Eksplor Barang",)
        )
    with quick2:
        st.markdown("<div style='font-size:30px;margin:4px 0 8px'>📣 🏷️</div>", unsafe_allow_html=True)
        st.markdown("**Punya barang untuk dijual?**")
        st.caption("Pasang produk dan tawarkan ke teman-teman kampus.")
        st.button(
            "Jual Produk",
            key="dashboard_to_sell",
            use_container_width=True,
            on_click=pilih_menu,
            args=("Mulai Jualan",)
        )

# BERANDA
# ==============================

elif menu == "Beranda":
    basket_file = os.path.join("campusmart_assets", "keranjang.png")
    basket_b64 = ""
    if os.path.exists(basket_file):
        with open(basket_file, "rb") as f_basket:
            basket_b64 = base64.b64encode(f_basket.read()).decode("ascii")
    st.markdown(
        f"""<div class="home-hero-banner">
          <div class="home-hero-copy">
            <div class="hero-eyebrow">DARI MAHASISWA, UNTUK MAHASISWA</div>
            <div class="hero-title">Cari kebutuhan kuliah ada di sini</div>
            <div class="hero-subtitle">Mau beli buku bekas, kalkulator, sampai perabot kosan? Atau mau jual barang nganggurmu ke teman sekampus? Semua bisa di sini.</div>
          </div>
          <div class="home-hero-art">
            <img src="data:image/png;base64,{basket_b64}" alt="Ilustrasi keranjang belanja CampusMart" />
          </div>
        </div>""",
        unsafe_allow_html=True
    )

    total = len(produk)
    tersedia = sum(1 for p in produk if str(p[8]).lower() == "tersedia")
    col1, col2 = st.columns(2)
    col1.metric("Total Produk", total)
    col2.metric("Produk Tersedia", tersedia)

    st.write("")
    st.subheader("Lagi nyari apa hari ini?")
    col1, col2 = st.columns([2, 1])
    with col1:
        kata_kunci = st.text_input(
            "Cari barang",
            placeholder="Ketik nama barang (misal: kalkulator scientific, buku algoritma, totebag...)",
            key="home_search"
        )
    with col2:
        pilihan_kategori = st.selectbox(
            "Kategori",
            ["Semua Kategori"] + kategori_list,
            key="home_category"
        )

    hasil = produk
    if kata_kunci:
        hasil = [p for p in hasil if kata_kunci.lower() in str(p[1]).lower()]
    if pilihan_kategori != "Semua Kategori":
        hasil = [p for p in hasil if p[2] == pilihan_kategori]

    st.write("")
    promo_left, promo_copy, promo_action = st.columns([0.22, 1.65, 0.55], vertical_alignment="center")
    with promo_left:
        gambar_aset("megaphone.png", lebar=105, tinggi=100)
    with promo_copy:
        st.markdown(
            "<div class='sell-promo-title'>Punya barang yang tidak terpakai?</div>"
            "<div class='sell-promo-text'>Jual barangmu dan temukan pembeli dari lingkungan kampus.</div>",
            unsafe_allow_html=True
        )
    with promo_action:
        st.button(
            "Mulai Jualan",
            key="home_start_selling",
            use_container_width=True,
            on_click=pilih_menu,
            args=("Mulai Jualan",)
        )

    st.write("")
    st.subheader("Pilihan Barang untukmu")
    if hasil:
        cols = st.columns(3)
        for i, item in enumerate(hasil[:6]):
            with cols[i % 3]:
                kartu_produk(item)
    else:
        st.info("Belum ada barang yang cocok. Coba kata kunci lain, ya.")
    st.caption("CampusMart · Titip Jual & Cari Barang Anak Kampus")


# ==============================
# EKSPLOR BARANG / DETAIL
# ==============================

elif menu == "Eksplor Barang":
    if "produk_dipilih" not in st.session_state:
        st.session_state.produk_dipilih = None

    id_pilihan = st.session_state.produk_dipilih
    if id_pilihan is not None:
        detail = next((p for p in produk if p[0] == id_pilihan), None)
        if detail is not None:
            kembali = st.button("←  Lihat Barang Lainnya", key="kembali_ke_katalog")
            if kembali:
                st.session_state.produk_dipilih = None
                st.rerun()

            st.title("Detail Produk")
            col1, col2 = st.columns([1, 1])
            with col1:
                foto = detail[9]
                if foto and os.path.exists(foto):
                    st.image(foto, use_container_width=True)
                else:
                    st.info("Foto barang belum tersedia.")
            with col2:
                st.caption(detail[2])
                st.header(detail[1])
                st.markdown(f"<div class='product-price' style='font-size:27px'>{format_rupiah(detail[3])}</div>", unsafe_allow_html=True)
                st.markdown(status_badge(detail[8]), unsafe_allow_html=True)
                st.write("**Kondisi:**", detail[4])
                st.write("**Penjual:**", detail[6])
                st.write("")
                st.subheader("Deskripsi Produk")
                st.write(detail[5] if detail[5] else "Penjual belum menambahkan deskripsi produk.")

                nomor = str(detail[7] or "").strip().replace(" ", "").replace("-", "")
                if nomor.startswith("0"):
                    nomor = "62" + nomor[1:]
                if nomor:
                    pesan = quote(
                        f"Halo, saya tertarik dengan barang {detail[1]} di CampusMart. Apakah masih tersedia?"
                    )
                    link_wa = f"https://wa.me/{nomor}?text={pesan}"
                    if str(detail[8]).lower() == "tersedia":
                        st.markdown(
                            f"<a class='wa-button' href='{link_wa}' target='_blank' rel='noopener'>"
                            "<span style='font-size:17px;vertical-align:-2px;margin-right:7px'>💬</span>"
                            "Hubungi Penjual via WhatsApp</a>",
                            unsafe_allow_html=True
                        )
                    else:
                        st.info("Barang ini tidak lagi tersedia.")
                else:
                    st.warning("Nomor WhatsApp penjual belum tersedia.")

            st.write("")
            if detail[11] == st.session_state.user_id:
                st.markdown(
                    "<div class='owner-product-note'>✓ Produk ini milik akun Anda.</div>",
                    unsafe_allow_html=True
                )
                konfirmasi_hapus = st.checkbox(
                    "Konfirmasi hapus barang ini dari daftar",
                    key=f"konfirmasi_hapus_{detail[0]}"
                )
                if st.button(
                    "Tarik / Hapus Barang",
                    key=f"hapus_{detail[0]}",
                    disabled=not konfirmasi_hapus,
                    use_container_width=True
                ):
                    conn = sqlite3.connect(DB_NAME)
                    cursor = conn.cursor()
                    cursor.execute(
                        "DELETE FROM produk WHERE id = ? AND user_id = ?",
                        (detail[0], st.session_state.user_id)
                    )
                    berhasil_hapus = cursor.rowcount > 0
                    conn.commit()
                    conn.close()
                    if berhasil_hapus:
                        if detail[9] and os.path.exists(detail[9]):
                            os.remove(detail[9])
                        st.session_state.produk_dipilih = None
                        st.success("Barang berhasil dihapus dari daftar.")
                        st.rerun()
                    else:
                        st.error("Barang tidak dapat dihapus.")
            else:
                st.caption("Barang ini dipasang oleh pengguna lain.")
        else:
            st.warning("Barang tidak ditemukan.")
            if st.button("Kembali ke daftar barang"):
                st.session_state.produk_dipilih = None
                st.rerun()
    else:
        # Banner katalog: ilustrasi motor berada DI DALAM panel gradasi.
        scooter_path = os.path.join("campusmart_assets", "scooter.png")
        scooter_data = ""
        if os.path.exists(scooter_path):
            with open(scooter_path, "rb") as file_scooter:
                scooter_data = base64.b64encode(file_scooter.read()).decode("ascii")
        st.markdown(
            f"""
            <div class="explore-intro explore-banner">
              <div class="explore-banner-copy">
                <h2>Eksplor Barang</h2>
                <p>Temukan barang menarik dari teman-teman kampus. Siapa tahu ada yang kamu cari!</p>
              </div>
              <div class="explore-banner-art">
                <img src="data:image/png;base64,{scooter_data}" alt="Ilustrasi motor pengiriman CampusMart" />
              </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        kata_kunci = st.text_input(
            "Cari barang",
            placeholder="Contoh: kalkulator, headset, tas...",
            key="catalog_search"
        )
        pilihan_kategori = st.selectbox(
            "Kategori",
            ["Semua Kategori"] + kategori_list,
            key="catalog_category"
        )
        hasil = produk
        if kata_kunci:
            hasil = [p for p in hasil if kata_kunci.lower() in str(p[1]).lower()]
        if pilihan_kategori != "Semua Kategori":
            hasil = [p for p in hasil if p[2] == pilihan_kategori]
        st.caption(f"Ada {len(hasil)} barang yang cocok")
        if hasil:
            cols = st.columns(3)
            for i, item in enumerate(hasil):
                with cols[i % 3]:
                    kartu_produk(item)
        else:
            st.info("Barang belum ditemukan. Coba pencarian lain, ya.")


# ==============================
# MULAI JUALAN
# ==============================

elif menu == "Mulai Jualan":
    megaphone_file = os.path.join("campusmart_assets", "megaphone.png")
    megaphone_b64 = ""
    if os.path.exists(megaphone_file):
        with open(megaphone_file, "rb") as f_megaphone:
            megaphone_b64 = base64.b64encode(f_megaphone.read()).decode("ascii")
    st.markdown(
        f"""<div class="sell-page-banner">
          <div class="sell-page-copy">
            <h1>Pasang Iklan Barang</h1>
            <p>Punya barang nganggur di kosan atau buku semester lalu? Jual ke teman kampus aja!</p>
          </div>
          <div class="sell-page-art">
            <img src="data:image/png;base64,{megaphone_b64}" alt="Ilustrasi megafon CampusMart" />
          </div>
        </div>""",
        unsafe_allow_html=True
    )

    # File uploader diletakkan di luar form agar pilihan foto langsung terlihat
    # tanpa harus menekan tombol posting terlebih dahulu.
    if "foto_upload_version" not in st.session_state:
        st.session_state.foto_upload_version = 0

    st.markdown("### Foto Produk")
    foto = st.file_uploader(
        "Pilih foto barang yang ingin kamu jual",
        type=["jpg", "jpeg", "png", "webp"],
        key=f"foto_produk_{st.session_state.foto_upload_version}",
        help="Setelah dipilih, nama file dan pratinjau foto akan langsung muncul."
    )
    if foto is not None:
        st.success(f"✓ Foto berhasil dipilih: {foto.name}")
        preview_col, info_col = st.columns([0.34, 0.66], gap="medium")
        with preview_col:
            st.image(foto, caption="Pratinjau foto barang", use_container_width=True)
        with info_col:
            st.markdown("**Foto siap diunggah**")
            st.caption(f"Nama file: {foto.name}")
            st.caption(f"Ukuran: {foto.size / 1024:.1f} KB")
            st.caption("Foto ini akan disimpan bersama produk saat kamu menekan Posting Barang Sekarang.")
    else:
        st.info("Belum ada foto dipilih. Pilih gambar agar pembeli bisa melihat barangmu.")

    with st.form("form_produk", clear_on_submit=True):
        nama = st.text_input("Nama Barang")
        kategori = st.selectbox("Kategori Barang", kategori_list)
        harga = st.number_input(
            "Mau Dijual Berapa? (Rp)",
            min_value=1000,
            max_value=MAX_HARGA,
            step=1000,
            format="%d"
        )
        kondisi = st.selectbox(
            "Kondisi Saat Ini",
            ["Baru", "Bekas"]
        )
        deskripsi = st.text_area(
            "Ceritain Kondisi Barangmu",
            placeholder="Contoh: Baru dipakai 2 kali, minus pemakaian wajar, COD area kampus..."
        )
        area_cod = st.text_input(
            "Area COD / Lokasi Kampus (opsional)",
            placeholder="Contoh: sekitar gerbang kampus atau kantin"
        )
        penjual = st.text_input(
            "Nama Penjual",
            value=st.session_state.nama_user or "",
            help="Nama ini akan ditampilkan pada barang."
        )
        whatsapp = st.text_input(
            "Nomor WhatsApp Aktif (untuk dihubungi pembeli)",
            placeholder="Contoh: 08xxxxxxxxxx"
        )
        tombol = st.form_submit_button("Posting Barang Sekarang", use_container_width=True)

        if tombol:
            if not nama.strip() or harga < 1000 or not penjual.strip() or not whatsapp.strip():
                st.warning("Lengkapi nama barang, harga, nama penjual, dan nomor WhatsApp.")
            elif len(whatsapp.strip()) < 9:
                st.warning("Periksa kembali nomor WhatsApp kamu.")
            else:
                lokasi_foto = None
                if foto is not None:
                    folder = "assets/foto_produk"
                    os.makedirs(folder, exist_ok=True)
                    ekstensi = foto.name.rsplit(".", 1)[-1].lower()
                    nama_file = f"{uuid.uuid4().hex}.{ekstensi}"
                    lokasi_foto = os.path.join(folder, nama_file)
                    with open(lokasi_foto, "wb") as file:
                        file.write(foto.getvalue())

                deskripsi_simpan = deskripsi.strip()
                if area_cod.strip():
                    tambahan_cod = f"Area COD: {area_cod.strip()}"
                    deskripsi_simpan = (
                        f"{deskripsi_simpan}\n\n{tambahan_cod}"
                        if deskripsi_simpan else tambahan_cod
                    )

                waktu_upload = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn = sqlite3.connect(DB_NAME)
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO produk
                    (nama, kategori, harga, kondisi, deskripsi, penjual, whatsapp,
                     foto, created_at, user_id)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    nama.strip(),
                    kategori,
                    int(harga),
                    kondisi,
                    deskripsi_simpan,
                    penjual.strip(),
                    whatsapp.strip(),
                    lokasi_foto,
                    waktu_upload,
                    st.session_state.user_id
                ))
                conn.commit()
                conn.close()
                st.success("Barang berhasil diposting!")
                # Reset widget uploader setelah produk tersimpan.
                st.session_state.foto_upload_version += 1
                st.rerun()
