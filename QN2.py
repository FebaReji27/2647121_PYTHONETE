import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
st.set_page_config(page_title="Student Performance Dashboard", layout="wide")
st.title("Student Performance Interactive Dashboard")
@st.cache_data
def load_data():
    df = pd.read_csv("StudentPerformanceFactors - StudentPerformanceFactors.csv")
    def categorize_score(score):
        if score >= 80:
            return "Excellent (80+)"
        elif score >= 70:
            return "Good (70-79)"
        elif score >= 60:
            return "Average (60-69)"
        else:
            return "Needs Improvement (<60)"
            
    df["Performance_Category"] = df["Exam_Score"].apply(categorize_score)
    return df

df = load_data()
st.sidebar.header("Filter Student Records")

gender_filter = st.sidebar.multiselect(
    "Gender",
    options=df["Gender"].dropna().unique(),
    default=df["Gender"].dropna().unique()
)

parental_filter = st.sidebar.multiselect(
    "Parental Involvement",
    options=df["Parental_Involvement"].dropna().unique(),
    default=df["Parental_Involvement"].dropna().unique()
)

resources_filter = st.sidebar.multiselect(
    "Access to Resources",
    options=df["Access_to_Resources"].dropna().unique(),
    default=df["Access_to_Resources"].dropna().unique()
)

motivation_filter = st.sidebar.multiselect(
    "Motivation Level",
    options=df["Motivation_Level"].dropna().unique(),
    default=df["Motivation_Level"].dropna().unique()
)
filtered_df = df[
    (df["Gender"].isin(gender_filter)) &
    (df["Parental_Involvement"].isin(parental_filter)) &
    (df["Access_to_Resources"].isin(resources_filter)) &
    (df["Motivation_Level"].isin(motivation_filter))
]

if filtered_df.empty:
    st.warning("No records match the selected filters. Please adjust your sidebar selections.")
    st.stop()
st.subheader("Overall Student Statistics")
col1, col2, col3 = st.columns(3)

avg_score = filtered_df["Exam_Score"].mean()
avg_attendance = filtered_df["Attendance"].mean()
avg_hours = filtered_df["Hours_Studied"].mean()

col1.metric("Average Exam Score", f"{avg_score:.2f}")
col2.metric("Average Attendance", f"{avg_attendance:.2f}%")
col3.metric("Average Study Hours", f"{avg_hours:.2f} hrs")

st.markdown("---")
st.subheader("Visualizations")
row1_col1, row1_col2 = st.columns(2)
row2_col1, row2_col2 = st.columns(2)
with row1_col1:
    fig1, ax1 = plt.subplots(figsize=(6, 4))
    gender_avg = filtered_df.groupby("Gender")["Exam_Score"].mean()
    ax1.bar(gender_avg.index, gender_avg.values, color=["#4C72B0", "#DD8452"])
    ax1.set_title("Average Exam Score by Gender")
    ax1.set_xlabel("Gender")
    ax1.set_ylabel("Average Exam Score")
    ax1.set_ylim(0, 100)
    for i, v in enumerate(gender_avg.values):
        ax1.text(i, v + 1.5, f"{v:.1f}", ha="center", fontweight="bold")
    st.pyplot(fig1)
#2.Pie chart
with row1_col2:
    fig2, ax2 = plt.subplots(figsize=(6, 4))
    perf_counts = filtered_df["Performance_Category"].value_counts()
    total = perf_counts.sum()
    def custom_autopct(pct):
        return f"{pct:.1f}%" if pct >= 3 else ""

    wedges, texts, autotexts = ax2.pie(
        perf_counts.values,
        autopct=custom_autopct,
        startangle=140,
        pctdistance=0.75,
        colors=["#55A868", "#4C72B0", "#CCB974", "#C44E52"]
    )
    legend_labels = [
        f"{cat} ({count / total * 100:.1f}%)"
        for cat, count in zip(perf_counts.index, perf_counts.values)
    ]

    ax2.legend(
        wedges,
        legend_labels,
        title="Performance Category",
        loc="center left",
        bbox_to_anchor=(1, 0.5)
    )

    ax2.set_title("Distribution Across Performance Categories")
    plt.tight_layout()
    st.pyplot(fig2)

# 3. Histogram
with row2_col1:
    fig3, ax3 = plt.subplots(figsize=(6, 4))
    ax3.hist(filtered_df["Exam_Score"], bins=15, color="#4C72B0", edgecolor="black", alpha=0.8)
    ax3.set_title("Distribution of Student Examination Scores")
    ax3.set_xlabel("Exam Score")
    ax3.set_ylabel("Number of Students")
    st.pyplot(fig3)

# 4. Scatter Plot
with row2_col2:
    fig4, ax4 = plt.subplots(figsize=(6, 4))
    ax4.scatter(filtered_df["Hours_Studied"], filtered_df["Exam_Score"], alpha=0.5, color="#8172B3")
    ax4.set_title("Hours Studied vs. Exam Score")
    ax4.set_xlabel("Hours Studied")
    ax4.set_ylabel("Exam Score")
    st.pyplot(fig4)

st.markdown("---")

#4.Comparative Summary Table ---
st.subheader("Comparative Summary: Average Exam Score by Parental Involvement")
summary_table = (
    filtered_df.groupby("Parental_Involvement", as_index=False)["Exam_Score"]
    .agg(Student_Count="count", Average_Exam_Score="mean")
    .sort_values(by="Average_Exam_Score", ascending=False)
)
summary_table["Average_Exam_Score"] = summary_table["Average_Exam_Score"].round(2)
st.dataframe(summary_table, use_container_width=True, hide_index=True)

st.markdown("---")
st.subheader("Export Filtered Data")
csv_data = filtered_df.drop(columns=["Performance_Category"]).to_csv(index=False).encode("utf-8")

st.download_button(
    label="Download Filtered Student Records (CSV)",
    data=csv_data,
    file_name="filtered_student_performance.csv",
    mime="text/csv"
)
