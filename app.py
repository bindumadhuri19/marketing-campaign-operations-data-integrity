import random
import re
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="Marketing Campaign Operations & Data Integrity System",
    page_icon="📈",
    layout="wide",
)

APP_TITLE = "Marketing Campaign Operations & Data Integrity System"
APP_SUBTITLE = "Independent portfolio prototype with fictional sample data only."
APPROVED_SOURCES = [
    "linkedin",
    "google",
    "facebook",
    "instagram",
    "email",
    "partner",
    "webinar",
    "direct",
]
APPROVED_MEDIUMS = [
    "paid-social",
    "organic-social",
    "cpc",
    "email",
    "referral",
    "webinar",
    "display",
    "affiliate",
]
CAMPAIGN_PATTERN = re.compile(r"^2027-q[1-4]-[a-z0-9]+(?:-[a-z0-9]+)*$")
CONTACT_COLUMNS = [
    "Company",
    "Industry",
    "Company Size",
    "Contact",
    "Job Title",
    "Seniority",
    "Geography",
    "Email",
]


def normalize_slug(value):
    """Lowercase and convert common separators to URL-safe hyphens."""
    return re.sub(r"[^a-z0-9]+", "-", value.strip().lower()).strip("-")


def auto_fix_campaign(value):
    """Fix common campaign naming mistakes and preserve the quarter pattern."""
    cleaned = normalize_slug(value)
    if re.fullmatch(r"2027-q[1-4]-[a-z0-9-]+", cleaned):
        return cleaned
    if re.match(r"^q[1-4]-", cleaned):
        return f"2027-{cleaned}"
    return f"2027-q1-{cleaned or 'campaign'}"


def validate_slug(value, field_name, required=True):
    """Return plain-English errors for one UTM parameter."""
    errors = []
    if required and not value.strip():
        errors.append(f"{field_name} is required.")
        return errors
    if value and value != value.lower():
        errors.append(f"{field_name} must be lowercase.")
    if value and (" " in value or "_" in value):
        errors.append(f"{field_name} must use hyphens instead of spaces or underscores.")
    if value and not re.fullmatch(r"[a-z0-9-]+", value):
        errors.append(f"{field_name} contains special characters.")
    return errors


def build_campaign_url(base_url, source, medium, campaign, content="", term=""):
    """Build a URL while preserving any existing query parameters."""
    parts = urlsplit(base_url)
    query = dict(parse_qsl(parts.query, keep_blank_values=True))
    query.update(
        {
            "utm_source": source,
            "utm_medium": medium,
            "utm_campaign": campaign,
        }
    )
    if content:
        query["utm_content"] = content
    if term:
        query["utm_term"] = term
    return urlunsplit(
        (parts.scheme, parts.netloc, parts.path, urlencode(query), parts.fragment)
    )


def validate_pasted_link(link):
    """Validate a pasted link and suggest a corrected version."""
    errors = []
    parts = urlsplit(link)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        errors.append("The URL must start with http:// or https://.")
        return errors, ""

    query = dict(parse_qsl(parts.query, keep_blank_values=True))
    source = query.get("utm_source", "")
    medium = query.get("utm_medium", "")
    campaign = query.get("utm_campaign", "")
    content = query.get("utm_content", "")
    term = query.get("utm_term", "")

    if source not in APPROVED_SOURCES:
        errors.append("utm_source is missing or not approved.")
    if medium not in APPROVED_MEDIUMS:
        errors.append("utm_medium is missing or not approved.")
    if not campaign:
        errors.append("utm_campaign is missing.")
    else:
        errors.extend(validate_slug(campaign, "utm_campaign", required=True))
        if not CAMPAIGN_PATTERN.fullmatch(campaign):
            errors.append("utm_campaign must carry the quarter: 2027-qN-short-name.")

    if content:
        errors.extend(validate_slug(content, "utm_content", required=False))
    if term:
        errors.extend(validate_slug(term, "utm_term", required=False))

    for name, value in (
        ("utm_source", source),
        ("utm_medium", medium),
        ("utm_campaign", campaign),
        ("utm_content", content),
        ("utm_term", term),
    ):
        if "@" in value or re.search(r"\b\d{7,}\b", value):
            errors.append(f"{name} appears to contain personal data.")

    fixed_source = normalize_slug(source)
    if fixed_source not in APPROVED_SOURCES:
        fixed_source = "linkedin"
    fixed_medium = normalize_slug(medium)
    if fixed_medium not in APPROVED_MEDIUMS:
        fixed_medium = "paid-social"
    fixed_campaign = auto_fix_campaign(campaign)
    fixed_content = normalize_slug(content)
    fixed_term = normalize_slug(term)
    fixed_link = build_campaign_url(
        link,
        fixed_source,
        fixed_medium,
        fixed_campaign,
        fixed_content,
        fixed_term,
    )
    return errors, fixed_link


