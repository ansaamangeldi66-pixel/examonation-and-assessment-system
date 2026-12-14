
import streamlit as st
from textwrap import dedent


def apply_styles():
    st.markdown("""
    <style>

    :root {
        color-scheme: light;
    }

    .stApp {
        background-color: #F4F6FA;
        color: #172B4D;
    }

    [data-testid="stMain"] {
        background-color: #F4F6FA;
        color: #172B4D;
    }

    .block-container {
        max-width: 1600px;
        padding: 2.5rem 3rem 3rem;
    }

    h1, h2, h3, h4 {
        color: #142743 !important;
        letter-spacing: -0.5px;
    }

    h1 {
        font-size: 32px !important;
        font-weight: 700 !important;
    }

    h2 {
        font-size: 24px !important;
        font-weight: 600 !important;
    }

    h3 {
        font-size: 18px !important;
        font-weight: 600 !important;
    }

    [data-testid="stMain"] [data-testid="stMarkdownContainer"] p {
        color: #475569;
    }

    [data-testid="stCaptionContainer"] p {
        color: #64748B !important;
        font-size: 13px !important;
    }

    [data-testid="stSidebar"] {
        background-color: #142743;
        border-right: 1px solid #243B55;
    }

    [data-testid="stSidebar"] [data-testid="stSidebarContent"] {
        padding: 12px;
    }

    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {
        color: #E2E8F0 !important;
    }

    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {
        color: #94A3B8 !important;
    }

    .portal-brand {
        font-size: 10px;
        font-weight: 600;
        letter-spacing: 2.5px;
        color: #94A3B8;
        margin-bottom: 10px;
    }

    .portal-name {
        font-size: 23px;
        font-weight: 700;
        line-height: 1.35;
        color: #FFFFFF;
    }

    .portal-kicker {
        color: #64748B;
        font-size: 11px;
        font-weight: 600;
        letter-spacing: 1.5px;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    [data-testid="stSidebar"] [data-testid="stRadio"] {
        margin-top: 12px;
    }

    [data-testid="stSidebar"] [role="radiogroup"] {
        gap: 5px;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label {
        width: 100%;
        min-height: 44px;
        padding: 10px 14px;
        border-radius: 8px;
        border-left: 3px solid transparent;
        cursor: pointer;
        transition: background-color 0.15s;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label > div:first-child {
        position: absolute;
        opacity: 0;
        width: 1px;
        height: 1px;
        overflow: hidden;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:hover {
        background-color: #203A58;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) {
        background-color: #294768;
        border-left: 3px solid #60A5FA;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label:focus-within {
        outline: 2px solid #93C5FD;
    }

    [data-testid="stSidebar"] [role="radiogroup"] label p {
        font-size: 14px !important;
        font-weight: 500;
        white-space: pre-wrap;
    }

    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #E1E7EF;
        border-radius: 12px;
        padding: 22px;
        min-height: 115px;
        box-shadow: 0 2px 8px rgba(20, 39, 67, 0.04);
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] p {
        color: #64748B !important;
        font-size: 13px !important;
        font-weight: 500;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] > div {
        color: #142743 !important;
        font-size: 32px !important;
        font-weight: 700 !important;
    }

    [data-testid="stDataFrame"] {
        background-color: #FFFFFF;
        border: 1px solid #E1E7EF;
        border-radius: 10px;
        overflow: hidden;
    }

    [data-testid="stTable"] {
        background-color: #FFFFFF;
        border-radius: 10px;
    }

    [data-testid="stTable"] table {
        background-color: #FFFFFF;
        color: #172B4D;
    }

    [data-testid="stTable"] th {
        background-color: #F1F5F9;
        color: #475569;
        font-weight: 600;
    }

    [data-testid="stTable"] td {
        color: #172B4D;
        border-bottom: 1px solid #E2E8F0;
    }

    [data-testid="stVegaLiteChart"],
    [data-testid="stPlotlyChart"] {
        background-color: #FFFFFF;
        border: 1px solid #E1E7EF;
        border-radius: 12px;
        padding: 12px;
    }

    [data-testid="stVerticalBlockBorderWrapper"] {
        border-radius: 12px;
    }

    [data-testid="stForm"] {
        background-color: #FFFFFF;
        border: 1px solid #E1E7EF;
        border-radius: 12px;
        padding: 24px;
    }

    [data-testid="stMain"] [data-testid="stWidgetLabel"] p {
        color: #334155 !important;
        font-weight: 500;
        font-size: 13px !important;
    }

    .stTextInput input,
    .stTextArea textarea,
    .stNumberInput input {
        background-color: #FFFFFF !important;
        color: #172B4D !important;
        font-size: 14px;
    }

    [data-testid="stMain"] [data-baseweb="input"],
    [data-testid="stMain"] [data-baseweb="textarea"],
    [data-testid="stMain"] [data-baseweb="select"] > div {
        background-color: #FFFFFF;
        color: #172B4D;
        border-radius: 8px;
        border-color: #CBD5E1;
    }

    .stTextInput input::placeholder,
    .stTextArea textarea::placeholder {
        color: #94A3B8;
    }

    .stButton button,
    .stFormSubmitButton button {
        background-color: #24466B;
        color: #FFFFFF !important;
        border: 1px solid #24466B;
        border-radius: 8px;
        padding: 10px 22px;
        min-height: 42px;
        font-weight: 600;
        transition: background-color 0.15s;
    }

    .stButton button p,
    .stFormSubmitButton button p {
        color: #FFFFFF !important;
    }

    .stButton button:hover,
    .stFormSubmitButton button:hover {
        background-color: #142743;
        border-color: #142743;
        color: #FFFFFF !important;
    }

    [data-testid="stSidebar"] .stButton button {
        width: 100%;
        background-color: #203A58;
        border: 1px solid #405A78;
        border-radius: 8px;
    }

    [data-testid="stSidebar"] .stButton button:hover {
        background-color: #294768;
    }

    .stTabs [data-baseweb="tab-list"] {
        gap: 20px;
        border-bottom: 1px solid #E2E8F0;
    }

    .stTabs [data-baseweb="tab"] {
        color: #64748B;
        font-weight: 500;
        padding: 12px 8px;
    }

    .stTabs [aria-selected="true"] {
        color: #24466B !important;
        font-weight: 600;
    }

    .stTabs [data-baseweb="tab-highlight"] {
        background-color: #24466B;
    }

    hr {
        border-color: #E2E8F0 !important;
        margin-top: 24px !important;
        margin-bottom: 24px !important;
    }

    [data-testid="stSidebar"] hr {
        border-color: #40536D !important;
    }

    header[data-testid="stHeader"] {
        background-color: #F4F6FA;
    }

    .login-header {
        text-align: center;
        padding: 30px 0 20px;
    }

    .login-icon {
        font-size: 48px;
        margin-bottom: 14px;
    }

    .login-title {
        color: #142743;
        font-size: 28px;
        font-weight: 700;
    }

    .login-subtitle {
        color: #64748B;
        font-size: 14px;
        margin-top: 10px;
    }

    .login-footer {
        text-align: center;
        color: #94A3B8;
        font-size: 12px;
        padding-top: 20px;
    }

    .status-passed {
        background-color: #DCFCE7;
        color: #15803D;
        padding: 5px 12px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 600;
    }

    .status-failed {
        background-color: #FEE2E2;
        color: #B91C1C;
        padding: 5px 12px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 600;
    }

    .status-pending {
        background-color: #FEF3C7;
        color: #92400E;
        padding: 5px 12px;
        border-radius: 6px;
        font-size: 12px;
        font-weight: 600;
    }

    footer {
        visibility: hidden;
    }

    @media (max-width: 768px) {
        .block-container {
            padding: 1rem;
        }

        [data-testid="stMetric"] {
            padding: 16px;
        }

        h1 {
            font-size: 26px !important;
        }
    }

    </style>
    """, unsafe_allow_html=True)


def navigation(options, key):
    icons = {
        "Dashboard": "▦",
        "Students": "♙",
        "Courses": "▤",
        "Enrollments": "⊕",
        "Assessments": "▣",
        "Questions": "☷",
        "Attempts": "◷",
        "Grades": "✓",
        "My Courses": "▤",
        "My Assessments": "▣",
        "Take Assessment": "✎",
        "My Grades": "✓"
    }

    return st.sidebar.radio(
        "Navigation",
        options,
        format_func=lambda name: f"{icons.get(name, '')}    {name}",
        key=key,
        label_visibility="collapsed"
    )


def sidebar_brand():
    st.sidebar.markdown(
        dedent("""
        <div class="portal-brand">ACADEMIC PORTAL</div>
        <div class="portal-name">
            Examination<br>&amp; Assessment
        </div>
        """).strip(),
        unsafe_allow_html=True
    )
