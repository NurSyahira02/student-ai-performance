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
st.title("🎓 AI Usage & Academic Performance")
st.caption(
    "Analyzing AI tool usage, procrastination, GPA, and program-level benchmarks across 520 university students."
)

# --- Sidebar Filters ---
st.sidebar.header("Filter Data")
st.sidebar.caption("Leave filters empty to view the full dataset.")

programs = sorted(df["academic_program"].dropna().astype(str).unique())
selected_programs = st.sidebar.multiselect(
    "Academic Program", options=programs, default=[], placeholder="All programs"
)

genders = sorted(df["gender"].dropna().astype(str).unique())
selected_gender = st.sidebar.radio(
    "Gender",
    options=["All"] + genders,
    horizontal=True
)

tiers = ["Low", "Moderate", "High"]
selected_tiers = st.sidebar.multiselect(
    "Pass Rate Tier", options=tiers, default=[], placeholder="All tiers"
)

# Apply filters (empty selection = show all)
filtered_df = df.copy()
if selected_programs:
    filtered_df = filtered_df[filtered_df["academic_program"].isin(selected_programs)]
if selected_gender != "All":
    filtered_df = filtered_df[filtered_df["gender"] == selected_gender]
if selected_tiers:
    filtered_df = filtered_df[filtered_df["pass_rate_tier"].isin(selected_tiers)]

st.sidebar.markdown("---")
st.sidebar.caption(f"Showing **{len(filtered_df)}** of **{len(df)}** students.")

# --- Tabs Layout ---
tab1, tab2, tab3 = st.tabs([
    "📊 Overview & KPIs",
    "🧠 Student Behavior & GPA",
    "🏛️ Institutional Benchmarks"
])

with tab1:
    st.subheader("Overview & Key Performance Indicators")
    st.caption("High-level summary of the filtered student cohort and program representation.")

    # Guard in case user unchecks all filters
    if filtered_df.empty:
        st.warning("No data matches the current filters. Please select at least one option in the sidebar.")
    else:
       # --- KPI Cards ---
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric(
                "Total Students",
                f"{len(filtered_df):,}",
                help="Total number of students currently shown based on the selected sidebar filters.",
                border=True
            )
        with col2:
            st.metric(
                "Average GPA",
                f"{filtered_df['cumulative_gpa_papa'].mean():.2f}",
                help="Mean cumulative GPA (on a 4.00 scale) across the filtered student cohort.",
                border=True
            )
        with col3:
            st.metric(
                "Avg AI Tools Used",
                f"{filtered_df['n_ai_tools'].mean():.1f}",
                help="Average number of distinct AI tools reported by students for academic work.",
                border=True
            )
        with col4:
            st.metric(
                "Avg Credit Pass Rate",
                f"{filtered_df['credit_pass_rate'].mean():.1f}%",
                help="Mean program-level credit pass rate (%) associated with the filtered students.",
                border=True
            )

        st.markdown("---")

        # --- Charts Row ---
        chart_col1, chart_col2 = st.columns([2, 1])

        with chart_col1:
            prog_gender = (
                filtered_df.groupby(["academic_program", "gender"])
                .size()
                .reset_index(name="student_count")
            )

            # Calculate totals so bars stay sorted largest-to-smallest
            prog_order = (
                prog_gender.groupby("academic_program")["student_count"]
                .sum()
                .sort_values(ascending=True)
                .index.tolist()
            )

            fig_prog = px.bar(
                prog_gender,
                x="student_count",
                y="academic_program",
                color="gender",
                orientation="h",
                barmode="stack",
                title="Student Count by Academic Program & Gender",
                labels={
                    "student_count": "Number of Students",
                    "academic_program": "Academic Program",
                    "gender": "Gender"
                },
                category_orders={"academic_program": prog_order},
                color_discrete_map={
                    "Male": "#1E88E5",
                    "Female": "#E91E63"
                }
            )
            fig_prog.update_layout(
                height=420,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                )
            )
            st.plotly_chart(fig_prog, use_container_width=True)

        with chart_col2:
            tier_summary = (
                filtered_df.groupby("pass_rate_tier", as_index=False)
                .agg(
                    student_count=("cumulative_gpa_papa", "count"),
                    male_count=("gender", lambda s: (s == "Male").sum()),
                    female_count=("gender", lambda s: (s == "Female").sum()),
                    avg_gpa=("cumulative_gpa_papa", "mean"),
                    avg_pass_rate=("credit_pass_rate", "mean"),
                    avg_ai_tools=("n_ai_tools", "mean")
                )
            )
            # Keep logical order: High -> Moderate -> Low
            tier_summary["pass_rate_tier"] = pd.Categorical(
                tier_summary["pass_rate_tier"],
                categories=["High", "Moderate", "Low"],
                ordered=True
            )
            tier_summary = tier_summary.sort_values("pass_rate_tier")

            fig_tier = px.pie(
                tier_summary,
                names="pass_rate_tier",
                values="student_count",
                title="Students by Pass Rate Tier",
                hole=0.45,
                color="pass_rate_tier",
                color_discrete_map={
                    "High": "#2E7D32",
                    "Moderate": "#F9A825",
                    "Low": "#C62828"
                },
                custom_data=[
                    "avg_gpa",
                    "avg_pass_rate",
                    "avg_ai_tools",
                    "female_count",
                    "male_count"
                ]
            )
            fig_tier.update_traces(
                textposition="inside",
                textinfo="percent+label",
                hovertemplate=(
                    "<b>%{label} Pass Rate Tier</b><br>"
                    "Students: %{value} (%{percent})<br>"
                    "Female: %{customdata[0][3]} | Male: %{customdata[0][4]}<br>"
                    "Avg GPA: %{customdata[0][0]:.2f}<br>"
                    "Avg Credit Pass Rate: %{customdata[0][1]:.1f}%<br>"
                    "Avg AI Tools Used: %{customdata[0][2]:.1f}"
                    "<extra></extra>"
                )
            )
            fig_tier.update_layout(showlegend=False, height=420)
            st.plotly_chart(fig_tier, use_container_width=True)
            
