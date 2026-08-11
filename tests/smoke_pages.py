from __future__ import annotations

from pathlib import Path

from streamlit.testing.v1 import AppTest


APP = str(Path(__file__).resolve().parents[1] / "app.py")
PAGES = ["Executive Brief", "기술 검증", "경제성", "가정 탐색", "쾌적성·실증", "검증·출처"]


for page in PAGES:
    app = AppTest.from_file(APP, default_timeout=60)
    app.run()
    app.sidebar.radio[0].set_value(page).run(timeout=60)
    assert not app.exception, f"{page}: {app.exception}"
    print(f"PAGE {page}: PASS")
