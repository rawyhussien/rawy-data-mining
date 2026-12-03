from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title="AI & Study Habits Dashboard", page_icon="🎓", layout="wide")

# Relative path (no hardcoded C:/Users/... paths)
DATA_PATH = Path(__file__).parent / "data" / "student_study_habits_ai_impact.csv"
NUM_COLS = ["Study_Hours_Per_Day", "Attendance_Percentage", "AI_Tools_Usage_Hours",
            "Sleep_Hours_Per_Night", "Previous_GPA"]


@st.cache_data
def load_data(path: Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    df = df.drop_duplicates(subset="Student_ID")
    df = df.dropna(subset=["Final_Exam_Score"])
    # Cleaning: ~1.5% of rows have missing numeric values -> fill with the column median
    for c in NUM_COLS:
        df[c] = df[c].fillna(df[c].median())
    # Derived bands for grouping / drill-down
    df["AI_Usage_Band"] = pd.cut(df["AI_Tools_Usage_Hours"], [-0.01, 0, 1, 2, 3, 6],
                                 labels=["0 h", "0-1 h", "1-2 h", "2-3 h", "3+ h"])
    df["Attendance_Band"] = pd.cut(df["Attendance_Percentage"], [0, 60, 70, 80, 90, 100],
                                   labels=["<60%", "60-70%", "70-80%", "80-90%", "90-100%"])
    df["Study_Band"] = pd.cut(df["Study_Hours_Per_Day"], [-0.01, 2, 4, 6, 8, 12],
                              labels=["0-2 h", "2-4 h", "4-6 h", "6-8 h", "8+ h"])
    return df


df = load_data(DATA_PATH)

# ---------------- Sidebar filters ----------------
st.sidebar.header("Filters")
purposes = st.sidebar.multiselect("AI usage purpose", sorted(df["AI_Usage_Purpose"].unique()),
                                  default=sorted(df["AI_Usage_Purpose"].unique()))
ai_rng = st.sidebar.slider("AI tool hours per day", 0.0, float(df["AI_Tools_Usage_Hours"].max()),
                           (0.0, float(df["AI_Tools_Usage_Hours"].max())), 0.25)
att_rng = st.sidebar.slider("Attendance %", 40.0, 100.0, (40.0, 100.0), 1.0)
gpa_rng = st.sidebar.slider("Previous GPA", 2.0, 4.0, (2.0, 4.0), 0.05)

fdf = df[
    df["AI_Usage_Purpose"].isin(purposes)
    & df["AI_Tools_Usage_Hours"].between(*ai_rng)
    & df["Attendance_Percentage"].between(*att_rng)
    & df["Previous_GPA"].between(*gpa_rng)
]

st.title("🎓 Executive Dashboard: AI Usage & Student Performance")
st.caption(f"{len(fdf):,} of {len(df):,} students match the current filters")

# Empty-state handling
if fdf.empty:
    st.warning("No students match the current filters. Widen the sliders or select more AI purposes.")
    st.stop()

# ---------------- KPI cards (delta vs. whole cohort) ----------------
def delta(col, unit=""):
    d = fdf[col].mean() - df[col].mean()
    return f"{d:+.2f}{unit} vs cohort"


c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Students", f"{len(fdf):,}", f"{len(fdf) / len(df) * 100:.0f}% of cohort", delta_color="off")
c2.metric("Avg Final Score", f"{fdf['Final_Exam_Score'].mean():.1f}", delta("Final_Exam_Score"))
c3.metric("Avg Study Hours/Day", f"{fdf['Study_Hours_Per_Day'].mean():.2f}", delta("Study_Hours_Per_Day"))
c4.metric("Avg AI Hours/Day", f"{fdf['AI_Tools_Usage_Hours'].mean():.2f}", delta("AI_Tools_Usage_Hours"))
c5.metric("Avg Attendance", f"{fdf['Attendance_Percentage'].mean():.1f}%", delta("Attendance_Percentage", " pts"))

# ---------------- Automated insight ----------------
by_purpose = fdf.groupby("AI_Usage_Purpose")["Final_Exam_Score"].mean().sort_values(ascending=False)
corr_study = fdf["Study_Hours_Per_Day"].corr(fdf["Final_Exam_Score"])
corr_ai = fdf["AI_Tools_Usage_Hours"].corr(fdf["Final_Exam_Score"])
msg = (f"Students using AI for **{by_purpose.index[0]}** score highest ({by_purpose.iloc[0]:.1f}), "
       f"while **{by_purpose.index[-1]}** scores lowest ({by_purpose.iloc[-1]:.1f}), a gap of "
       f"{by_purpose.iloc[0] - by_purpose.iloc[-1]:.1f} points. "
       f"Study hours correlate with final score at r = {corr_study:.2f}; AI hours at r = {corr_ai:.2f}.")
if "Not Used" in by_purpose.index and "Direct Assignment Solving" in by_purpose.index:
    if by_purpose["Direct Assignment Solving"] < by_purpose["Not Used"]:
        msg += " Using AI to solve assignments directly scores below not using AI at all."
st.info("💡 " + msg)

# ---------------- Visuals ----------------
left, right = st.columns(2)
with left:
    trend = fdf.groupby("AI_Usage_Band", observed=True)["Final_Exam_Score"].mean().reset_index()
    st.plotly_chart(px.line(trend, x="AI_Usage_Band", y="Final_Exam_Score", markers=True,
                            title="Trend: Avg Final Score by Daily AI Usage",
                            labels={"AI_Usage_Band": "AI hours / day", "Final_Exam_Score": "Avg final score"}),
                    use_container_width=True)
with right:
    comp = fdf.groupby("AI_Usage_Purpose")["Final_Exam_Score"].mean().reset_index().sort_values("Final_Exam_Score")
    st.plotly_chart(px.bar(comp, x="Final_Exam_Score", y="AI_Usage_Purpose", orientation="h",
                           color="Final_Exam_Score", color_continuous_scale="Blues",
                           title="Comparison: Avg Final Score by AI Purpose",
                           labels={"Final_Exam_Score": "Avg final score", "AI_Usage_Purpose": ""}),
                    use_container_width=True)

sample = fdf.sample(min(len(fdf), 1500), random_state=1)  # sample keeps the chart fast on mobile
st.plotly_chart(px.scatter(sample, x="Study_Hours_Per_Day", y="Final_Exam_Score", color="AI_Usage_Purpose",
                           opacity=0.6, trendline="ols", trendline_scope="overall",
                           title="Relationship: Study Hours vs Final Score (1,500-student sample)"),
                use_container_width=True)

st.subheader("Drill-down")
d1, d2 = st.columns([1, 3])
dim = d1.radio("Break down by", ["Attendance_Band", "Study_Band", "AI_Usage_Band"], horizontal=False)
pick = d1.selectbox("AI purpose", ["All"] + sorted(fdf["AI_Usage_Purpose"].unique()))
dd = fdf if pick == "All" else fdf[fdf["AI_Usage_Purpose"] == pick]
drill = dd.groupby(dim, observed=True)["Final_Exam_Score"].agg(["mean", "count"]).reset_index()
d2.plotly_chart(px.bar(drill, x=dim, y="mean", text=drill["count"].map("n={}".format),
                       title=f"Avg Final Score by {dim.replace('_', ' ')} ({pick})",
                       labels={"mean": "Avg final score"}), use_container_width=True)

with st.expander("Correlation heatmap"):
    corr = fdf[NUM_COLS + ["Final_Exam_Score"]].corr().round(2)
    st.plotly_chart(px.imshow(corr, text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1),
                    use_container_width=True)

# ---------------- Download ----------------
st.download_button("⬇️ Download filtered data (CSV)",
                   fdf.drop(columns=["AI_Usage_Band", "Attendance_Band", "Study_Band"]).to_csv(index=False),
                   file_name="filtered_students.csv", mime="text/csv")
