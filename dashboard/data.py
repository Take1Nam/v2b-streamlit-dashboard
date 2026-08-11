from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"


@st.cache_data(show_spinner=False)
def read_csv(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA_DIR / name)


@st.cache_data(show_spinner="15분 단위 운전 데이터를 불러오는 중입니다…")
def load_dispatch() -> pd.DataFrame:
    frame = pd.read_csv(DATA_DIR / "dispatch_15min_SYNTHETIC.csv")
    frame["timestamp_kst"] = pd.to_datetime(frame["timestamp_kst"], utc=True).dt.tz_convert("Asia/Seoul")
    frame["date"] = frame["timestamp_kst"].dt.date
    return frame


@st.cache_data(show_spinner=False)
def load_core() -> dict[str, object]:
    with (DATA_DIR / "run_summary.json").open(encoding="utf-8") as handle:
        run_summary = json.load(handle)
    return {
        "scenario": read_csv("scenario_summary_SYNTHETIC.csv"),
        "economic": read_csv("economic_results_SYNTHETIC.csv"),
        "sensitivity": read_csv("sensitivity_results_SYNTHETIC.csv"),
        "comfort": read_csv("comfort_results_SYNTHETIC.csv"),
        "trace": read_csv("presentation_number_trace.csv"),
        "reconciliation": read_csv("reconciliation_TASK4.csv"),
        "acceptance": read_csv("input_acceptance.csv"),
        "manifest": read_csv("PACKAGE_MANIFEST_SHA256_v02.csv"),
        "gate": read_csv("REWORK_ACCEPTANCE_GATE.csv"),
        "run_summary": run_summary,
    }


def scenario_row(frame: pd.DataFrame, scenario: str) -> pd.Series:
    return frame.loc[frame["scenario"].eq(scenario)].iloc[0]


def economic_row(frame: pd.DataFrame, scenario: str, band: str = "base") -> pd.Series:
    return frame.loc[frame["scenario"].eq(scenario) & frame["band"].eq(band)].iloc[0]