def create_utm_registry():
    """Create 21 fictional links; most pass and a few demonstrate common errors."""
    specs = [
        ("2027-q1-product-launch", "linkedin", "paid-social"),
        ("2027-q1-hero-cta", "google", "cpc"),
        ("2027-q1-webinar-invite", "email", "email"),
        ("2027-q1-partner-launch", "partner", "referral"),
        ("2027-q1-social-reach", "facebook", "organic-social"),
        ("2027-q1-retargeting", "instagram", "paid-social"),
        ("2027-q2-expansion", "linkedin", "paid-social"),
        ("2027-q2-search", "google", "cpc"),
        ("2027-q2-affiliate", "partner", "affiliate"),
        ("2027-q2-display", "google", "display"),
        ("2027-q2-webinar", "webinar", "webinar"),
        ("2027-q3-icp-expansion", "linkedin", "paid-social"),
        ("2027-q3-direct", "direct", "referral"),
        ("2027-q3-newsletter", "email", "email"),
        ("2027-q3-social", "instagram", "organic-social"),
        ("2027 Q1 Product Launch", "LinkedIn", "Paid Social"),
        ("2027-q1-underscores", "google", "cpc"),
        ("2027-q1-special!", "facebook", "organic-social"),
        ("q1-missing-year", "linkedin", "paid-social"),
        ("2027-q1-unapproved", "linkedin", "sponsored"),
        ("2027-q1-personal", "email", "email"),
    ]
    rows = []
    for index, (campaign, source, medium) in enumerate(specs, start=1):
        url = (
            "https://example.com/solutions/marketing-ops?"
            f"utm_source={source}&utm_medium={medium}&utm_campaign={campaign}"
        )
        if index == 17:
            url = url.replace("2027-q1-underscores", "2027_q1_underscores")
        if index == 21:
            url += "&utm_term=jane@example.com"
        errors, suggestion = validate_pasted_link(url)
        rows.append(
            {
                "Campaign": campaign,
                "Source": source,
                "Medium": medium,
                "URL": url,
                "Status": "Pass" if not errors else "Error",
                "Errors found": "; ".join(errors) if errors else "None",
                "Error count": len(errors),
                "Suggested fix": suggestion if errors else "No fix needed",
            }
        )
    return pd.DataFrame(rows)


def create_contact_data():
    """Create a deterministic set of 50 fictional contacts."""
    random.seed(42)
    industries = [
        "SaaS",
        "Technology",
        "Financial Services",
        "Healthcare",
        "Manufacturing",
        "Retail",
        "Education",
    ]
    sizes = ["1-50", "51-200", "201-1000", "1001-5000", "5001+"]
    titles = [
        ("VP Marketing", "VP"),
        ("Director of Demand Gen", "Director"),
        ("Marketing Manager", "Manager"),
        ("Growth Lead", "Lead"),
        ("CMO", "C-suite"),
        ("Marketing Coordinator", "Coordinator"),
    ]
    geographies = ["United States", "Canada", "United Kingdom", "Germany", "Australia"]
    names = [
        ("Alex", "Smith"),
        ("Jordan", "Lee"),
        ("Taylor", "Patel"),
        ("Morgan", "Garcia"),
        ("Casey", "Brown"),
        ("Riley", "Wilson"),
    ]
    rows = []
    for number in range(1, 51):
        industry = random.choice(industries)
        size = random.choice(sizes)
        title, seniority = random.choice(titles)
        geography = random.choice(geographies)
        first, last = random.choice(names)
        email = f"{first.lower()}.{last.lower()}@example.com"
        rows.append(
            {
                "Company": f"Company {number:03d}",
                "Industry": industry,
                "Company Size": size,
                "Contact": f"{first} {last}",
                "Job Title": title,
                "Seniority": seniority,
                "Geography": geography,
                "Email": email,
            }
        )

    # Seed a few deliberate quality problems for the portfolio demo.
    rows[6]["Email"] = "alex.smith@gmail.com"
    rows[18]["Email"] = "jordan.lee@yahoo.com"
    rows[31]["Email"] = rows[30]["Email"]
    rows[43]["Industry"] = ""
    rows[46]["Email"] = "invalid-email"
    rows[47]["Job Title"] = "CMO"
    rows[47]["Seniority"] = "C-suite"
    rows[47]["Company Size"] = "1-50"
    rows[48]["Email"] = "taylor.patel@example.com"
    rows[48]["Contact"] = ""
    return pd.DataFrame(rows)


def score_contact(row):
    """Score a contact using transparent industry, size, seniority, and geography rules."""
    score = 0
    if row["Industry"] in ("SaaS", "Technology", "Financial Services"):
        score += 30
    elif row["Industry"] in ("Healthcare", "Manufacturing"):
        score += 20
    else:
        score += 10

    if row["Company Size"] in ("201-1000", "1001-5000", "5001+"):
        score += 25
    elif row["Company Size"] == "51-200":
        score += 15
    else:
        score += 5

    if row["Seniority"] in ("VP", "C-suite", "Director"):
        score += 25
    elif row["Seniority"] in ("Lead", "Manager"):
        score += 15
    else:
        score += 5

    if row["Geography"] in ("United States", "Canada", "United Kingdom"):
        score += 10
    else:
        score += 5

    if score >= 70:
        band = "High ICP"
    elif score >= 45:
        band = "Potential ICP"
    else:
        band = "Not ICP"
    return pd.Series({"ICP Band": band, "Score": score})


def apply_contact_quality(df):
    """Apply scoring and quality flags to sample or uploaded contacts."""
    data = df.copy()
    for column in CONTACT_COLUMNS:
        if column not in data.columns:
            data[column] = ""

    data["Email"] = data["Email"].fillna("").astype(str)
    data["Contact"] = data["Contact"].fillna("").astype(str)
    data["Industry"] = data["Industry"].fillna("").astype(str)
    data["Company Size"] = data["Company Size"].fillna("").astype(str)
    data["Job Title"] = data["Job Title"].fillna("").astype(str)
    data["Seniority"] = data["Seniority"].fillna("").astype(str)
    data["Geography"] = data["Geography"].fillna("").astype(str)
    data["Company"] = data["Company"].fillna("").astype(str)

    data[["ICP Band", "Score"]] = data.apply(score_contact, axis=1)
    duplicate_emails = data["Email"].duplicated(keep=False)
    flags = []
    for index, row in data.iterrows():
        row_flags = []
        if duplicate_emails.loc[index]:
            row_flags.append("duplicate email")
        if any(not str(row[column]).strip() for column in CONTACT_COLUMNS):
            row_flags.append("missing field")
        domain = row["Email"].split("@")[-1].lower()
        if domain in ("gmail.com", "yahoo.com", "hotmail.com"):
            row_flags.append("personal email domain")
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", row["Email"]):
            row_flags.append("invalid email format")
        if (
            row["Seniority"] == "C-suite"
            and row["Company Size"] in ("1-50", "51-200")
        ) or (
            row["Seniority"] == "Coordinator"
            and row["Company Size"] in ("5001+", "1001-5000")
        ):
            row_flags.append("title/company mismatch")
        flags.append("; ".join(row_flags) if row_flags else "No flag")
    data["Quality flags"] = flags
    return data


