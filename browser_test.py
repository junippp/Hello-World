#!/usr/bin/env python3
"""
chewchew-lead-test/index.html 실제 동작 검증 (Chromium headless).
- 5개 아키타입(A~E)이 각각 기대 유형으로 판정되는지
- 320 / 390 / 1280px 에서 가로 스크롤이 없는지 (질문·결과 화면)
- 선택 후 220ms 자동 전환, 뒤로 가기, 진행률, 지표 바 렌더
- 콘솔 오류 0건

사용법:
  playwright 설치 + chromium 필요
  python3 chewchew-lead-test/browser_test.py
"""
import os
import sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = "file://" + os.path.join(HERE, "index.html")

ARCHETYPES = [
    ("A · 편식·거절", [0, 3, 0, 1, 0, 1, 3, 0, 0, 0], "고집 있는 나침반형"),
    ("B · 순둥이·체중", [4, 4, 1, 1, 0, 0, 1, 2, 1, 2], "착한 순둥이형"),
    ("C · 분리·소화", [0, 3, 2, 1, 0, 1, 3, 0, 0, 4], "따로국밥 소화력형"),
    ("D · 간식·맨밥", [2, 2, 4, 0, 2, 2, 2, 2, 3, 1], "간식·단맛·맨밥 의존형"),
    ("D · 맨밥만", [1, 1, 4, 0, 0, 1, 3, 2, 0, 1], "간식·단맛·맨밥 의존형"),
    ("E · 입 짧음", [3, 1, 3, 2, 1, 1, 4, 3, 4, 3], "입 짧은 소식·탐색형"),
]

FAILS = []


def check(cond, msg):
    if cond:
        print("  ✓ " + msg)
    else:
        print("  ✗ " + msg)
        FAILS.append(msg)


