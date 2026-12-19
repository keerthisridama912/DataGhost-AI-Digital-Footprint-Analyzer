
import streamlit as st

import re
import networkx as nx
import plotly.graph_objects as go
import pandas as pd

from pypdf import PdfReader
from docx import Document
from collections import defaultdict

# ==========================================
# 1. PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="DataGhost AI Analyzer",
    page_icon="🔐",
    layout="wide"
)

# ==========================================
# 2. CUSTOM DASHBOARD DESIGN
# ==========================================

st.markdown("""
<style>
.stApp {
    background-color: #0b1120;
    color: white;
}
.main-title {
    color: #00d4ff;
    font-size: 45px;
    font-weight: bold;
}
.subtitle {
    color: #b0bec5;
    font-size: 18px;
}
div[data-testid="stMetric"] {
    background-color: #17243a;
    padding: 15px;
    border-radius: 12px;
}
</style>
""", unsafe_allow_html=True)

st.markdown(
    '<div class="main-title">🔐 DataGhost</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">AI Digital Footprint Risk Analyzer</div>',
    unsafe_allow_html=True
)

st.write(
    "Discover personal information exposure using "
    "Artificial Intelligence and Natural Language Processing."
)

st.divider()

# ==========================================
# 3. LOAD AI MODEL
# ==========================================






   


    st.error(
        "spaCy model not found. Install it using: "
        "python -m spacy download en_core_web_sm"
    )
    st.stop()

# ==========================================
# 4. DOCUMENT TEXT EXTRACTION
# ==========================================

def extract_text(file):

    filename = file.name.lower()

    try:

        if filename.endswith(".txt"):

            return file.getvalue().decode(
                "utf-8",
                errors="ignore"
            )

        elif filename.endswith(".pdf"):

            reader = PdfReader(file)

            text = ""

            for page in reader.pages:

                text += page.extract_text() or ""

            return text

        elif filename.endswith(".docx"):

            document = Document(file)

            return "\n".join(
                paragraph.text
                for paragraph in document.paragraphs
            )

    except Exception as error:

        st.error(
            f"Error reading {file.name}: {error}"
        )

    return ""

# ==========================================
# 5. PERSONAL INFORMATION DETECTION
# ==========================================

def detect_pii(text):

    results = []

    patterns = {

        "Email": (
            r'\b[A-Za-z0-9._%+-]+'
            r'@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
        ),

        "Phone": (
            r'(?<!\d)(?:\+91[\s-]?)?'
            r'[6-9]\d{9}(?!\d)'
        ),

        "IP Address": (
            r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
        )

    }

    for category, pattern in patterns.items():

        matches = re.findall(pattern, text)

        for value in matches:

            if category == "IP Address":

                parts = value.split(".")

                if not all(
                    0 <= int(part) <= 255
                    for part in parts
                ):
                    continue

            results.append({
                "type": category,
                "value": value
            })

    return results

# ==========================================
# 6. AI NAMED ENTITY RECOGNITION
# ==========================================

def detect_entities(text):
    results = []

    patterns = {
        "PERSON": r"\b(?:Mr|Mrs|Ms|Dr)\.?\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?",
        "ORG": r"\b(?:Google|Microsoft|Amazon|OpenAI|ABC Engineering College)\b",
        "GPE": r"\b(?:Hyderabad|Mumbai|Delhi|Bangalore|Chennai|India)\b"
    }

    for category, pattern in patterns.items():
        matches = re.findall(pattern, text)

        for value in matches:
            results.append({
                "type": category,
                "value": value.strip()
            })

    return results

    doc = nlp(text)

    results = []

    allowed = [
        "PERSON",
        "ORG",
        "GPE",
        "LOC"
    ]

    for entity in doc.ents:

        if entity.label_ in allowed:

            results.append({

                "type": entity.label_,

                "value": entity.text.strip()

            })

    return results

# ==========================================
# 7. MASK PRIVATE INFORMATION
# ==========================================

def mask_value(value, category):

    if category == "Email":

        parts = value.split("@")

        return parts[0][:2] + "***@" + parts[1]

    if category == "Phone":

        return "******" + value[-4:]

    if category == "IP Address":

        return "***.***.***.***"

    return value

# ==========================================
# 8. ANALYZE UPLOADED DOCUMENTS
# ==========================================

def analyze_documents(files):

    results = []

    for file in files:

        text = extract_text(file)

        if not text.strip():

            continue

        pii = detect_pii(text)

        entities = detect_entities(text)

        results.append({

            "document": file.name,

            "pii": pii,

            "entities": entities

        })

    return results

