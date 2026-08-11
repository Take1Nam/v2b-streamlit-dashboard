# V2B 사전타당성 분석 대시보드

Task 1~5 최종 검증 패키지의 승인 수치를 발표와 의사결정에 활용하기 위한 독립 실행형 Streamlit 대시보드입니다. 원본 검증 패키지를 수정하지 않으며, 포함 데이터는 모두 `SYNTHETIC_PRE_FEASIBILITY`입니다.

## 실행

Windows에서 `run_dashboard.bat`을 더블클릭하거나 PowerShell에서 다음을 실행합니다.

```powershell
py -3.11 -m pip install -r requirements.txt
py -3.11 -m streamlit run app.py
```

브라우저가 자동으로 열리지 않으면 `http://localhost:8501`로 접속합니다.

## GitHub·Streamlit Cloud 배포

1. 이 폴더 전체를 GitHub 저장소의 루트에 올립니다.
2. [Streamlit Community Cloud](https://share.streamlit.io/)에서 GitHub 계정을 연결합니다.
3. **Create app → Yup, I have an app**을 선택합니다.
4. Repository와 `main` 브랜치를 선택하고, Main file path에 `app.py`를 입력합니다.
5. **Advanced settings**에서 Python `3.11`을 선택한 뒤 Deploy를 누릅니다.

배포 후에는 `https://원하는이름.streamlit.app` 형태의 공개 주소를 공유할 수 있습니다. GitHub에 새 커밋을 push하면 배포 앱도 자동으로 갱신됩니다.

## 화면 구성

- Executive Brief: 기술 GO·투자 HOLD·실증 GO 결론과 핵심 숫자
- 기술 검증: 시나리오별 연 최대피크와 15분 운전 데이터
- 경제성: low/base/high NPV, 비용·편익 구조
- 가정 탐색: 승인 결과와 분리된 비검증 What-if 계산
- 쾌적성·실증: 냉방 보강 비용과 다음 파일럿 수집 항목
- 검증·출처: 테스트, 입력 해시, 숫자 추적표

## 주의

대시보드 수치는 실데이터 기반 사업성 확정값이 아닙니다. 발표에서는 “합성 데이터 기반 사전타당성 결과”로 표현하고, 실제 투자 결정 전 15분 실부하·차량 이용·SOC·견적·쾌적성 데이터를 다시 수집해 검증해야 합니다.

이 공개용 저장소에는 비밀번호나 API 키가 필요하지 않습니다. `.streamlit/secrets.toml`과 `.env`는 Git 추적에서 제외되어 있습니다.
