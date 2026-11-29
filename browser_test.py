#!/usr/bin/env python3
"""
chewchew-lead-test/index.html 실제 동작 검증 (Chromium headless) — 9차 · 카피 절반 압축
- 5개 아키타입(A~E)이 각각 기대 유형으로 판정되는지
- 인트로가 4단계 단일 흐름(흥미 → 문제 → 해결 → CTA)이고 화면에 보이는 CTA 가 하나뿐인지
- 결과 화면이 4개 본문 블록(요약·지표·인사이트·처방전) + 1개 다음 단계 블록(츄츄로그 기능 3포인트)인지
- 320 / 390 / 1280px 에서 가로 스크롤이 없고, 보이는 문단이 모두 3줄 이하인지 (인트로·질문·결과)
- 구간 포인트 장치: 01~05 번호 배지, 작은 질문 리드인 + 훅 제목, 흔한 오해 ✕ → 진짜 이유 ○,
  한 줄 결론 배지, 키워드 3포인트, 다크 액션 영역/처방전 메뉴의 명암 대비(4.5:1 이상)
- 카피 예산: 인트로 화면 텍스트 300자 이하, 결과 화면 텍스트 800자 이하,
  지표 해설·미션·기능 설명은 각각 한 줄(짧은 문장)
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
    """현재 보이는 화면에서 문단(p) 중 가장 많은 줄 수를 반환."""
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


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        print("Chromium:", browser.version)

        # ---------- 1) 5개 유형 판정 + 결과 구성 ----------
        print("\n[1] 5개 유형 판정 · 결과 4블록 + 다음 단계")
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
            h3s = page.eval_on_selector_all(
                "#result-body .block h3", "els => els.map(e => e.textContent.trim())")
            next_visible = page.is_visible("#result-next")
            link = page.get_attribute("#result-next .brandcta", "href")
            cta_text = page.inner_text("#result-next .brandcta__title")
            points = page.eval_on_selector_all(
                "#result-next .next__points li .next__point-title",
                "els => els.map(e => e.textContent.trim())")
            lead = page.inner_text("#result-next .next__lead")
            cards = page.eval_on_selector_all(".prog__card, #result-next .next__card", "els => els.length")
            check(title == expect, "%s → '%s' (기대 '%s')" % (label, title, expect))
            check(bars == 4, "%s · 지표 바 4개" % label)
            check(missions == 3, "%s · 관찰 미션 3개" % label)
            check(h3s == ["이런 아이예요", "우리 아이의 식사 성향 지표", "핵심 인사이트", "오늘 저녁 식탁 처방전"],
                  "%s · 결과 블록 4개 %s" % (label, h3s))
            check(next_visible and link == "https://chewchewlog.com/",
                  "%s · 다음 단계 블록 + chewchewlog.com 링크" % label)
            check(lead == "츄츄로그는 이렇게 도와줘요",
                  "%s · 츄츄로그 소개 라벨 '%s'" % (label, lead))
            check(points == ["매일 1분 기록", "AI 오늘의 츄츄 쪽지", "우리 아이 츄츄지도"],
                  "%s · 츄츄로그 기능 3포인트 %s" % (label, points))
            verdict = page.inner_text("#summary-block .verdict")
            check("한 줄 결론" in verdict, "%s · 한 줄 결론 배지 '%s'" % (label, verdict.strip()[:24]))
            summary_lines = page.eval_on_selector_all("#summary-block .pane .say", "els => els.length")
            check(1 <= summary_lines <= 2, "%s · 유형 요약 1~2줄 (실제 %d)" % (label, summary_lines))
            trait_len = page.eval_on_selector_all(
                "#summary-block .pane .say", "els => Math.max(...els.map(e => e.textContent.trim().length))")
            check(trait_len <= 40, "%s · 핵심 특징 한 줄 %d자 (40자 이하)" % (label, trait_len))
            notes = page.eval_on_selector_all("#metrics-block .bar__note", "els => els.map(e => e.textContent.trim())")
            check(len(notes) == 4 and max(len(n) for n in notes) <= 18,
                  "%s · 지표 해설 4줄·최대 %d자" % (label, max(len(n) for n in notes) if notes else 0))
            rx_lines = page.eval_on_selector_all("#rx-block .rx__detail", "els => els.length")
            check(rx_lines == 2, "%s · 처방 원칙 2줄 (실제 %d)" % (label, rx_lines))
            mission_desc = page.eval_on_selector_all(
                ".mission__desc", "els => els.map(e => e.textContent.trim().length)")
            check(len(mission_desc) == 3 and max(mission_desc) <= 18,
                  "%s · 미션 설명 3줄·최대 %d자" % (label, max(mission_desc) if mission_desc else 0))
            result_chars = len("".join(page.inner_text("#screen-result").split()))
            check(result_chars <= 800, "%s · 결과 화면 텍스트 %d자 (800자 이하)" % (label, result_chars))
            check(page.is_visible("#insight-block .myth") and page.is_visible("#insight-block .truth"),
                  "%s · 흔한 오해 → 진짜 이유 대비 블록" % label)
            truth_tag = page.inner_text("#insight-block .truth__tag")
            check("진짜 이유" in truth_tag, "%s · 진짜 이유 라벨 '%s'" % (label, truth_tag))
            check(page.is_visible("#rx-block .rx__menu"), "%s · 오늘의 한 상 메뉴 강조" % label)
            badges = page.eval_on_selector_all(
                "#result-body .block h3",
                "els => els.map(e => getComputedStyle(e, '::before').content)")
            check(len(badges) == 4 and all("counter(sec" in b for b in badges),
                  "%s · 결과 섹션 01~04 번호 배지 (counter)" % label)
            check("츄츄로그에서 우리 아이 기록 시작하기" in cta_text,
                  "%s · CTA 문구 '%s'" % (label, cta_text.strip()))
            check(cards == 0, "%s · 프로그램 카드 0개" % label)
            check(not console_errors, "%s · 콘솔 오류 0건 %s" % (label, console_errors or ""))
            ctx.close()

        # ---------- 2) 인트로: 4단계 단일 흐름 · CTA 1개 ----------
        print("\n[2] 인트로 4단계 흐름 · 단일 CTA")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(INDEX)
        page.wait_for_timeout(700)

        h1 = page.inner_text("#intro-title")
        ask = page.inner_text(".hero__ask")
        check("100개의 몸" in h1, "1단계 훅 제목: %s" % h1.replace("\n", " "))
        check("실랑이" in ask, "1단계 질문 리드인: %s" % ask.strip())
        check(page.eval_on_selector_all("#screen-intro > .hero h1", "els => els.length") == 1,
              "크게 경쟁하는 제목은 h1 하나뿐")
        steps = page.eval_on_selector_all("#screen-intro .step__no", "els => els.map(e => e.textContent.trim())")
        check(steps == ["01", "02", "03", "04"], "구간 배지 01~04 %s" % steps)
        keys = page.eval_on_selector_all("#screen-intro .points__key", "els => els.map(e => e.textContent.trim())")
        check(len(keys) == 3, "2단계 [키워드] + 1줄 포인트 3개 %s" % keys)
        check(page.is_visible("#screen-intro .conclusion"), "2단계 결론 포인트 박스")
        vs = page.eval_on_selector_all("#screen-intro .vs__text", "els => els.map(e => e.textContent.trim())")
        check(vs == ["정답 식단", "아이 신호 읽기"], "3단계 정답 식단 ✕ / 아이 신호 ○ %s" % vs)
        roles = page.eval_on_selector_all("#screen-intro .mini__role", "els => els.map(e => e.textContent.trim())")
        check(roles == ["줌에서 함께 연습", "기록으로 패턴 읽기"], "3단계 츄츄클래스·츄츄로그 역할 칩 %s" % roles)
        meta = page.inner_text(".ending__meta").strip()
        check("10문항" in meta and "1분" in meta and "무료" in meta, "4단계 안내 칩: %s" % meta)
        intro_chars = len("".join(page.inner_text("#screen-intro").split()))
        check(intro_chars <= 300, "인트로 화면 텍스트 %d자 (300자 이하)" % intro_chars)
        problem = page.inner_text('section[aria-labelledby="story-problem"]')
        solution = page.inner_text('section[aria-labelledby="story-solution"]')
        action = page.inner_text(".ending")
        check("무뎌집니다" in problem and "한 입만" in problem, "2단계 문제 인지: 입맛이 무뎌짐")
        check("70명+" in solution and "10~30kg+" in solution, "3단계 해결책: 70명+ / 10~30kg+ 스탯 바")
        check("츄츄클래스" in solution and "츄츄로그" in solution, "3단계 해결책: 츄츄클래스·츄츄로그")
        check("의학적 진단이 아닙니다" in action, "4단계 아래 면책 고지 1줄")

        cta_text = page.inner_text("#btn-start")
        check("1분 만에 우리 아이 식사 유형 찾기" in cta_text, "메인 CTA 문구: %s" % cta_text.strip())
        check(page.query_selector("#btn-start-2") is None, "두 번째 CTA(#btn-start-2) 없음")
        visible_ctas = page.eval_on_selector_all(
            "#screen-intro button", "els => els.filter(e => e.offsetParent !== null).length")
        check(visible_ctas == 1, "인트로 화면에 보이는 버튼 1개 (실제 %d개)" % visible_ctas)

        order_ok = page.evaluate(
            """() => {
                 const top = el => el.getBoundingClientRect().top + window.scrollY;
                 const a = top(document.querySelector('#intro-title'));
                 const b = top(document.querySelector('section[aria-labelledby="story-problem"]'));
                 const c = top(document.querySelector('section[aria-labelledby="story-solution"]'));
                 const d = top(document.querySelector('.ending'));
                 const e = top(document.querySelector('#btn-start'));
                 return a < b && b < c && c < d && d <= e;
               }""")
        check(order_ok, "순서: 훅 → 문제 → 해결 → CTA(마지막)")
        check(not errors, "인트로 콘솔 오류 0건 %s" % (errors or ""))

        # CTA 로 설문에 들어가는지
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
                """() => Array.from(document.querySelectorAll('.intro__thesis, .story, .ending, #btn-start'))
                     .filter(el => el.scrollWidth > el.clientWidth + 1).length""")
            intro_lines = max_paragraph_lines(page, "#screen-intro p, #screen-intro li p")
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
            result_overflow = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            result_el_overflow = page.evaluate(
                """() => Array.from(document.querySelectorAll('#result-body .block, .rx, .callout, .missions, #result-next, #result-next .brandcta'))
                     .filter(el => el.scrollWidth > el.clientWidth + 1).length""")
            check(intro_overflow <= 0 and quiz_overflow <= 0 and result_overflow <= 0,
                  "%dpx · 가로 스크롤 없음 (인트로 %d / 질문 %d / 결과 %d)"
                  % (width, intro_overflow, quiz_overflow, result_overflow))
            check(intro_el_overflow == 0 and result_el_overflow == 0,
                  "%dpx · 요소 넘침 0개 (인트로 %d / 결과 %d)"
                  % (width, intro_el_overflow, result_el_overflow))
            result_lines = max_paragraph_lines(page, "#result-body p")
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

        # ---------- 5) 결과 블록 순서 · 지표 바 ----------
        print("\n[5] 결과 블록 순서 · 지표 바 · 다음 단계 순서")
        page.click("#options .option")
        page.wait_for_timeout(300)
        page.wait_for_selector("#screen-gate.is-active")
        page.click("#btn-preview")
        page.wait_for_selector("#screen-result.is-active")
        widths_ok = page.evaluate(
            """() => Array.from(document.querySelectorAll('#metrics-block .bar__track'))
                 .every(t => { const f = t.querySelector('.bar__fill');
                   const w = f.getBoundingClientRect().width;
                   const p = t.getBoundingClientRect().width;
                   return w >= 0 && w <= p + 1; })""")
        check(widths_ok, "지표 바 폭이 트랙 안에 있음")
        order_ok = page.evaluate(
            """() => {
                 const top = s => document.querySelector(s).getBoundingClientRect().top;
                 return top('#summary-block') < top('#metrics-block')
                     && top('#metrics-block') < top('#insight-block')
                     && top('#insight-block') < top('#rx-block')
                     && top('#rx-block') < top('#result-next')
                     && top('#result-next') < top('#result-notice');
               }""")
        check(order_ok, "순서: 요약 → 지표 → 인사이트 → 처방전 → 다음 단계 → 알림 안내")
        check(page.eval_on_selector_all("#insight-block .callout__cont", "els => els.length") == 1,
              "인사이트: 오해 + '왜 이런 결과가 나왔나요' 한 흐름")
        check(page.inner_text("#rx-block").count("관찰 미션") >= 1, "처방전 안에 관찰 미션 3가지 포함")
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

        # ---------- 7) 구간별 명암 대비 ----------
        print("\n[7] 구간별 포인트 명암 대비 (4.5:1 이상)")

        def contrast(page, sels):
            return page.evaluate(r"""(sels) => {
                const rgb = c => (c.match(/[\\d.]+/g) || [0, 0, 0]).slice(0, 3).map(Number);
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
        intro_c = contrast(page, ["#intro-title", ".hero__ask", ".conclusion p", ".vs--yes .vs__text", "#btn-start", ".points__key"])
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
        result_c = contrast(page, [".verdict__text", ".myth__title", ".truth__line", ".rx__menu", ".rx__kicker", ".next__point-title"])
        for sel, r in result_c.items():
            check(r >= 4.5, "결과 대비 %s = %.1f:1" % (sel, r))
        check(page.eval_on_selector_all("#screen-result .step__no", "els => els.map(e => e.textContent.trim())") == ["05"],
              "다음 단계 05 배지")
        ctx.close()

        # ---------- 8) 스크린샷 ----------
        print("\n[8] 스크린샷")
        os.makedirs(SHOTS, exist_ok=True)
        for width in (320, 390):
            ctx = browser.new_context(viewport={"width": width, "height": 900})
            page = ctx.new_page()
            page.goto(INDEX)
            page.wait_for_timeout(1000)
            full = os.path.join(SHOTS, "intro-full-%d.png" % width)
            page.screenshot(path=full, full_page=True)
            print("  · 저장:", full)
            page.locator(".ending").screenshot(path=os.path.join(SHOTS, "intro-cta-%d.png" % width))
            print("  · 저장:", os.path.join(SHOTS, "intro-cta-%d.png" % width))

            page.click("#btn-start")
            for _ in range(10):
                page.wait_for_selector("#screen-quiz.is-active")
                page.click("#options .option")
                page.wait_for_timeout(260)
            page.wait_for_selector("#screen-gate.is-active")
            page.click("#btn-preview")
            page.wait_for_selector("#screen-result.is-active")
            page.wait_for_timeout(900)
            page.screenshot(path=os.path.join(SHOTS, "result-full-%d.png" % width), full_page=True)
            print("  · 저장:", os.path.join(SHOTS, "result-full-%d.png" % width))
            page.locator("#result-next").screenshot(path=os.path.join(SHOTS, "result-next-%d.png" % width))
            print("  · 저장:", os.path.join(SHOTS, "result-next-%d.png" % width))
            ctx.close()

        browser.close()

    print("\n" + ("실패 %d건: %s" % (len(FAILS), FAILS) if FAILS else "모든 브라우저 검증 통과 ✓"))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(run())
