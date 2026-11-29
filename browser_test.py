#!/usr/bin/env python3
"""
chewchew-lead-test/index.html 실제 동작 검증 (Chromium headless) — 10차 · 초압축 미니멀
- 5개 아키타입(A~E)이 각각 기대 유형으로 판정되는지
- 인트로: 훅 → h1 → 문제·해결 2줄 → 실적 배지 → 단일 CTA 흐름, 보이는 버튼 1개,
  본문 170자 이하, 390px 스크롤 높이 950px 이하(목표 850px)
- 결과: 3블록(유형+한 줄 결론 / 흔한 오해→진짜 이유 + 오늘의 한 상 / 성향 지표 4개 + 다음 단계 CTA),
  텍스트 450자 이하, 390px 스크롤 높이 1,500px 이하(목표 1,300px), 관찰 미션·기능 카드 없음
- E 유형의 소아과 안내는 하단 면책에만, 다른 유형에서는 숨김
- 320 / 390 / 1280px 가로 스크롤 0, 인트로·결과 문단 3줄 이하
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
SHOTS = os.path.normpath(os.path.join(HERE, "..", "chewchew-shots"))

# 이 환경은 시스템 라이브러리(nspr·nss 등)가 빠져 있어, 워크스페이스에 받아 둔
# 라이브러리 디렉터리가 있으면 브라우저 실행 전에 LD_LIBRARY_PATH 로 붙인다.
DEPS = os.path.normpath(os.path.join(HERE, "..", ".cache", "chromedeps", "usr", "lib", "x86_64-linux-gnu"))
if os.path.isdir(DEPS):
    os.environ["LD_LIBRARY_PATH"] = DEPS + (
        ":" + os.environ["LD_LIBRARY_PATH"] if os.environ.get("LD_LIBRARY_PATH") else ""
    )

ARCHETYPES = [
    ("A · 편식·거절", [0, 3, 0, 1, 0, 1, 3, 0, 0, 0], "고집 있는 나침반형"),
    ("B · 순둥이·체중", [4, 4, 1, 1, 0, 0, 1, 2, 1, 2], "착한 순둥이형"),
    ("C · 분리·소화", [0, 3, 2, 1, 0, 1, 3, 0, 0, 4], "따로국밥 소화력형"),
    ("D · 간식·맨밥", [2, 2, 4, 0, 2, 2, 2, 2, 3, 1], "간식·단맛·맨밥 의존형"),
    ("D · 맨밥만", [1, 1, 4, 0, 0, 1, 3, 2, 0, 1], "간식·단맛·맨밥 의존형"),
    ("E · 입 짧음", [3, 1, 3, 2, 1, 1, 4, 3, 4, 3], "입 짧은 소식·탐색형"),
]

INTRO_MAX_CHARS = 170
INTRO_MAX_HEIGHT = 950
RESULT_MAX_CHARS = 450
RESULT_MAX_HEIGHT = 1500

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


def max_paragraph_lines(page, selector):
    return page.evaluate("""(sel) => {
        const lh = el => parseFloat(getComputedStyle(el).lineHeight) || 0;
        let worst = 0, text = "";
        document.querySelectorAll(sel).forEach(el => {
            if (el.offsetParent === null) return;
            const h = el.getBoundingClientRect().height;
            const l = Math.round(h / lh(el));
            if (l > worst) { worst = l; text = el.textContent.trim().slice(0, 26); }
        });
        return { worst: worst, text: text };
    }""", selector)


def screen_height(page, sel):
    return page.evaluate("(s) => document.querySelector(s).scrollHeight", sel)


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        print("Chromium:", browser.version)

        # ---------- 1) 5개 유형 판정 + 결과 3블록 ----------
        print("\n[1] 5개 유형 판정 · 결과 3블록")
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
            page.wait_for_timeout(500)

            title = page.inner_text("#result-title").strip()
            tagline = page.inner_text("#result-tagline").strip()
            closing = page.inner_text("#result-closing").strip()
            bars = page.eval_on_selector_all("#metrics-block .bar", "els => els.length")
            values = page.eval_on_selector_all("#metrics-block .bar__value", "els => els.map(e => e.textContent.trim())")
            notes = page.eval_on_selector_all("#metrics-block .bar__note", "els => els.length")
            avoid = page.eval_on_selector_all("#rx-block .avoid span", "els => els.map(e => e.textContent.trim())")
            menu = page.inner_text("#rx-block .rx__menu").strip()
            h2s = page.eval_on_selector_all("#result-body section", "els => els.map(e => e.id)")
            missions = page.eval_on_selector_all(".mission, .rx__detail", "els => els.length")
            cards = page.eval_on_selector_all(".next__points, .next__card, .prog__card", "els => els.length")
            link = page.get_attribute("#result-next .brandcta", "href")
            cta_text = page.inner_text("#result-next .brandcta").strip()
            safety_visible = page.is_visible("#result-safety")
            safety_text = page.inner_text("#result-safety") if safety_visible else ""
            result_chars = len("".join(page.inner_text("#screen-result").split()))
            result_h = screen_height(page, "#screen-result")

            check(title == expect, "%s → '%s' (기대 '%s')" % (label, title, expect))
            check(bool(tagline) and bool(closing), "%s · 부제 + 한 줄 결론" % label)
            check(h2s == ["insight-block", "metrics-block"], "%s · 본문 2블록 %s" % (label, h2s))
            check(page.is_visible("#insight-block .myth") and page.is_visible("#insight-block .truth")
                  and page.is_visible("#insight-block .rx"), "%s · 오해 → 진짜 이유 → 오늘의 한 상" % label)
            check(4 <= len(avoid) <= 5, "%s · 피해야 할 음식 칩 %d개 (4~5개)" % (label, len(avoid)))
            check(bool(menu), "%s · 오늘의 한 상 메뉴 '%s'" % (label, menu[:16]))
            check(bars == 4 and len(values) == 4 and notes == 0,
                  "%s · 지표 4개 (바+%%, 해설 없음)" % label)
            check(missions == 0 and cards == 0, "%s · 관찰 미션·기능 카드 0개" % label)
            check(link == "https://chewchewlog.com/", "%s · 츄츄로그 링크" % label)
            check("츄츄로그에서 기록 시작하기" in cta_text, "%s · 다음 단계 CTA '%s'" % (label, cta_text[:20]))
            if expect == "입 짧은 소식·탐색형":
                check(safety_visible and "소아과" in safety_text,
                      "%s · E 유형 소아과 안내 '%s'" % (label, safety_text))
            else:
                check(not safety_visible, "%s · 소아과 안내 숨김" % label)
            check(result_chars <= RESULT_MAX_CHARS,
                  "%s · 결과 텍스트 %d자 (%d자 이하)" % (label, result_chars, RESULT_MAX_CHARS))
            check(result_h <= RESULT_MAX_HEIGHT,
                  "%s · 결과 스크롤 높이 %dpx (%dpx 이하)" % (label, result_h, RESULT_MAX_HEIGHT))
            check(not console_errors, "%s · 콘솔 오류 0건 %s" % (label, console_errors or ""))
            ctx.close()

        # ---------- 2) 인트로: 슬림 랜딩 ----------
        print("\n[2] 인트로 슬림 랜딩 · 단일 CTA")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(INDEX)
        page.wait_for_timeout(700)

        h1 = page.inner_text("#intro-title")
        ask = page.inner_text(".hero__ask")
        problem = page.inner_text(".hero__problem")
        proof = page.inner_text(".hero__proof")
        meta = page.inner_text(".hero__meta")
        note = page.inner_text(".intro__note")
        check("100개의 몸" in h1, "훅 제목: %s" % h1.replace("\n", " "))
        check("실랑이" in ask, "리드인: %s" % ask.strip())
        check(page.eval_on_selector_all("#screen-intro > .hero h1", "els => els.length") == 1,
              "크게 경쟁하는 제목은 h1 하나뿐")
        check("무뎌집니다" in problem and "아이 신호" in problem, "문제·해결 2줄")
        check("70명+" in proof and "츄츄클래스" in proof, "실적 배지: %s" % proof.replace("\n", " "))
        check("10문항" in meta and "무료" in meta, "CTA 안내: %s" % meta.strip())
        check("의학적 진단이 아닙니다" in note, "면책 1줄: %s" % note.strip())
        check(page.eval_on_selector_all("#screen-intro .step__no, #screen-intro .points, #screen-intro .conclusion, "
                                        "#screen-intro .vs, #screen-intro .stats, #screen-intro .mini", "els => els.length") == 0,
              "번호 배지·문제 카드·결론 박스·✕/○ 행·스탯 바·미니 카드 0개")
        visible_ctas = page.eval_on_selector_all(
            "#screen-intro button", "els => els.filter(e => e.offsetParent !== null).length")
        check(visible_ctas == 1, "인트로 화면에 보이는 버튼 1개 (실제 %d개)" % visible_ctas)
        intro_chars = len("".join(page.inner_text("#screen-intro").split()))
        check(intro_chars <= INTRO_MAX_CHARS, "인트로 텍스트 %d자 (%d자 이하)" % (intro_chars, INTRO_MAX_CHARS))
        intro_h = screen_height(page, "#screen-intro")
        check(intro_h <= INTRO_MAX_HEIGHT, "인트로 스크롤 높이 %dpx (%dpx 이하, 목표 850px)" % (intro_h, INTRO_MAX_HEIGHT))

        cta_text = page.inner_text("#btn-start")
        check("1분 만에 우리 아이 식사 유형 찾기" in cta_text, "메인 CTA 문구: %s" % cta_text.strip())
        order_ok = page.evaluate("""() => {
             const top = el => el.getBoundingClientRect().top + window.scrollY;
             const a = top(document.querySelector('.hero__ask'));
             const b = top(document.querySelector('#intro-title'));
             const c = top(document.querySelector('.hero__problem'));
             const d = top(document.querySelector('.hero__proof'));
             const e = top(document.querySelector('#btn-start'));
             return a < b && b < c && c < d && d < e;
           }""")
        check(order_ok, "순서: 훅 → h1 → 문제 → 배지 → CTA")
        check(not errors, "인트로 콘솔 오류 0건 %s" % (errors or ""))

        page.click("#btn-start")
        page.wait_for_selector("#screen-quiz.is-active")
        check(page.inner_text("#q-num").strip() == "Q1", "CTA → Q1 진입")
        ctx.close()

        # ---------- 3) 레이아웃 3종 ----------
        print("\n[3] 레이아웃 320 / 390 / 1280px")
        for width in (320, 390, 1280):
            ctx = browser.new_context(viewport={"width": width, "height": 900})
            page = ctx.new_page()
            page.goto(INDEX)
            intro_overflow = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            intro_el_overflow = page.evaluate(
                """() => Array.from(document.querySelectorAll('.hero__problem, .hero__proof, #btn-start'))
                     .filter(el => el.scrollWidth > el.clientWidth + 1).length""")
            intro_lines = max_paragraph_lines(page, "#screen-intro p")
            check(intro_lines["worst"] <= 3,
                  "%dpx · 인트로 문단 최대 %d줄 (3줄 이하) %s"
                  % (width, intro_lines["worst"], intro_lines["text"]))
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
            for _ in range(10):
                page.wait_for_selector("#screen-quiz.is-active")
                page.click("#options .option")
                page.wait_for_timeout(260)
            page.wait_for_selector("#screen-gate.is-active")
            page.click("#btn-preview")
            page.wait_for_selector("#screen-result.is-active")
            page.wait_for_timeout(500)
            result_overflow = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            result_el_overflow = page.evaluate(
                """() => Array.from(document.querySelectorAll('.result-hero, #insight-block, .rx, .bars, #result-next, #result-next .brandcta'))
                     .filter(el => el.scrollWidth > el.clientWidth + 1).length""")
            check(intro_overflow <= 0 and quiz_overflow <= 0 and result_overflow <= 0,
                  "%dpx · 가로 스크롤 없음 (인트로 %d / 질문 %d / 결과 %d)"
                  % (width, intro_overflow, quiz_overflow, result_overflow))
            check(intro_el_overflow == 0 and result_el_overflow == 0,
                  "%dpx · 요소 넘침 0개 (인트로 %d / 결과 %d)"
                  % (width, intro_el_overflow, result_el_overflow))
            result_lines = max_paragraph_lines(page, "#result-body p, #screen-result .next__body")
            check(result_lines["worst"] <= 3,
                  "%dpx · 결과 문단 최대 %d줄 (3줄 이하) %s"
                  % (width, result_lines["worst"], result_lines["text"]))
            check(opt_overflow == 0, "%dpx · 선택지 텍스트 넘침 %d개" % (width, opt_overflow))
            check(min_h >= 44, "%dpx · 선택지 최소 높이 %.1fpx (터치 44px 이상)" % (width, min_h))
            ctx.close()

        # ---------- 4) 10문항 · 진행률 · 뒤로 가기 ----------
        print("\n[4] 10문항 흐름 · 진행률 · 뒤로 가기")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(INDEX)
        page.click("#btn-start")
        labels, parts = [], []
        for _ in range(10):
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

        # ---------- 5) 블록 순서 · 지표 바 ----------
        print("\n[5] 결과 블록 순서 · 지표 바")
        page.click("#options .option")
        page.wait_for_timeout(300)
        page.wait_for_selector("#screen-gate.is-active")
        page.click("#btn-preview")
        page.wait_for_selector("#screen-result.is-active")
        page.wait_for_timeout(800)
        widths_ok = page.evaluate("""() => Array.from(document.querySelectorAll('#metrics-block .bar__track'))
             .every(t => { const f = t.querySelector('.bar__fill');
               const w = f.getBoundingClientRect().width;
               const p = t.getBoundingClientRect().width;
               return w > 0 && w <= p + 1; })""")
        check(widths_ok, "지표 바가 0%에서 실제 값까지 채워짐")
        order_ok = page.evaluate("""() => {
             const top = s => document.querySelector(s).getBoundingClientRect().top;
             return top('.result-hero') < top('#insight-block')
                 && top('#insight-block') < top('.rx')
                 && top('.rx') < top('#metrics-block')
                 && top('#metrics-block') < top('#result-next')
                 && top('#result-next') < top('#result-notice');
           }""")
        check(order_ok, "순서: 유형·결론 → 인사이트 → 한 상 → 지표 → 다음 단계 → 알림 안내")
        ctx.close()

        # ---------- 6) 저장 · 재방문 복원 ----------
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
        page.reload()
        resume_visible = page.is_visible("#btn-resume")
        check(resume_visible, "재방문 시 '지난번 결과 다시 보기' 노출")
        page.click("#btn-resume")
        page.wait_for_selector("#screen-result.is-active")
        check(page.inner_text("#result-title").strip() == "입 짧은 소식·탐색형",
              "복원된 결과 화면 유형 일치")
        ctx.close()

        # ---------- 7) 명암 대비 ----------
        print("\n[7] 포인트 명암 대비 (4.5:1 이상)")

        def contrast(page, sels):
            return page.evaluate(r"""(sels) => {
                const rgb = c => (c.match(/[\d.]+/g) || [0, 0, 0]).slice(0, 3).map(Number);
                const lum = c => {
                    const v = rgb(c).map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
                    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2];
                };
                const ratio = (a, b) => {
                    const l1 = lum(a), l2 = lum(b);
                    const hi = Math.max(l1, l2), lo = Math.min(l1, l2);
                    return Math.round(((hi + 0.05) / (lo + 0.05)) * 10) / 10;
                };
                const bg = el => {
                    let n = el;
                    while (n) {
                        const c = getComputedStyle(n).backgroundColor;
                        if (c && !/rgba\(0, 0, 0, 0\)|transparent/.test(c)) return c;
                        n = n.parentElement;
                    }
                    return "rgb(250, 246, 238)";
                };
                const out = {};
                sels.forEach(s => {
                    const el = document.querySelector(s);
                    out[s] = el ? ratio(getComputedStyle(el).color, bg(el)) : 0;
                });
                return out;
            }""", sels)

        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(INDEX)
        page.wait_for_timeout(700)
        intro_c = contrast(page, ["#intro-title", ".hero__ask", ".hero__problem strong",
                                  "#btn-start", ".hero__proof span", ".intro__note"])
        for sel, r in intro_c.items():
            check(r >= 4.5, "인트로 대비 %s = %.1f:1" % (sel, r))
        page.click("#btn-start")
        for _ in range(10):
            page.wait_for_selector("#screen-quiz.is-active")
            page.click("#options .option")
            page.wait_for_timeout(260)
        page.wait_for_selector("#screen-gate.is-active")
        page.click("#btn-preview")
        page.wait_for_selector("#screen-result.is-active")
        page.wait_for_timeout(900)
        result_c = contrast(page, [".verdict__text", ".myth__title", ".truth__line", ".rx__menu",
                                   ".rx__kicker", ".rx__sub", "#result-next .brandcta__title"])
        for sel, r in result_c.items():
            check(r >= 4.5, "결과 대비 %s = %.1f:1" % (sel, r))
        ctx.close()

        # ---------- 8) 스크린샷 ----------
        print("\n[8] 스크린샷")
        os.makedirs(SHOTS, exist_ok=True)
        for width in (320, 390):
            ctx = browser.new_context(viewport={"width": width, "height": 844}, device_scale_factor=2)
            page = ctx.new_page()
            page.goto(INDEX)
            page.wait_for_timeout(1000)
            path = os.path.join(SHOTS, "intro-full-%d.png" % width)
            page.screenshot(path=path, full_page=True)
            print("  · 저장:", path)

            page.click("#btn-start")
            for _ in range(10):
                page.wait_for_selector("#screen-quiz.is-active")
                page.click("#options .option")
                page.wait_for_timeout(260)
            page.wait_for_selector("#screen-gate.is-active")
            page.click("#btn-preview")
            page.wait_for_selector("#screen-result.is-active")
            page.wait_for_timeout(900)
            path = os.path.join(SHOTS, "result-full-%d.png" % width)
            page.screenshot(path=path, full_page=True)
            print("  · 저장:", path)
            ctx.close()

        # 1280px (데스크톱) 캡처
        ctx = browser.new_context(viewport={"width": 1280, "height": 900}, device_scale_factor=2)
        page = ctx.new_page()
        page.goto(INDEX)
        page.wait_for_timeout(1000)
        path = os.path.join(SHOTS, "intro-1280.png")
        page.screenshot(path=path, full_page=True)
        print("  · 저장:", path)
        page.click("#btn-start")
        for _ in range(10):
            page.wait_for_selector("#screen-quiz.is-active")
            page.click("#options .option")
            page.wait_for_timeout(260)
        page.wait_for_selector("#screen-gate.is-active")
        page.click("#btn-preview")
        page.wait_for_selector("#screen-result.is-active")
        page.wait_for_timeout(900)
        path = os.path.join(SHOTS, "result-1280.png")
        page.screenshot(path=path, full_page=True)
        print("  · 저장:", path)
        ctx.close()

        browser.close()

    print("\n" + ("실패 %d건: %s" % (len(FAILS), FAILS) if FAILS else "모든 브라우저 검증 통과 ✓"))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(run())
