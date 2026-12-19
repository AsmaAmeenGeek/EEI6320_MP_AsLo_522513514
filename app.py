import json
from pathlib import Path

import streamlit as st

from agents.student_diagnostic_agent import StudentDiagnosticAgent
from database.db_manager import DatabaseManager
from ui.styles import apply_styles
from ui.home import show_home
from ui.student_profile import show_student_profile
from ui.diagnostic_assessment import show_diagnostic_assessment
from ui.learning_pathway import show_learning_pathway
from ui.progress_dashboard import show_progress_dashboard


PROJECT_ROOT = Path(__file__).resolve().parent
db = DatabaseManager()

st.set_page_config(
    page_title="AsLo | Adaptive Smart Learning - Online",
    page_icon="logo.png",
    layout="wide"
)

apply_styles()

# loading the assessment questions once when the app starts
questions_file = PROJECT_ROOT / "data" / "assessment_questions.json"
with open(questions_file, "r", encoding="utf-8") as file:
    assessment_questions = json.load(file)

# keeping the diagnostic agent available during Streamlit reruns
if "diagnostic_agent" not in st.session_state:
    st.session_state["diagnostic_agent"] = StudentDiagnosticAgent()

# sidebare navigation
left, center, right = st.sidebar.columns([1, 2, 1])
with center:
    st.image("logo.png", width=80)

st.sidebar.markdown(
    """
    <div style="text-align:center; color:#E8D5C0; font-size:12px;
                letter-spacing:1.5px; padding:0 4px 18px;">
        YOUR ENGLISH LEARNING SPACE
        <hr style="border-color:#B88A65; margin-top:18px;">
    </div>
    """,
    unsafe_allow_html=True
)

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Home",
        "Student Profile",
        "Diagnostic Assessment",
        "My Learning Pathway",
        "Progress Dashboard"
    ]
)

st.sidebar.markdown(
    """
    <div style="padding-top:25px; color:#E8D5C0;
                font-size:11px; text-align:center;">
        Learn • Practise • Improve
    </div>
    """,
    unsafe_allow_html=True
)

st.divider()

# disply the selectd pg
if page == "Home":
    show_home()

elif page == "Student Profile":
    show_student_profile(db)

elif page == "Diagnostic Assessment":
    show_diagnostic_assessment(db, assessment_questions)

elif page == "My Learning Pathway":
    show_learning_pathway(db)

elif page == "Progress Dashboard":
    show_progress_dashboard(db)

st.divider()
st.caption(
    "AsLo – Adaptive Smart Learning Online | Intelligent Personalised English Language Learning"
)
