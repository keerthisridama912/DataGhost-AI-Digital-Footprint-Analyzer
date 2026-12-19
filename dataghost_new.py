
import streamlit as st
import re
import csv
import io
from collections import defaultdict

# PAGE SETTINGS
st.set_page_config(
    page_title="DataGhost",
    page_icon="🔐",
    layout="wide"
)

# DESIGN
st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: white;
}
h1 {
    color: #00d4ff;
}
</style>
""", unsafe_allow_html=True)

st.title("🔐 DataGhost")
st.subheader("AI Digital Footprint Risk Analyzer")
st.write("Discover personal information hidden in your documents.")
st.info("Use sample documents or files you have permission to analyze.")

# DETECT PERSONAL INFORMATION
def detect_information(text):

    patterns = {
        "Email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
        "Phone": r"(?<!\d)(?:\+91[\s-]?)?[6-9]\d{9}(?!\d)",
        "IP Address": r"\b(?:\d{1,3}\.){3}\d{1,3}\b"
    }

    found = []

    for category, pattern in patterns.items():
        matches = re.findall(pattern, text)

        for value in matches:
            if category == "IP Address":
                parts = value.split(".")
                if not all(0 <= int(p) <= 255 for p in parts):
                    continue

            found.append({
                "type": category,
                "value": value
            })

    return found

# MASK INFORMATION
def mask_value(value, category):

    if category == "Email":
        name, domain = value.split("@", 1)
        return name[:2] + "***@" + domain

    if category == "Phone":
        return "******" + value[-4:]

    if category == "IP Address":
        return "***.***.***.***"

    return value

# ANALYZE FILES
def analyze_files(files):

    results = []

    for file in files:
        content = file.getvalue().decode(
            "utf-8", errors="ignore"
        )

        information = detect_information(content)

        results.append({
            "document": file.name,
            "information": information
        })

    return results

# CALCULATE RISK
def calculate_risk(results):

    unique_details = set()

    for result in results:
        for item in result["information"]:
            unique_details.add(
                (item["type"], item["value"].lower())
            )

    score = min(len(unique_details) * 15, 100)

    if score < 30:
        level = "Low"
    elif score < 60:
        level = "Medium"
    else:
        level = "High"

    return score, level

# UPLOAD SECTION
st.divider()
st.header("📁 Upload Your Documents")

uploaded_files = st.file_uploader(
    "Upload TXT documents",
    type=["txt"],
    accept_multiple_files=True
)

# ANALYZE BUTTON
if st.button("🔍 Analyze Privacy Exposure", type="primary"):

    if not uploaded_files:
        st.warning("Please upload at least one TXT document.")

    else:
        results = analyze_files(uploaded_files)

        score, level = calculate_risk(results)

        st.session_state["results"] = results
        st.session_state["score"] = score
        st.session_state["level"] = level

# DISPLAY RESULTS
if "results" in st.session_state:

    results = st.session_state["results"]
    score = st.session_state["score"]
    level = st.session_state["level"]

    st.divider()
    st.header("📊 Privacy Analysis Dashboard")

    total_documents = len(results)

    total_details = sum(
        len(result["information"])
        for result in results
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Documents Scanned", total_documents)
    col2.metric("Personal Details Found", total_details)
    col3.metric("Risk Score", str(score) + "/100")

    # RISK LEVEL
    st.subheader("🚨 Privacy Risk Level")

    st.progress(score / 100)

    if level == "High":
        st.error("High Privacy Exposure Risk")
    elif level == "Medium":
        st.warning("Medium Privacy Exposure Risk")
    else:
        st.success("Low Privacy Exposure Risk")

    # DETECTED DETAILS
    st.subheader("🔎 Detected Personal Information")

    rows = []

    for result in results:
        for item in result["information"]:

            rows.append({
                "Document": result["document"],
                "Type": item["type"],
                "Information": mask_value(
                    item["value"],
                    item["type"]
                )
            })

    if rows:
        st.dataframe(rows, use_container_width=True)
    else:
        st.info("No supported personal information was detected.")

    # CONNECT REPEATED INFORMATION
    st.subheader("🔗 Digital Footprint Connections")

    connections = defaultdict(list)

    for result in results:
        for item in result["information"]:

            key = (item["type"], item["value"].lower())

            if result["document"] not in connections[key]:
                connections[key].append(result["document"])

    repeated = []

    for (category, value), documents in connections.items():

        if len(documents) > 1:

            repeated.append({
                "Information": mask_value(value, category),
                "Category": category,
                "Found In": ", ".join(documents)
            })

    if repeated:
        st.dataframe(repeated, use_container_width=True)
        st.success("Repeated personal details were found!")
    else:
        st.info("No repeated details found across documents.")

    # RECOMMENDATIONS
    st.subheader("🛡️ Privacy Recommendations")

    recommendations = [
        "Avoid sharing personal email addresses publicly.",
        "Protect your phone number.",
        "Remove unnecessary personal details from documents.",
        "Check whether personal information appears in multiple files.",
        "Review your online privacy settings."
    ]

    for recommendation in recommendations:
        st.write("✅ " + recommendation)

    # CSV REPORT
    st.subheader("📥 Download Privacy Report")

    output = io.StringIO()

    writer = csv.DictWriter(
        output,
        fieldnames=["Document", "Type", "Information"]
    )

    writer.writeheader()
    writer.writerows(rows)

    st.download_button(
        label="Download CSV Report",
        data=output.getvalue(),
        file_name="DataGhost_Report.csv",
        mime="text/csv"
    )

    st.caption(
        "Educational prototype. Detection uses regular expressions. "
        "The risk score is an estimated demo score, not a certified security assessment."
    )

st.divider()
st.caption("🔐 DataGhost | AI Digital Footprint Risk Analyzer")