def create_enrichment_data():
    """Create fictional provider waterfall results with integrity rules."""
    rows = [
        ("Company 101", "Avery Kim", "avery.kim@example.com", "Job Title", "Marketing Manager", "VP Marketing", "Provider A", "Yes", "High"),
        ("Company 102", "Blake Jones", "blake.jones@example.com", "Job Title", "Director", "", "Provider A", "Yes", "High"),
        ("Company 103", "Cameron Diaz", "cameron.diaz@example.com", "Job Title", "Growth Lead", "Marketing Director", "Provider B", "Yes", "Medium"),
        ("Company 104", "Devon Patel", "devon.patel@example.com", "Job Title", "Marketing Lead", "VP Marketing", "Provider A", "Yes", "High"),
        ("Company 105", "Emery Brown", "emery.brown@example.com", "Email", "emery.brown@example.com", "emery.brown@other.test", "Provider A", "No", "High"),
        ("Company 106", "Finley Wilson", "finley.wilson@example.com", "Job Title", "CMO", "", "Provider C", "Yes", "Low"),
        ("Company 107", "Gray Chen", "gray.chen@example.com", "Job Title", "Marketing Manager", "Director of Marketing", "Provider A", "Yes", "High"),
        ("Company 108", "Harper Davis", "harper.davis@example.com", "Job Title", "Marketing Manager", "Marketing Coordinator", "Provider B", "Yes", "Medium"),
        ("Company 109", "Indigo Moore", "indigo.moore@example.com", "Company", "Company 109", "Company 109 Europe", "Provider C", "Yes", "Medium"),
        ("Company 110", "Jules Taylor", "jules.taylor@example.com", "Job Title", "Growth Manager", "Marketing Director", "Provider B", "Yes", "Low"),
        ("Company 111", "Kai Martin", "kai.martin@example.com", "Job Title", "Marketing Coordinator", "Marketing Manager", "Provider C", "Yes", "Medium"),
        ("Company 112", "Logan Clark", "logan.clark@example.com", "Job Title", "Marketing Lead", "Director", "Provider B", "Yes", "High"),
    ]
    output = []
    for company, contact, email, field, original, enriched, provider, domain_match, confidence in rows:
        result = "Pass"
        reason = "Integrity checks passed."
        if not enriched:
            result = "Review"
            reason = "Blank enrichment was blocked to protect the CRM value."
        elif domain_match == "No":
            result = "Quarantine"
            reason = "Enriched email domain does not match the company domain."
        elif field == "Company" and "Europe" in enriched:
            result = "Quarantine"
            reason = "Possible subsidiary or regional ownership risk."
        elif field == "Job Title" and original in ("VP Marketing", "CMO") and enriched in ("Marketing Coordinator", "Marketing Manager"):
            result = "Quarantine"
            reason = "Senior title was replaced by a junior or generic title."
        elif confidence == "Low":
            result = "Review"
            reason = "Low-confidence match requires a human review."
        output.append(
            {
                "Company": company,
                "Contact": contact,
                "Email": email,
                "Field": field,
                "Original value": original,
                "Enriched value": enriched,
                "Provider": provider,
                "Domain match": domain_match,
                "Result": result,
                "Reason": reason,
            }
        )
    return pd.DataFrame(output)


def apply_enrichment_decisions(enrichment, decisions):
    """Apply queue decisions to the current enrichment table."""
    data = enrichment.copy()
    for index, decision in decisions.items():
        if decision == "Approve":
            data.at[index, "Result"] = "Pass"
            data.at[index, "Reason"] = "Approved by a reviewer."
        elif decision == "Keep original":
            data.at[index, "Result"] = "Original retained"
            data.at[index, "Reason"] = "Original CRM value retained."
        elif decision == "Hold":
            data.at[index, "Result"] = "Hold"
            data.at[index, "Reason"] = "Record is held for a later review."
    return data


def campaign_performance_data():
    """Return the same fictional source/medium sample used across reporting."""
    return pd.DataFrame(
        [
            ("2027-q1-product-launch", "linkedin", "paid-social", 4200, 168, 80),
            ("2027-q2-expansion", "linkedin", "organic-social", 2800, 98, 65),
            ("2027-q3-newsletter", "email", "newsletter", 3600, 216, 72),
            ("2027-q1-hero-cta", "google", "cpc", 5100, 255, 76),
            ("2027-q1-partner-launch", "partner", "referral", 1900, 76, 55),
            ("2027-q1-webinar-invite", "webinar", "email", 1300, 65, 60),
            ("2027-q1-broken", "untagged", "untagged", 740, 18, 12),
        ],
        columns=[
            "Campaign",
            "Source",
            "Medium",
            "Sessions",
            "Conversions",
            "ICP traffic share",
        ],
    )


def campaign_top_data():
    """Create a small top-campaign table with fictional UTM statuses."""
    return pd.DataFrame(
        [
            ("2027-q1-product-launch", 4200, 168, "Pass"),
            ("2027-q1-hero-cta", 5100, 255, "Pass"),
            ("2027-q1-webinar-invite", 1300, 65, "Pass"),
            ("2027-q2-expansion", 2800, 98, "Pass"),
            ("2027-q3-newsletter", 3600, 216, "Pass"),
            ("2027-q1-partner-launch", 1900, 76, "Pass"),
            ("2027-q1-broken", 740, 18, "Error"),
        ],
        columns=["Campaign", "Sessions", "Conversions", "UTM status"],
    )


