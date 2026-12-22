"""Marketing Campaign Operations & Data Integrity System (Streamlit prototype).

Independent portfolio prototype by Bindu Madhuri Chalasani.
Fictional/anonymized sample data only. Not connected to any company's
any real company systems.
Logic designed by Bindu; AI used to build the prototype faster, then tested.
"""
import re
import pandas as pd
import streamlit as st

st.set_page_config(page_title="Marketing Campaign Operations & Data Integrity", layout="wide")
st.title("Marketing Campaign Operations & Data Integrity System")
st.caption("Independent prototype · fictional sample data · illustrative figures")
st.markdown("""
<style>
.stApp{background:#fff7fa;color:#111111}
[data-testid="stSidebar"]{background:#ffeef4}
h1,h2,h3,h4,p,li,label,span,div{color:#111111}
.stCaption,[data-testid="stCaptionContainer"]{color:#444444!important}
div[data-testid="stMetric"],div[data-testid="stDataFrame"],div[data-testid="stExpander"]{background:#ffffff;border:1px solid #f3c6d3;border-radius:16px;padding:12px}
.stButton>button,.stDownloadButton>button{background:#f9a8c0;color:#111111;border:1px solid #f3c6d3;border-radius:12px;font-weight:600}
.stButton>button:hover,.stDownloadButton>button:hover{background:#f78fb0;color:#111111;border-color:#e75480}
input,textarea,[data-baseweb="select"]>div{background:#ffeef4!important;color:#111111!important;border-color:#f3c6d3!important}
button[data-baseweb="tab"]{background:#ffe0ea;color:#111111;border-radius:12px;margin-right:6px}
button[data-baseweb="tab"][aria-selected="true"]{background:#f9a8c0;color:#111111}
a{color:#e75480}
</style>
""", unsafe_allow_html=True)


APPROVED_SOURCES = ["linkedin", "email", "event", "google", "partner", "webinar"]
APPROVED_MEDIUMS = ["paid-social", "organic-social", "newsletter", "cpc", "referral", "email"]

def clean(value: str) -> str:
    return re.sub(r"[^a-z0-9-]", "-", value.strip().lower().replace(" ", "-")).strip("-")

def validate_utm(source, medium, campaign):
    errors = []
    if source != clean(source): errors.append("utm_source must be lowercase with hyphens")
    if source not in APPROVED_SOURCES: errors.append(f"utm_source '{source}' is not in the approved list")
    if medium != clean(medium): errors.append("utm_medium must be lowercase with hyphens")
    if medium not in APPROVED_MEDIUMS: errors.append(f"utm_medium '{medium}' is not in the approved list")
    if campaign != clean(campaign): errors.append("utm_campaign must be lowercase with hyphens, no spaces")
    if not campaign: errors.append("utm_campaign is missing")
    return errors

tab1, tab2, tab3, tab4 = st.tabs(["UTM Builder & QA", "ICP Audience Quality", "Enrichment Integrity", "Campaign Dashboard"])

with tab1:
    st.header("UTM Builder & Campaign QA")
    base = st.text_input("Base URL", "https://example.com/landing")
    source = st.selectbox("utm_source", APPROVED_SOURCES)
    medium = st.selectbox("utm_medium", APPROVED_MEDIUMS)
    campaign = st.text_input("utm_campaign", "2027-q1-icp-expansion")
    content = st.text_input("utm_content (optional)", "")
    if st.button("Build & validate"):
        errors = validate_utm(source, medium, campaign)
        if errors:
            for e in errors: st.error(e)
            st.info(f"Suggested fix: {base}?utm_source={clean(source)}&utm_medium={clean(medium)}&utm_campaign={clean(campaign)}")
        else:
            url = f"{base}?utm_source={source}&utm_medium={medium}&utm_campaign={campaign}"
            if content: url += f"&utm_content={clean(content)}"
            st.success("Passed QA — campaign-ready URL:")
            st.code(url)
    st.subheader("5-step pre-launch QA checklist")
    for step in ["Click the live link in an incognito window",
                 "Confirm UTMs do not strip off on redirect",
                 "Submit a test form and verify UTMs populate on the CRM contact record",
                 "Check analytics realtime to confirm source/medium fires cleanly",
                 "Verify session tagging in the heatmap/session tool"]:
        st.checkbox(step)

