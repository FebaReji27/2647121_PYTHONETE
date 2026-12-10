import pandas as pd
import numpy as np

# 1. Load the dataset and display the first 10 student records
# Replace 'student_data.csv' with your actual file path
df = pd.read_csv("StudentPerformanceFactors - StudentPerformanceFactors.csv")
print("--- First 10 Student Records ---")
print(df.head(10))

# 2. Display the dataset information
print("\n--- Dataset Information ---")
df.info()
print("\n--- Missing Values Count ---")
print(df.isnull().sum())
for col in df.columns:
    if df[col].isnull().sum() > 0:
        if pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        else:
            df[col] = df[col].fillna(df[col].mode()[0])

# 4. Use NumPy to calculate summary metrics
# Note: Adjust 'Exam_Score' if your column is strictly spelled 'Edxam_Score' in the CSV
scores = df['Exam_Score'].to_numpy()
hours = df['Hours_Studied'].to_numpy()

mean_score = np.mean(scores)
median_score = np.median(scores)
std_score = np.std(scores)

min_hours = np.min(hours)
max_hours = np.max(hours)

above_80_count = np.sum(scores > 80)

print("\n--- NumPy Statistics ---")
print(f"Exam Score -> Mean: {mean_score:.2f}, Median: {median_score:.2f}, Std Dev: {std_score:.2f}")
print(f"Hours Studied -> Min: {min_hours}, Max: {max_hours}")
print(f"Students scoring above 80: {above_80_count}")

# 5. Create 2 new columns
# Study_Efficiency: Ratio of Exam_Score to Hours_Studied (guarding against division by zero)
df['Study_Efficiency'] = np.where(
    df['Hours_Studied'] > 0,
    df['Exam_Score'] / df['Hours_Studied'],
    np.nan
)

conditions = [
    df['Exam_Score'] >= 80,
    (df['Exam_Score'] >= 60) & (df['Exam_Score'] < 80),
    df['Exam_Score'] < 60
]
choices = ['Excellent', 'Good', 'Needs improvement']

df['Performance_Category'] = np.select(conditions, choices, default='Unknown')

print("\n--- Updated Dataset Preview ---")
print(df[['Hours_Studied', 'Exam_Score', 'Study_Efficiency', 'Performance_Category']].head(10))