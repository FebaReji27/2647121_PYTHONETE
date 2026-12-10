import sqlite3
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

st.set_page_config(page_title="Student Performance Dashboard & DB", layout="wide")
st.title("Student Performance Dashboard & SQLite Manager")

DB_NAME = "student_performance.db"
CSV_FILE = "StudentPerformanceFactors - StudentPerformanceFactors.csv"

def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

def init_db():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS student (
            StudentID INTEGER PRIMARY KEY AUTOINCREMENT,
            Gender TEXT,
            Age INTEGER,
            Hours_Studied REAL,
            Attendance REAL,
            Exam_Score REAL,
            Parental_Involvement TEXT,
            Access_to_Resources TEXT,
            Motivation_Level TEXT
        )
    """)
    cursor.execute("SELECT COUNT(*) FROM student")
    if cursor.fetchone()[0] == 0:
        df_csv = pd.read_csv(CSV_FILE)
        records = []
        for _, row in df_csv.iterrows():
            records.append((
                row.get("Gender", "Unknown"),
                int(row["Age"]) if "Age" in df_csv.columns and pd.notna(row["Age"]) else 18,
                float(row["Hours_Studied"]) if pd.notna(row["Hours_Studied"]) else 0.0,
                float(row["Attendance"]) if pd.notna(row["Attendance"]) else 0.0,
                float(row["Exam_Score"]) if pd.notna(row["Exam_Score"]) else 0.0,
                row.get("Parental_Involvement", "Medium"),
                row.get("Access_to_Resources", "Medium"),
                row.get("Motivation_Level", "Medium")
            ))
        cursor.executemany("""
            INSERT INTO student (
                Gender, Age, Hours_Studied, Attendance, Exam_Score,
                Parental_Involvement, Access_to_Resources, Motivation_Level
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, records)
        conn.commit()
    conn.close()

def fetch_all_students():
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM student", conn)
    conn.close()
    return df

def add_student(gender, age, hours, attendance, score, parental, resources, motivation):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO student (
            Gender, Age, Hours_Studied, Attendance, Exam_Score,
            Parental_Involvement, Access_to_Resources, Motivation_Level
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (gender, age, hours, attendance, score, parental, resources, motivation))
    conn.commit()
    conn.close()

def get_student_by_id(student_id):
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM student WHERE StudentID = ?", conn, params=(student_id,))
    conn.close()
    return df

