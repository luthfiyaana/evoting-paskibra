import base64
import hashlib
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="E-Voting Paskibra",
    page_icon="🗳️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# =====================================================================
# KONFIGURASI (ganti sesuai tema lombamu)
# =====================================================================
EVENT = "Lomba Paskibra 2026"
PERIOD = "1 – 7 Des 2026"
CANDIDATES = {
    "Garuda Muda": "SMAN 1 Surabaya",
    "Merah Putih": "SMAN 5 Surabaya",
    "Nusantara": "SMAN 2 Malang",
    "Bhayangkara": "SMAN 3 Sidoarjo",
}
COLORS = ["#F28C4B", "#4C9A62", "#E9908E", "#F7C948"]  # urut sesuai CANDIDATES
TEXT_ON = ["#FFFFFF", "#FFFFFF", "#FFFFFF", "#4A2A24"]
PACKAGES = {
    "Hemat": {"ballots": 1, "price": 5_000, "tag": ""},
    "Standar": {"ballots": 5, "price": 20_000, "tag": "🔥 Paling laris"},
    "Super": {"ballots": 10, "price": 35_000, "tag": "💎 Paling untung"},
}
# Foto/logo peserta: taruh file di folder "images" (sebelah app.py).
# Nama file = nama peserta, huruf besar/kecil, spasi, "-" atau "_" tidak masalah,
# contoh: "Garuda Muda.png", garuda_muda.jpg, GARUDA-MUDA.jpeg
# Kalau tidak ada gambarnya, otomatis dipakai avatar inisial berwarna.
CAND_COLOR = dict(zip(CANDIDATES, COLORS))
CAND_TEXT = dict(zip(CANDIDATES, TEXT_ON))