# Fictional sample contacts
contacts = pd.DataFrame([
    {"Company": f"Company {i:03d}", "Industry": ["SaaS", "Fintech", "Healthcare", "Retail"][i % 4],
     "Company Size": [50, 200, 1000, 5000][i % 4], "Contact": f"Contact {i:03d}",
     "Job Title": ["Marketing Manager", "VP Sales", "Analyst", "Director of RevOps"][i % 4],
     "Seniority": ["Manager", "VP", "IC", "Director"][i % 4],
     "Geography": ["US", "US", "EU", "US"][i % 4],
     "Email": f"contact{i:03d}@example.com" if i % 7 else f"contact{i:03d}@gmail.com"}
    for i in range(1, 51)])

def icp_band(row):
    score = 0
    if row["Industry"] in ("SaaS", "Fintech"): score += 30
    if row["Company Size"] >= 200: score += 25
    if row["Seniority"] in ("VP", "Director", "Manager"): score += 25
    if row["Geography"] == "US": score += 10
    if row["Email"].endswith("example.com"): score += 10
    return "High ICP" if score >= 70 else "Potential ICP" if score >= 45 else "Not ICP"

with tab2:
    st.header("ICP Audience & Contact Quality")
    contacts["ICP Band"] = contacts.apply(icp_band, axis=1)
    contacts["Flag"] = contacts["Email"].apply(lambda e: "Personal domain" if "gmail" in e else "")
    st.metric("ICP-qualified contacts", int((contacts["ICP Band"] == "High ICP").sum()))
    st.dataframe(contacts, use_container_width=True)

enriched = pd.DataFrame([
    {"Company": "Company 001", "Contact": "Contact 001", "Email": "contact001@example.com",
     "Original Title": "Marketing Manager", "Enriched Title": "Marketing Manager",
     "Source": "Provider A", "Domain Match": "Yes", "Result": "Pass", "Reason": ""},
    {"Company": "Company 008", "Contact": "Contact 008", "Email": "contact008@gmail.com",
     "Original Title": "Director of RevOps", "Enriched Title": "Director of RevOps",
     "Source": "Provider C", "Domain Match": "No", "Result": "Quarantine", "Reason": "Personal email domain on enterprise account"},
    {"Company": "Company 011", "Contact": "Contact 011", "Email": "contact011@example.com",
     "Original Title": "VP Sales", "Enriched Title": "",
     "Source": "Provider B", "Domain Match": "Yes", "Result": "Review", "Reason": "Blank enriched title — null protection keeps original"},
    {"Company": "Company 044", "Contact": "Contact 044", "Email": "contact044@example.com",
     "Original Title": "Analyst", "Enriched Title": "Chief Executive Officer",
     "Source": "Provider C", "Domain Match": "Yes", "Result": "Quarantine", "Reason": "Title jump too large — likely wrong match"},
])

with tab3:
    st.header("Enrichment Data Integrity")
    st.write("Waterfall: Provider A → Provider B → Provider C. Rules: source priority, null protection, domain/format check, quarantine queue.")
    st.metric("Records needing review", int((enriched["Result"] != "Pass").sum()))
    st.dataframe(enriched, use_container_width=True)

with tab4:
    st.header("Campaign Performance Dashboard (sample data)")
    perf = pd.DataFrame({"Source / Medium": ["linkedin / paid-social", "email / newsletter", "google / cpc", "untagged"],
                         "Sessions": [1240, 860, 640, 535], "Conversions": [96, 74, 41, 12]})
    st.bar_chart(perf.set_index("Source / Medium")[["Sessions", "Conversions"]])
    st.warning("16.3% of sample traffic is untagged — the gap UTM QA closes.")