def update_student(student_id, gender, age, hours, attendance, score, parental, resources, motivation):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        UPDATE student
        SET Gender = ?, Age = ?, Hours_Studied = ?, Attendance = ?, Exam_Score = ?,
            Parental_Involvement = ?, Access_to_Resources = ?, Motivation_Level = ?
        WHERE StudentID = ?
    """, (gender, age, hours, attendance, score, parental, resources, motivation, student_id))
    updated = cursor.rowcount
    conn.commit()
    conn.close()
    return updated

def delete_student(student_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM student WHERE StudentID = ?", (student_id,))
    deleted = cursor.rowcount
    conn.commit()
    conn.close()
    return deleted

init_db()
df = fetch_all_students()

def categorize_score(score):
    if score >= 80:
        return "Excellent (80+)"
    elif score >= 70:
        return "Good (70-79)"
    elif score >= 60:
        return "Average (60-69)"
    return "Needs Improvement (<60)"

df["Performance_Category"] = df["Exam_Score"].apply(categorize_score)

tab1, tab2 = st.tabs(["Analytics Dashboard", "Student Database (CRUD & Search)"])

with tab1:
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
        st.warning("No records match the selected filters.")
    else:
        st.subheader("Overall Student Statistics")
        col1, col2, col3 = st.columns(3)
        col1.metric("Average Exam Score", f"{filtered_df['Exam_Score'].mean():.2f}")
        col2.metric("Average Attendance", f"{filtered_df['Attendance'].mean():.2f}%")
        col3.metric("Average Study Hours", f"{filtered_df['Hours_Studied'].mean():.2f} hrs")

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
            ax2.legend(wedges, legend_labels, title="Performance Category", loc="center left", bbox_to_anchor=(1, 0.5))
            ax2.set_title("Distribution Across Performance Categories")
            plt.tight_layout()
            st.pyplot(fig2)

        with row2_col1:
            fig3, ax3 = plt.subplots(figsize=(6, 4))
            ax3.hist(filtered_df["Exam_Score"], bins=15, color="#4C72B0", edgecolor="black", alpha=0.8)
            ax3.set_title("Distribution of Student Examination Scores")
            ax3.set_xlabel("Exam Score")
            ax3.set_ylabel("Number of Students")
            st.pyplot(fig3)

        with row2_col2:
            fig4, ax4 = plt.subplots(figsize=(6, 4))
            ax4.scatter(filtered_df["Hours_Studied"], filtered_df["Exam_Score"], alpha=0.5, color="#8172B3")
            ax4.set_title("Hours Studied vs. Exam Score")
            ax4.set_xlabel("Hours Studied")
            ax4.set_ylabel("Exam Score")
            st.pyplot(fig4)

        st.markdown("---")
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

with tab2:
    st.subheader("Search Student by StudentID")
    search_id = st.number_input("Enter StudentID to Search", min_value=1, step=1, key="search_id")
    if st.button("Search Student"):
        result = get_student_by_id(search_id)
        if not result.empty:
            st.dataframe(result, use_container_width=True, hide_index=True)
        else:
            st.error(f"No student found with StudentID {search_id}.")

    st.markdown("---")
    crud_col1, crud_col2, crud_col3 = st.columns(3)

    # Create
    with crud_col1:
        st.subheader("Add New Student")
        with st.form("create_form"):
            new_gender = st.selectbox("Gender", ["Male", "Female"])
            new_age = st.number_input("Age", min_value=10, max_value=100, value=18)
            new_hours = st.number_input("Hours Studied", min_value=0.0, max_value=100.0, value=10.0)
            new_attendance = st.number_input("Attendance (%)", min_value=0.0, max_value=100.0, value=85.0)
            new_score = st.number_input("Exam Score", min_value=0.0, max_value=100.0, value=75.0)
            new_parental = st.selectbox("Parental Involvement", ["Low", "Medium", "High"])
            new_resources = st.selectbox("Access to Resources", ["Low", "Medium", "High"])
            new_motivation = st.selectbox("Motivation Level", ["Low", "Medium", "High"])
            if st.form_submit_button("Add Student"):
                add_student(new_gender, new_age, new_hours, new_attendance, new_score, new_parental, new_resources, new_motivation)
                st.success("Student added successfully!")
                st.rerun()

    # Update
    with crud_col2:
        st.subheader("Update Student")
        upd_id = st.number_input("StudentID to Update", min_value=1, step=1, key="upd_id")
        existing = get_student_by_id(upd_id)
        if not existing.empty:
            row = existing.iloc[0]
            with st.form("update_form"):
                upd_gender = st.selectbox("Gender", ["Male", "Female"], index=0 if row["Gender"] == "Male" else 1)
                upd_age = st.number_input("Age", min_value=10, max_value=100, value=int(row["Age"]))
                upd_hours = st.number_input("Hours Studied", min_value=0.0, max_value=100.0, value=float(row["Hours_Studied"]))
                upd_attendance = st.number_input("Attendance (%)", min_value=0.0, max_value=100.0, value=float(row["Attendance"]))
                upd_score = st.number_input("Exam Score", min_value=0.0, max_value=100.0, value=float(row["Exam_Score"]))
                levels = ["Low", "Medium", "High"]
                upd_parental = st.selectbox("Parental Involvement", levels, index=levels.index(row["Parental_Involvement"]) if row["Parental_Involvement"] in levels else 1)
                upd_resources = st.selectbox("Access to Resources", levels, index=levels.index(row["Access_to_Resources"]) if row["Access_to_Resources"] in levels else 1)
                upd_motivation = st.selectbox("Motivation Level", levels, index=levels.index(row["Motivation_Level"]) if row["Motivation_Level"] in levels else 1)
                if st.form_submit_button("Update Student"):
                    update_student(upd_id, upd_gender, upd_age, upd_hours, upd_attendance, upd_score, upd_parental, upd_resources, upd_motivation)
                    st.success(f"StudentID {upd_id} updated!")
                    st.rerun()
        else:
            st.info("Enter a valid StudentID to load details.")

    # Delete
    with crud_col3:
        st.subheader("Delete Student")
        del_id = st.number_input("StudentID to Delete", min_value=1, step=1, key="del_id")
        if st.button("Delete Student"):
            if delete_student(del_id) > 0:
                st.success(f"StudentID {del_id} deleted!")
                st.rerun()
            else:
                st.error(f"StudentID {del_id} not found.")

    st.markdown("---")
    # Read
    st.subheader("All Student Records (SQLite Database)")
    updated_df = fetch_all_students()
    st.dataframe(updated_df, use_container_width=True, hide_index=True)