# =====================================================================
# CSS
# =====================================================================
st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
:root {--card:#FFF9F1; --line:#EBD5BC; --brown:#4A2A24; --orange:#E8743B; --muted:#8A6F63; --green:#4C9A62;}
html, body, .stApp, .stMarkdown, .stButton button, input, label, p {font-family:'Plus Jakarta Sans', sans-serif;}
#MainMenu, footer, [data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="collapsedControl"] {display:none !important;}
header[data-testid="stHeader"] {background:transparent;}
.block-container {max-width:1120px; padding-top:1rem; padding-bottom:3rem;}

.logo {display:flex; align-items:center; gap:10px; font-weight:800; font-size:1.3rem; color:var(--brown);}
.chip {background:#fff; border:1px solid var(--line); border-radius:99px; padding:7px 14px; font-weight:600; font-size:.85rem; color:var(--brown); text-align:center; white-space:nowrap;}

.pill {display:inline-flex; align-items:center; gap:8px; background:#fff; border:1px solid var(--line); border-radius:99px; padding:6px 14px; font-weight:600; font-size:.85rem; color:var(--brown);}
.pdot {width:9px; height:9px; border-radius:50%; background:var(--orange);}
.hero-title {font-size:3.3rem; font-weight:800; line-height:1.08; color:var(--brown); margin:14px 0 10px; letter-spacing:-0.02em;}
.hero-sub {color:var(--muted); font-size:1.05rem; max-width:470px; margin-bottom:18px;}

.statbar {display:grid; grid-template-columns:repeat(3,1fr); background:#fff; border:1px solid var(--line); border-radius:22px; padding:18px 8px; margin-top:28px; box-shadow:0 8px 24px rgba(74,42,36,.08);}
.statitem {display:flex; align-items:center; gap:12px; padding:0 22px; border-right:1px solid var(--line);}
.statitem:last-child {border-right:none;}
.sicon {width:46px; height:46px; border-radius:14px; display:flex; align-items:center; justify-content:center; font-size:1.3rem;}
.slabel {font-size:.78rem; color:var(--muted);}
.sval {font-size:1.2rem; font-weight:800; color:var(--brown);}

.ptitle {font-size:2rem; font-weight:800; color:var(--brown); margin:0;}
.psub {color:var(--muted); margin:2px 0 18px;}
.panel {background:var(--card); border:1px solid var(--line); border-radius:22px; padding:24px;}

.stepper {display:flex; align-items:center; gap:10px; margin:4px 0 22px; flex-wrap:wrap;}
.step {display:flex; align-items:center; gap:8px; font-weight:600; font-size:.9rem; color:var(--muted);}
.step .dot {width:28px; height:28px; border-radius:50%; background:#EFDCC6; color:var(--muted); display:flex; align-items:center; justify-content:center; font-size:.8rem; font-weight:800;}
.step.active {color:var(--brown);}
.step.active .dot {background:var(--orange); color:#fff;}
.step.done {color:var(--brown);}
.step.done .dot {background:var(--green); color:#fff;}
.sline {width:34px; height:2px; background:var(--line);}

.price {background:var(--card); border:2px solid var(--line); border-radius:22px; padding:22px 16px; text-align:center; margin-bottom:8px;}
.price.feat {border-color:var(--orange); background:#FFF1E4;}
.ptag {min-height:24px; font-size:.8rem; font-weight:700; color:var(--orange);}
.pname {font-size:1.15rem; font-weight:700; color:var(--brown);}
.pbig {font-size:3rem; font-weight:800; color:var(--orange); line-height:1.1;}
.pbal {color:var(--muted); font-size:.9rem;}
.prp {font-size:1.05rem; font-weight:700; margin-top:6px; color:var(--brown);}

.cand {background:var(--card); border:2px solid var(--line); border-radius:20px; padding:24px 12px 18px; text-align:center; position:relative; margin-bottom:8px;}
.cand.sel {border-color:var(--orange); background:#FFF1E4; box-shadow:0 8px 20px rgba(232,116,59,.2);}
.cand .badge {position:absolute; top:10px; right:10px; width:26px; height:26px; border-radius:50%; background:var(--orange); color:#fff; font-weight:800; display:flex; align-items:center; justify-content:center;}
.avatar {width:84px; height:84px; border-radius:50%; margin:0 auto 12px; display:flex; align-items:center; justify-content:center; font-size:1.8rem; font-weight:800;}
.cname {font-weight:800; color:var(--brown); font-size:1.05rem;}
.cschool {color:var(--muted); font-size:.82rem;}

.sumrow {display:flex; justify-content:space-between; padding:10px 0; border-bottom:1px dashed var(--line); color:var(--brown);}
.sumrow:last-child {border-bottom:none;}

.herophoto {width:100% !important; height:380px !important; max-width:none !important; object-fit:cover !important; border-radius:28px; display:block; box-shadow:0 18px 40px rgba(74,42,36,.22); border:6px solid #fff;}
.sectitle {font-size:1.5rem; font-weight:800; color:var(--brown); margin:34px 0 14px;}
.pgrid {display:grid; grid-template-columns:repeat(4,1fr); gap:16px;}
.pcard {background:var(--card); border:1px solid var(--line); border-radius:20px; padding:14px 14px 16px; text-align:center;}
.pcard .avatar {width:100%; height:150px; border-radius:14px; font-size:2.4rem;}
.pcard .pv {margin-top:8px; font-size:.82rem; font-weight:700; color:var(--orange);}
.bigcheck {width:96px; height:96px; border-radius:50%; background:var(--green); color:#fff; font-size:3rem; display:flex; align-items:center; justify-content:center; margin:10px auto 16px; box-shadow:0 10px 24px rgba(76,154,98,.35);}
.center {text-align:center;}

.trophy {background:linear-gradient(160deg,#FCE3C5,#F9C9C0); border-radius:22px; padding:30px 20px; text-align:center; min-height:330px; display:flex; flex-direction:column; justify-content:center; align-items:center;}
.trophy .t {font-size:5rem; line-height:1;}
.trophy .n {font-size:1.5rem; font-weight:800; color:var(--brown); margin-top:10px;}
.trophy .s {color:var(--brown); opacity:.8;}

.stButton > button, .stFormSubmitButton > button {border-radius:14px; font-weight:700; padding:.55rem 1rem;}
button[data-testid="stBaseButton-primary"], button[data-testid="stBaseButton-primaryFormSubmit"] {background:var(--orange) !important; color:#fff !important; border:none !important; box-shadow:0 6px 14px rgba(232,116,59,.35);}
button[data-testid="stBaseButton-secondary"], button[data-testid="stBaseButton-secondaryFormSubmit"] {background:#fff; border:1px solid var(--line); color:var(--brown);}
button[data-testid="stBaseButton-tertiary"] {color:var(--brown); font-weight:600;}
div[data-testid="stForm"] {background:var(--card); border:1px solid var(--line); border-radius:22px; padding:24px;}

@media (max-width: 700px) {
  .hero-title {font-size:2.3rem;}
  .statbar {grid-template-columns:1fr; gap:14px;}
  .statitem {border-right:none;}
  .pgrid {grid-template-columns:repeat(2,1fr);}
  .herophoto {height:260px !important;}
}
</style>
""",
    unsafe_allow_html=True,
)

# =====================================================================
# DATA (dibagi ke semua pengguna selama server hidup)
# =====================================================================
@st.cache_resource
def get_db():
    return {
        "users": {},  # username -> {"pw": hash, "ballots": int}
        "votes": {n: 0 for n in CANDIDATES},
        "purchases": [],
        "log": [],
    }


db = get_db()

for k, v in {"page": "home", "user": None, "selected": None, "vote_amt": 1, "last": None}.items():
    st.session_state.setdefault(k, v)


# =====================================================================
# HELPER
# =====================================================================
def html(s: str):
    s = "\n".join(line.strip() for line in s.splitlines() if line.strip())
    st.markdown(s, unsafe_allow_html=True)


def rupiah(n: int) -> str:
    return "Rp " + f"{n:,}".replace(",", ".")


def hash_pw(pw: str) -> str:
    return hashlib.sha256(pw.encode()).hexdigest()


def set_page(p: str):
    st.session_state.page = p


def start_voting():
    st.session_state.page = "buy" if st.session_state.user else "login"


def logout():
    st.session_state.user = None
    st.session_state.selected = None
    st.session_state.page = "home"


def select_cand(name: str):
    st.session_state.selected = name


def balance() -> int:
    u = st.session_state.user
    return db["users"][u]["ballots"] if u else 0


def initials(name: str) -> str:
    return "".join(w[0] for w in name.split()[:2]).upper()


def _norm(t: str) -> str:
    return "".join(c for c in t.lower() if c.isalnum())


def find_image(name: str):
    folder = Path(__file__).parent / "images"
    if not folder.is_dir():
        return None
    for f in sorted(folder.iterdir()):
        if f.is_file() and f.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"} and _norm(f.stem) == _norm(name):
            return f
    return None


def visual(name: str, circle: bool = False) -> str:
    """Foto peserta kalau ada, kalau tidak avatar inisial."""
    f = find_image(name)
    if f:
        mime = {"png": "png", "webp": "webp"}.get(f.suffix.lstrip(".").lower(), "jpeg")
        b64 = base64.b64encode(f.read_bytes()).decode()
        if circle:
            style = "width:110px;height:110px;border-radius:50%;margin:0 auto 12px;display:block;"
        else:
            style = "width:100%;height:150px;border-radius:14px;margin-bottom:12px;display:block;"
        return f'<img src="data:image/{mime};base64,{b64}" style="{style}object-fit:cover;">'
    return (
        f'<div class="avatar" style="background:{CAND_COLOR[name]};color:{CAND_TEXT[name]}">'
        f"{initials(name)}</div>"
    )


def hero_visual() -> str:
    """Gambar utama beranda: file 'hero' atau 'banner' di folder images, kalau tidak ada pakai ilustrasi."""
    f = find_image("hero") or find_image("banner")
    if f:
        mime = {"png": "png", "webp": "webp"}.get(f.suffix.lstrip(".").lower(), "jpeg")
        b64 = base64.b64encode(f.read_bytes()).decode()
        return f'<img class="herophoto" src="data:image/{mime};base64,{b64}">'
    return HERO_SVG


def leaderboard():
    total = sum(db["votes"].values())
    df = pd.DataFrame({"Peserta": list(db["votes"]), "Suara": list(db["votes"].values())})
    df["Persen"] = (df["Suara"] / total * 100) if total else 0.0
    return df.sort_values("Suara", ascending=False).reset_index(drop=True), total


LOGO_SVG = """<svg width="34" height="34" viewBox="0 0 32 32"><g transform="rotate(-8 16 10)"><rect x="9" y="2" width="14" height="14" rx="2" fill="#fff" stroke="#E8743B" stroke-width="2"/><path d="M12 9l3 3 5-6" stroke="#E8743B" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g><rect x="3" y="12" width="26" height="17" rx="4" fill="#4A2A24"/><rect x="8" y="11" width="16" height="4" rx="2" fill="#2E1815"/></svg>"""

HERO_SVG = """
<svg viewBox="0 0 420 380" xmlns="http://www.w3.org/2000/svg" style="width:100%;max-width:460px;display:block;margin:auto">
<circle cx="300" cy="120" r="92" fill="#F7C948"/>
<circle cx="105" cy="270" r="68" fill="#E9908E"/>
<path d="M50 95 q40 -55 95 -12 q32 52 -22 84 q-62 22 -73 -72z" fill="#4C9A62"/>
<circle cx="345" cy="305" r="38" fill="#F28C4B"/>
<circle cx="70" cy="200" r="10" fill="#4A2A24"/>
<circle cx="372" cy="205" r="8" fill="#4C9A62"/>
<g transform="rotate(-8 210 90)">
<rect x="160" y="22" width="100" height="125" rx="10" fill="#fff" stroke="#4A2A24" stroke-width="4"/>
<path d="M183 82 l20 20 l36 -42" stroke="#E8743B" stroke-width="11" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</g>
<rect x="100" y="150" width="220" height="185" rx="24" fill="#4A2A24"/>
<rect x="90" y="132" width="240" height="38" rx="16" fill="#6B3A30"/>
<rect x="140" y="143" width="140" height="14" rx="7" fill="#2E1815"/>
<circle cx="210" cy="250" r="38" fill="#F7C948"/>
<path d="M192 250 l13 13 l25 -29" stroke="#4A2A24" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""

STEPS = ["Beli Ballot", "Pilih Peserta", "Konfirmasi", "Selesai"]


def stepper(cur: int):
    parts = []
    for i, s in enumerate(STEPS):
        cls = "done" if i < cur else "active" if i == cur else ""
        mark = "✓" if i < cur else str(i + 1)
        parts.append(f'<div class="step {cls}"><span class="dot">{mark}</span>{s}</div>')
        if i < len(STEPS) - 1:
            parts.append('<div class="sline"></div>')
    html('<div class="stepper">' + "".join(parts) + "</div>")


def navbar():
    c = st.columns([2.3, 1, 1, 2, 1.3], vertical_alignment="center")
    with c[0]:
        html(f'<div class="logo">{LOGO_SVG}E-Voting</div>')
    c[1].button("Beranda", key="n_home", on_click=set_page, args=("home",), type="tertiary")
    c[2].button("Hasil", key="n_res", on_click=set_page, args=("results",), type="tertiary")
    if st.session_state.user:
        with c[3]:
            html(f'<div class="chip">👤 {st.session_state.user} &nbsp;·&nbsp; 🎟️ {balance()} ballot</div>')
        c[4].button("Keluar", key="n_out", on_click=logout, width="stretch")
    else:
        c[4].button("Masuk →", key="n_in", on_click=set_page, args=("login",), type="primary", width="stretch")


# =====================================================================
# HALAMAN
# =====================================================================
def page_home():
    left, right = st.columns([1.15, 1], vertical_alignment="center")
    with left:
        html(
            f"""
            <div class="pill"><span class="pdot"></span>{EVENT}</div>
            <h1 class="hero-title">Dukung Pasukanmu,<br>Suaramu Berarti!</h1>
            <p class="hero-sub">Beli ballot, pilih peserta favoritmu, lalu lihat hasilnya secara langsung. Mudah, transparan, dan seru.</p>
            """
        )
        b1, b2, _ = st.columns([1.3, 1.1, 1])
        b1.button("Mulai Voting →", key="start", type="primary", on_click=start_voting, width="stretch")
        b2.button("Lihat Hasil", key="home_res", on_click=set_page, args=("results",), width="stretch")
    with right:
        html(hero_visual())

    _, total = leaderboard()
    sold = sum(p["Ballot"] for p in db["purchases"])
    html(
        f"""
        <div class="statbar">
          <div class="statitem"><div class="sicon" style="background:#FCE3C5">📅</div>
            <div><div class="slabel">Periode Voting</div><div class="sval">{PERIOD}</div></div></div>
          <div class="statitem"><div class="sicon" style="background:#DCEFE0">🗳️</div>
            <div><div class="slabel">Total Suara Masuk</div><div class="sval">{total}</div></div></div>
          <div class="statitem"><div class="sicon" style="background:#F9D6D3">🎟️</div>
            <div><div class="slabel">Ballot Terjual</div><div class="sval">{sold}</div></div></div>
        </div>
        """
    )

    cards = "".join(
        f'<div class="pcard">{visual(n)}<div class="cname">{n}</div>'
        f'<div class="cschool">{sch}</div><div class="pv">{db["votes"][n]} suara</div></div>'
        for n, sch in CANDIDATES.items()
    )
    html(f'<div class="sectitle">Peserta Lomba</div><div class="pgrid">{cards}</div>')


def page_login():
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        html('<h2 class="ptitle center">Selamat Datang!</h2><p class="psub center">Login untuk melanjutkan ke proses voting.</p>')
        with st.form("login"):
            u = st.text_input("NIM / Username", key="li_user", placeholder="mis. 2024001").strip()
            p = st.text_input("Password", type="password", key="li_pw", placeholder="Password")
            ok = st.form_submit_button("Login", key="li_submit", type="primary", width="stretch")
        st.caption("Pengguna baru: akun dibuat otomatis saat login pertama (versi demo).")
        if ok:
            if not u or not p:
                st.error("Isi NIM/Username dan password dulu.")
            elif u not in db["users"]:
                db["users"][u] = {"pw": hash_pw(p), "ballots": 0}
                st.session_state.user, st.session_state.page = u, "buy"
                st.rerun()
            elif db["users"][u]["pw"] == hash_pw(p):
                st.session_state.user, st.session_state.page = u, "buy"
                st.rerun()
            else:
                st.error("Password salah.")


def page_buy():
    stepper(0)
    html(f'<h2 class="ptitle">Beli Ballot</h2><p class="psub">1 ballot = 1 suara. Saldo kamu saat ini: <b>{balance()} ballot</b>.</p>')
    cols = st.columns(len(PACKAGES))
    for col, (name, pkg) in zip(cols, PACKAGES.items()):
        with col:
            feat = " feat" if pkg["tag"] == "🔥 Paling laris" else ""
            html(
                f"""
                <div class="price{feat}">
                  <div class="ptag">{pkg['tag']}</div>
                  <div class="pname">Paket {name}</div>
                  <div class="pbig">{pkg['ballots']}</div>
                  <div class="pbal">ballot</div>
                  <div class="prp">{rupiah(pkg['price'])}</div>
                </div>
                """
            )
            if st.button("Beli sekarang", key=f"buy_{name}", type="primary", width="stretch"):
                db["users"][st.session_state.user]["ballots"] += pkg["ballots"]
                db["purchases"].append(
                    {
                        "Pengguna": st.session_state.user,
                        "Paket": name,
                        "Ballot": pkg["ballots"],
                        "Harga (Rp)": pkg["price"],
                    }
                )
                st.toast(f"Berhasil membeli {pkg['ballots']} ballot!", icon="✅")
                st.rerun()
    st.caption("ℹ️ Pembayaran hanya simulasi, tidak ada uang sungguhan yang diproses.")
    st.write("")
    _, r = st.columns([3, 1.2])
    r.button(
        "Lanjutkan →",
        key="to_pick",
        type="primary",
        on_click=set_page,
        args=("pick",),
        disabled=balance() < 1,
        width="stretch",
    )
    if balance() < 1:
        st.caption("Beli minimal satu paket ballot untuk melanjutkan.")


def page_pick():
    bal = balance()
    if bal < 1:
        st.session_state.page = "buy"
        st.rerun()
    stepper(1)
    html('<h2 class="ptitle">Pilih Peserta</h2><p class="psub">Pastikan pilihanmu sebelum melanjutkan ke langkah berikutnya.</p>')
    cols = st.columns(len(CANDIDATES))
    for col, (name, school) in zip(cols, CANDIDATES.items()):
        sel = st.session_state.selected == name
        with col:
            html(
                f"""
                <div class="cand{' sel' if sel else ''}">
                  {'<div class="badge">✓</div>' if sel else ''}
                  {visual(name)}
                  <div class="cname">{name}</div>
                  <div class="cschool">{school}</div>
                </div>
                """
            )
            st.button(
                "✓ Terpilih" if sel else "Pilih",
                key=f"sel_{name}",
                type="primary" if sel else "secondary",
                on_click=select_cand,
                args=(name,),
                width="stretch",
            )

    if not any(find_image(n) for n in CANDIDATES):
        st.caption(f"📷 Belum ada foto peserta. Letakkan gambar di folder: {Path(__file__).parent / 'images'}")
    st.write("")
    a, _ = st.columns([1.2, 2])
    amount = a.number_input(
        f"Jumlah suara (maks. {bal})",
        min_value=1,
        max_value=bal,
        value=min(st.session_state.vote_amt, bal),
        step=1,
        key="amount_input",
    )
    b1, _, b2 = st.columns([1.2, 2, 1.4])
    b1.button("← Kembali", key="back_buy", on_click=set_page, args=("buy",), width="stretch")
    if b2.button("Lanjutkan →", key="to_confirm", type="primary", disabled=st.session_state.selected is None, width="stretch"):
        st.session_state.vote_amt = int(amount)
        st.session_state.page = "confirm"
        st.rerun()
    if st.session_state.selected is None:
        st.caption("Pilih salah satu peserta dulu.")


def page_confirm():
    cand, amt, bal = st.session_state.selected, st.session_state.vote_amt, balance()
    if cand is None or bal < 1:
        st.session_state.page = "pick"
        st.rerun()
    amt = min(amt, bal)
    stepper(2)
    html('<h2 class="ptitle">Konfirmasi Suara</h2><p class="psub">Cek lagi sebelum suaramu dikirim. Suara yang sudah dikirim tidak bisa diubah.</p>')
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        html(
            f"""
            <div class="panel">
              <div class="center">
                {visual(cand, circle=True)}
                <div class="cname" style="font-size:1.3rem">{cand}</div>
                <div class="cschool" style="margin-bottom:12px">{CANDIDATES[cand]}</div>
              </div>
              <div class="sumrow"><span>Ballot saat ini</span><b>{bal}</b></div>
              <div class="sumrow"><span>Ballot dipakai</span><b>{amt}</b></div>
              <div class="sumrow"><span>Sisa ballot</span><b>{bal - amt}</b></div>
            </div>
            """
        )
        st.write("")
        c1, c2 = st.columns(2)
        c1.button("← Kembali", key="back_pick", on_click=set_page, args=("pick",), width="stretch")
        if c2.button("Kirim Suara", key="do_vote", type="primary", width="stretch"):
            db["users"][st.session_state.user]["ballots"] -= amt
            db["votes"][cand] += amt
            db["log"].append({"Pengguna": st.session_state.user, "Peserta": cand, "Suara": amt})
            st.session_state.last = (cand, amt)
            st.session_state.page = "done"
            st.rerun()


def page_done():
    stepper(4)
    cand, amt = st.session_state.last or ("-", 0)
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        html(
            f"""
            <div class="panel center">
              <div class="bigcheck">✓</div>
              <h2 class="ptitle">Terima Kasih!</h2>
              <p class="psub"><b>{amt} suara</b> untuk <b>{cand}</b> telah berhasil direkam.<br>
              Sisa ballot kamu: <b>{balance()}</b></p>
            </div>
            """
        )
        st.write("")
        c1, c2 = st.columns(2)
        c1.button("Vote lagi", key="again", on_click=set_page, args=("buy",), width="stretch")
        c2.button("Lihat Hasil", key="done_res", type="primary", on_click=set_page, args=("results",), width="stretch")


def page_results():
    df, total = leaderboard()
    html(f'<h2 class="ptitle">Hasil Sementara</h2><p class="psub">Perolehan suara {EVENT}. Total suara masuk: <b>{total}</b>.</p>')
    left, right = st.columns([2, 1])
    with left:
        base = alt.Chart(df).transform_calculate(label="format(datum.Persen, '.0f') + '%'")
        bars = base.mark_bar(cornerRadiusTopLeft=10, cornerRadiusTopRight=10, size=64).encode(
            x=alt.X("Peserta:N", sort="-y", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("Persen:Q", title=None, axis=None, scale=alt.Scale(domain=[0, 100])),
            color=alt.Color(
                "Peserta:N",
                legend=None,
                scale=alt.Scale(domain=list(CAND_COLOR), range=list(CAND_COLOR.values())),
            ),
            tooltip=["Peserta", "Suara", alt.Tooltip("Persen:Q", format=".1f")],
        )
        labels = base.mark_text(dy=-12, fontWeight="bold", fontSize=15, color="#4A2A24").encode(
            x=alt.X("Peserta:N", sort="-y"), y="Persen:Q", text="label:N"
        )
        chart = (bars + labels).properties(height=320).configure_axis(
            grid=False, domain=False, ticks=False, labelColor="#4A2A24", labelFontSize=13
        ).configure_view(strokeWidth=0)
        st.altair_chart(chart, width="stretch")
    with right:
        if total:
            top = df.iloc[0]
            html(
                f"""
                <div class="trophy"><div class="t">🏆</div>
                <div class="n">{top['Peserta']}</div>
                <div class="s">memimpin dengan {int(top['Suara'])} suara</div></div>
                """
            )
        else:
            html('<div class="trophy"><div class="t">🗳️</div><div class="n">Belum ada suara</div><div class="s">Jadilah yang pertama!</div></div>')

    st.write("")
    t1, t2 = st.columns([1.3, 1])
    with t1:
        st.markdown("**Klasemen**")
        show = df.copy()
        show.insert(0, "Peringkat", range(1, len(show) + 1))
        st.dataframe(
            show,
            hide_index=True,
            width="stretch",
            column_config={"Persen": st.column_config.ProgressColumn("Persentase", format="%.1f%%", min_value=0, max_value=100)},
        )
    with t2:
        st.markdown("**Suara terbaru**")
        if db["log"]:
            st.dataframe(pd.DataFrame(db["log"][::-1][:10]), hide_index=True, width="stretch")
        else:
            st.caption("Belum ada suara masuk.")
    if db["purchases"]:
        with st.expander("Riwayat pembelian ballot"):
            st.dataframe(pd.DataFrame(db["purchases"][::-1]), hide_index=True, width="stretch")


# =====================================================================
# ROUTER
# =====================================================================
PROTECTED = {"buy", "pick", "confirm", "done"}
if st.session_state.page in PROTECTED and not st.session_state.user:
    st.session_state.page = "login"

navbar()
st.write("")
{
    "home": page_home,
    "login": page_login,
    "buy": page_buy,
    "pick": page_pick,
    "confirm": page_confirm,
    "done": page_done,
    "results": page_results,
}[st.session_state.page]()
