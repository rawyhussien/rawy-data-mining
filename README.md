# AI Usage & Student Performance: Executive BI Dashboard

Interactive Streamlit + Plotly dashboard on 5,000 students' study habits, AI tool usage and final exam scores.

🔗 **Live app:** https://YOUR-APP-NAME.streamlit.app

![Dashboard screenshot](screenshots/dashboard.png)

## Features
- 4 sidebar filters (AI purpose, AI hours, attendance, previous GPA) with empty-state handling
- 5 KPI cards with deltas vs the whole cohort
- Interactive Plotly visuals: trend, comparison, relationship (with trendline), drill-down, correlation heatmap
- Automated insight callout and filtered CSV download

## Data cleaning
Duplicates dropped; ~1.5% missing numeric values filled with the column median; derived bands for AI hours, attendance and study hours.

## Run locally
```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

## 3 Actionable Business Recommendations
1. **Promote "Concept Understanding" AI use.** These students average about 6 points above students who don't use AI. Run workshops that teach AI as a tutor.
2. **Discourage direct assignment solving.** This group averages about 1 point below students who use no AI, and 7 below concept users. Adjust assignment design and set clear AI-use policies.
3. **Protect study time and attendance.** Study hours are by far the strongest score driver (r ≈ 0.81) and attendance is also positive. Prioritise study-habit coaching and attendance monitoring over AI access alone.

> Note: this is observational data. These patterns show association, not proof of causation.
