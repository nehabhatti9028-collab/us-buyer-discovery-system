
import os
import re
import json
import sqlite3
import html
from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse

import streamlit as st
import pandas as pd
import requests
from dotenv import load_dotenv
from google import genai


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DB_PATH = BASE_DIR / "buyers.db"

SERPER_API_KEY = os.getenv("SERPER_API_KEY", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

st.set_page_config(
    page_title="TradePilot | Buyer Intelligence",
    page_icon="🌎",
    layout="wide",
    initial_sidebar_state="expanded"
)


st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #10131c;
    --surface: #191e2b;
    --surface2: #202637;
    --border: #30394d;
    --text: #edf1fa;
    --muted: #a0abc0;
    --blue: #7189ff;
    --purple: #a78bfa;
}

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif !important;
}

.stApp {
    background:
        radial-gradient(ellipse at 80% 0%, rgba(92,110,210,.12), transparent 32%),
        radial-gradient(ellipse at 5% 70%, rgba(130,95,190,.08), transparent 30%),
        #10131c !important;
    color: var(--text) !important;
}

.main .block-container {
    max-width: 1500px;
    padding: 2rem 2.5rem 3rem;
}

.stApp p, .stApp li, .stApp label,
.stApp [data-testid="stMarkdownContainer"] {
    color: #c4ccdc;
}

h1, h2, h3, h4 {
    color: #f2f4fc !important;
    font-weight: 700 !important;
    letter-spacing: -.45px;
}

h1 { font-size: 2rem !important; }
h2 { font-size: 1.5rem !important; }
h3 { font-size: 1.12rem !important; }

/* SIDEBAR */

section[data-testid="stSidebar"] {
    background: #171c29 !important;
    border-right: 1px solid #30394d !important;
}

section[data-testid="stSidebar"] > div {
    background: #171c29 !important;
}

section[data-testid="stSidebar"] * {
    color: #d9e0ef !important;
}

section[data-testid="stSidebar"] h2 {
    color: #9eafff !important;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label {
    border-radius: 10px !important;
    padding: 9px 12px !important;
    margin: 3px 0 !important;
    background: transparent !important;
    transition: all .2s ease !important;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #293149 !important;
    transform: translateX(3px);
}

section[data-testid="stSidebar"] [data-testid="stRadio"] label p {
    color: #d9e0ef !important;
    font-weight: 550 !important;
}

section[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    gap: 5px !important;
}

/* TOP HEADER */

header[data-testid="stHeader"] {
    background: #10131c !important;
    border-bottom: 1px solid #252d3e !important;
}

header[data-testid="stHeader"] * {
    color: #e5eafa !important;
}

div[data-testid="stToolbar"] {
    background: #10131c !important;
}

.stDeployButton button {
    background: #202637 !important;
    color: #f0f3ff !important;
    border: 1px solid #3b4660 !important;
    border-radius: 9px !important;
}

.stDeployButton button * {
    color: #f0f3ff !important;
}

/* HERO */

.hero-panel {
    position: relative;
    overflow: hidden;
    padding: 32px 35px;
    margin-bottom: 25px;
    border: 1px solid #3b4565;
    border-radius: 20px;
    background: linear-gradient(115deg, #202a42, #25233d 65%, #302746);
    box-shadow: 0 15px 40px rgba(0,0,0,.22);
    animation: rise .5s ease both;
}

.hero-panel:after {
    content: "";
    position: absolute;
    width: 190px;
    height: 190px;
    right: -55px;
    top: -80px;
    border-radius: 50%;
    background: radial-gradient(circle, rgba(139,155,255,.28), rgba(139,155,255,0));
    pointer-events: none;
}

.hero-panel h1 {
    color: #f5f6ff !important;
    font-size: 1.85rem !important;
    margin-bottom: 8px !important;
}

.hero-panel p {
    color: #b8c3dc !important;
    margin-bottom: 0 !important;
    font-size: 14px;
}

/* METRICS */

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #202738, #1a2030) !important;
    border: 1px solid #35405a !important;
    border-radius: 16px !important;
    padding: 19px 20px !important;
    box-shadow: 0 9px 22px rgba(0,0,0,.16) !important;
    transition: all .25s ease !important;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: #7189ff !important;
    box-shadow: 0 15px 30px rgba(65,83,170,.18) !important;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] label *,
