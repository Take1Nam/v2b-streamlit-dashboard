from __future__ import annotations

from datetime import date

import altair as alt
import pandas as pd
import streamlit as st

from dashboard.calculations import break_even_extra_revenue, calculate_npv, simple_payback
from dashboard.data import economic_row, load_core, load_dispatch, scenario_row


st.set_page_config(
    page_title="V2B 사전타당성 대시보드",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .block-container {padding-top: 1.4rem; padding-bottom: 3rem; max-width: 1500px;}
    [data-testid="stSidebar"] {border-right: 1px solid rgba(255,255,255,.08);}
    [data-testid="stMetric"] {
        background: linear-gradient(145deg, rgba(24,43,67,.92), rgba(13,28,46,.92));
        border: 1px solid rgba(132,165,198,.16); border-radius: 14px; padding: 14px 16px;
    }
    [data-testid="stMetricValue"] {font-size: 1.55rem;}
    .hero {
        background: radial-gradient(circle at 86% 0%, rgba(32,201,177,.24), transparent 34%),
                    linear-gradient(135deg, #14243a, #0b1728);
        border: 1px solid rgba(32,201,177,.25); border-radius: 20px; padding: 26px 30px;
        margin: 2px 0 20px 0;
    }
    .hero h1 {font-size: 2.25rem; margin: 0 0 8px 0; letter-spacing: -.04em;}
    .hero p {color: #afc2d8; margin: 0; font-size: 1.03rem;}
    .decision {font-weight: 800; color: #65e4cf; letter-spacing: .02em;}
    .synthetic {
        background: rgba(245,158,11,.10); border: 1px solid rgba(245,158,11,.34);
        border-radius: 12px; color: #ffd48a; padding: 10px 13px; margin: 8px 0 18px 0;
    }
    .callout {
        border-left: 4px solid #20c9b1; background: rgba(32,201,177,.07);
        border-radius: 0 10px 10px 0; padding: 13px 16px; margin: 12px 0;
    }
    .danger {border-left-color: #fb7185; background: rgba(251,113,133,.08);}
    .small-muted {font-size: .84rem; color: #8fa5bd;}
    div[data-testid="stDataFrame"] {border: 1px solid rgba(132,165,198,.14); border-radius: 10px;}
    </style>
    """,
    unsafe_allow_html=True,
)

SCENARIO_LABELS = {
    "BASE": "BASE · 기준",
    "FIXED_ESS_50": "고정형 ESS 50 kW",
    "FIXED_ESS_100": "고정형 ESS 100 kW",
    "V2B": "V2B",
    "V2B_COMFORT": "V2B + 쾌적성",
}
COLORS = {
    "BASE": "#94A3B8",
    "FIXED_ESS_50": "#20C9B1",
    "FIXED_ESS_100": "#38BDF8",
    "V2B": "#F59E0B",
    "V2B_COMFORT": "#FB7185",
}
BAND_LABELS = {"optimistic": "낙관", "base": "기준", "conservative": "보수"}


def won(value: float, compact: bool = True) -> str:
    value = float(value)
    if not compact:
        return f"{value:,.0f}원"
    magnitude = abs(value)
    if magnitude >= 100_000_000:
        return f"{value / 100_000_000:,.2f}억원"
    if magnitude >= 10_000:
        return f"{value / 10_000:,.0f}만원"
    return f"{value:,.0f}원"


def section(title: str, caption: str | None = None) -> None:
    st.subheader(title)
    if caption:
        st.caption(caption)


def base_chart(chart: alt.Chart) -> alt.Chart:
    return chart.configure_view(strokeOpacity=0).configure_axis(
        gridColor="#243449", domainColor="#52667f", labelColor="#b9c9db", titleColor="#dce8f5"
    ).configure_legend(labelColor="#dce8f5", titleColor="#dce8f5")


data = load_core()
scenarios: pd.DataFrame = data["scenario"]  # type: ignore[assignment]
economic: pd.DataFrame = data["economic"]  # type: ignore[assignment]
sensitivity: pd.DataFrame = data["sensitivity"]  # type: ignore[assignment]
comfort: pd.DataFrame = data["comfort"]  # type: ignore[assignment]
trace: pd.DataFrame = data["trace"]  # type: ignore[assignment]
run_summary: dict = data["run_summary"]  # type: ignore[assignment]

with st.sidebar:
    st.markdown("## ⚡ V2B Decision Lab")
    st.caption("합성 데이터 기반 사전타당성 분석")
    page = st.radio(
        "화면",
        ["Executive Brief", "기술 검증", "경제성", "가정 탐색", "쾌적성·실증", "검증·출처"],
        label_visibility="collapsed",
    )
    st.divider()
    st.markdown("**PM 최종 판정**")
    st.success("APPROVED · 사전타당성")
    st.error("REAL · NOT READY")
    st.caption("검증일 2026-08-11 · Task 1~5 릴리스")

st.markdown(
    '<div class="synthetic">⚠️ 모든 결과는 <b>SYNTHETIC_PRE_FEASIBILITY</b>입니다. '
    '실측 성과·확정 수익·투자 승인으로 표현할 수 없습니다.</div>',
    unsafe_allow_html=True,
)


if page == "Executive Brief":
    st.markdown(
        """
        <div class="hero">
          <h1>V2B 사전타당성 의사결정판</h1>
          <p><span class="decision">기술 GO · 투자 HOLD · 실증 GO</span> — 구현 가능성은 확인했고,
          현 가정만으로 CAPEX 회수는 어려우므로 실데이터 파일럿으로 다음 판단 근거를 확보합니다.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    base = scenario_row(scenarios, "BASE")
    v2b = scenario_row(scenarios, "V2B")
    v2b_econ = economic_row(economic, "V2B")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("기준 연 최대피크", f"{base['baseline_peak_kw']:.2f} kW")
    c2.metric("V2B 연 최대피크 저감", f"{v2b['peak_reduction_kw']:.2f} kW", help="연간 최대값 기준")
    c3.metric("출발 SOC 목표 성공", f"{v2b['departure_soc_success_pct']:.0f}%", delta="실패 0건")
    c4.metric("V2B 기준 NPV · 10년", won(v2b_econ["npv_10yr_krw"]), delta="투자 HOLD", delta_color="inverse")

    section("한눈에 보는 시나리오", "승인된 Task 4 운영 결과와 Task 5 경제성 기준 밴드")
    chart_data = scenarios.loc[scenarios["scenario"].ne("BASE"), ["scenario", "peak_reduction_kw", "bill_savings_krw"]].copy()
    chart_data["시나리오"] = chart_data["scenario"].map(SCENARIO_LABELS)
    chart_data["색상"] = chart_data["scenario"].map(COLORS)
    left, right = st.columns(2)
    with left:
        peak_chart = (
            alt.Chart(chart_data)
            .mark_bar(cornerRadiusEnd=5)
            .encode(
                x=alt.X("peak_reduction_kw:Q", title="연 최대피크 저감 (kW)"),
                y=alt.Y("시나리오:N", sort=None, title=None),
                color=alt.Color("색상:N", scale=None, legend=None),
                tooltip=["시나리오:N", alt.Tooltip("peak_reduction_kw:Q", title="저감 kW", format=",.2f")],
            )
            .properties(height=245)
        )
        st.altair_chart(base_chart(peak_chart), width="stretch")
    with right:
        saving_chart = (
            alt.Chart(chart_data)
            .mark_bar(cornerRadiusEnd=5)
            .encode(
                x=alt.X("bill_savings_krw:Q", title="연간 전기요금 절감 (원)"),
                y=alt.Y("시나리오:N", sort=None, title=None),
                color=alt.Color("색상:N", scale=None, legend=None),
                tooltip=["시나리오:N", alt.Tooltip("bill_savings_krw:Q", title="절감액", format=",")],
            )
            .properties(height=245)
        )
        st.altair_chart(base_chart(saving_chart), width="stretch")

    st.markdown(
        '<div class="callout"><b>핵심 해석</b><br>V2B는 충·방전과 출발 SOC 제약을 만족했지만 '
        '방전 시점이 연간 최대피크와 겹치지 않아 최대피크 저감은 0 kW였습니다. 연간 운영 순편익은 '
        f'{won(v2b["net_benefit_krw"], False)}이나, OPEX 반영 후 현금흐름은 '
        f'{won(v2b_econ["annual_cash_krw"], False)}으로 음수입니다.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="callout danger"><b>발표 결론</b><br>“경제성이 없다”로 끝내기보다, '
        '“현재 합성 가정에서는 투자 조건이 성립하지 않았고, 피크 동시성·추가 수익·실제 CAPEX를 '
        '파일럿에서 검증해야 한다”로 제시합니다.</div>',
        unsafe_allow_html=True,
    )


elif page == "기술 검증":
    st.title("기술 검증")
    st.caption("연간 결과와 선택일의 15분 운전 흐름을 함께 확인합니다.")
    selected = st.selectbox(
        "시나리오",
        scenarios["scenario"].tolist(),
        index=scenarios["scenario"].tolist().index("V2B"),
        format_func=lambda x: SCENARIO_LABELS[x],
    )
    row = scenario_row(scenarios, selected)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("운영 후 최대피크", f"{row['post_peak_kw']:.2f} kW")
    c2.metric("연 최대피크 저감", f"{row['peak_reduction_kw']:.2f} kW")
    c3.metric("방전량", f"{row['discharge_kwh']:,.0f} kWh")
    failures = int(row["departure_failures"])
    c4.metric("출발 SOC 실패", f"{failures}건", delta="제약 충족" if failures == 0 and selected.startswith("V2B") else None)

    dispatch = load_dispatch()
    subset = dispatch.loc[dispatch["scenario"].eq(selected)].copy()
    peak_day = subset.loc[subset["grid_after_kw"].idxmax(), "date"]
    chosen_date = st.date_input(
        "표시 날짜",
        value=peak_day,
        min_value=subset["date"].min(),
        max_value=subset["date"].max(),
        help="기본값은 해당 시나리오에서 계통 부하가 가장 높은 날입니다.",
    )
    if isinstance(chosen_date, tuple):
        chosen_date = chosen_date[0]
    day = subset.loc[subset["date"].eq(chosen_date)].copy()
    series = day.melt(
        id_vars=["timestamp_kst"],
        value_vars=["building_kw", "grid_after_kw", "ev_discharge_kw", "ess_discharge_kw", "hvac_boost_kw"],
        var_name="계열",
        value_name="kW",
    )
    labels = {
        "building_kw": "건물 부하",
        "grid_after_kw": "운영 후 계통 부하",
        "ev_discharge_kw": "EV 방전",
        "ess_discharge_kw": "ESS 방전",
        "hvac_boost_kw": "냉방 보강",
    }
    series["계열"] = series["계열"].map(labels)
    line = (
        alt.Chart(series)
        .mark_line(strokeWidth=2)
        .encode(
            x=alt.X("timestamp_kst:T", title="시간"),
            y=alt.Y("kW:Q", title="전력 (kW)"),
            color=alt.Color("계열:N", title=None),
            tooltip=[alt.Tooltip("timestamp_kst:T", title="시각"), "계열:N", alt.Tooltip("kW:Q", format=",.2f")],
        )
        .properties(height=390)
        .interactive()
    )
    st.altair_chart(base_chart(line), width="stretch")

    section("검증 판정")
    a, b, c = st.columns(3)
    a.success("Task 4 자동 테스트\n\n**32 / 32 PASS**")
    b.success("출발 SOC 제약\n\n**실패 0건**")
    c.success("쾌적성 시나리오\n\n**BASE 피크 이하 유지**")
    if selected == "V2B":
        st.info("V2B가 방전하지 않은 것이 아닙니다. 연중 방전량은 존재하지만, 연 최대피크가 발생한 15분과 방전 효과가 겹치지 않아 ‘연 최대피크 저감’이 0 kW입니다.")


elif page == "경제성":
    st.title("경제성")
    st.caption("승인된 비용 가정과 10년 현금흐름 결과입니다. 모든 밴드에서 단순회수는 불가능했습니다.")
    selection = st.selectbox(
        "상세 시나리오", economic["scenario"].tolist(), index=2, format_func=lambda x: SCENARIO_LABELS[x]
    )
    erow = economic_row(economic, selection)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("초기 CAPEX", won(erow["capex_krw"]))
    c2.metric("연 OPEX", won(erow["opex_annual_krw"]))
    c3.metric("연 현금흐름", won(erow["annual_cash_krw"]), delta="음수" if erow["annual_cash_krw"] < 0 else "양수", delta_color="inverse")
    c4.metric("10년 기준 NPV", won(erow["npv_10yr_krw"]), delta="미회수", delta_color="inverse")

    section("민감도 밴드별 NPV", "low/base/high 가정은 낙관/기준/보수 밴드로 표시합니다.")
    sens = sensitivity.copy()
    sens["시나리오"] = sens["scenario"].map(SCENARIO_LABELS)
    sens["가정 밴드"] = sens["band"].map(BAND_LABELS)
    npv_chart = (
        alt.Chart(sens)
        .mark_bar(cornerRadiusEnd=3)
        .encode(
            x=alt.X("가정 밴드:N", sort=["낙관", "기준", "보수"], title=None),
            xOffset="시나리오:N",
            y=alt.Y("npv_10yr_krw:Q", title="10년 NPV (원)"),
            color=alt.Color("시나리오:N", scale=alt.Scale(range=list(COLORS.values())), title=None),
            tooltip=["시나리오:N", "가정 밴드:N", alt.Tooltip("npv_10yr_krw:Q", title="NPV", format=",")],
        )
        .properties(height=390)
    )
    st.altair_chart(base_chart(npv_chart), width="stretch")

    section("V2B 연간 가치 구조", "Task 4 운영 순편익에서 Task 5 연 OPEX를 차감한 기준값")
    v2b_s = scenario_row(scenarios, "V2B")
    v2b_e = economic_row(economic, "V2B")
    drivers = pd.DataFrame(
        {
            "항목": ["전기요금 절감", "배터리 열화비", "충방전 손실비", "연 OPEX", "최종 연 현금흐름"],
            "금액": [
                v2b_s["bill_savings_krw"],
                -v2b_s["degradation_cost_krw"],
                -v2b_s["loss_cost_krw"],
                -v2b_e["opex_annual_krw"],
                v2b_e["annual_cash_krw"],
            ],
        }
    )
    drivers["구분"] = drivers["금액"].apply(lambda x: "편익" if x >= 0 else "비용")
    driver_chart = (
        alt.Chart(drivers)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            x=alt.X("금액:Q", title="연간 금액 (원)"),
            y=alt.Y("항목:N", sort=None, title=None),
            color=alt.Color("구분:N", scale=alt.Scale(domain=["편익", "비용"], range=["#20C9B1", "#FB7185"]), legend=None),
            tooltip=["항목:N", alt.Tooltip("금액:Q", format=",")],
        )
        .properties(height=270)
    )
    st.altair_chart(base_chart(driver_chart), width="stretch")
    st.dataframe(
        sens.loc[sens["scenario"].eq(selection), ["가정 밴드", "capex_krw", "opex_annual_krw", "annual_cash_krw", "npv_10yr_krw"]],
        width="stretch",
        hide_index=True,
        column_config={
            "capex_krw": st.column_config.NumberColumn("CAPEX", format="localized"),
            "opex_annual_krw": st.column_config.NumberColumn("연 OPEX", format="localized"),
            "annual_cash_krw": st.column_config.NumberColumn("연 현금흐름", format="localized"),
            "npv_10yr_krw": st.column_config.NumberColumn("10년 NPV", format="localized"),
        },
    )


elif page == "가정 탐색":
    st.title("가정 탐색 · What-if")
    st.warning("이 화면의 결과는 승인된 Task 5 결과가 아닌 ‘비검증 탐색값’입니다. 발표 본문 수치로 사용하려면 별도 근거와 재검증이 필요합니다.")
    target = st.selectbox(
        "탐색 시나리오", economic["scenario"].tolist(), index=2, format_func=lambda x: SCENARIO_LABELS[x]
    )
    approved = economic_row(economic, target)
    left, right = st.columns([1, 1.45], gap="large")
    with left:
        st.markdown("#### 입력 가정")
        capex_mult = st.slider("CAPEX 배율", 0.50, 1.50, 1.00, 0.05)
        opex_mult = st.slider("OPEX 배율", 0.50, 1.50, 1.00, 0.05)
        extra_revenue_m = st.slider("추가 연간 수익 (백만원)", 0.0, 15.0, 0.0, 0.5, help="DR·충전서비스 등 현재 승인 모델에 없는 수익")
        discount_pct = st.slider("할인율 (%)", 0.0, 10.0, float(approved["discount_rate"] * 100), 0.1)
        analysis_years = st.slider("분석기간 (년)", 5, 15, 10)
        residual_pct = st.slider("잔존가치율 (%)", 0.0, 20.0, float(approved["residual_value_krw"] / approved["capex_krw"] * 100), 0.5)

    capex = float(approved["capex_krw"]) * capex_mult
    opex = float(approved["opex_annual_krw"]) * opex_mult
    operational_net = float(approved["task4_operational_net_krw"])
    current_cash = operational_net - opex
    annual_cash = current_cash + extra_revenue_m * 1_000_000
    rate = discount_pct / 100
    residual = capex * residual_pct / 100
    explored_npv = calculate_npv(capex, annual_cash, rate, analysis_years, residual)
    payback = simple_payback(capex, annual_cash)
    required_extra = break_even_extra_revenue(capex, current_cash, rate, analysis_years, residual)

    with right:
        st.markdown("#### 탐색 결과")
        a, b = st.columns(2)
        a.metric("탐색 NPV", won(explored_npv), delta="비검증")
        b.metric("연 현금흐름", won(annual_cash))
        c, d = st.columns(2)
        c.metric("단순 회수기간", f"{payback:.1f}년" if payback else "회수 불가")
        d.metric("NPV 0 필요 추가수익", f"연 {won(required_extra)}")
        comparison = pd.DataFrame(
            {
                "구분": ["승인 기준", "탐색값"],
                "NPV": [float(approved["npv_10yr_krw"]), explored_npv],
                "상태": ["승인 결과", "비검증 탐색"],
            }
        )
        compare_chart = (
            alt.Chart(comparison)
            .mark_bar(cornerRadiusEnd=5, size=55)
            .encode(
                x=alt.X("구분:N", title=None),
                y=alt.Y("NPV:Q", title="NPV (원)"),
                color=alt.Color("상태:N", scale=alt.Scale(domain=["승인 결과", "비검증 탐색"], range=["#64748B", "#F59E0B"]), legend=None),
                tooltip=["구분:N", alt.Tooltip("NPV:Q", format=",")],
            )
            .properties(height=250)
        )
        st.altair_chart(base_chart(compare_chart), width="stretch")

    st.info("탐색기는 Task 4 운영 순편익을 고정합니다. 차량 수·방전 전략·피크 저감량은 임의로 확대하지 않으며, 교체비는 포함하지 않습니다. 정식 수치화 시 교체주기와 추가 수익 근거를 모델에 다시 반영해야 합니다.")


elif page == "쾌적성·실증":
    st.title("쾌적성·실증")
    st.caption("냉방 보강은 피크 제약을 지켰지만 절감액 일부를 사용합니다. 생산성·만족도 편익은 아직 미실측입니다.")
    comfort_values = comfort.set_index("item")["value"]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("적용 기간", f"{int(float(comfort_values['event_days']))}일")
    c2.metric("일일 보강", f"{int(float(comfort_values['event_minutes_per_day']))}분")
    c3.metric("냉방 보강 전력", f"{float(comfort_values['hvac_boost_kw']):.1f} kW")
    c4.metric("연 보강 전력량", f"{float(comfort_values['hvac_boost_kwh_total']):,.1f} kWh")

    v2b = scenario_row(scenarios, "V2B")
    comfort_s = scenario_row(scenarios, "V2B_COMFORT")
    compare = pd.DataFrame(
        {
            "시나리오": ["V2B", "V2B + 쾌적성"],
            "전기요금 절감": [v2b["bill_savings_krw"], comfort_s["bill_savings_krw"]],
            "Task 4 운영 순편익": [v2b["net_benefit_krw"], comfort_s["net_benefit_krw"]],
        }
    ).melt("시나리오", var_name="지표", value_name="금액")
    comfort_chart = (
        alt.Chart(compare)
        .mark_bar(cornerRadiusEnd=4)
        .encode(
            x=alt.X("시나리오:N", title=None),
            xOffset="지표:N",
            y=alt.Y("금액:Q", title="연간 금액 (원)"),
            color=alt.Color("지표:N", scale=alt.Scale(range=["#38BDF8", "#20C9B1"]), title=None),
            tooltip=["시나리오:N", "지표:N", alt.Tooltip("금액:Q", format=",")],
        )
        .properties(height=330)
    )
    st.altair_chart(base_chart(comfort_chart), width="stretch")
    st.markdown(
        '<div class="callout danger"><b>쾌적성의 현재 비용</b><br>V2B 단독 대비 연간 전기요금 절감 '
        f'{won(float(comfort_values["comfort_extra_bill_vs_v2b_krw"]), False)}을 포기합니다. '
        '대신 실내 온도·만족도·생산성 편익은 측정하지 않았으므로 경제성에 더하지 않았습니다.</div>',
        unsafe_allow_html=True,
    )

    section("다음 파일럿에서 반드시 수집할 것")
    checklist = pd.DataFrame(
        [
            ("15분 실부하", "연 최대피크 발생 시점과 반복성", "최소 3개월, 가능하면 1년"),
            ("차량 연결·SOC·출발", "실제 가용 배터리와 출발 제약", "차량별 타임스탬프"),
            ("충전기·공사 견적", "CAPEX와 유지보수비 확정", "2개 이상 공급사"),
            ("DR·요금제 정산", "추가 수익의 계약 가능성", "단가·발령 횟수·패널티"),
            ("실내 온습도·설문", "쾌적성 편익과 불편 정량화", "대조일 포함"),
            ("배터리 열화", "방전량당 실제 비용 검증", "차종·보증조건 연계"),
        ],
        columns=["데이터", "판단 목적", "수집 기준"],
    )
    st.dataframe(checklist, width="stretch", hide_index=True)


else:
    st.title("검증·출처")
    st.caption("숫자의 재현성, 입력 일치, 발표 문구 허용 범위를 확인합니다.")
    manifest: pd.DataFrame = data["manifest"]  # type: ignore[assignment]
    acceptance: pd.DataFrame = data["acceptance"]  # type: ignore[assignment]
    reconciliation: pd.DataFrame = data["reconciliation"]  # type: ignore[assignment]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Task 4 테스트", "32 / 32", delta="PASS")
    c2.metric("Task 5 테스트", "13 / 13", delta="PASS")
    c3.metric("입력 해시", f"{int(acceptance['status'].eq('MATCH').sum())} / {len(acceptance)}", delta="MATCH")
    c4.metric("발표 숫자 추적", f"{len(trace)}행")
    a, b = st.columns(2)
    a.success(f"루트 매니페스트 **{len(manifest)}개 파일** 검증 기준")
    b.success(f"Task 4 재계산 **{int(reconciliation['status'].eq('WITHIN').sum())}/{len(reconciliation)} WITHIN**")

    section("발표 숫자 추적표", "검색어를 입력하면 숫자·시나리오·출처·허용 문구를 함께 필터링합니다.")
    query = st.text_input("검색", placeholder="예: V2B, NPV, peak, 쾌적성")
    shown = trace.copy()
    if query:
        matched = shown.astype(str).apply(lambda col: col.str.contains(query, case=False, na=False)).any(axis=1)
        shown = shown.loc[matched]
    preferred = [
        "number_id", "value", "unit", "scenario", "band", "source_file", "source_column",
        "evidence_status", "allowed_wording", "forbidden_wording", "appears_in",
    ]
    st.dataframe(shown[[c for c in preferred if c in shown.columns]], width="stretch", hide_index=True, height=430)

    with st.expander("입력 파일 해시 일치", expanded=False):
        st.dataframe(acceptance, width="stretch", hide_index=True)
    with st.expander("Task 4 재계산 대조", expanded=False):
        st.dataframe(reconciliation, width="stretch", hide_index=True)
    with st.expander("릴리스 상태", expanded=False):
        st.json(run_summary)
    st.info("대시보드의 `data/`는 최종 검증 패키지에서 복제한 읽기 전용 스냅샷입니다. 대시보드에서 원본 CSV를 수정하지 않습니다.")

st.divider()
st.markdown(
    '<span class="small-muted">3조 V2B · Task 1~5 최종 검증 결과 기반 · '
    'APPROVED_SYNTHETIC_PRE_FEASIBILITY / NOT_READY_REAL</span>',
    unsafe_allow_html=True,
)
