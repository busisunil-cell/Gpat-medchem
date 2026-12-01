"""
GPAT Medicinal Chemistry Concepts — starter Streamlit app
Author: Dr. Sunil Kumar Busi, Shantha College of Pharmacy

Run locally:   streamlit run app.py
Content lives in the data/ folder (CSV files) — edit those in Excel to add topics.
"""

import hashlib
import os
import random
from pathlib import Path

import pandas as pd
import streamlit as st

APP_NAME = "GPAT Medicinal Chemistry Concepts"
BASE = Path(__file__).parent
DATA = BASE / "data"
USERS_FILE = DATA / "users.csv"

st.set_page_config(page_title=APP_NAME, page_icon="⚗️", layout="wide")

# ---------------------------------------------------------------- styling
st.markdown(
    """
<style>
.stApp { background: linear-gradient(135deg, #0b1f3a 0%, #0f3460 60%, #0e5a73 100%); }
.hero { border: 1px solid #14b8a6; border-radius: 18px; padding: 28px; text-align: center;
        background: linear-gradient(135deg, #0b2545, #0e6b73); margin-bottom: 20px; }
.hero h1 { margin: 0; font-size: 2.2rem; }
.hero p { margin: 6px 0 0 0; opacity: .9; }
.card { background: rgba(255,255,255,.06); border: 1px solid rgba(255,255,255,.12);
        border-radius: 14px; padding: 16px 20px; margin-bottom: 12px; }
.card h4 { margin: 0 0 6px 0; color: #5eead4; }
.tip { background: #78350f; border-left: 5px solid #fbbf24; padding: 10px 14px; border-radius: 8px; }
</style>
""",
    unsafe_allow_html=True,
)


# ---------------------------------------------------------------- data
@st.cache_data
def load_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA / name).fillna("")


def bullets(text: str) -> str:
    """Turn 'a; b; c' into a markdown bullet list."""
    return "\n".join(f"- {p.strip()}" for p in str(text).split(";") if p.strip())


# ---------------------------------------------------------------- simple login
# NOTE: fine for a prototype. For a real public app, move users to
# Firebase / Supabase (files on Streamlit Cloud are wiped on restart).
def _hash(pw: str, salt: str) -> str:
    return hashlib.sha256((salt + pw).encode()).hexdigest()


def load_users() -> pd.DataFrame:
    if USERS_FILE.exists():
        return pd.read_csv(USERS_FILE, dtype=str)
    return pd.DataFrame(columns=["email", "name", "salt", "pw_hash"])


def create_user(email, name, pw) -> str | None:
    users = load_users()
    if email in users["email"].values:
        return "An account with this email already exists."
    salt = os.urandom(8).hex()
    row = pd.DataFrame([{"email": email, "name": name, "salt": salt, "pw_hash": _hash(pw, salt)}])
    pd.concat([users, row]).to_csv(USERS_FILE, index=False)
    return None


def check_user(email, pw):
    users = load_users()
    match = users[users["email"] == email]
    if match.empty:
        return None
    u = match.iloc[0]
    return u["name"] if _hash(pw, u["salt"]) == u["pw_hash"] else None


def login_page():
    st.markdown(f"<div class='hero'><h1>⚗️ {APP_NAME}</h1>"
                "<p>Concepts • SAR • MCQs • Viva — for B.Pharm & GPAT</p></div>",
                unsafe_allow_html=True)
    mode = st.radio("Choose an option", ["Sign In", "Create Account"], horizontal=True)
    email = st.text_input("Email address").strip().lower()
    if mode == "Create Account":
        name = st.text_input("Full name")
    pw = st.text_input("Password", type="password")

    if mode == "Sign In" and st.button("Sign In", use_container_width=True):
        name = check_user(email, pw)
        if name:
            st.session_state.user = {"email": email, "name": name}
            st.rerun()
        else:
            st.error("Incorrect email or password.")
    if mode == "Create Account" and st.button("Create Account", use_container_width=True):
        if not (email and name and len(pw) >= 6):
            st.warning("Fill all fields; password must be at least 6 characters.")
        else:
            err = create_user(email, name, pw)
            st.error(err) if err else st.success("Account created — now sign in.")

    st.caption("Developed by Dr. Sunil Kumar Busi • Shantha College of Pharmacy")


# ---------------------------------------------------------------- pages
def page_home():
    st.markdown(f"<div class='hero'><h1>⚗️ {APP_NAME}</h1>"
                "<p>Learn smarter • Revise faster • Crack GPAT</p></div>", unsafe_allow_html=True)
    concepts, mcqs, viva = load_csv("concepts.csv"), load_csv("mcqs.csv"), load_csv("viva.csv")
    c1, c2, c3 = st.columns(3)
    c1.metric("Drug classes", concepts["drug_class"].nunique())
    c2.metric("MCQs", len(mcqs))
    c3.metric("Viva questions", len(viva))
    st.subheader("🧭 Modules")
    for icon, title, desc in [
        ("📘", "Concept Library", "Mechanism, SAR, uses and adverse effects by drug class."),
        ("📝", "MCQ Practice", "GPAT-style questions with instant answers and explanations."),
        ("🎤", "Viva Flashcards", "Quick oral-exam revision, one card at a time."),
        ("📂", "Study Materials", "Notes, practical manuals and useful links."),
    ]:
        st.markdown(f"<div class='card'><h4>{icon} {title}</h4>{desc}</div>", unsafe_allow_html=True)