# --- Dynamic Key Insight ---
        top_prog = filtered_df["academic_program"].value_counts().idxmax()
        top_prog_count = filtered_df["academic_program"].value_counts().max()
        top_tier = filtered_df["pass_rate_tier"].value_counts().idxmax()
        top_tier_pct = (
            filtered_df["pass_rate_tier"].value_counts().max() / len(filtered_df) * 100
        )

        overall_gpa = df["cumulative_gpa_papa"].mean()
        curr_gpa = filtered_df["cumulative_gpa_papa"].mean()
        gpa_diff = curr_gpa - overall_gpa

        if abs(gpa_diff) < 0.01:
            gpa_cmp = "on par with the overall average"
        elif gpa_diff > 0:
            gpa_cmp = f"**{gpa_diff:.2f} above** the overall average ({overall_gpa:.2f})"
        else:
            gpa_cmp = f"**{abs(gpa_diff):.2f} below** the overall average ({overall_gpa:.2f})"

        # Gender split
        gender_counts = filtered_df["gender"].value_counts()
        male_pct = gender_counts.get("Male", 0) / len(filtered_df) * 100
        female_pct = gender_counts.get("Female", 0) / len(filtered_df) * 100

        # Smart program phrasing (avoids awkward repetition when 1 program is selected)
        unique_progs = filtered_df["academic_program"].nunique()
        if unique_progs == 1:
            only_prog = filtered_df["academic_program"].iloc[0]
            prog_sentence = f"Focusing solely on **{only_prog}** (**{len(filtered_df):,}** students: {female_pct:.0f}% Female, {male_pct:.0f}% Male)."
        else:
            top_prog = filtered_df["academic_program"].value_counts().idxmax()
            top_prog_count = filtered_df["academic_program"].value_counts().max()
            prog_sentence = (
                f"Across **{len(filtered_df):,}** students ({female_pct:.0f}% Female, {male_pct:.0f}% Male), "
                f"**{top_prog}** has the largest representation ({top_prog_count} students)."
            )

        # Tier summary
        top_tier = filtered_df["pass_rate_tier"].value_counts().idxmax()
        top_tier_pct = (
            filtered_df["pass_rate_tier"].value_counts().max() / len(filtered_df) * 100
        )

        st.info(
            f"**Key Insight:** {prog_sentence} "
            f"The cohort holds an average GPA of **{curr_gpa:.2f}** ({gpa_cmp}) and uses "
            f"**{filtered_df['n_ai_tools'].mean():.1f}** AI tools per student. "
            f"Most students (**{top_tier_pct:.1f}%**) fall into the **{top_tier}** pass-rate tier."
        )
        
        # --- Hidden Raw Data Preview (per lecturer feedback) ---
        with st.expander("View Filtered Dataset"):
            st.dataframe(filtered_df, use_container_width=True)

