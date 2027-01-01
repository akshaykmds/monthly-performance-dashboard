"""
Monthly Performance Dashboard

Upload a CSV export and download presentation-ready charts.
Learner identity is limited to User - User ID.

Run:
    streamlit run streamlit_quiz_analysis.py
"""

from __future__ import annotations

import io
import zipfile
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

NAVY = "#1F4E79"
GREEN = "#2E7D4F"
AMBER = "#C47A2C"
FAIL = "#B5522A"
MAROON = "#8B3A3A"
INK = "#1B2430"
MUTED = "#5E6A75"
BG = "#EEF2F5"
CARD = "#FFFFFF"
LINE = "#D5DEE6"

PII_COLUMNS = [
    "User - User Full Name",
    "User - User Name",
    "User - User Email",
]

REQUIRED_COLUMNS = [
    "User - User ID",
    "Test Report - Attempt Number",
    "Transcript - Transcript Status",
    "Test Report - Attempt Score",
    "Transcript - Passed",
    "Test Report - Question",
    "Test Report - Question User Response Correct",
    "User - User Type (Workday)",
    "User - User Orig. Hire Date",
]

COLUMN_MAP = {
    "User - User ID": "user_id",
    "Test Report - Title": "quiz_title",
    "Test Report - Attempt Number": "attempt_number",
    "Transcript - Transcript Status": "status",
    "Transcript - Transcript Completed Date": "completed_date",
    "Test Report - Attempt Date": "attempt_date",
    "Transcript - Transcript Score": "transcript_score",
    "Test Report - Max Attempts": "max_attempts",
    "Test Report - Attempt Score": "attempt_score",
    "Transcript - Passed": "passed",
    "Test Report - Question": "question",
    "Test Report - Question User Response": "response",
    "Test Report - Question User Response Correct": "is_correct",
    "User - User Type (Workday)": "user_type",
    "User - User Orig. Hire Date": "hire_date",
}

APP_DIR = Path(__file__).resolve().parent


def resolve_sample_csv() -> Path:
    for candidate in (
        APP_DIR / "sample_quiz_export.csv",
        APP_DIR / "sample_data" / "sample_quiz_export.csv",
    ):
        if candidate.exists():
            return candidate
    return APP_DIR / "sample_quiz_export.csv"


SAMPLE_CSV = resolve_sample_csv()
PAIR_SIZE = (8.6, 5.4)
WORKER_COLORS = ["#1F4E79", "#C47A2C", "#2E7D4F", "#8B3A3A", "#5C6B7A", "#3D6B8C", "#A67C52", "#6B4C7A"]
CHART_ORDER = [
    "01_completion_rate.png",
    "02_pass_vs_fail.png",
    "08_score_distribution.png",
    "03_questions_wrong_most.png",
    "04_avg_score_by_user_type.png",
    "06_worker_type_pie.png",
    "07_tenure_vs_score.png",
    "09_failed_by_user_type.png",
    "09b_failed_rate_by_user_type.png",
]


