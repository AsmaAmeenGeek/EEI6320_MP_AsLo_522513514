import streamlit as st

def apply_styles():
    """Apply the AsLo colour theme and shared page styling."""

    st.markdown(
        """
        <style>
        .stApp {
            background: #FAF7F2;
            color: #38291F;
        }

        .block-container {
            max-width: 1200px;
            padding-top: 2rem;
            padding-bottom: 2rem;
        }

        h1, h2, h3, h4, h5 {
            color: #6F4933 !important;
        }

        [data-testid="stSidebar"] {
            background: #6F4933;
            border-right: 1px solid #B88A65;
        }

        [data-testid="stSidebar"] h1,
        [data-testid="stSidebar"] h2,
        [data-testid="stSidebar"] h3,
        [data-testid="stSidebar"] p,
        [data-testid="stSidebar"] label,
        [data-testid="stSidebar"] span {
            color: #FAF7F2 !important;
        }

        [data-testid="stSidebar"] [data-testid="stRadio"] label {
            color: #E8D5C0 !important;
            font-weight: 600;
        }

        [data-testid="stSidebar"] [role="radiogroup"] {
            gap: 8px;
        }

        [data-testid="stSidebar"] [role="radiogroup"] label {
            border-radius: 10px;
            padding: 10px 12px;
        }

        [data-testid="stSidebar"] [role="radiogroup"] label:hover {
            background: #8A6046;
        }

        [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
            background: #B88A65;
        }

        .stButton > button,
        .stFormSubmitButton > button {
            background: #6F4933 !important;
            color: #F5E6C8 !important;
            border: 1px solid #6F4933 !important;
            border-radius: 10px !important;
            padding: 10px 22px !important;
            font-weight: 700 !important;
        }

        .stButton > button:hover,
        .stFormSubmitButton > button:hover {
            background: #8A6046 !important;
            border-color: #8A6046 !important;
        }

        .stTextInput input,
        .stNumberInput input,
        .stTextArea textarea {
            background: white !important;
            color: #38291F !important;
            border: 1px solid #D6B99E !important;
            border-radius: 8px !important;
        }

        .stSelectbox div[data-baseweb="select"],
        .stMultiSelect div[data-baseweb="select"] {
            background: white !important;
            border-radius: 8px !important;
        }

        .stRadio label,
        .stCheckbox label {
            color: #38291F !important;
        }

        .stAlert {
            border-radius: 10px;
        }

        [data-testid="stMetric"] {
            background: #F1E5D8;
            border: 1px solid #E8D5C0;
            padding: 16px;
            border-radius: 12px;
        }

        [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 12px;
        }

        hr {
            border-color: #E8D5C0 !important;
        }

        .stProgress > div > div > div > div {
            background: #B88A65;
        }

        @media (max-width: 768px) {
            .block-container {
                padding-left: 1rem;
                padding-right: 1rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True
    )