with tab2:
    st.subheader("AI Usage, Procrastination & GPA")
    st.caption("Explore how student AI adoption and procrastination habits relate to individual academic performance.")

    if filtered_df.empty:
        st.warning("No data matches the current filters. Please select at least one option in the sidebar.")
    else:
        freq_order = ["Never", "Rarely", "Occasionally", "Almost always", "Always"]
        overall_avg_gpa = filtered_df["cumulative_gpa_papa"].mean()

        # --- Top Row: Jittered Strip Plot & Ordered AI Frequency Bar Chart ---
        col_left, col_right = st.columns(2)

        with col_left:
            score_tier_summary = (
                filtered_df.groupby(["ai_use_score", "pass_rate_tier"], as_index=False)
                .agg(
                    student_count=("cumulative_gpa_papa", "count"),
                    male_count=("gender", lambda s: (s == "Male").sum()),
                    female_count=("gender", lambda s: (s == "Female").sum()),
                    avg_gpa=("cumulative_gpa_papa", "mean"),
                    avg_tools=("n_ai_tools", "mean")
                )
            )

            fig_bubble = px.scatter(
                score_tier_summary,
                x="ai_use_score",
                y="avg_gpa",
                size="student_count",
                size_max=45,
                color="pass_rate_tier",
                title="Avg GPA by AI Usage Score & Pass Rate Tier (Size = Students)",
                labels={
                    "ai_use_score": "AI Usage Score (0–4)",
                    "avg_gpa": "Average GPA",
                    "pass_rate_tier": "Pass Rate Tier",
                    "student_count": "Students"
                },
                color_discrete_map={
                    "High": "#2E7D32",
                    "Moderate": "#F9A825",
                    "Low": "#C62828"
                },
                custom_data=[
                    "student_count",
                    "female_count",
                    "male_count",
                    "avg_tools",
                    "pass_rate_tier"
                ]
            )
            fig_bubble.update_traces(
                marker=dict(opacity=0.85, line=dict(width=1, color="white")),
                hovertemplate=(
                    "<b>AI Usage Score %{x} — %{customdata[4]} Tier</b><br>"
                    "Students: %{customdata[0]} (Female: %{customdata[1]} | Male: %{customdata[2]})<br>"
                    "Average GPA: %{y:.2f}<br>"
                    "Avg AI Tools Used: %{customdata[3]:.1f}"
                    "<extra></extra>"
                )
            )
            fig_bubble.update_layout(
                xaxis=dict(tickmode="linear", tick0=0, dtick=1),
                yaxis=dict(range=[3.4, 4.35]),
                height=420,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            st.plotly_chart(fig_bubble, use_container_width=True)

        with col_right:
            ai_freq_summary = (
                filtered_df.groupby("ai_use_frequency_for_study", as_index=False)
                .agg(
                    avg_gpa=("cumulative_gpa_papa", "mean"),
                    student_count=("cumulative_gpa_papa", "count"),
                    avg_tools=("n_ai_tools", "mean")
                )
            )
            ai_freq_summary["ai_use_frequency_for_study"] = pd.Categorical(
                ai_freq_summary["ai_use_frequency_for_study"],
                categories=freq_order,
                ordered=True
            )
            ai_freq_summary = ai_freq_summary.sort_values("ai_use_frequency_for_study")

            fig_ai_bar = px.bar(
                ai_freq_summary,
                x="ai_use_frequency_for_study",
                y="avg_gpa",
                text_auto=".2f",
                title="Average GPA by AI Study Frequency",
                labels={
                    "ai_use_frequency_for_study": "AI Use Frequency for Study",
                    "avg_gpa": "Average GPA"
                },
                custom_data=["student_count", "avg_tools"]
            )
            fig_ai_bar.update_traces(
                marker_color="#42A5F5",
                textposition="inside",
                textfont_color="white",
                hovertemplate=(
                    "<b>%{x}</b><br>"
                    "Average GPA: %{y:.2f}<br>"
                    "Students: %{customdata[0]}<br>"
                    "Avg AI Tools Used: %{customdata[1]:.1f}"
                    "<extra></extra>"
                )
            )
            fig_ai_bar.add_hline(
                y=overall_avg_gpa,
                line_dash="dash",
                line_color="#78909C",
                annotation_text=f"Cohort Avg: {overall_avg_gpa:.2f}",
                annotation_position="top left"
            )
            fig_ai_bar.update_layout(
                yaxis=dict(range=[3.5, 4.15]),
                height=420
            )
            st.plotly_chart(fig_ai_bar, use_container_width=True)

        st.markdown("---")

        # --- Bottom Row: Procrastination Frequency vs Average GPA (Ordered Bar) ---
        proc_summary = (
            filtered_df.groupby("procrastination_frequency", as_index=False)
            .agg(
                avg_gpa=("cumulative_gpa_papa", "mean"),
                student_count=("cumulative_gpa_papa", "count"),
                avg_ai_score=("ai_use_score", "mean")
            )
        )
        proc_summary["procrastination_frequency"] = pd.Categorical(
            proc_summary["procrastination_frequency"],
            categories=freq_order,
            ordered=True
        )
        proc_summary = proc_summary.sort_values("procrastination_frequency")

        fig_proc = px.bar(
            proc_summary,
            x="procrastination_frequency",
            y="avg_gpa",
            text_auto=".2f",
            title="Average GPA by Procrastination Frequency (Zoomed: 3.5–4.15)",
            labels={
                "procrastination_frequency": "Procrastination Frequency",
                "avg_gpa": "Average GPA"
            },
            custom_data=["student_count", "avg_ai_score"]
        )
        fig_proc.update_traces(
            marker_color="#FFA726",
            textposition="outside",
            hovertemplate=(
                "<b>%{x}</b><br>"
                "Average GPA: %{y:.2f}<br>"
                "Students: %{customdata[0]}<br>"
                "Avg AI Usage Score: %{customdata[1]:.2f}"
                "<extra></extra>"
            )
        )
        fig_proc.add_hline(
            y=overall_avg_gpa,
            line_dash="dash",
            line_color="#78909C",
            annotation_text=f"Cohort Avg: {overall_avg_gpa:.2f}",
            annotation_position="top left"
        )
        fig_proc.update_layout(
            yaxis=dict(range=[3.5, 4.15]),
            height=360
        )
        st.plotly_chart(fig_proc, use_container_width=True)

        # --- Dynamic Interpretive Key Insight for Tab 2 ---
        corr_ai_gpa = filtered_df["ai_use_score"].corr(filtered_df["cumulative_gpa_papa"])
        if pd.isna(corr_ai_gpa):
            corr_desc = "insufficient data to measure"
        elif abs(corr_ai_gpa) < 0.2:
            corr_desc = f"**virtually no linear link** (r = {corr_ai_gpa:.2f})"
        elif abs(corr_ai_gpa) < 0.5:
            direction = "positive" if corr_ai_gpa > 0 else "negative"
            corr_desc = f"a **weak-to-moderate {direction} link** (r = {corr_ai_gpa:.2f})"
        else:
            direction = "positive" if corr_ai_gpa > 0 else "negative"
            corr_desc = f"a **strong {direction} link** (r = {corr_ai_gpa:.2f})"

        best_ai = ai_freq_summary.loc[ai_freq_summary["avg_gpa"].idxmax()]
        worst_ai = ai_freq_summary.loc[ai_freq_summary["avg_gpa"].idxmin()]
        ai_gap = best_ai["avg_gpa"] - worst_ai["avg_gpa"]

        best_proc = proc_summary.loc[proc_summary["avg_gpa"].idxmax()]
        worst_proc = proc_summary.loc[proc_summary["avg_gpa"].idxmin()]

        st.info(
            f"**Key Takeaway:** Overall, AI usage score shows {corr_desc} with Cumulative GPA—meaning heavier AI use alone doesn't guarantee higher grades. "
            f"However, usage *pattern* matters: students who use AI **{best_ai['ai_use_frequency_for_study']}** lead with a **{best_ai['avg_gpa']:.2f}** average GPA, "
            f"**+{ai_gap:.2f}** higher than **{worst_ai['ai_use_frequency_for_study']}** ({worst_ai['avg_gpa']:.2f}). "
            f"Surprisingly, procrastination doesn't heavily penalize grades here—**{best_proc['procrastination_frequency']}** procrastinators average **{best_proc['avg_gpa']:.2f}**, "
            f"compared to **{worst_proc['avg_gpa']:.2f}** for **{worst_proc['procrastination_frequency']}**."
        )

with tab3:
    st.subheader("Institutional Benchmarks & Correlations")
    st.caption("Compare program-level pass and evaluation rates, and inspect correlations across numeric variables.")

    if filtered_df.empty:
        st.warning("No data matches the current filters. Please select at least one option in the sidebar.")
    else:
        col_left, col_right = st.columns(2)

        # --- Left Chart: Program Benchmarks (Pass Rate vs Evaluation Rate) ---
        with col_left:
            prog_summary = (
                filtered_df.groupby(["academic_program", "pass_rate_tier"], as_index=False)
                .agg(
                    avg_gpa=("cumulative_gpa_papa", "mean"),
                    credit_pass_rate=("credit_pass_rate", "mean"),
                    evaluation_rate=("evaluation_rate", "mean"),
                    student_count=("cumulative_gpa_papa", "count")
                )
            )

            fig_bench = px.scatter(
                prog_summary,
                x="evaluation_rate",
                y="credit_pass_rate",
                size="student_count",
                color="pass_rate_tier",
                hover_name="academic_program",
                hover_data={"avg_gpa": ":.2f", "student_count": True, "pass_rate_tier": True},
                title="Credit Pass Rate vs. Evaluation Rate by Program",
                labels={
                    "evaluation_rate": "Evaluation Rate (%)",
                    "credit_pass_rate": "Credit Pass Rate (%)",
                    "pass_rate_tier": "Pass Rate Tier",
                    "student_count": "Students"
                },
                color_discrete_map={
                    "High": "#2E7D32",
                    "Moderate": "#F9A825",
                    "Low": "#C62828"
                }
            )
            fig_bench.update_layout(height=420)
            st.plotly_chart(fig_bench, use_container_width=True)

        # --- Right Chart: Correlation Heatmap ---
        with col_right:
            num_cols = [
                "n_ai_tools",
                "ai_use_score",
                "procrastination_score",
                "cumulative_gpa_papa",
                "credit_pass_rate",
                "evaluation_rate"
            ]
            corr_matrix = filtered_df[num_cols].corr().round(2)

            fig_corr = px.imshow(
                corr_matrix,
                text_auto=True,
                color_continuous_scale="RdBu_r",
                zmin=-1,
                zmax=1,
                title="Correlation Matrix (Numeric Metrics)",
                aspect="auto"
            )
            fig_corr.update_layout(height=420)
            st.plotly_chart(fig_corr, use_container_width=True)

        st.markdown("---")

        # --- Bottom Row: Average GPA by Pass Rate Tier ---
        tier_gpa = (
            filtered_df.groupby("pass_rate_tier", as_index=False)["cumulative_gpa_papa"]
            .mean()
        )
        tier_gpa["pass_rate_tier"] = pd.Categorical(
            tier_gpa["pass_rate_tier"],
            categories=["Low", "Moderate", "High"],
            ordered=True
        )
        tier_gpa = tier_gpa.sort_values("pass_rate_tier")

        fig_tier_gpa = px.bar(
            tier_gpa,
            x="pass_rate_tier",
            y="cumulative_gpa_papa",
            color="pass_rate_tier",
            text_auto=".2f",
            title="Average Student GPA by Program Pass Rate Tier",
            labels={
                "pass_rate_tier": "Pass Rate Tier",
                "cumulative_gpa_papa": "Average GPA"
            },
            color_discrete_map={
                "High": "#2E7D32",
                "Moderate": "#F9A825",
                "Low": "#C62828"
            }
        )
        fig_tier_gpa.update_layout(showlegend=False, height=380)
        st.plotly_chart(fig_tier_gpa, use_container_width=True)
