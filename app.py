import streamlit as st
import pandas as pd
import plotly.express as px

# --- Page Configuration ---
st.set_page_config(
    page_title="Student AI Usage & Academic Performance",
    page_icon="🎓",
    layout="wide"
)

# --- Load Data ---
@st.cache_data
def load_data():
    return pd.read_csv("syahira_dataset_final.csv")

df = load_data()

# --- Title & Intro ---
st.title("🎓 Student AI Usage, Study Habits & Academic Performance")
st.markdown(
    "Exploring the relationship between **AI tool usage**, **procrastination**, "
    "**individual GPA**, and **program-level institutional benchmarks** across 520 university students."
)

# --- Sidebar Filters ---
st.sidebar.header("Filter Data")

programs = sorted(df["academic_program"].unique())
selected_programs = st.sidebar.multiselect(
    "Academic Program", options=programs, default=programs
)

genders = sorted(df["gender"].unique())
selected_genders = st.sidebar.multiselect(
    "Gender", options=genders, default=genders
)

tiers = ["Low", "Moderate", "High"]
selected_tiers = st.sidebar.multiselect(
    "Pass Rate Tier", options=tiers, default=tiers
)

# Apply filters
filtered_df = df[
    (df["academic_program"].isin(selected_programs)) &
    (df["gender"].isin(selected_genders)) &
    (df["pass_rate_tier"].isin(selected_tiers))
]

st.sidebar.markdown("---")
st.sidebar.caption(f"Showing **{len(filtered_df)}** of **{len(df)}** students.")

# --- Tabs Layout ---
tab1, tab2, tab3 = st.tabs([
    "📊 Overview & KPIs",
    "🧠 Student Behavior & GPA",
    "🏛️ Institutional Benchmarks"
])

with tab1:
    st.subheader("Overview & Key Metrics")
    st.info("We will add your KPI cards and program distribution chart here in Step 3.")

with tab2:
    st.subheader("AI Usage, Procrastination & GPA")
    st.info("We will add your behavioral scatter/box plots here in Step 4.")

with tab3:
    st.subheader("Program Benchmarks & Correlations")
    st.info("We will add your correlation heatmap and tier charts here in Step 5.")