def page_concepts():
    st.title("📘 Concept Library")
    df = load_csv("concepts.csv")
    col1, col2 = st.columns(2)
    subject = col1.selectbox("Subject area", ["All"] + sorted(df["subject"].unique()))
    view = df if subject == "All" else df[df["subject"] == subject]
    search = col2.text_input("Search drug or class", placeholder="e.g. diazepam")
    if search:
        s = search.lower()
        view = view[view["drug"].str.lower().str.contains(s) | view["drug_class"].str.lower().str.contains(s)]
    if view.empty:
        st.info("No matching topic yet.")
        return
    choice = st.selectbox("Select drug class", view["drug_class"] + " — " + view["drug"])
    row = view[(view["drug_class"] + " — " + view["drug"]) == choice].iloc[0]

    st.markdown(f"## {row['drug']}  \n*{row['drug_class']} • {row['subject']}*")
    st.markdown(f"<div class='card'><h4>⚙️ Mechanism of action</h4>{row['mechanism']}</div>",
                unsafe_allow_html=True)
    st.markdown("#### 🧪 SAR — key points")
    st.markdown(bullets(row["sar_points"]))
    a, b = st.columns(2)
    a.markdown("#### 💊 Uses\n" + bullets(row["uses"]))
    b.markdown("#### ⚠️ Adverse effects\n" + bullets(row["adverse_effects"]))
    st.markdown(f"<div class='tip'>🎯 <b>GPAT tip:</b> {row['gpat_tip']}</div>", unsafe_allow_html=True)


def page_mcq():
    st.title("📝 MCQ Practice")
    df = load_csv("mcqs.csv")
    topic = st.selectbox("Topic", ["All topics"] + sorted(df["topic"].unique()))
    pool = df if topic == "All topics" else df[df["topic"] == topic]

    key = f"quiz_{topic}"
    reshuffle = st.button("🔄 New shuffle")
    if key not in st.session_state or reshuffle:
        st.session_state[key] = random.sample(list(pool.index), len(pool))
    order = st.session_state[key]

    with st.form(f"form_{topic}"):
        picks = {}
        for n, idx in enumerate(order, 1):
            q = df.loc[idx]
            opts = {L: q[f"option_{L.lower()}"] for L in "ABCD"}
            picks[idx] = st.radio(f"**Q{n}. {q['question']}**", list(opts),
                                  format_func=lambda L, o=opts: f"{L}. {o[L]}",
                                  index=None, key=f"q_{topic}_{idx}")
        submitted = st.form_submit_button("Submit answers", use_container_width=True)

    if submitted:
        score = 0
        for n, idx in enumerate(order, 1):
            q = df.loc[idx]
            ok = picks[idx] == q["answer"]
            score += ok
            (st.success if ok else st.error)(
                f"Q{n}: {'Correct' if ok else 'Wrong'} — answer **{q['answer']}**. {q['explanation']}")
        pct = round(100 * score / len(order))
        st.metric("Your score", f"{score} / {len(order)}", f"{pct}%")
        if pct >= 80:
            st.balloons()


def page_viva():
    st.title("🎤 Viva Flashcards")
    df = load_csv("viva.csv")
    if "card" not in st.session_state:
        st.session_state.card, st.session_state.show = 0, False
    i = st.session_state.card % len(df)
    row = df.iloc[i]
    st.caption(f"Card {i + 1} of {len(df)} • {row['topic']}")
    st.markdown(f"<div class='card'><h4>❓ Question</h4>{row['question']}</div>", unsafe_allow_html=True)
    if st.session_state.show:
        st.markdown(f"<div class='card'><h4>✅ Answer</h4>{row['answer']}</div>", unsafe_allow_html=True)
    a, b, c = st.columns(3)
    if a.button("⬅️ Previous", use_container_width=True):
        st.session_state.card, st.session_state.show = i - 1, False
        st.rerun()
    if b.button("👁️ Show answer", use_container_width=True):
        st.session_state.show = True
        st.rerun()
    if c.button("Next ➡️", use_container_width=True):
        st.session_state.card, st.session_state.show = i + 1, False
        st.rerun()


def page_materials():
    st.title("📂 Study Materials")
    st.info("Add your PDFs to a 'materials' folder or paste Google Drive / YouTube links below in the code.")
    st.markdown("""
- 📄 PCI B.Pharm syllabus — Medicinal Chemistry I, II, III
- 🧪 Practical manual: synthesis of benzocaine, phenytoin, sulphanilamide (add your PDF)
- 🎥 Video lectures — link your YouTube playlist here
- 📚 GPAT previous-year questions — add as more MCQs in data/mcqs.csv
""")


def page_about():
    st.title("👤 About the Author")
    st.markdown("""
<div class='card'>
<h4>Dr. Sunil Kumar Busi</h4>
Professor & Head, Department of Pharmaceutical Chemistry<br>
Shantha College of Pharmacy, Peresandra, Chikkaballapur, Karnataka – 562104
</div>
""", unsafe_allow_html=True)
    st.markdown("**Vision:** to make medicinal chemistry — mechanisms, SAR and synthesis — "
                "simple and exam-ready for B.Pharm, D.Pharm and GPAT students.")
    st.caption("Content is for educational use. Verify with standard textbooks before clinical use.")


# ---------------------------------------------------------------- main
PAGES = {
    "🏠 Home": page_home,
    "📘 Concept Library": page_concepts,
    "📝 MCQ Practice": page_mcq,
    "🎤 Viva Flashcards": page_viva,
    "📂 Study Materials": page_materials,
    "👤 About": page_about,
}

if "user" not in st.session_state:
    login_page()
else:
    with st.sidebar:
        st.markdown(f"**Signed in:** {st.session_state.user['name']}")
        if st.button("Logout", use_container_width=True):
            del st.session_state.user
            st.rerun()
        st.markdown("### Navigation")
        page = st.radio("Select module", list(PAGES))
    PAGES[page]()