def answer_all(page, picks):
    page.click("#btn-start")
    for i, pick in enumerate(picks):
        page.wait_for_selector("#screen-quiz.is-active")
        opts = page.query_selector_all("#options .option")
        assert len(opts) == 5, "Q%d 선택지 %d개" % (i + 1, len(opts))
        opts[pick].click()
        page.wait_for_timeout(300)


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        print("Chromium:", browser.version)

        # ---------- 1) 아키타입별 판정 ----------
        print("\n[1] 5개 유형 판정")
        for label, picks, expect in ARCHETYPES:
            ctx = browser.new_context(viewport={"width": 390, "height": 844})
            page = ctx.new_page()
            console_errors = []
            page.on("console", lambda m: console_errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: console_errors.append(str(e)))
            page.goto(INDEX)
            answer_all(page, picks)
            page.click("#btn-preview")
            page.wait_for_selector("#screen-result.is-active")
            title = page.inner_text("#result-title").strip()
            bars = page.eval_on_selector_all("#metrics-block .bar", "els => els.length")
            missions = page.eval_on_selector_all(".mission", "els => els.length")
            check(title == expect, "%s → '%s' (기대 '%s')" % (label, title, expect))
            check(bars == 4, "%s · 지표 바 4개" % label)
            check(missions == 3, "%s · 관찰 미션 3개" % label)
            check(not console_errors, "%s · 콘솔 오류 0건 %s" % (label, console_errors or ""))
            ctx.close()

        # ---------- 2) 자동 전환 타이밍 ----------
        print("\n[2] 선택 → 220ms 자동 전환")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(INDEX)
        page.click("#btn-start")
        page.wait_for_selector("#screen-quiz.is-active")
        before = page.inner_text("#q-num")
        page.click("#options .option")
        page.wait_for_timeout(120)
        mid = page.inner_text("#q-num")
        page.wait_for_timeout(180)
        after = page.inner_text("#q-num")
        check(before == "Q1" and mid == "Q1" and after == "Q2",
              "120ms엔 같은 문항(%s), 300ms 뒤 다음 문항(%s)" % (mid, after))
        elapsed = page.evaluate("""() => performance.now()""")  # noop, keeps page alive
        ctx.close()

        # ---------- 3) 레이아웃 3종 ----------
        print("\n[3] 레이아웃 320 / 390 / 1280px")
        for width in (320, 390, 1280):
            ctx = browser.new_context(viewport={"width": width, "height": 900})
            page = ctx.new_page()
            page.goto(INDEX)
            intro_overflow = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            page.click("#btn-start")
            page.wait_for_selector("#screen-quiz.is-active")
            quiz_overflow = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            opt_overflow = page.evaluate(
                """() => Array.from(document.querySelectorAll('#options .option'))
                     .filter(el => el.scrollWidth > el.clientWidth + 1).length""")
            min_h = page.evaluate(
                """() => Math.min(...Array.from(document.querySelectorAll('#options .option'))
                     .map(el => el.getBoundingClientRect().height))""")
            page.click("#options .option")
            page.wait_for_timeout(300)
            # 모든 문항을 넘겨 결과까지
            for _ in range(9):
                page.click("#options .option")
                page.wait_for_timeout(260)
            page.click("#btn-preview")
            page.wait_for_selector("#screen-result.is-active")
            result_overflow = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            check(intro_overflow <= 0 and quiz_overflow <= 0 and result_overflow <= 0,
                  "%dpx · 가로 스크롤 없음 (인트로 %d / 질문 %d / 결과 %d)"
                  % (width, intro_overflow, quiz_overflow, result_overflow))
            check(opt_overflow == 0, "%dpx · 선택지 텍스트 넘침 %d개" % (width, opt_overflow))
            check(min_h >= 44, "%dpx · 선택지 최소 높이 %.1fpx (터치 44px 이상)" % (width, min_h))
            ctx.close()

        # ---------- 4) 10문항 · 진행률 · 뒤로 가기 ----------
        print("\n[4] 10문항 흐름 · 진행률 · 뒤로 가기")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(INDEX)
        page.click("#btn-start")
        labels = []
        parts = []
        for i in range(10):
            labels.append(page.inner_text("#progress-label").strip())
            parts.append(page.inner_text("#part-label").strip())
            page.click("#options .option")
            page.wait_for_timeout(280)
        check(labels[0] == "1 / 10" and labels[-1] == "10 / 10", "진행률 %s ~ %s" % (labels[0], labels[-1]))
        check(parts[0] == "1/3" and parts[-1] == "3/3", "파트 라벨 %s ~ %s" % (parts[0], parts[-1]))
        page.wait_for_selector("#screen-gate.is-active")
        check(page.is_visible("#screen-gate"), "10문항 뒤 리드 게이트 도달")
        page.click("#btn-gate-back")
        page.wait_for_selector("#screen-quiz.is-active")
        back_num = page.inner_text("#q-num")
        selected = page.eval_on_selector_all("#options .option.is-selected", "els => els.length")
        check(back_num == "Q10" and selected == 1, "게이트에서 돌아오면 Q10·이전 선택 유지")

        # 같은 답을 다시 골라 게이트로 돌아간 뒤 결과 화면으로
        page.click("#options .option")
        page.wait_for_timeout(300)
        page.wait_for_selector("#screen-gate.is-active")

        # ---------- 5) 결과 블록 ----------
        page.click("#btn-preview")
        page.wait_for_selector("#screen-result.is-active")
        h3s = page.eval_on_selector_all("#result-body .block h3", "els => els.map(e => e.textContent.trim())")
        check(len(h3s) >= 7, "결과 블록 %d개: %s" % (len(h3s), " / ".join(h3s)))
        widths_ok = page.evaluate(
            """() => Array.from(document.querySelectorAll('#metrics-block .bar__track'))
                 .every(t => { const f = t.querySelector('.bar__fill');
                   const w = f.getBoundingClientRect().width;
                   const p = t.getBoundingClientRect().width;
                   return w >= 0 && w <= p + 1; })""")
        check(widths_ok, "지표 바 폭이 트랙 안에 있음")
        ctx.close()

        # ---------- 6) 저장 · 재방문 복원 (5유형) ----------
        print("\n[6] localStorage 저장 · 재방문 복원")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(INDEX)
        answer_all(page, [3, 1, 3, 2, 1, 1, 4, 3, 4, 3])
        page.fill("#lead-name", "테스트")
        page.fill("#lead-contact", "test@example.com")
        page.check("#lead-consent")
        page.click("#btn-submit")
        page.wait_for_selector("#screen-result.is-active", timeout=5000)
        saved = page.evaluate(
            "() => JSON.parse(localStorage.getItem('chewchew-lead-test.last.v3') || 'null')")
        check(saved and saved["resultKey"] == "E", "제출 결과가 .last.v3 에 E 유형으로 저장")
        check(saved and "E" in saved["scores"], "저장된 scores 에 E 키 포함: %s" % (saved or {}).get("scores"))
        page.reload()
        resume_visible = page.is_visible("#btn-resume")
        resume_text = page.inner_text("#btn-resume") if resume_visible else ""
        check(resume_visible and "입 짧은 소식·탐색형" in resume_text,
              "재방문 시 '지난번 결과 다시 보기 · 입 짧은 소식·탐색형' 노출")
        page.click("#btn-resume")
        page.wait_for_selector("#screen-result.is-active")
        check(page.inner_text("#result-title").strip() == "입 짧은 소식·탐색형",
              "복원된 결과 화면 유형 일치")
        ctx.close()

        browser.close()

    print("\n" + ("실패 %d건: %s" % (len(FAILS), FAILS) if FAILS else "모든 브라우저 검증 통과 ✓"))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(run())