def apply_style() -> None:
    st.markdown(
        f"""
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Source+Sans+3:wght@400;600;700&display=swap');
        html, body, .stApp {{
            background: {BG};
            color: {INK};
            font-family: "Source Sans 3", "Segoe UI", sans-serif;
            overflow-x: hidden;
        }}
        [data-testid="stHeader"] {{
            background: {NAVY};
            height: 2.75rem;
        }}
        [data-testid="stToolbar"] {{
            display: flex !important;
            visibility: visible !important;
        }}
        [data-testid="stBaseButton-header"] {{ display: none !important; }}
        [data-testid="stExpandSidebarButton"],
        [data-testid="stSidebarCollapseButton"],
        [data-testid="stSidebarCollapsedControl"] {{
            display: flex !important;
            visibility: visible !important;
            opacity: 1 !important;
            width: 2.1rem !important;
            height: 2.1rem !important;
            color: {NAVY} !important;
            z-index: 1001 !important;
        }}
        [data-testid="stHeader"] [data-testid="stExpandSidebarButton"],
        [data-testid="stHeader"] [data-testid="stSidebarCollapsedControl"] {{
            color: white !important;
        }}
        footer {{ visibility: hidden; }}
        [data-testid="stAppViewContainer"] {{ padding: 0 !important; }}
        section[data-testid="stMain"],
        [data-testid="stMainBlockContainer"] {{
            padding-left: 0 !important;
            padding-right: 0 !important;
        }}
        .block-container,
        [data-testid="stMainBlockContainer"] {{
            padding-top: 0 !important;
            padding-bottom: 2rem;
            padding-left: 1.75rem !important;
            padding-right: 1.75rem !important;
            max-width: none !important;
        }}
        section[data-testid="stSidebar"],
        section[data-testid="stSidebar"] > div {{
            background: #F4F6F8;
            border-right: 1px solid {LINE};
        }}
        section[data-testid="stSidebar"] * {{ color: {INK} !important; }}
        section[data-testid="stSidebar"] h3 {{ color: {NAVY} !important; }}
        section[data-testid="stSidebar"] .stButton button,
        section[data-testid="stSidebar"] .stDownloadButton button,
        section[data-testid="stSidebar"] .stDownloadButton button * {{
            background: {NAVY};
            color: #FFFFFF !important;
            border: 0;
        }}
        section[data-testid="stSidebar"] hr {{
            border-color: {LINE};
            margin: 0.85rem 0;
        }}
        section[data-testid="stSidebar"] code {{
            background: #E4EAF0 !important;
            color: {NAVY} !important;
            padding: 0.05rem 0.3rem;
            border-radius: 4px;
        }}
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] {{
            background: {CARD};
            border: 1px solid {LINE};
        }}
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button,
        section[data-testid="stSidebar"] [data-testid="stFileUploaderDropzone"] button * {{
            background: {NAVY} !important;
            color: white !important;
        }}
        section[data-testid="stSidebar"] [data-testid="stNumberInputContainer"],
        section[data-testid="stSidebar"] [data-testid="stNumberInputContainer"] > div,
        section[data-testid="stSidebar"] [data-testid="stNumberInputField"],
        section[data-testid="stSidebar"] [data-testid="stNumberInputStepDown"],
        section[data-testid="stSidebar"] [data-testid="stNumberInputStepUp"] {{
            background: {CARD} !important;
            color: {INK} !important;
            border-color: {LINE} !important;
        }}
        h1, h2, h3 {{ color: {NAVY}; }}
        .hero {{
            background: {NAVY};
            color: white;
            padding: 1.7rem 1.75rem 1.5rem;
            border-radius: 0;
            margin: 0 -1.75rem 1.35rem -1.75rem;
            width: calc(100% + 3.5rem);
            box-sizing: border-box;
            text-align: center;
        }}
        .hero h1 {{
            color: white;
            margin: 0;
            font-size: 2.45rem;
            font-weight: 700;
            line-height: 1.15;
            text-align: center;
        }}
        .hero p {{
            color: #D7E4F0;
            margin: 0.45rem auto 0 auto;
            font-size: 1.05rem;
            text-align: center;
        }}
        @media (max-width: 700px) {{
            .hero h1 {{ font-size: 1.9rem; }}
        }}
        .notice-tile {{
            background: {CARD};
            border: 1px solid {LINE};
            color: {INK};
            font-size: 0.95rem;
            font-weight: 600;
            padding: 0.75rem 1rem;
            margin: 0 0 0.95rem 0;
            text-align: center;
        }}
        .kpi-strip {{
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            background: {CARD};
            border: 1px solid {LINE};
            margin: 0 0 0.4rem 0;
        }}
        .kpi {{
            padding: 0.85rem 1rem 0.8rem;
            border-right: 1px solid {LINE};
        }}
        .kpi:last-child {{ border-right: 0; }}
        .kpi .label {{
            color: {MUTED};
            font-size: 0.84rem;
            font-weight: 600;
        }}
        .kpi .value {{
            color: {INK};
            font-size: 1.55rem;
            font-weight: 700;
            line-height: 1.2;
            margin-top: 0.15rem;
        }}
        .kpi .sub {{ color: {MUTED}; font-size: 0.82rem; margin-top: 0.12rem; }}
        div[data-testid="stImage"] img {{
            width: 100% !important;
            height: auto !important;
            background: white;
        }}
        .chart-heading {{
            font-size: 1.12rem;
            font-weight: 700;
            color: {NAVY};
            margin: 1.15rem 0 0.15rem 0;
        }}
        .chart-desc {{
            color: {MUTED};
            font-size: 0.92rem;
            margin: 0 0 0.55rem 0;
        }}
        .chart-card {{
            background: {CARD};
            border: 1px solid {LINE};
            border-radius: 10px;
            padding: 0.7rem 0.8rem 0.85rem;
            margin-bottom: 0.85rem;
        }}
        .stDownloadButton button {{
            background: {NAVY};
            color: white;
            border: 0;
            border-radius: 6px;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def worker_type_order(series: pd.Series) -> list[str]:
    values = [str(v) for v in series.dropna().unique()]
    preferred = ["Teammate", "Contractor", "Contingent Worker"]
    ordered = [t for t in preferred if t in values]
    ordered.extend(sorted(t for t in values if t not in ordered))
    return ordered


def worker_palette(types: list[str]) -> dict[str, str]:
    return {t: WORKER_COLORS[i % len(WORKER_COLORS)] for i, t in enumerate(types)}


def kpi_strip(items: list[tuple[str, str, str]]) -> None:
    cells = []
    for label, value, sub in items:
        cells.append(
            f'<div class="kpi"><div class="label">{label}</div>'
            f'<div class="value">{value}</div><div class="sub">{sub}</div></div>'
        )
    st.markdown(f'<div class="kpi-strip">{"".join(cells)}</div>', unsafe_allow_html=True)


def strip_pii(df: pd.DataFrame) -> pd.DataFrame:
    drop_cols = [c for c in PII_COLUMNS if c in df.columns]
    return df.drop(columns=drop_cols) if drop_cols else df


def read_upload(uploaded) -> pd.DataFrame:
    name = uploaded.name.lower()
    raw = uploaded.getvalue()
    if name.endswith(".csv"):
        df = pd.read_csv(io.BytesIO(raw))
    elif name.endswith((".xlsx", ".xls")):
        df = pd.read_excel(io.BytesIO(raw))
    else:
        raise ValueError("Upload a .csv file.")
    df = df.loc[:, ~df.columns.astype(str).str.startswith("Unnamed")]
    df.columns = [str(c).strip() for c in df.columns]
    return strip_pii(df)


def validate_columns(df: pd.DataFrame) -> list[str]:
    return [c for c in REQUIRED_COLUMNS if c not in df.columns]


def _clean_str(series: pd.Series) -> pd.Series:
    return series.map(
        lambda x: str(x).strip()
        if pd.notna(x) and str(x).strip() not in {"", "nan", "None"}
        else np.nan
    )


def parse_hire_dates(series: pd.Series) -> pd.Series:
    """Prefer MM/DD/YYYY; also accept YYYY-MM-DD."""
    text = series.map(
        lambda x: str(x).strip() if pd.notna(x) and str(x).strip() not in {"", "nan", "None"} else np.nan
    )
    parsed = pd.to_datetime(text, format="%m/%d/%Y", errors="coerce")
    missing = parsed.isna() & text.notna()
    if missing.any():
        parsed.loc[missing] = pd.to_datetime(text[missing], format="%Y-%m-%d", errors="coerce")
    missing = parsed.isna() & text.notna()
    if missing.any():
        parsed.loc[missing] = pd.to_datetime(text[missing], errors="coerce")
    return parsed


def prepare_frames(df: pd.DataFrame, passing_score: float, reference_date: pd.Timestamp):
    work = df.rename(columns={k: v for k, v in COLUMN_MAP.items() if k in df.columns}).copy()
    work["user_id"] = work["user_id"].astype(str).str.strip()
    work["attempt_number"] = pd.to_numeric(work.get("attempt_number"), errors="coerce")
    work["attempt_score"] = pd.to_numeric(work.get("attempt_score"), errors="coerce")
    work["hire_date"] = parse_hire_dates(work.get("hire_date")) if "hire_date" in work.columns else pd.NaT
    work["passed"] = _clean_str(work["passed"]) if "passed" in work.columns else np.nan
    work["status"] = _clean_str(work["status"]) if "status" in work.columns else np.nan
    work["user_type"] = _clean_str(work["user_type"]) if "user_type" in work.columns else np.nan
    work["is_correct"] = _clean_str(work["is_correct"]) if "is_correct" in work.columns else np.nan

    questions = []
    seen = set()
    for q in work["question"].dropna():
        text = str(q)
        if text not in seen:
            seen.add(text)
            questions.append(text)

    question_label = {i: f"Question {i}" for i in range(1, len(questions) + 1)}
    work["question_num"] = work["question"].map({text: i for i, text in enumerate(questions, 1)})
    work["question_label"] = work["question_num"].map(question_label)

    latest = (
        work.dropna(subset=["attempt_score"])
        .groupby("user_id")["attempt_number"]
        .max()
        .rename("latest_attempt")
    )
    latest_rows = work.merge(latest, on="user_id", how="left")
    latest_rows = latest_rows[
        latest_rows["attempt_score"].isna()
        | (latest_rows["attempt_number"] == latest_rows["latest_attempt"])
    ].copy()

    learners = latest_rows.groupby("user_id", as_index=False).agg(
        user_type=("user_type", "first"),
        status=("status", "first"),
        attempt_number=("attempt_number", "max"),
        attempt_score=("attempt_score", "first"),
        passed=("passed", "first"),
        hire_date=("hire_date", "first"),
    )
    learners["attempted"] = learners["attempt_score"].notna()
    learners["tenure_years"] = (reference_date - learners["hire_date"]).dt.days / 365.25
    return work, latest_rows, learners, question_label


def fig_to_png_bytes(fig) -> bytes:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150, bbox_inches="tight", facecolor="white")
    buf.seek(0)
    return buf.getvalue()


def render_chart(fig, filename: str, chart_store: dict, heading: str, description: str) -> None:
    png = fig_to_png_bytes(fig)
    chart_store[filename] = png
    st.markdown(f'<div class="chart-heading">{heading}</div>', unsafe_allow_html=True)
    st.markdown(f'<div class="chart-desc">{description}</div>', unsafe_allow_html=True)
    st.image(png, width="stretch")
    st.download_button(
        label=f"Download {filename}",
        data=png,
        file_name=filename,
        mime="image/png",
        key=f"dl_{filename}",
    )
    plt.close(fig)


def chart_completion(enrolled: int, attempted: int, not_completed: int, completion_rate: float):
    fig, ax = plt.subplots(figsize=PAIR_SIZE)
    categories = ["Enrolled", "Participated", "Not completed"]
    values = [enrolled, attempted, not_completed]
    colors = [NAVY, GREEN, FAIL]
    bars = ax.bar(categories, values, color=colors, edgecolor="white", width=0.58)
    for bar, val in zip(bars, values):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + max(enrolled * 0.02, 0.35),
            str(val),
            ha="center",
            va="bottom",
            fontsize=12,
            fontweight="bold",
        )
    ax.set_ylim(0, enrolled + max(6, int(enrolled * 0.16)))
    ax.set_ylabel("Learners")
    ax.set_title(f"Participation vs Enrollment\nParticipation rate: {completion_rate:.1f}% ({attempted}/{enrolled})")
    sns.despine()
    fig.tight_layout()
    return fig


def chart_pass_fail(pass_count: int, fail_count: int, n_att: int, passing_score: float):
    pass_rate = pass_count / n_att * 100 if n_att else 0
    fail_rate = fail_count / n_att * 100 if n_att else 0
    fig, ax = plt.subplots(figsize=PAIR_SIZE)
    if pass_count + fail_count == 0:
        ax.text(0.5, 0.5, "No scored attempts", ha="center")
        ax.axis("off")
    else:
        ax.pie(
            [pass_count, fail_count],
            labels=[
                f"Passed (≥{passing_score:.0f}%)\n{pass_count} ({pass_rate:.1f}%)",
                f"Failed (<{passing_score:.0f}%)\n{fail_count} ({fail_rate:.1f}%)",
            ],
            colors=[GREEN, FAIL],
            startangle=90,
            explode=(0.02, 0.05),
            textprops={"fontsize": 11},
        )
    ax.set_title(f"Pass vs Fail among {n_att} participants")
    fig.tight_layout()
    return fig


def chart_score_distribution(attempters: pd.DataFrame, passing_score: float):
    counts = attempters["attempt_score"].value_counts().sort_index()
    fig, ax = plt.subplots(figsize=PAIR_SIZE)
    labels = [f"{s:.0f}%" for s in counts.index]
    colors = [FAIL if s < passing_score else GREEN for s in counts.index]
    bars = ax.bar(labels, counts.values, color=colors, edgecolor="white", width=0.65)
    for bar, n in zip(bars, counts.values):
        ax.text(bar.get_x() + bar.get_width() / 2, n + 0.2, str(int(n)),
                ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax.set_xlabel("Assessment score")
    ax.set_ylabel("Learners")
    ax.set_title(f"Score breakdown (n={len(attempters)})")
    ax.set_ylim(0, int(counts.max()) + 3 if len(counts) else 5)
    from matplotlib.patches import Patch
    ax.legend(handles=[
        Patch(facecolor=GREEN, label=f"Passed (≥{passing_score:.0f}%)"),
        Patch(facecolor=FAIL, label=f"Failed (<{passing_score:.0f}%)"),
    ], loc="upper left")
    sns.despine()
    fig.tight_layout()
    return fig, counts


def chart_questions_wrong(answers: pd.DataFrame, question_label: dict, n_attempters: int):
    wrong_counts = (
        answers[answers["is_correct"] == "Incorrect"]
        .groupby(["question_num", "question_label"])
        .size()
        .reset_index(name="incorrect_count")
    )
    all_q = pd.DataFrame({
        "question_num": list(question_label.keys()),
        "question_label": list(question_label.values()),
    })
    wrong_counts = all_q.merge(wrong_counts, on=["question_num", "question_label"], how="left")
    wrong_counts["incorrect_count"] = wrong_counts["incorrect_count"].fillna(0).astype(int)
    wrong_counts = wrong_counts.sort_values("incorrect_count", ascending=False)
    wrong_counts["pct_of_attempters"] = (
        (wrong_counts["incorrect_count"] / n_attempters * 100).round(1) if n_attempters else 0
    )
    fig, ax = plt.subplots(figsize=(10.4, 6.2))
    plot_df = wrong_counts.sort_values("incorrect_count", ascending=True)
    bars = ax.barh(plot_df["question_label"], plot_df["incorrect_count"], color=MAROON, edgecolor="white")
    xmax = max(int(plot_df["incorrect_count"].max()) + 3, 5) if len(plot_df) else 5
    for bar, n, pct in zip(bars, plot_df["incorrect_count"], plot_df["pct_of_attempters"]):
        ax.text(bar.get_width() + 0.12, bar.get_y() + bar.get_height() / 2, f"{int(n)}  ({pct}%)",
                va="center", fontsize=10)
    ax.set_xlabel("Incorrect answers")
    ax.set_title("Questions answered incorrectly most often")
    ax.set_xlim(0, xmax)
    sns.despine()
    fig.tight_layout()
    return fig, wrong_counts


def chart_avg_by_type(attempters: pd.DataFrame, passing_score: float):
    order = worker_type_order(attempters["user_type"])
    palette = worker_palette(order)
    means = [attempters.loc[attempters["user_type"] == t, "attempt_score"].mean() for t in order]
    counts = [int((attempters["user_type"] == t).sum()) for t in order]
    colors = [palette[t] for t in order]
    fig, ax = plt.subplots(figsize=PAIR_SIZE)
    bars = ax.bar(order, means, color=colors, edgecolor="white", width=0.52)
    for bar, m, c in zip(bars, means, counts):
        ax.text(bar.get_x() + bar.get_width() / 2, (m or 0) + 1.2, f"{m:.1f}%\nn={c}",
                ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax.axhline(passing_score, color="#666666", linestyle="--", linewidth=1, label=f"Passing ({passing_score:.0f}%)")
    ax.set_ylim(0, 110)
    ax.set_ylabel("Average assessment score (%)")
    ax.set_xlabel("User type")
    ax.set_title("Average score by user type")
    if len(order) > 2:
        ax.tick_params(axis="x", labelrotation=15)
    ax.legend(loc="lower right")
    sns.despine()
    fig.tight_layout()
    return fig, order, colors


def chart_type_pie(learners: pd.DataFrame, enrolled: int):
    order = worker_type_order(learners["user_type"])
    type_counts = learners["user_type"].value_counts().reindex(order).dropna()
    palette = worker_palette(order)
    fig, ax = plt.subplots(figsize=PAIR_SIZE)
    labels = [f"{idx}\n{int(val)} ({val / enrolled * 100:.1f}%)" for idx, val in type_counts.items()]
    colors = [palette.get(str(idx), "#6B7C8A") for idx in type_counts.index]
    ax.pie(
        type_counts.values, labels=labels, colors=colors, startangle=90,
        explode=[0.03] * len(type_counts), textprops={"fontsize": 11},
    )
    ax.set_title("Enrollment mix by user type")
    fig.tight_layout()
    return fig, type_counts


def chart_tenure(attempters: pd.DataFrame, passing_score: float):
    tenure_df = attempters.dropna(subset=["tenure_years", "attempt_score"]).copy()
    corr = tenure_df["tenure_years"].corr(tenure_df["attempt_score"]) if len(tenure_df) > 1 else np.nan
    fig, ax = plt.subplots(figsize=PAIR_SIZE)
    if len(tenure_df):
        order = worker_type_order(tenure_df["user_type"])
        sns.scatterplot(
            data=tenure_df, x="tenure_years", y="attempt_score", hue="user_type",
            hue_order=order, palette=worker_palette(order), s=70, alpha=0.85, ax=ax,
        )
        sns.regplot(
            data=tenure_df, x="tenure_years", y="attempt_score", scatter=False,
            color="#444444", line_kws={"linewidth": 2, "linestyle": "--"}, ax=ax,
        )
    ax.axhline(passing_score, color="#888888", linestyle=":", linewidth=1, label=f"Passing ({passing_score:.0f}%)")
    ax.set_xlabel("Years at company")
    ax.set_ylabel("Assessment score (%)")
    title_corr = f"{corr:.3f}" if pd.notna(corr) else "n/a"
    ax.set_title(f"Tenure vs assessment score\nCorrelation r = {title_corr}")
    ax.legend(title="User type", loc="lower right")
    sns.despine()
    fig.tight_layout()
    return fig, corr


def chart_failed_pie(failed_learners: pd.DataFrame):
    fail_by_type = failed_learners["user_type"].value_counts()
    fig, ax = plt.subplots(figsize=PAIR_SIZE)
    color_map = worker_palette(worker_type_order(failed_learners["user_type"]))
    if len(fail_by_type) == 0:
        ax.text(0.5, 0.5, "No failed learners", ha="center", va="center")
        ax.axis("off")
    else:
        colors = [color_map.get(str(idx), "#888888") for idx in fail_by_type.index]
        labels = [
            f"{idx}\n{val} of {len(failed_learners)} ({val / len(failed_learners) * 100:.1f}%)"
            for idx, val in fail_by_type.items()
        ]
        ax.pie(
            fail_by_type.values, labels=labels, colors=colors, startangle=90,
            explode=[0.04] * len(fail_by_type), textprops={"fontsize": 11},
        )
    ax.set_title(f"Who failed (n={len(failed_learners)})")
    fig.tight_layout()
    return fig, fail_by_type


def chart_failed_rate(attempters: pd.DataFrame, fail_by_type: pd.Series):
    order = worker_type_order(attempters["user_type"])
    color_map = worker_palette(order)
    colors = [color_map.get(t, "#6B7C8A") for t in order]
    counts = [int(fail_by_type.get(t, 0)) for t in order]
    rates = []
    for t in order:
        n_att = int((attempters["user_type"] == t).sum())
        n_fail = int(fail_by_type.get(t, 0))
        rates.append(n_fail / n_att * 100 if n_att else 0)

    fig, axes = plt.subplots(1, 2, figsize=PAIR_SIZE)
    bars = axes[0].bar(order, counts, color=colors, edgecolor="white", width=0.55)
    for bar, n in zip(bars, counts):
        axes[0].text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.08, str(n),
                     ha="center", va="bottom", fontsize=12, fontweight="bold")
    axes[0].set_ylim(0, max(counts + [1]) + 2)
    axes[0].set_ylabel("Failed learners")
    axes[0].set_title("Failed headcount by type")
    sns.despine(ax=axes[0])

    bars2 = axes[1].bar(order, rates, color=colors, edgecolor="white", width=0.55)
    for bar, r, t in zip(bars2, rates, order):
        n_att = int((attempters["user_type"] == t).sum())
        n_fail = int(fail_by_type.get(t, 0))
        axes[1].text(
            bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.4,
            f"{r:.1f}%\n({n_fail}/{n_att})", ha="center", va="bottom", fontsize=10, fontweight="bold",
        )
    axes[1].set_ylim(0, max(rates + [1]) + 8)
    axes[1].set_ylabel("Failure rate among participants (%)")
    axes[1].set_title("Failure rate within each type")
    sns.despine(ax=axes[1])
    fig.suptitle("Failures by user type", fontsize=13, fontweight="bold", y=1.02)
    fig.tight_layout()
    return fig


def zip_charts(chart_store: dict) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in CHART_ORDER:
            if name in chart_store:
                zf.writestr(name, chart_store[name])
        for name, data in chart_store.items():
            if name not in CHART_ORDER:
                zf.writestr(name, data)
    buf.seek(0)
    return buf.getvalue()


def main() -> None:
    st.set_page_config(
        page_title="Customer Operations Dashboard",
        layout="wide",
        initial_sidebar_state="expanded",
    )
    sns.set_theme(style="whitegrid", context="notebook")
    apply_style()

    st.markdown(
        """
        <div class="hero">
          <h1>Customer Operations Dashboard</h1>
          <p>Automated reporting from ERP, LMS and Compliance Data.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="notice-tile">Upload a file to generate charts. Your data is not saved or shared.</div>',
        unsafe_allow_html=True,
    )

    with st.sidebar:
        st.subheader("Upload")
        uploaded = st.file_uploader("CSV or Excel file", type=["csv", "xlsx", "xls"])
        st.divider()
        if SAMPLE_CSV.exists():
            st.download_button(
                "Download sample CSV",
                data=SAMPLE_CSV.read_bytes(),
                file_name="sample_quiz_export.csv",
                mime="text/csv",
            )
        st.divider()
        st.subheader("Settings")
        passing_score = st.number_input("Passing score (%)", min_value=1.0, max_value=100.0, value=80.0, step=1.0)
        reference_date = datetime.today().date()
        st.divider()
        st.subheader("File format")
        st.markdown(
            "Upload a monthly or quarterly export that matches the sample CSV.\n\n"
            "- Use **CSV** or **Excel** (`.xlsx` / `.xls`).\n"
            "- Keep the **same column names** as the sample file.\n"
            "- One row per learner per question.\n"
            "- Hire dates: **MM/DD/YYYY**, for example 03/15/2018."
        )
        st.markdown("**Expected columns**")
        st.markdown(
            "- User - User ID\n"
            "- Attempt Number, Status, Score, and Passed\n"
            "- Question and Correct / Incorrect response\n"
            "- User Type and Hire Date"
        )

    if uploaded is not None:
        try:
            df = read_upload(uploaded)
        except Exception as exc:
            st.error(f"Could not read the uploaded file: {exc}")
            return
    elif SAMPLE_CSV.exists():
        df = strip_pii(pd.read_csv(SAMPLE_CSV))
    else:
        st.info("Upload a CSV file to generate the dashboard.")
        return

    missing = validate_columns(df)
    if missing:
        st.error("The file is missing required columns:")
        st.write(missing)
        return

    work, latest_rows, learners, question_label = prepare_frames(
        df, passing_score, pd.Timestamp(reference_date)
    )
    unparsed_hire = int(learners["hire_date"].isna().sum())
    if unparsed_hire:
        st.warning(
            f"{unparsed_hire} learner(s) have a missing or invalid hire date. "
            "Use MM/DD/YYYY, for example 03/15/2018. Tenure charts skip those learners."
        )

    enrolled = int(learners["user_id"].nunique())
    participated = int(learners["attempted"].sum())
    not_completed = enrolled - participated
    participation_rate = participated / enrolled * 100 if enrolled else 0
    attempters = learners[learners["attempted"]].copy()
    pass_count = int((attempters["passed"] == "Yes").sum()) if len(attempters) else 0
    fail_count = int((attempters["passed"] == "No").sum()) if len(attempters) else 0
    if len(attempters) and pass_count + fail_count == 0:
        pass_count = int((attempters["attempt_score"] >= passing_score).sum())
        fail_count = int((attempters["attempt_score"] < passing_score).sum())
    pass_rate = pass_count / participated * 100 if participated else 0
    fail_rate = fail_count / participated * 100 if participated else 0

    kpi_strip([
        ("Enrollment", str(enrolled), "Unique User IDs"),
        ("Participation", str(participated), f"{participation_rate:.1f}% of enrollment"),
        ("Not completed", str(not_completed), f"{(100 - participation_rate):.1f}% of enrollment"),
        ("Passed", str(pass_count), f"{pass_rate:.1f}% of participants"),
        ("Failed", str(fail_count), f"{fail_rate:.1f}% of participants"),
    ])

    chart_store: dict[str, bytes] = {}

    left, right = st.columns(2)
    with left:
        render_chart(
            chart_completion(enrolled, participated, not_completed, participation_rate),
            "01_completion_rate.png",
            chart_store,
            "Participation vs enrollment",
            "Shows how many enrolled learners completed an attempt versus those who have not finished.",
        )
    with right:
        if len(attempters):
            fig_scores, _ = chart_score_distribution(attempters, passing_score)
            render_chart(
                fig_scores,
                "08_score_distribution.png",
                chart_store,
                "Score breakdown",
                "How many people received each score. Green bars passed; orange bars did not meet the passing score.",
            )
        else:
            st.warning("No scored attempts in this file.")

    left, right = st.columns(2)
    with left:
        render_chart(
            chart_pass_fail(pass_count, fail_count, participated, passing_score),
            "02_pass_vs_fail.png",
            chart_store,
            "Pass vs fail",
            "Share of participants who met the passing score on their latest attempt.",
        )
    with right:
        if len(attempters):
            fig_avg, _, _ = chart_avg_by_type(attempters, passing_score)
            render_chart(
                fig_avg,
                "04_avg_score_by_user_type.png",
                chart_store,
                "Average score by user type",
                "Compares mean assessment scores across every user type in the file.",
            )

    answers = latest_rows[latest_rows["attempt_score"].notna() & latest_rows["question_num"].notna()].copy()
    fig_q, _ = chart_questions_wrong(answers, question_label, int(answers["user_id"].nunique()) if len(answers) else 0)
    render_chart(
        fig_q,
        "03_questions_wrong_most.png",
        chart_store,
        "Questions missed most often",
        "Ranks questions by incorrect answers on each learner’s latest attempt.",
    )

    left, right = st.columns(2)
    fig_pie, _ = chart_type_pie(learners, enrolled)
    with left:
        render_chart(
            fig_pie,
            "06_worker_type_pie.png",
            chart_store,
            "Enrollment mix",
            "Headcount split of enrolled learners by user type.",
        )
    fig_ten, corr = chart_tenure(attempters, passing_score)
    with right:
        tenure_note = (
            f" Each point is one participant. Tenure is years from hire date to today"
            + (f"; correlation r = {corr:.3f}." if pd.notna(corr) else ".")
        )
        render_chart(
            fig_ten,
            "07_tenure_vs_score.png",
            chart_store,
            "Tenure vs assessment score",
            "Scatterplot of years at the company against latest score." + tenure_note,
        )

    failed = learners[learners["passed"] == "No"].copy()
    if len(failed) == 0 and len(attempters):
        failed = learners[learners["attempted"] & (learners["attempt_score"] < passing_score)].copy()

    left, right = st.columns(2)
    fig_fp, fail_by_type = chart_failed_pie(failed)
    with left:
        render_chart(
            fig_fp,
            "09_failed_by_user_type.png",
            chart_store,
            "Failures by user type",
            "Of learners who failed, how many belonged to each user type.",
        )
    if len(attempters):
        with right:
            render_chart(
                chart_failed_rate(attempters, fail_by_type),
                "09b_failed_rate_by_user_type.png",
                chart_store,
                "Failure rate within each user type",
                "Failed headcount and the share of participants who failed in each group.",
            )

    st.markdown("---")
    if chart_store:
        st.download_button(
            "Download all charts (ZIP)",
            data=zip_charts(chart_store),
            file_name="monthly_performance_charts.zip",
            mime="application/zip",
        )


if __name__ == "__main__":
    main()