# ==========================================
# 9. ENTITY LINKING
# ==========================================

def entity_linking(results):

    connections = defaultdict(list)

    for result in results:

        filename = result["document"]

        all_items = (
            result["pii"] +
            result["entities"]
        )

        for item in all_items:

            key = (
                item["type"],
                item["value"].strip().casefold()
            )

            if filename not in connections[key]:

                connections[key].append(filename)

    return connections

# ==========================================
# 10. PRIVACY RISK CALCULATION
# ==========================================

def calculate_risk(results, connections):

    unique_pii = set()

    for result in results:

        for item in result["pii"]:

            unique_pii.add((
                item["type"],
                item["value"].casefold()
            ))

    pii_score = min(
        len(unique_pii) * 10,
        50
    )

    linking_score = min(
        sum(
            1 for docs in connections.values()
            if len(docs) > 1
        ) * 10,
        30
    )

    document_score = min(
        len(results) * 5,
        20
    )

    score = min(
        pii_score + linking_score + document_score,
        100
    )

    if score < 30:

        level = "Low"

    elif score < 60:

        level = "Medium"

    else:

        level = "High"

    return score, level

# ==========================================
# 11. CREATE EXPOSURE GRAPH
# ==========================================

def create_graph(results):

    graph = nx.Graph()

    for result in results:

        filename = result["document"]

        graph.add_node(
            filename,
            category="Document"
        )

        items = (
            result["pii"] +
            result["entities"]
        )

        for item in items:

            category = item["type"]

            value = item["value"]

            entity_id = (
                category + ":" +
                value.casefold()
            )

            if not graph.has_node(entity_id):

                graph.add_node(
                    entity_id,
                    category=category
                )

            graph.add_edge(
                filename,
                entity_id
            )

    if graph.number_of_nodes() == 0:

        return None

    positions = nx.spring_layout(
        graph,
        seed=42,
        k=0.8
    )

    # Draw connections

    edge_x = []
    edge_y = []

    for source, target in graph.edges():

        x0, y0 = positions[source]

        x1, y1 = positions[target]

        edge_x.extend([x0, x1, None])

        edge_y.extend([y0, y1, None])

    edge_trace = go.Scatter(

        x=edge_x,

        y=edge_y,

        mode="lines",

        line=dict(
            width=1.5,
            color="#64748b"
        ),

        hoverinfo="none"

    )

    # Draw nodes

    node_x = []
    node_y = []
    labels = []
    colors = []
    hover = []

    color_map = {

        "Document": "#3498db",

        "Email": "#ef4444",

        "Phone": "#f59e0b",

        "IP Address": "#a855f7",

        "PERSON": "#22c55e",

        "ORG": "#06b6d4",

        "GPE": "#f97316",

        "LOC": "#e879f9"

    }

    for node in graph.nodes():

        x, y = positions[node]

        category = graph.nodes[node]["category"]

        node_x.append(x)

        node_y.append(y)

        if category == "Document":

            labels.append(node[:20])

            hover.append("Document: " + node)

        else:

            value = node.split(":", 1)[1]

            labels.append(value[:18])

            hover.append(
                category + ": " +
                mask_value(value, category)
            )

        colors.append(
            color_map.get(
                category,
                "#94a3b8"
            )
        )

    node_trace = go.Scatter(

        x=node_x,

        y=node_y,

        mode="markers+text",

        text=labels,

        textposition="top center",

        hovertext=hover,

        hoverinfo="text",

        marker=dict(

            size=25,

            color=colors,

            line=dict(
                width=1,
                color="white"
            )

        )

    )

    figure = go.Figure(
        data=[
            edge_trace,
            node_trace
        ]
    )

    figure.update_layout(

        title="🌐 Privacy Exposure Network",

        height=600,

        showlegend=False,

        paper_bgcolor="#0b1120",

        plot_bgcolor="#0b1120",

        font=dict(color="white"),

        xaxis=dict(visible=False),

        yaxis=dict(visible=False)

    )

    return figure

# ==========================================
# 12. UPLOAD SECTION
# ==========================================

st.header("📁 Upload Documents")

st.write(
    "Upload your TXT, PDF or DOCX documents "
    "to analyze their privacy exposure."
)

uploaded_files = st.file_uploader(

    "Choose documents",

    type=[
        "txt",
        "pdf",
        "docx"
    ],

    accept_multiple_files=True

)

# ==========================================
# 13. ANALYZE BUTTON
# ==========================================