div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] * {
    color: #aebbd2 !important;
    opacity: 1 !important;
    font-size: 12px !important;
    font-weight: 600 !important;
}

div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] * {
    color: #f3f5ff !important;
    font-weight: 800 !important;
}

div[data-testid="stMetricDelta"],
div[data-testid="stMetricDelta"] * {
    color: #aebbd2 !important;
}

/* CONTENT CARDS */

.feature-card {
    background: linear-gradient(145deg, #202738, #1b2231) !important;
    border: 1px solid #35405a;
    border-radius: 15px;
    padding: 20px 22px;
    margin: 12px 0;
    box-shadow: 0 8px 22px rgba(0,0,0,.14);
    transition: all .25s ease;
}

.feature-card:hover {
    transform: translateY(-3px);
    border-color: #6579d9;
    box-shadow: 0 14px 28px rgba(0,0,0,.22);
}

.feature-card h3 {
    color: #f1f4ff !important;
}

.feature-card p {
    color: #b5c0d3 !important;
    line-height: 1.6;
}

.status-pill {
    display: inline-block;
    padding: 6px 12px;
    border-radius: 30px;
    background: #303b5b;
    border: 1px solid #475783;
    color: #b9c7ff !important;
    font-size: 11px;
    font-weight: 700;
}

/* BUTTONS */

.stButton > button,
.stDownloadButton > button,
.stFormSubmitButton > button {
    border: 1px solid #7189ff !important;
    border-radius: 10px !important;
    padding: 10px 17px !important;
    background: linear-gradient(135deg, #657df0, #5265cf) !important;
    color: #ffffff !important;
    font-weight: 650 !important;
    box-shadow: 0 6px 16px rgba(82,103,232,.19);
    transition: all .22s ease !important;
}

.stButton > button p,
.stDownloadButton > button p,
.stFormSubmitButton > button p {
    color: #ffffff !important;
}

.stButton > button:hover,
.stDownloadButton > button:hover,
.stFormSubmitButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 10px 22px rgba(82,103,232,.30);
    border-color: #a1afff !important;
}

.stButton > button:disabled {
    opacity: .45 !important;
}

/* INPUTS */

.stTextInput input,
.stTextArea textarea,
.stSelectbox div[data-baseweb="select"],
.stMultiSelect div[data-baseweb="select"] {
    background: #202738 !important;
    color: #f1f4fc !important;
    border: 1px solid #3b4660 !important;
    border-radius: 10px !important;
}

.stTextInput input::placeholder,
.stTextArea textarea::placeholder {
    color: #8794ad !important;
}

.stSelectbox div[data-baseweb="select"] * {
    color: #edf1fa !important;
}

div[data-baseweb="popover"],
div[data-baseweb="menu"] {
    background: #202738 !important;
}

div[data-baseweb="menu"] * {
    color: #edf1fa !important;
}

.stTextArea textarea {
    line-height: 1.6 !important;
}

.stCheckbox label p {
    color: #d4dbea !important;
}

/* TABLES */

div[data-testid="stDataFrame"],
div[data-testid="stTable"] {
    border: 1px solid #35405a;
    border-radius: 13px;
    overflow: hidden;
}

/* EXPANDERS */

div[data-testid="stExpander"] {
    background: #1c2332 !important;
    border: 1px solid #35405a !important;
    border-radius: 12px !important;
}

div[data-testid="stExpander"] summary,
div[data-testid="stExpander"] summary p {
    color: #e6ebf7 !important;
}

/* ALERTS AND PROGRESS */

div[data-testid="stAlert"] {
    border-radius: 11px;
}

div[data-testid="stProgress"] > div > div {
    background: #7189ff !important;
}

/* LINKS */

a {
    color: #9eafff !important;
}

/* DIVIDERS */

hr {
    border: none !important;
    height: 1px !important;
    background: #30394d !important;
    margin: 24px 0 !important;
}

/* ANIMATION */

@keyframes rise {
    from { opacity: 0; transform: translateY(10px); }
    to { opacity: 1; transform: translateY(0); }
}

@media (max-width: 768px) {
    .main .block-container {
        padding: 1rem;
    }

    .hero-panel {
        padding: 22px;
    }
}

@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after {
        animation-duration: .01ms !important;
        transition-duration: .01ms !important;
    }
}
</style>
""", unsafe_allow_html=True)


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS buyers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_name TEXT NOT NULL,
            description TEXT,
            website TEXT UNIQUE,
            product TEXT,
            country TEXT,
            state TEXT,
            city TEXT,
            saved_at TEXT,
            category TEXT DEFAULT '',
            score INTEGER DEFAULT 0,
            ai_reason TEXT DEFAULT '',
            pipeline_status TEXT DEFAULT 'New'
        )
    """)

    columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(buyers)").fetchall()
    ]

    migrations = {
        "category": "TEXT DEFAULT ''",
        "score": "INTEGER DEFAULT 0",
        "ai_reason": "TEXT DEFAULT ''",
        "pipeline_status": "TEXT DEFAULT 'New'"
    }

    for column, definition in migrations.items():
        if column not in columns:
            conn.execute(
                f"ALTER TABLE buyers ADD COLUMN {column} {definition}"
            )

    conn.commit()
    conn.close()