def render_kpi_card(column, label, value, explanation, color="mint"):
    """Render a large custom KPI card with a small explanation."""
    column.markdown(
        f"""
        <div class="kpi-card {color}">
            <div class="kpi-label">{label}</div>
            <div class="kpi-number">{value}</div>
            <div class="kpi-explanation">{explanation}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_insights(items):
    """Render a consistent three-bullet insights box."""
    st.markdown("**Insights**")
    for item in items:
        st.write(f"- {item}")


def auto_fix_utm_callback():
    """Update campaign naming before its widget is recreated."""
    fixed_campaign = auto_fix_campaign(
        st.session_state.get("utm_campaign_input", "")
    )
    st.session_state.utm_campaign_input = fixed_campaign
    st.session_state.fixed_url = build_campaign_url(
        st.session_state.get("destination_url", ""),
        st.session_state.get("utm_source", "linkedin"),
        st.session_state.get("utm_medium", "paid-social"),
        fixed_campaign,
        normalize_slug(st.session_state.get("utm_content_input", "")),
        normalize_slug(st.session_state.get("utm_term_input", "")),
    )


def load_clean_example_callback():
    """Load the clean example before the text-area widget is recreated."""
    st.session_state.existing_link_input = (
        "https://example.com/solutions/marketing-ops?"
        "utm_source=linkedin&utm_medium=paid-social&"
        "utm_campaign=2027-q1-icp-expansion&"
        "utm_content=hero-cta-a&utm_term=marketing-ops-software"
    )


def style_status_table(dataframe, status_column):
    """Apply dark-dashboard colors to Pass/Error/Review/Quarantine statuses."""
    def status_colors(series):
        colors = []
        for value in series:
            if value == "Pass":
                colors.append("background-color: #ffe0ea; color: #2e9e6b; font-weight: 700")
            elif value == "Error":
                colors.append("background-color: #ffe0ea; color: #dc2626; font-weight: 700")
            elif value == "Quarantine":
                colors.append("background-color: #ffe0ea; color: #dc2626; font-weight: 700")
            elif value == "Review":
                colors.append("background-color: #ffe0ea; color: #d97706; font-weight: 700")
            else:
                colors.append("background-color: #ffffff; color: #4a2c35")
        return colors

    return dataframe.style.apply(status_colors, subset=[status_column])


st.markdown(
    """
    <style>
    :root {
        --page: #fff7fa;
        --card: #ffffff;
        --input: #ffeef4;
        --text: #111111;
        --muted: #444444;
        --border: #f3c6d3;
        --teal: #f9a8c0;
        --teal-hover: #f78fb0;
        --accent: #e75480;
        --mint: #e75480;
        --chip: #ffe0ea;
        --chip-text: #8a2f4b;
        --amber: #d97706;
        --orange: #dc2626;
        --success: #2e9e6b;
        --info: #2563eb;
    }
    .stApp { background: var(--page); color: var(--text); }
    [data-testid="stHeader"] { background: rgba(255,247,250,.94); }
    h1,h2,h3 { color: var(--text) !important; letter-spacing: -.02em; }
    p,label,[data-testid="stMarkdownContainer"] { color: var(--text); }
    [data-testid="stCaptionContainer"] { color: var(--muted); }
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 22px;
    }
    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea,
    [data-baseweb="select"] > div {
        background: var(--input) !important;
        color: var(--text) !important;
        border-color: var(--border) !important;
        border-radius: 10px;
    }
    .stButton > button, [data-testid="stDownloadButton"] > button {
        background: var(--teal);
        color: #111111;
        border: 1px solid var(--teal);
        border-radius: 10px;
        font-weight: 700;
    }
    .stButton > button:hover, [data-testid="stDownloadButton"] > button:hover {
        background: var(--teal-hover);
        border-color: var(--teal-hover);
        color: #111111;
    }
    [data-testid="stBaseButton-secondary"] {
        background: transparent !important;
        color: var(--teal) !important;
        border: 1px solid var(--teal) !important;
    }
    [data-testid="stAlert"][kind="error"] {
        border-color: var(--orange) !important;
    }
    [data-testid="stDataFrame"] {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        overflow: hidden;
    }
    [data-testid="stDataFrame"] [role="columnheader"] {
        background: var(--input) !important;
        color: var(--mint) !important;
    }
    [data-testid="stDataFrame"] [role="gridcell"] {
        background: var(--card) !important;
        color: var(--text) !important;
        border-color: var(--border) !important;
    }
    [data-testid="stAlert"] {
        background: var(--card);
        color: var(--text);
        border: 1px solid var(--border);
        border-radius: 12px;
    }
    [data-testid="stMetric"] {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 18px;
    }
    [data-testid="stMetricLabel"] { color: var(--muted) !important; }
    [data-testid="stMetricValue"] { color: var(--mint) !important; }
    [data-testid="stCodeBlock"] {
        background: var(--input) !important;
        border: 1px solid var(--border);
        border-radius: 12px;
    }
    .dashboard-nav { display:flex; flex-wrap:wrap; gap:10px; margin:20px 0 28px; }
    .dashboard-nav a {
        background: var(--chip);
        color: var(--chip-text);
        border: 1px solid var(--border);
        border-radius: 10px;
        padding: 10px 14px;
        text-decoration: none;
        font-weight: 700;
    }
    .dashboard-nav a:hover { background: var(--teal-hover); color:#111111; }
    .kpi-card {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 22px;
        min-height: 156px;
        box-shadow: 0 10px 24px rgba(90,35,51,.10);
    }
    .kpi-label { color:var(--muted); font-weight:700; font-size:.9rem; }
    .kpi-number { color:var(--mint); font-size:3rem; font-weight:800; line-height:1.1; margin:10px 0; }
    .kpi-card.amber .kpi-number { color:var(--amber); }
    .kpi-card.orange .kpi-number { color:var(--orange); }
    .kpi-explanation { color:var(--muted); font-size:.82rem; }
    .flow-row { display:flex; align-items:stretch; gap:8px; margin:10px 0 26px; }
    .flow-card {
        flex:1;
        background:var(--card);
        border:1px solid var(--border);
        border-radius:16px;
        padding:15px;
        min-height:116px;
    }
    .flow-card strong { color:var(--mint); display:block; margin-bottom:8px; }
    .flow-card span { color:var(--muted); font-size:.82rem; }
    .flow-arrow { color:var(--teal); align-self:center; font-size:1.5rem; }
    .section-anchor { height:1px; margin-top:10px; }
    .main-chip {
        display:inline-block;
        background:var(--chip);
        color:var(--chip-text);
        border:1px solid var(--border);
        border-radius:999px;
        padding:6px 12px;
        font-weight:700;
        margin-bottom:10px;
    }
    [data-testid="stExpander"] {
        background: var(--card);
        border: 1px solid var(--border);
        border-radius: 16px;
    }
    [data-testid="stRadio"] label,
    [data-testid="stCheckbox"] label,
    [data-testid="stWidgetLabel"] p {
        color: var(--text) !important;
    }
    [data-baseweb="checkbox"] > div {
        border-color: var(--border) !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


st.title(APP_TITLE)
st.caption(APP_SUBTITLE)

st.markdown(
    """
    <div class="dashboard-nav">
      <a href="#overview">Overview</a>
      <a href="#utm-section">1 · UTM Builder & QA</a>
      <a href="#icp-section">2 · ICP Audience</a>
      <a href="#enrichment-section">3 · Enrichment Integrity</a>
      <a href="#dashboard-section">4 · Campaign Dashboard</a>
      <a href="#launch-section">5 · Launch Checklist</a>
    </div>
    """,
    unsafe_allow_html=True,
)

# Shared sample data is created once and reused by the overview and sections.
registry = create_utm_registry()
contacts = apply_contact_quality(create_contact_data())
enrichment = create_enrichment_data()
if "enrichment_decisions" not in st.session_state:
    st.session_state.enrichment_decisions = {}
current_enrichment = apply_enrichment_decisions(
    enrichment, st.session_state.enrichment_decisions
)

st.markdown('<div id="overview" class="section-anchor"></div>', unsafe_allow_html=True)
st.subheader("Executive overview")
qualified_count = contacts["ICP Band"].isin(["High ICP", "Potential ICP"]).sum()
high_count = (contacts["ICP Band"] == "High ICP").sum()
potential_count = (contacts["ICP Band"] == "Potential ICP").sum()
review_count = current_enrichment["Result"].isin(
    ["Review", "Quarantine", "Hold"]
).sum()
passed_utms = (registry["Status"] == "Pass").sum()
utm_error_count = registry["Error count"].sum()

kpi_columns = st.columns(4)
render_kpi_card(
    kpi_columns[0],
    "ICP-qualified contacts",
    f"{qualified_count} / 50",
    f"{high_count} High + {potential_count} Potential",
)
render_kpi_card(
    kpi_columns[1],
    "Records needing review",
    int(review_count),
    "Held in the enrichment quarantine queue",
    "amber",
)
render_kpi_card(
    kpi_columns[2],
    "UTMs passed QA",
    int(passed_utms),
    "Passes in the campaign link registry",
)
render_kpi_card(
    kpi_columns[3],
    "UTM links with errors",
    int(utm_error_count),
    "Individual errors flagged before launch",
    "orange",
)

st.markdown(
    """
    <div class="flow-row">
      <div class="flow-card"><strong>1 · UTM QA</strong><span>Standardised links validated against naming rules before launch</span></div>
      <div class="flow-arrow">→</div>
      <div class="flow-card"><strong>2 · Audience</strong><span>Score contacts against the ICP; remove duplicates and mismatches</span></div>
      <div class="flow-arrow">→</div>
      <div class="flow-card"><strong>3 · Enrichment</strong><span>Waterfall providers, with integrity rules and a quarantine queue</span></div>
      <div class="flow-arrow">→</div>
      <div class="flow-card"><strong>4 · Reporting</strong><span>Performance by source/medium, with untagged traffic called out</span></div>
      <div class="flow-arrow">→</div>
      <div class="flow-card"><strong>5 · Launch check</strong><span>Five-step pre-launch verification any teammate can run</span></div>
    </div>
    """,
    unsafe_allow_html=True,
)

with st.expander("Presenter notes — the 60-second walkthrough"):
    st.write(
        "Clean UTMs go out, clean contacts come in, bad enrichment is caught before "
        "the data reaches the CRM, and reporting shows the work actually landed."
    )


st.markdown('<div id="utm-section" class="section-anchor"></div>', unsafe_allow_html=True)
with st.container(border=True):
    st.markdown('<div class="main-chip">Main feature</div>', unsafe_allow_html=True)
    st.header("1 · UTM Builder & Campaign QA")
    st.write(
        "The fix for 'UTMs created but never QA'd.' Pick approved values, and the "
        "builder enforces the naming rules — lowercase only, hyphens instead of "
        "spaces, campaign names that carry the quarter — then validates the finished "
        "link before anyone can launch with it."
    )

    build_panel, validate_panel = st.columns(2, gap="large")
    with build_panel:
        st.subheader("Build a campaign link")
        destination_url = st.text_input(
            "Destination URL",
            "https://example.com/solutions/marketing-ops",
            key="destination_url",
        )
        source = st.selectbox("utm_source", APPROVED_SOURCES, key="utm_source")
        medium = st.selectbox("utm_medium", APPROVED_MEDIUMS, key="utm_medium")
        if "utm_campaign_input" not in st.session_state:
            st.session_state.utm_campaign_input = "2027-q1-icp-expansion"
        campaign = st.text_input(
            "utm_campaign",
            key="utm_campaign_input",
        )
        st.caption("Pattern yyyy-qN-short-name — so reporting can group by quarter")
        content = st.text_input(
            "utm_content (optional)",
            "hero-cta-a",
            key="utm_content_input",
        )
        term = st.text_input(
            "utm_term (optional)",
            "marketing-ops-software",
            key="utm_term_input",
        )

        st.button(
            "Auto-fix naming",
            type="secondary",
            on_click=auto_fix_utm_callback,
        )

        if st.button("Build & validate", type="primary"):
            errors = []
            parts = urlsplit(destination_url)
            if parts.scheme not in ("http", "https") or not parts.netloc:
                errors.append("Destination URL must start with http:// or https://.")
            errors.extend(validate_slug(campaign, "utm_campaign", required=True))
            if not CAMPAIGN_PATTERN.fullmatch(campaign):
                errors.append("utm_campaign must carry the quarter: 2027-qN-short-name.")
            if content:
                errors.extend(validate_slug(content, "utm_content", required=False))
            if term:
                errors.extend(validate_slug(term, "utm_term", required=False))
            for value in (campaign, content, term):
                if "@" in value or re.search(r"\b\d{7,}\b", value):
                    errors.append("UTMs cannot contain personal data.")

            if errors:
                st.error("The link did not pass QA.")
                for error in errors:
                    st.write(f"- {error}")
            else:
                ready_url = build_campaign_url(
                    destination_url, source, medium, campaign, content, term
                )
                st.success("Campaign-ready URL")
                st.code(ready_url, language="text")

            st.write("**Rule checklist**")
            rules = [
                ("Lowercase only", not any(c.isupper() for c in campaign + content + term)),
                ("Hyphens, never spaces", " " not in campaign + content + term),
                ("Approved source", source in APPROVED_SOURCES),
                ("Approved medium", medium in APPROVED_MEDIUMS),
                ("Quarter in campaign", bool(CAMPAIGN_PATTERN.fullmatch(campaign))),
                ("No personal data", not any("@" in v or re.search(r"\b\d{7,}\b", v) for v in (campaign, content, term))),
            ]
            for rule, passed in rules:
                st.write(f"{'✅' if passed else '❌'} {rule}")

        if st.session_state.get("fixed_url"):
            st.success("Auto-fixed campaign URL")
            st.code(st.session_state.fixed_url, language="text")

    with validate_panel:
        st.subheader("Validate an existing link")
        st.write(
            "Paste any campaign URL — for example one a teammate generated with "
            "an AI tool — and check it against the same rules before it goes live."
        )
        broken_example = (
            "https://example.com/solutions/marketing-ops?"
            "utm_source=LinkedIn&utm_medium=Paid Social&"
            "utm_campaign=2027 Q1 ICP Expansion"
        )
        clean_example = (
            "https://example.com/solutions/marketing-ops?"
            "utm_source=linkedin&utm_medium=paid-social&"
            "utm_campaign=2027-q1-icp-expansion&"
            "utm_content=hero-cta-a&utm_term=marketing-ops-software"
        )
        st.button(
            "Try a clean example",
            type="secondary",
            on_click=load_clean_example_callback,
        )

        if "existing_link_input" not in st.session_state:
            st.session_state.existing_link_input = broken_example
        existing_link = st.text_area(
            "Campaign URL to check",
            key="existing_link_input",
        )
        if st.button("Run QA check", type="primary"):
            link_errors, fixed_link = validate_pasted_link(existing_link)
            if link_errors:
                st.error("Errors found:")
                for error in link_errors:
                    st.write(f"- {error}")
                st.write("**Corrected link**")
                st.code(fixed_link, language="text")
            else:
                st.success("This link passed every naming rule.")

        st.write("**Naming rules enforced**")
        st.write("- **Lowercase only** — LinkedIn and linkedin split one channel into two rows.")
        st.write("- **Hyphens, never spaces or underscores** — spaces break copied links.")
        st.write("- **Approved source and medium** — reporting stays comparable.")
        st.write("- **Campaign carries the quarter** — 2027-q1-… groups by quarter.")
        st.write("- **No personal data** — never an email, name, or account ID.")

    st.subheader("Campaign link registry")
    registry_filter = st.selectbox(
        "Registry filter",
        ["All", "Pass only", "Errors only"],
        key="registry_filter",
    )
    filtered_registry = registry.copy()
    if registry_filter == "Pass only":
        filtered_registry = filtered_registry[filtered_registry["Status"] == "Pass"]
    elif registry_filter == "Errors only":
        filtered_registry = filtered_registry[filtered_registry["Status"] == "Error"]
    registry_display = filtered_registry[
        ["Campaign", "Source", "Medium", "URL", "Status", "Errors found", "Suggested fix"]
    ]
    st.dataframe(
        style_status_table(registry_display, "Status"),
        width="stretch",
        hide_index=True,
    )
    st.download_button(
        "Download registry CSV",
        registry.to_csv(index=False),
        "campaign_link_registry.csv",
        "text/csv",
    )


st.markdown('<div id="icp-section" class="section-anchor"></div>', unsafe_allow_html=True)
with st.container(border=True):
    st.header("2 · ICP Audience & Contact Quality")
    st.write(
        "Ideal Customer Profile — the type of company and person we actually want to reach."
    )

    uploaded = st.file_uploader(
        "Upload your own CSV with the same columns",
        type=["csv"],
        key="icp_csv_upload",
    )
    active_contacts = contacts
    active_label = "built-in sample data"
    if uploaded:
        uploaded_df = pd.read_csv(uploaded)
        missing_columns = [
            column for column in CONTACT_COLUMNS if column not in uploaded_df.columns
        ]
        if missing_columns:
            st.error("Missing required columns: " + ", ".join(missing_columns))
        elif uploaded_df.empty:
            st.error(
                "The uploaded CSV has no data rows, so the built-in sample data is still shown."
            )
        else:
            active_contacts = apply_contact_quality(uploaded_df)
            active_label = "uploaded CSV"
            st.success(
                f"Scored {len(active_contacts)} uploaded contacts. "
                "The filters below now apply to your uploaded data."
            )
    st.caption(
        f"Active dataset: {active_label} ({len(active_contacts)} rows). "
        "The band and quality flag filters below apply to this dataset."
    )
    band_filter = st.multiselect(
        "Band filter",
        ["High ICP", "Potential ICP", "Not ICP"],
        default=["High ICP", "Potential ICP", "Not ICP"],
    )
    flag_filter = st.multiselect(
        "Quality flag filter",
        ["No flag", "duplicate email", "missing field", "personal email domain",
         "title/company mismatch", "invalid email format"],
        default=["No flag", "duplicate email", "missing field",
                 "personal email domain", "title/company mismatch",
                 "invalid email format"],
    )
    search = st.text_input("Search company, contact, title, or email")

    filtered_contacts = active_contacts[
        active_contacts["ICP Band"].isin(band_filter)
        & active_contacts["Quality flags"].apply(
            lambda flags: any(flag in flags for flag in flag_filter)
        )
    ]
    if search:
        mask = filtered_contacts[
            ["Company", "Contact", "Job Title", "Email"]
        ].apply(lambda row: row.astype(str).str.contains(search, case=False).any(), axis=1)
        filtered_contacts = filtered_contacts[mask]

    st.write(
        f"Showing {len(filtered_contacts)} of {len(active_contacts)} rows "
        f"from the {active_label}."
    )
    metric_columns = st.columns(5)
    metric_columns[0].metric("Total contacts", len(active_contacts))
    metric_columns[1].metric("High", int((active_contacts["ICP Band"] == "High ICP").sum()))
    metric_columns[2].metric("Potential", int((active_contacts["ICP Band"] == "Potential ICP").sum()))
    metric_columns[3].metric("Not ICP", int((active_contacts["ICP Band"] == "Not ICP").sum()))
    metric_columns[4].metric(
        "Flagged",
        int((active_contacts["Quality flags"] != "No flag").sum()),
    )

    contact_display = filtered_contacts.style.apply(
        lambda series: [
            "background-color: #ffe0ea; color: #8a2f4b; font-weight: 700"
            if value == "High ICP"
            else "background-color: #ffeef4; color: #2563eb; font-weight: 700"
            if value == "Potential ICP"
            else "background-color: #ffe0ea; color: #dc2626; font-weight: 700"
            for value in series
        ],
        subset=["ICP Band"],
    )
    st.dataframe(contact_display, width="stretch", hide_index=True)
    qualified = filtered_contacts[
        filtered_contacts["ICP Band"].isin(["High ICP", "Potential ICP"])
        & (filtered_contacts["Quality flags"] == "No flag")
    ]
    flagged = filtered_contacts[filtered_contacts["Quality flags"] != "No flag"]
    download_columns = st.columns(2)
    download_columns[0].download_button(
        "Download qualified list",
        qualified.to_csv(index=False),
        "qualified_contacts.csv",
        "text/csv",
    )
    download_columns[1].download_button(
        "Download flagged records",
        flagged.to_csv(index=False),
        "flagged_contacts.csv",
        "text/csv",
    )

    

    flag_counts = active_contacts["Quality flags"].value_counts()
    biggest_problem = (
        flag_counts.drop("No flag", errors="ignore").idxmax()
        if (active_contacts["Quality flags"] != "No flag").any()
        else "No quality problems"
    )
    render_insights(
        [
            f"{int(active_contacts['ICP Band'].isin(['High ICP', 'Potential ICP']).sum())} of {len(active_contacts)} contacts in the {active_label} qualify as High or Potential ICP.",
            f"The biggest quality problem is: {biggest_problem}.",
            "Bad contacts can waste sales time, create mismatched outreach, and pollute CRM reporting.",
        ]
    )


st.markdown(
    '<div id="enrichment-section" class="section-anchor"></div>',
    unsafe_allow_html=True,
)
with st.container(border=True):
    st.header("3 · Enrichment Data Integrity")
    st.write(
        "Enrichment fills missing contact or company data from providers; bad "
        "enrichment overwrites good CRM data, so we check before pushing."
    )

    st.dataframe(
        style_status_table(current_enrichment, "Result"),
        width="stretch",
        hide_index=True,
    )
    result_counts = current_enrichment["Result"].value_counts()
    summary = st.columns(5)
    summary[0].metric("Records checked", len(current_enrichment))
    summary[1].metric("Passed", int(result_counts.get("Pass", 0)))
    summary[2].metric("Review", int(result_counts.get("Review", 0)))
    summary[3].metric("Quarantined", int(result_counts.get("Quarantine", 0)))
    summary[4].metric(
        "Provider fill rate",
        f"{(current_enrichment['Enriched value'].astype(str).str.strip() != '').mean():.0%}",
    )

    st.write("**Provider priority:** Provider A → Provider B → Provider C")
    st.write("**Integrity rules enforced**")
    st.write("- Never overwrite a non-empty CRM field with a blank/null value.")
    st.write("- Enriched email domain must match the company domain.")
    st.write("- Parent vs subsidiary ownership risk is flagged.")
    st.write("- Senior title downgrades are protected.")
    st.write("- Low-confidence matches go to Review.")

    st.subheader("Quarantine queue")
    queue = current_enrichment[
        current_enrichment["Result"].isin(["Review", "Quarantine", "Hold"])
    ]
    if queue.empty:
        st.success("No records currently need review.")
    for index, record in queue.iterrows():
        with st.container(border=True):
            st.write(f"**{record['Company']} — {record['Contact']}**")
            st.write(record["Reason"])
            action_columns = st.columns(3)
            if action_columns[0].button("Approve", key=f"approve-{index}"):
                st.session_state.enrichment_decisions[index] = "Approve"
                st.rerun()
            if action_columns[1].button("Keep original", key=f"original-{index}"):
                st.session_state.enrichment_decisions[index] = "Keep original"
                st.rerun()
            if action_columns[2].button("Hold", key=f"hold-{index}"):
                st.session_state.enrichment_decisions[index] = "Hold"
                st.rerun()

    st.download_button(
        "Download integrity report CSV",
        current_enrichment.to_csv(index=False),
        "integrity_report.csv",
        "text/csv",
    )


st.markdown(
    '<div id="dashboard-section" class="section-anchor"></div>',
    unsafe_allow_html=True,
)
with st.container(border=True):
    st.header("4 · Campaign Performance Dashboard")
    performance = campaign_performance_data()
    total_campaign_rows = len(performance)
    filter_columns = st.columns(3)
    campaign_filter = filter_columns[0].selectbox(
        "Filter by campaign",
        ["All campaigns"] + sorted(performance["Campaign"].unique()),
        key="dashboard_campaign_filter",
    )
    campaign_rows = performance
    if campaign_filter != "All campaigns":
        campaign_rows = campaign_rows[campaign_rows["Campaign"] == campaign_filter]
    source_filter = filter_columns[1].selectbox(
        "Filter by source",
        ["All sources"] + sorted(campaign_rows["Source"].unique()),
        key="dashboard_source_filter",
    )
    source_rows = campaign_rows
    if source_filter != "All sources":
        source_rows = source_rows[source_rows["Source"] == source_filter]
    medium_filter = filter_columns[2].selectbox(
        "Filter by medium",
        ["All mediums"] + sorted(source_rows["Medium"].unique()),
        key="dashboard_medium_filter",
    )
    performance = source_rows.copy()
    if medium_filter != "All mediums":
        performance = performance[performance["Medium"] == medium_filter]
    st.write(
        f"Showing {len(performance)} of {total_campaign_rows} campaign rows"
        + (
            f" for {campaign_filter}."
            if campaign_filter != "All campaigns"
            else " for all campaigns."
        )
    )
    performance["Source / Medium"] = (
        performance["Source"] + " / " + performance["Medium"]
    )
    performance["Conversion rate"] = (
        performance["Conversions"] / performance["Sessions"]
    )
    performance["Status"] = performance["Source"].apply(
        lambda source: "Untagged" if source == "untagged" else "Tagged"
    )

    total_sessions = performance["Sessions"].sum()
    total_conversions = performance["Conversions"].sum()
    conversion_rate = total_conversions / total_sessions
    untagged_sessions = performance.loc[
        performance["Source"] == "untagged", "Sessions"
    ].sum()
    untagged_percent = untagged_sessions / total_sessions

    dashboard_columns = st.columns(4)
    render_kpi_card(
        dashboard_columns[0],
        "Total sessions",
        f"{total_sessions:,}",
        "Fictional tagged + untagged sessions",
    )
    render_kpi_card(
        dashboard_columns[1],
        "Total conversions",
        f"{total_conversions:,}",
        "Fictional conversions across channels",
    )
    render_kpi_card(
        dashboard_columns[2],
        "Conversion rate",
        f"{conversion_rate:.1%}",
        "Conversions divided by sessions",
    )
    render_kpi_card(
        dashboard_columns[3],
        "Untagged traffic %",
        f"{untagged_percent:.1%}",
        "Amber warning: attribution is incomplete",
        "amber",
    )

    metric_choice = st.radio("Chart metric", ["Sessions", "Conversions"], horizontal=True)
    chart_data = performance.set_index("Source / Medium")[[metric_choice]]
    st.bar_chart(chart_data)

    tagged_vs_untagged = performance.groupby("Status")["Sessions"].sum()
    st.subheader("Tagged vs untagged traffic")
    st.bar_chart(tagged_vs_untagged)

    reporting_table = performance[
        [
            "Campaign",
            "Source",
            "Medium",
            "Sessions",
            "Conversions",
            "Conversion rate",
            "ICP traffic share",
            "Status",
        ]
    ]
    st.dataframe(reporting_table, width="stretch", hide_index=True)

    top_campaigns = campaign_top_data()
    top_campaigns = top_campaigns[
        top_campaigns["Campaign"].isin(performance["Campaign"])
    ].copy()
    top_campaigns["Conversion rate"] = (
        top_campaigns["Conversions"] / top_campaigns["Sessions"]
    )
    st.subheader("Top campaigns")
    st.dataframe(top_campaigns, width="stretch", hide_index=True)

    best_channel = performance.loc[
        performance["Conversion rate"].idxmax(), "Source / Medium"
    ]
    render_insights(
        [
            f"The best converting channel is {best_channel}.",
            f"Untagged traffic is {untagged_percent:.1%}, which hurts attribution.",
            "Fix UTM QA before the next launch.",
        ]
    )
    st.caption("Reporting you can trust starts with clean UTMs going out.")
    st.download_button(
        "Download reporting table CSV",
        reporting_table.to_csv(index=False),
        "reporting_table.csv",
        "text/csv",
    )


st.markdown(
    '<div id="launch-section" class="section-anchor"></div>',
    unsafe_allow_html=True,
)
with st.container(border=True):
    st.header("5 · Launch Checklist")
    checklist_items = [
        "UTMs built from approved lists and validated",
        "Audience scored against ICP and duplicates removed",
        "Enrichment checked, quarantine cleared",
        "Links tested end-to-end (click test)",
        "Reporting view confirmed (source/medium visible)",
    ]
    checked = []
    for index, item in enumerate(checklist_items, start=1):
        checked.append(st.checkbox(f"{index}) {item}", key=f"launch-check-{index}"))
    progress = sum(checked) / len(checklist_items)
    st.progress(progress)
    st.write(f"**{progress:.0%} complete**")
    if progress == 1:
        st.success("Launch readiness complete.")

    st.write(
        "**Team rollout:** Run this checklist before every launch. The teammate "
        "who owns the campaign should validate links, review audience quality, "
        "clear the queue, click-test the destination, and confirm reporting."
    )
    readiness = [
        "# Launch readiness report",
        "",
        f"ICP-qualified contacts: {qualified_count}",
        f"Records needing review: {review_count}",
        f"UTMs passed QA: {passed_utms}",
        f"UTM errors: {utm_error_count}",
        "",
        "## Checklist",
    ]
    readiness.extend(
        f"- [{'x' if is_checked else ' '}] {item}"
        for item, is_checked in zip(checklist_items, checked)
    )
    st.download_button(
        "Download readiness report",
        "\n".join(readiness),
        "launch_readiness.md",
        "text/markdown",
    )

st.caption(
    "Built as an independent portfolio prototype with fictional sample data. "
    "Happy to walk through the logic live. No real data or external connections."
)