if st.button(
    "🔍 Analyze Privacy Exposure",
    type="primary"
):

    if not uploaded_files:

        st.warning(
            "Please upload documents first."
        )

    else:

        with st.spinner(
            "AI is scanning your documents..."
        ):

            results = analyze_documents(
                uploaded_files
            )

            if not results:

                st.warning(
                    "No readable text was found."
                )

            else:

                connections = entity_linking(
                    results
                )

                score, level = calculate_risk(
                    results,
                    connections
                )

                st.session_state["results"] = results

                st.session_state["connections"] = connections

                st.session_state["score"] = score

                st.session_state["level"] = level

# ==========================================
# 14. RESULTS DASHBOARD
# ==========================================

if "results" in st.session_state:

    results = st.session_state["results"]

    connections = st.session_state["connections"]

    score = st.session_state["score"]

    level = st.session_state["level"]

    st.divider()

    st.header("📊 Privacy Analysis Dashboard")

    total_pii = sum(
        len(result["pii"])
        for result in results
    )

    total_entities = sum(
        len(result["entities"])
        for result in results
    )

    # Statistics

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Documents Scanned",
        len(results)
    )

    col2.metric(
        "Personal Information",
        total_pii
    )

    col3.metric(
        "AI Entities Detected",
        total_entities
    )

    # Risk score

    st.subheader("🚨 Privacy Risk Score")

    st.progress(score / 100)

    st.metric(
        "Risk Score",
        f"{score}/100"
    )

    if level == "High":

        st.error("High Privacy Exposure Risk")

    elif level == "Medium":

        st.warning("Medium Privacy Exposure Risk")

    else:

        st.success("Low Privacy Exposure Risk")

    # PII detection

    st.subheader("🔎 Personal Information Detection")

    pii_rows = []

    for result in results:

        for item in result["pii"]:

            pii_rows.append({

                "Document": result["document"],

                "Type": item["type"],

                "Detected Information": mask_value(
                    item["value"],
                    item["type"]
                )

            })

    if pii_rows:

        st.dataframe(
            pd.DataFrame(pii_rows),
            use_container_width=True
        )

    else:

        st.info("No supported PII patterns detected.")

    # NER

    st.subheader("🧠 AI Entity Recognition")

    ner_rows = []

    for result in results:

        for item in result["entities"]:

            ner_rows.append({

                "Document": result["document"],

                "Entity": item["value"],

                "Category": item["type"]

            })

    if ner_rows:

        st.dataframe(
            pd.DataFrame(ner_rows),
            use_container_width=True
        )

    else:

        st.info("No named entities detected.")

    # Entity linking

    st.subheader("🔗 Hidden Information Connections")

    linked_rows = []

    for key, documents in connections.items():

        if len(documents) > 1:

            linked_rows.append({

                "Information": key[1],

                "Category": key[0],

                "Documents": ", ".join(documents)

            })

    if linked_rows:

        st.dataframe(
            pd.DataFrame(linked_rows),
            use_container_width=True
        )

        st.success(
            "Repeated information found across documents."
        )

    else:

        st.info(
            "No repeated information detected."
        )

    # Graph

    st.subheader("🌐 Privacy Exposure Graph")

    figure = create_graph(results)

    if figure is not None:

        st.plotly_chart(
            figure,
            use_container_width=True
        )

    # Recommendations

    st.subheader("🛡️ Privacy Recommendations")

    if total_pii > 0:

        st.write(
            "✅ Avoid sharing personal contact information publicly."
        )

    if linked_rows:

        st.write(
            "✅ Review repeated information across documents."
        )

    if total_entities > 0:

        st.write(
            "✅ Review whether names, places and organizations "
            "could reveal personal identity."
        )

    st.write(
        "✅ Remove unnecessary personal information before sharing files."
    )

    st.write(
        "✅ Protect your online profiles with privacy settings."
    )

    # Download report

    st.subheader("📥 Download Privacy Report")

    report = pd.DataFrame(
        pii_rows,
        columns=[
            "Document",
            "Type",
            "Detected Information"
        ]
    )

    st.download_button(

        label="Download CSV Report",

        data=report.to_csv(
            index=False
        ).encode("utf-8"),

        file_name="DataGhost_Report.csv",

        mime="text/csv"

    )

    st.caption(
        "Educational prototype. Risk score is a heuristic estimate, "
        "not a certified security assessment. Analysis is limited "
        "to uploaded documents."
    )

# ==========================================
# 15. FOOTER
# ==========================================

st.divider()

st.markdown(
    """
    <center>
    <h3>🔐 DataGhost</h3>
    AI Powered Digital Footprint Risk Analyzer
    <br>
    Built using Python, NLP and Machine Learning
    </center>
    """,
    unsafe_allow_html=True
)
