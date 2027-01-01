# Monthly Performance Dashboard

Live dashboard: [https://monthly-performance-dashboard.streamlit.app/](https://monthly-performance-dashboard.streamlit.app/)

This Streamlit app was built for **faster data visualization** of monthly and quarterly assessment exports. It turns raw LMS and compliance results into presentation-ready charts so teams can **provide executive reports to company senior leaders** and **target areas where employees required training**.

Instead of reviewing spreadsheets row by row, leadership can see completion, pass/fail outcomes, score distribution, worker-type performance, and the questions employees miss most often. Those patterns highlight knowledge gaps that should drive coaching, refresher training, and follow-up assessments.

## Why this exists

Assessment data typically arrives as a long export: one row per learner per question, mixed completion statuses, and personal details that should not appear in a leadership pack.

This dashboard was built to:

- Speed up visualization so monthly and quarterly results can be reviewed the same day an export is available.
- Produce an executive report for company seniors, with KPI totals and chart downloads they can drop into a briefing.
- Identify training priorities by ranking frequently missed questions, comparing scores by user type, and showing who failed within each group.

## What senior leaders see

The dashboard opens with sample data and charts so the report is visible immediately. Upload your own monthly or quarterly export to replace the sample view. The dashboard then shows:

- **Basic KPIs:** enrollment, participation, not completed, passed, and failed.
- **Participation vs enrollment:** how many assigned learners actually completed an attempt.
- **Pass vs fail:** share of participants who met the passing score on their latest attempt.
- **Score breakdown:** how many people received each score, and whether those scores passed or failed.
- **Questions missed most often:** the clearest view of areas/knowledge gaps that needs training focus.
- **Average score by user type:** performance comparison across teammate, contractor, contingent, and any other types in the file.
- **Enrollment mix:** headcount split by user type.
- **Tenure vs score:** whether tenure length or experience at the company relate to assessment results.
- **Failures by user type:** failed headcount and failure rate within each group.

Each chart can be downloaded as a PNG, and all charts can be downloaded together as a ZIP for the executive report.

## How it was built

The app is a single Python Streamlit file (`streamlit_quiz_analysis.py`) that:

1. Accepts a CSV or Excel export that matches the sample column layout.
2. Drops personally identifying columns and keeps learner identity limited to **User - User ID**.
3. Uses each learner’s latest scored attempt so reports reflect current performance.
4. Builds executive charts with pandas, matplotlib, and seaborn.
5. Lets the passing score be adjusted in the sidebar (default 80%).

## Run locally

```bash
cd monthly-assessment-dashboard
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run streamlit_quiz_analysis.py
```

Then open the local URL Streamlit prints (usually `http://localhost:8501`).

You can also open the hosted app at [https://monthly-performance-dashboard.streamlit.app/](https://monthly-performance-dashboard.streamlit.app/).

Sample data and charts load by default. Upload a monthly or quarterly export that matches the sample format to replace the sample view.

## Data privacy

Uploaded files are not saved by this dashboard. A file is processed in memory for your current browser session only, is not written to disk or a database, and is not shared with other users. Clear the upload or close the tab to drop that session data. If a file includes names or emails, those columns are removed before any charts are generated.

The hosted app runs on Streamlit Community Cloud, so an upload is sent over HTTPS to that app for the current session. If you need the file to stay only on your computer, run the dashboard locally.

## Required input format

Use a CSV (UTF-8) or Excel file (`.xlsx` / `.xls`) with the same column names as `sample_quiz_export.csv`. One row should represent one learner per question.

Required columns:

- `User - User ID`
- `Test Report - Attempt Number`
- `Transcript - Transcript Status`
- `Test Report - Attempt Score`
- `Transcript - Passed`
- `Test Report - Question`
- `Test Report - Question User Response Correct`
- `User - User Type (Workday)`
- `User - User Orig. Hire Date`

Hire dates should use `MM/DD/YYYY` (for example `03/15/2018`). `YYYY-MM-DD` is also accepted.

Before uploading production data, restructure the export to match the sample CSV. The dashboard will then generate the same charts for the executive report.

## Using the results for training

Start with the questions missed most often, then check failure rates by user type and any low-scoring tenure groups. Those views point to the topics, audiences, and groups that need targeted training, which can be included in the same senior briefing as the completion and pass-rate charts.

## Repository contents

| File | Purpose |
| --- | --- |
| `streamlit_quiz_analysis.py` | Dashboard app |
| `requirements.txt` | Python dependencies |
| `sample_quiz_export.csv` | Sample assessment export (synthetic data) |
| `README.md` | Project overview and run instructions |