init_database()


def get_all_buyers():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM buyers ORDER BY id DESC"
    ).fetchall()
    conn.close()
    return [dict(row) for row in rows]


def get_buyer_by_id(buyer_id):
    conn = get_connection()
    row = conn.execute(
        "SELECT * FROM buyers WHERE id = ?",
        (buyer_id,)
    ).fetchone()
    conn.close()
    return dict(row) if row else None


def is_valid_url(url):
    try:
        parsed = urlparse(str(url))
        return parsed.scheme in ("http", "https") and bool(parsed.netloc)
    except Exception:
        return False


def save_buyer(company):
    website = str(company.get("website", "")).strip()

    if not is_valid_url(website):
        return False, "Invalid company website."

    conn = get_connection()

    try:
        conn.execute("""
            INSERT INTO buyers (
                company_name, description, website, product,
                country, state, city, saved_at,
                category, score, ai_reason, pipeline_status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            company.get("company_name", "Unknown Company"),
            company.get("description", ""),
            website,
            str(company.get("product", "")).strip().title(),
            company.get("country", "United States"),
            company.get("state", ""),
            company.get("city", ""),
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "", 0, "", "New"
        ))

        conn.commit()
        return True, "Buyer saved successfully."

    except sqlite3.IntegrityError:
        return False, "This buyer already exists."

    except sqlite3.Error as error:
        return False, str(error)

    finally:
        conn.close()


def save_ai_result(buyer_id, category, score, reason):
    conn = get_connection()
    conn.execute("""
        UPDATE buyers
        SET category = ?, score = ?, ai_reason = ?,
            pipeline_status = 'Classified'
        WHERE id = ?
    """, (category, score, reason, buyer_id))
    conn.commit()
    conn.close()


def update_status(buyer_id, status):
    conn = get_connection()
    conn.execute(
        "UPDATE buyers SET pipeline_status = ? WHERE id = ?",
        (status, buyer_id)
    )
    conn.commit()
    conn.close()


def delete_buyer(buyer_id):
    conn = get_connection()
    conn.execute("DELETE FROM buyers WHERE id = ?", (buyer_id,))
    conn.commit()
    conn.close()


def search_companies(product, state, city=""):
    if not SERPER_API_KEY:
        return [], "SERPER_API_KEY missing in .env"

    location = city.strip() if city.strip() else state
    query = f"importers distributors wholesalers of {product} in {location} USA"

    headers = {
        "X-API-KEY": SERPER_API_KEY,
        "Content-Type": "application/json"
    }

    payload = {
        "q": query,
        "gl": "us",
        "hl": "en",
        "num": 10
    }

    try:
        response = requests.post(
            "https://google.serper.dev/search",
            headers=headers,
            json=payload,
            timeout=25
        )
        response.raise_for_status()
        data = response.json()

        results = []

        for item in data.get("organic", []):
            website = item.get("link", "")

            if not is_valid_url(website):
                continue

            results.append({
                "company_name": item.get("title", "Unknown Company"),
                "description": item.get("snippet", ""),
                "website": website,
                "product": product.strip().title(),
                "country": "United States",
                "state": state,
                "city": city
            })

        return results, None

    except requests.RequestException as error:
        return [], f"Search request failed: {error}"

    except ValueError:
        return [], "Invalid search response."


def classify_company(company):
    if not GEMINI_API_KEY:
        return None, "GEMINI_API_KEY missing in .env"

    try:
        client = genai.Client(api_key=GEMINI_API_KEY)

        prompt = f"""
You are an international trade research analyst.
Analyze this company for buyer potential.

Company: {company.get('company_name')}
Website: {company.get('website')}
Description: {company.get('description')}
Product: {company.get('product')}

Return only valid JSON:
{{
    "category": "Importer",
    "score": 75,
    "reason": "Short explanation"
}}

Allowed categories:
Importer, Wholesaler, Distributor, Retailer,
Manufacturer, Other, Unclear.

Score must be between 0 and 100.
Do not invent facts.
"""

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        response_text = response.text or ""
        match = re.search(r"\{.*\}", response_text, re.DOTALL)

        if not match:
            return None, "Invalid AI response."

        result = json.loads(match.group())

        allowed = [
            "Importer", "Wholesaler", "Distributor",
            "Retailer", "Manufacturer", "Other", "Unclear"
        ]

        category = str(result.get("category", "Unclear")).strip()

        if category not in allowed:
            category = "Unclear"

        score = max(0, min(100, int(result.get("score", 0))))
        reason = str(result.get("reason", "")).strip()

        return {
            "category": category,
            "score": score,
            "reason": reason
        }, None

    except Exception as error:
        return None, f"AI classification failed: {error}"


def safe_text(value):
    return html.escape(str(value or ""))


def show_hero(title, subtitle):
    st.markdown(f"""
    <div class="hero-panel">
        <h1>{safe_text(title)}</h1>
        <p>{safe_text(subtitle)}</p>
    </div>
    """, unsafe_allow_html=True)


def show_company_card(company):
    st.markdown(f"""
    <div class="feature-card">
        <h3>{safe_text(company.get('company_name'))}</h3>
        <p>{safe_text(company.get('description'))}</p>
        <span class="status-pill">
            {safe_text(company.get('category') or 'Not Classified')}
        </span>
        <p><b>AI Score:</b> {company.get('score') or 0}/100</p>
    </div>
    """, unsafe_allow_html=True)

    website = company.get("website", "")
    if is_valid_url(website):
        st.markdown(f"[Visit Company Website]({website})")


if "search_results" not in st.session_state:
    st.session_state.search_results = []

if "navigation" not in st.session_state:
    st.session_state.navigation = "Overview"


def go_to_page(page):
    st.session_state.navigation = page


with st.sidebar:
    st.markdown("""
    <div style="padding:12px 5px 20px;">
        <h2 style="color:#9eafff !important;margin-bottom:3px;">
            🌎 TradePilot
        </h2>
        <p style="font-size:10px;color:#94a3bd !important;
                  letter-spacing:1.5px;font-weight:700;">
            BUYER INTELLIGENCE PLATFORM
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    pages = [
        "Overview",
        "Buyer Discovery",
        "AI Classification",
        "Buyer Database",
        "Trade Pipeline",
        "Campaign Report",
        "Email Campaign",
        "Settings"
    ]

    selected_page = st.radio(
        "WORKSPACE",
        pages,
        key="navigation"
    )

    st.divider()
    st.caption("SYSTEM CONNECTIONS")
    st.write("🟢 Application running")
    st.caption(datetime.now().strftime("%d %b %Y"))


buyers = get_all_buyers()
total_buyers = len(buyers)

classified_buyers = [
    buyer for buyer in buyers if buyer.get("category")
]

pending_buyers = total_buyers - len(classified_buyers)

qualified_buyers = [
    buyer for buyer in buyers if (buyer.get("score") or 0) >= 70
]


if selected_page == "Overview":

    show_hero(
        "Buyer Intelligence Dashboard",
        "Discover, classify and manage potential US buyers from one workspace."
    )

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.metric("Total Buyers", total_buyers)

    with c2:
        st.metric("AI Classified", len(classified_buyers))

    with c3:
        st.metric("Pending Review", pending_buyers)

    with c4:
        st.metric("High Potential", len(qualified_buyers))

    st.divider()
    st.subheader("Recent Buyers")

    if buyers:
        for company in buyers[:5]:
            show_company_card(company)
    else:
        st.info("No buyers saved yet. Start with Buyer Discovery.")

    st.divider()
    st.subheader("Quick Actions")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.button(
            "🔎 Discover Buyers",
            use_container_width=True,
            on_click=go_to_page,
            args=("Buyer Discovery",)
        )

    with col2:
        st.button(
            "🤖 AI Classification",
            use_container_width=True,
            on_click=go_to_page,
            args=("AI Classification",)
        )

    with col3:
        st.button(
            "📊 View Pipeline",
            use_container_width=True,
            on_click=go_to_page,
            args=("Trade Pipeline",)
        )


elif selected_page == "Buyer Discovery":

    show_hero(
        "Buyer Discovery",
        "Find potential US importers, distributors and wholesale companies."
    )

    st.subheader("Search Configuration")

    with st.form("buyer_search_form"):

        product = st.text_input(
            "Product Category",
            placeholder="Example: Home Decor, Textiles, Furniture"
        )

        state = st.selectbox(
            "Target State",
            [
                "California", "New York", "Texas", "Florida",
                "New Jersey", "Illinois", "Georgia",
                "Pennsylvania", "Washington"
            ]
        )

        city = st.text_input(
            "City (Optional)",
            placeholder="Example: Los Angeles"
        )

        submitted = st.form_submit_button(
            "🔎 Find Potential Buyers",
            use_container_width=True
        )

    if submitted:
        if not product.strip():
            st.warning("Please enter a product category.")
        else:
            with st.spinner("Searching for buyers..."):
                results, error = search_companies(product, state, city)

            if error:
                st.error(error)
            else:
                st.session_state.search_results = results
                st.success(f"{len(results)} companies found.")

    results = st.session_state.search_results

    if results:
        st.divider()
        st.subheader("Discovery Results")
        st.write(f"{len(results)} companies found.")

        for index, company in enumerate(results):
            with st.container(border=True):
                st.subheader(company["company_name"])
                st.write(company["description"])
                st.caption(company["website"])

                if st.button("Save Buyer", key=f"save_{index}"):
                    success, message = save_buyer(company)

                    if success:
                        st.success(message)
                    else:
                        st.warning(message)


elif selected_page == "AI Classification":

    show_hero(
        "AI Buyer Classification",
        "Evaluate and categorize companies using Gemini AI."
    )

    buyers = get_all_buyers()

    if not buyers:
        st.info("Discover and save buyers first.")

    else:
        pending = [
            buyer for buyer in buyers if not buyer.get("category")
        ]

        st.metric("Pending Classification", len(pending))

        if st.button(
            "🤖 Classify All Pending Buyers",
            use_container_width=True,
            disabled=not pending
        ):
            progress = st.progress(0)

            for index, buyer in enumerate(pending):
                result, error = classify_company(buyer)

                if result:
                    save_ai_result(
                        buyer["id"],
                        result["category"],
                        result["score"],
                        result["reason"]
                    )
                else:
                    st.warning(f"{buyer['company_name']}: {error}")

                progress.progress((index + 1) / len(pending))

            st.success("Classification process completed.")
            st.rerun()

        st.divider()
        st.subheader("Company Classification")

        for buyer in buyers:
            with st.container(border=True):
                col1, col2 = st.columns([3, 1])

                with col1:
                    st.subheader(buyer["company_name"])

                    if buyer.get("category"):
                        st.write(f"Category: {buyer['category']}")
                        score = buyer.get("score") or 0
                        st.progress(max(0, min(1, score / 100)))
                        st.write(f"AI Score: {score}/100")
                        st.caption(buyer.get("ai_reason", ""))
                    else:
                        st.info("Not classified yet.")

                with col2:
                    if st.button("Classify", key=f"classify_{buyer['id']}"):
                        with st.spinner("Analyzing company..."):
                            result, error = classify_company(buyer)

                        if error:
                            st.error(error)
                        else:
                            save_ai_result(
                                buyer["id"],
                                result["category"],
                                result["score"],
                                result["reason"]
                            )
                            st.success("Classification saved.")
                            st.rerun()


elif selected_page == "Buyer Database":

    show_hero(
        "Buyer Database",
        "Manage your complete company intelligence database."
    )

    buyers = get_all_buyers()

    if buyers:
        df = pd.DataFrame(buyers)

        search = st.text_input(
            "Search Company",
            placeholder="Search company, product or location..."
        )

        if search:
            mask = df.astype(str).apply(
                lambda column: column.str.contains(
                    search, case=False, na=False, regex=False
                )
            ).any(axis=1)
            df = df[mask]

        columns = [
            "id", "company_name", "product", "country",
            "state", "category", "score", "pipeline_status", "website"
        ]

        st.dataframe(
            df[columns],
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇ Download Buyer Database",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="tradepilot_buyers.csv",
            mime="text/csv"
        )

        st.divider()
        st.subheader("Delete Buyer")

        options = {
            f"{buyer['company_name']} (ID: {buyer['id']})": buyer["id"]
            for buyer in buyers
        }

        selected = st.selectbox("Select Company", list(options.keys()))
        confirm = st.checkbox(
            "I confirm that I want to delete this buyer."
        )

        if st.button("Delete Selected Buyer", disabled=not confirm):
            delete_buyer(options[selected])
            st.success("Buyer deleted.")
            st.rerun()

    else:
        st.info("No buyer records available.")


elif selected_page == "Trade Pipeline":

    show_hero(
        "Trade Pipeline",
        "Track the progress of your potential buyers."
    )

    buyers = get_all_buyers()

    stages = [
        "New", "Classified", "Contact Verified", "Ready for Review",
        "Contacted", "Replied", "Qualified", "Not a Fit"
    ]

    if not buyers:
        st.info("Save buyers to start your pipeline.")

    else:
        counts = {
            stage: sum(
                1 for buyer in buyers
                if buyer.get("pipeline_status") == stage
            )
            for stage in stages
        }

        cols = st.columns(4)

        for index, stage_name in enumerate(stages[:4]):
            with cols[index]:
                st.metric(stage_name, counts[stage_name])

        st.divider()
        st.subheader("Update Buyer Stage")

        options = {
            f"{buyer['company_name']} (ID: {buyer['id']})": buyer["id"]
            for buyer in buyers
        }

        selected = st.selectbox("Select Buyer", list(options.keys()))
        buyer = get_buyer_by_id(options[selected])

        current_stage = buyer.get("pipeline_status", "New")

        stage = st.selectbox(
            "Pipeline Stage",
            stages,
            index=stages.index(current_stage) if current_stage in stages else 0
        )

        if st.button("Update Pipeline Stage"):
            update_status(options[selected], stage)
            st.success("Pipeline stage updated.")
            st.rerun()

        st.divider()
        st.subheader("Pipeline Overview")

        stage_df = pd.DataFrame([
            {"Stage": stage_name, "Companies": counts[stage_name]}
            for stage_name in stages
        ])

        st.bar_chart(stage_df.set_index("Stage"))

        pipeline_df = pd.DataFrame([
            {
                "Company": buyer["company_name"],
                "Category": buyer.get("category"),
                "Score": buyer.get("score"),
                "Stage": buyer.get("pipeline_status")
            }
            for buyer in buyers
        ])

        st.dataframe(
            pipeline_df,
            use_container_width=True,
            hide_index=True
        )


elif selected_page == "Campaign Report":

    show_hero(
        "Campaign Intelligence Report",
        "Analyze buyer discovery and qualification performance."
    )

    buyers = get_all_buyers()

    if not buyers:
        st.info("No data available for reporting.")

    else:
        classified = [
            buyer for buyer in buyers if buyer.get("category")
        ]

        scores = [
            buyer.get("score", 0) or 0 for buyer in classified
        ]

        average_score = (
            round(sum(scores) / len(scores), 1) if scores else 0
        )

        c1, c2, c3 = st.columns(3)

        with c1:
            st.metric("Total Buyers", len(buyers))

        with c2:
            st.metric("Classified Buyers", len(classified))

        with c3:
            st.metric("Average AI Score", average_score)

        st.divider()
        st.subheader("Buyer Category Distribution")

        categories = [
            buyer.get("category") or "Unclassified"
            for buyer in buyers
        ]

        category_df = (
            pd.Series(categories)
            .value_counts()
            .rename_axis("Category")
            .reset_index(name="Companies")
        )

        st.bar_chart(category_df.set_index("Category"))

        st.subheader("Report Details")

        report_df = pd.DataFrame([
            {
                "Company": buyer["company_name"],
                "Product": buyer.get("product"),
                "Category": buyer.get("category"),
                "AI Score": buyer.get("score"),
                "Pipeline Status": buyer.get("pipeline_status")
            }
            for buyer in buyers
        ])

        st.dataframe(
            report_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "⬇ Download Campaign Report",
            data=report_df.to_csv(index=False).encode("utf-8"),
            file_name="tradepilot_campaign_report.csv",
            mime="text/csv"
        )


elif selected_page == "Email Campaign":

    show_hero(
        "Email Campaign Studio",
        "Prepare professional buyer outreach emails."
    )

    buyers = get_all_buyers()

    if not buyers:
        st.info("Save buyers before creating email campaigns.")

    else:
        options = {
            f"{buyer['company_name']} (ID: {buyer['id']})": buyer
            for buyer in buyers
        }

        selected_company = st.selectbox(
            "Select Target Company",
            list(options.keys())
        )

        buyer = options[selected_company]
        company_name = buyer["company_name"]

        default_subject = (
            f"Business Partnership Opportunity | "
            f"{buyer.get('product') or 'Products'}"
        )

        default_message = f"""Dear {company_name} Team,

I hope you are doing well.

We are reaching out to explore a potential business partnership with your company.

We would be interested in learning more about your sourcing requirements and discussing how our products may support your business.

Please let us know if you would be open to a brief discussion.

Looking forward to hearing from you.

Best Regards,
[Your Name]
[Your Company]
[Your Contact Details]
"""

        subject = st.text_input("Email Subject", value=default_subject)

        message = st.text_area(
            "Email Message",
            value=default_message,
            height=300
        )

        st.divider()
        st.subheader("Email Preview")

        st.markdown(f"""
        <div class="feature-card">
            <h3>{safe_text(company_name)}</h3>
            <p><b>Subject:</b> {safe_text(subject)}</p>
            <hr>
            <p style="white-space:pre-wrap;">
                {safe_text(message)}
            </p>
        </div>
        """, unsafe_allow_html=True)

        st.download_button(
            "⬇ Download Email Draft",
            data=f"Subject: {subject}\n\n{message}".encode("utf-8"),
            file_name="buyer_outreach_email.txt",
            mime="text/plain"
        )

        st.caption(
            "Email sending is not connected. "
            "This module generates downloadable drafts only."
        )


elif selected_page == "Settings":

    show_hero(
        "System Settings",
        "Monitor application services and configuration."
    )

    st.subheader("Connected Services")

    services = [
        ("Serper Search API", bool(SERPER_API_KEY)),
        ("Gemini AI", bool(GEMINI_API_KEY)),
        ("SQLite Database", DB_PATH.exists()),
        ("Apify Integration", False),
        ("Gmail SMTP", False)
    ]

    for service, active in services:
        col1, col2 = st.columns([3, 1])

        with col1:
            st.write(f"**{service}**")

        with col2:
            if active:
                st.success("Configured")
            else:
                st.warning("Not configured")

    st.divider()
    st.subheader("Application Information")

    st.write("**Application:** TradePilot Buyer Intelligence")
    st.write("**Database:** SQLite")
    st.write("**Search Provider:** Serper")
    st.write("**AI Provider:** Google Gemini")
    st.write("**Interface:** Streamlit")

    st.divider()
    st.metric("Stored Company Records", total_buyers)

    st.caption(
        "API credentials are loaded from your private .env file."
    )


st.divider()

st.markdown("""
<div style="
    text-align:center;
    padding:18px;
    color:#8995ad;
    font-size:12px;
">
    <b style="color:#aab9ff;">TradePilot</b>
    · Buyer Intelligence Platform
    <br>
    Discover · Classify · Manage · Grow
</div>
""", unsafe_allow_html=True)
