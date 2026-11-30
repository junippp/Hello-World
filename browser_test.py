#!/usr/bin/env python3
"""
chewchew-lead-test/index.html 실제 동작 검증 (Chromium headless) — 15차 · 첫 화면 CTA · 1초 스캔 압축
- 5개 아키타입(A~E)이 각각 기대 유형으로 판정되는지
- 인트로: 번호 배지 0개, 풀블리드 밴드 3개(크림 → 짙은 올리브 → 크림),
  표지(로고 바·츄츄 캐릭터·식판 일러스트 150px·프리뷰 칩·두 줄 헤드라인·한 줄 서브) 안에 유일한 CTA,
  그 아래 문제 3줄 스트립 + 전환 문장, 츄츄로그 앱 미리보기 + 츄츄클래스 카드
  · 390×844 첫 화면 안에 CTA 버튼이 완전히 보임(CTA bottom ≤ 720px), 페이지 전체 CTA 1개
  · 인트로 세로 길이 1,150~1,300px(390px 기준), 인트로 본문 420자 이하
- 결과: 번호 라벨 0개, 6밴드(표지 → 지표 → 오해/이유 → 한 상 → 미션 → 다음 단계)
  · 유형별 고유 일러스트 5종, 식판 미리보기(칸 수 = 메뉴 재료 수, 이름·아이콘)
  · 지표 4개·퍼센트, 오해·진짜 이유, 한 상 + 피할 음식 4~5, 미션 3, 츄츄로그 기능 3포인트
  · E 유형의 소아과 안내만 하단 면책에 표시
- 320 / 390 / 1280px 가로 스크롤 0, 문단 5줄 이하, 선택지 터치 44px 이상
- 선택 후 220ms 자동 전환, 뒤로 가기, 진행률, 지표 바 렌더, 저장·재방문 복원, 명암 대비(>=4.5:1)
- 콘솔 오류 0건, 스크린샷(intro/result × 320·390·1280 + 첫 화면 390)

사용법:
  playwright 설치 + chromium 필요
  python3 chewchew-lead-test/browser_test.py
"""
import os
import re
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

INTRO_MAX_CHARS = 420
INTRO_HEIGHT_MIN = 1150
INTRO_HEIGHT_MAX = 1300
CTA_BOTTOM_MAX = 720          # 첫 화면(390×844) 안, 손 닿는 높이
RESULT_MAX_CHARS = 900
MAX_PARA_LINES = 5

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


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text.strip()) if s.strip()]


def band_classes(page, screen):
    return page.eval_on_selector_all(
        "#%s .band" % screen,
        "els => els.map(e => Array.from(e.classList).filter(c => c.indexOf('band--') === 0).join(' '))")


def contrast(page, sels):
    return page.evaluate(r"""(sels) => {
        const num = c => (c.match(/[\d.]+/g) || []).map(Number);
        const parse = c => { const v = num(c); return { r: v[0] || 0, g: v[1] || 0, b: v[2] || 0, a: v.length > 3 ? v[3] : 1 }; };
        const blend = (fg, bg) => ({ r: fg.r * fg.a + bg.r * (1 - fg.a), g: fg.g * fg.a + bg.g * (1 - fg.a), b: fg.b * fg.a + bg.b * (1 - fg.a) });
        const lum = c => {
            const v = [c.r, c.g, c.b].map(x => { x /= 255; return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4); });
            return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2];
        };
        const ratio = (a, b) => {
            const l1 = lum(a), l2 = lum(b);
            const hi = Math.max(l1, l2), lo = Math.min(l1, l2);
            return Math.round(((hi + 0.05) / (lo + 0.05)) * 10) / 10;
        };
        // 반투명 배경은 부모 배경과 합성해서 실제 보이는 색을 구해요.
        const bg = el => {
            let n = el, stack = [];
            while (n) {
                const p = parse(getComputedStyle(n).backgroundColor);
                if (p.a > 0) { stack.push(p); if (p.a >= 1) break; }
                n = n.parentElement;
            }
            let base = { r: 251, g: 247, b: 239 };
            for (let i = stack.length - 1; i >= 0; i--) base = blend(stack[i], base);
            return base;
        };
        const out = {};
        sels.forEach(s => {
            const el = document.querySelector(s);
            out[s] = el ? ratio(parse(getComputedStyle(el).color), bg(el)) : 0;
        });
        return out;
    }""", sels)


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        print("Chromium:", browser.version)

        # ---------- 1) 5개 유형 판정 + 결과 밴드 ----------
        print("\n[1] 5개 유형 판정 · 결과 6밴드")
        art_sigs = {}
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
            page.wait_for_timeout(600)

            title = page.inner_text("#result-title").strip()
            tagline = page.inner_text("#result-tagline").strip()
            closing = page.inner_text("#result-closing").strip()
            blocks = page.eval_on_selector_all("#result-body > *", "els => els.map(e => e.id)")
            badges = page.eval_on_selector_all("#screen-result .step__no, #screen-result .block__label",
                                               "els => els.length")
            bands = band_classes(page, "screen-result")
            bars = page.eval_on_selector_all("#metrics-block .bar", "els => els.length")
            values = page.eval_on_selector_all("#metrics-block .bar__value", "els => els.map(e => e.textContent.trim())")
            hint = page.inner_text("#metrics-block .metrics__hint").strip()
            myth = page.inner_text("#insight-block .myth__title").strip()
            truth = page.inner_text("#insight-block .truth__line").strip()
            menu = page.inner_text("#rx-block .rx__menu").strip()
            detail = page.inner_text("#rx-block .rx__detail").strip()
            avoid = page.eval_on_selector_all("#rx-block .avoid span", "els => els.map(e => e.textContent.trim())")
            missions = page.eval_on_selector_all("#missions-block .mission", "els => els.length")
            mission_desc = page.eval_on_selector_all("#missions-block .mission__desc", "els => els.length")
            points = page.eval_on_selector_all("#result-next .next__points li", "els => els.length")
            link = page.get_attribute("#result-next .brandcta", "href")
            art_html = page.inner_html("#result-art")
            letter = page.inner_text("#result-letter").strip()
            tray_slots = page.eval_on_selector_all("#rx-block .tray__slot", "els => els.length")
            tray_labels = page.eval_on_selector_all("#rx-block .tray__name", "els => els.map(e => e.textContent.trim())")
            tray_icons = page.eval_on_selector_all("#rx-block .tray__slot svg", "els => els.length")
            tray_box = page.eval_on_selector("#rx-block .tray", "e => { const b = e.getBoundingClientRect(); return [b.width, b.height]; }")
            menu_items = [x.strip() for x in menu.split("+") if x.strip()]
            art_sigs[label] = art_html
            cta_text = page.inner_text("#result-next .brandcta").strip()
            safety_visible = page.is_visible("#result-safety")
            safety_text = page.inner_text("#result-safety") if safety_visible else ""
            result_chars = len("".join(page.inner_text("#screen-result").split()))

            check(title == expect, "%s → '%s' (기대 '%s')" % (label, title, expect))
            check(bool(tagline) and bool(closing), "%s · 한 줄 정의 + 인용 한마디" % label)
            check(blocks == ["metrics-block", "insight-block", "rx-block", "missions-block"],
                  "%s · 결과 본문 블록 순서 %s" % (label, blocks))
            check(badges == 0, "%s · 결과 번호 배지/라벨 0개 (실제 %d개)" % (label, badges))
            check(bands == ["band--olive band--round-bottom", "band--paper band--rule", "band--sage band--round-top", "band--olive band--round-bottom", "band--paper band--rule", "band--apricot band--round-top"],
                  "%s · 결과 밴드 %s" % (label, bands))
            check(bars == 4 and len(values) == 4 and all(v.endswith("%") for v in values),
                  "%s · 성향 지표 4개 %s" % (label, values))
            check("좋고 나쁨이 아닙니다" in hint, "%s · 지표 안내 문장" % label)
            check(bool(myth) and len(sentences(truth)) <= 2,
                  "%s · 오해 1줄 → 진짜 이유 %d문장 (2문장 이내)" % (label, len(sentences(truth))))
            check(bool(menu) and bool(detail), "%s · 오늘의 한 상 '%s' + 원리 1문장" % (label, menu[:18]))
            check("<svg" in art_html and art_html.count("<") > 8,
                  "%s · 유형 표지 일러스트 SVG (%d자)" % (label, len(art_html)))
            check(letter == label[0], "%s · TYPE 배지 '%s'" % (label, letter))
            check(tray_slots == len(menu_items) and tray_icons == tray_slots and len(tray_labels) == tray_slots,
                  "%s · 식판 %d칸 = 메뉴 %d개 (이름 %s)" % (label, tray_slots, len(menu_items), tray_labels))
            check(tray_box[1] >= 100 and tray_labels and tray_labels[0].startswith("밥"),
                  "%s · 식판 미리보기 %dx%d, 첫 칸 '%s'" % (label, tray_box[0], tray_box[1], tray_labels[0] if tray_labels else ""))
            check(4 <= len(avoid) <= 5, "%s · 피할 음식 %d개 (4~5개)" % (label, len(avoid)))
            check(missions == 3 and mission_desc == 3, "%s · 관찰 미션 3개(설명 포함)" % label)
            check(points == 3, "%s · 다음 단계 츄츄로그 기능 3포인트" % label)
            check(link == "https://chewchewlog.com/", "%s · 츄츄로그 링크" % label)
            check("츄츄로그에서 기록 시작하기" in cta_text, "%s · 다음 단계 CTA '%s'" % (label, cta_text[:20]))
            if expect == "입 짧은 소식·탐색형":
                check(safety_visible and "소아과" in safety_text,
                      "%s · E 유형 소아과 안내 '%s'" % (label, safety_text))
            else:
                check(not safety_visible, "%s · 소아과 안내 숨김" % label)
            check(result_chars <= RESULT_MAX_CHARS,
                  "%s · 결과 텍스트 %d자 (%d자 이하)" % (label, result_chars, RESULT_MAX_CHARS))
            check(not console_errors, "%s · 콘솔 오류 0건 %s" % (label, console_errors or ""))
            ctx.close()

        unique_arts = len(set(art_sigs.values()))
        check(unique_arts == 5, "5유형 일러스트가 모두 다름 (%d/5 고유)" % unique_arts)

        # ---------- 2) 인트로 ----------
        print("\n[2] 인트로 — 첫 화면 안 CTA · 초압축 스트립 · 페이지 CTA 1개")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(INDEX)
        page.wait_for_timeout(800)

        h1 = page.inner_text("#intro-title")
        sub = page.inner_text(".hero__sub")
        bands = band_classes(page, "screen-intro")
        badges = page.eval_on_selector_all("#screen-intro .step__no", "els => els.length")
        scenes = page.eval_on_selector_all(".scenes li", "els => els.length")
        keys = page.eval_on_selector_all(".scenes__key", "els => els.map(e => e.textContent.trim())")
        punch = page.inner_text(".punch").strip()
        proof = page.inner_text(".proof__badge").strip()
        proof_text = page.inner_text(".proof__text").strip()
        cards = page.eval_on_selector_all(".card", "els => els.length")
        roles = page.eval_on_selector_all(".card__role", "els => els.map(e => e.textContent.trim())")
        names = page.eval_on_selector_all(".card h3", "els => els.map(e => e.textContent.trim())")
        fine = page.inner_text(".fineprint")

        check("오늘도 밥상 실랑이로" in h1 and "하루가 끝났나요" in h1,
              "표지 헤드라인: %s" % h1.replace("\n", " "))
        check(h1.count("\n") <= 1, "표지 헤드라인 2줄 이내 (실제 %d줄)" % (h1.count("\n") + 1))
        check("고집이 아니라" in sub and "몸이 보내는 신호" in sub,
              "표지 한 줄 서브: %s" % sub.strip())
        check(badges == 0, "인트로 번호 배지 0개 (실제 %d개)" % badges)
        check(bands == ["band--paper", "band--olive band--round-top band--round-bottom", "band--paper"],
              "밴드 교차 %s" % bands)
        check(scenes == 3, "문제 장면 %d개 (3개)" % scenes)
        check(len(keys) == 3 and "옆집 아이 식단표" in keys[-1], "문제 장면 제목 %s" % keys)
        check("편식은 고쳐야 할 버릇이 아닙니다" in punch and "1차 파수꾼" in punch,
              "전환 문장")
        check(proof == "70명+" and "10~30kg" in proof_text and "감량 원리" in proof_text,
              "실적 배지 '%s' + %s" % (proof, proof_text))
        check(cards == 2 and names == ["츄츄로그", "츄츄클래스"]
              and "원리를 배우는 줌클래스" in roles and "패턴을 찾아주는 기록 앱" in roles,
              "흰 카드 2장 %s / %s" % (names, roles))
        stage = page.eval_on_selector(".hero__stage svg",
                                      "e => { const b = e.getBoundingClientRect(); return [b.width, b.height]; }")
        check(stage[0] >= 300 and 140 <= stage[1] <= 160,
              "표지 일러스트 %.0fx%.0f (가로 300 이상 · 높이 140~160)" % (stage[0], stage[1]))
        chips = page.inner_text(".hero__chips")
        check("1분" in chips and "맞춤 한 상" in chips and "처방전" in chips,
              "프리뷰 칩: %s" % chips.replace("\n", " "))
        scene_icons = page.eval_on_selector_all(".scene__ic svg", "els => els.length")
        check(scene_icons == 3, "문제 장면 아이콘 %d개 (3개)" % scene_icons)
        bubble = page.inner_text(".bubble")
        check("오늘의 츄츄 쪽지" in bubble and "브로콜리" in bubble,
              "앱 미리보기 · 쪽지 말풍선")
        n_tags = page.eval_on_selector_all(".tagmap .tag", "els => els.length")
        check(n_tags >= 4, "츄츄지도 음식 태그 %d개 (4개 이상)" % n_tags)
        check("무료" in fine and "약 1분" in fine and "관찰용" in fine, "CTA 안내 1줄: %s" % fine.strip())
        visible_ctas = page.eval_on_selector_all(
            "#screen-intro button", "els => els.filter(e => e.offsetParent !== null).length")
        check(visible_ctas == 1, "인트로 화면에 보이는 버튼 1개 (실제 %d개)" % visible_ctas)
        n_cta = page.eval_on_selector_all("#screen-intro .cta", "els => els.length")
        check(n_cta == 1, "페이지 전체 CTA 1개 (인트로 .cta 실제 %d개)" % n_cta)
        cta_after_hero = page.evaluate("""() => {
             const hero = document.querySelector('#screen-intro .hero');
             return Array.from(document.querySelectorAll('#screen-intro .cta'))
               .filter(el => !hero.contains(el)).length;
           }""")
        check(cta_after_hero == 0, "표지 밖(아래)에 두 번째 CTA 없음 (실제 %d개)" % cta_after_hero)
        cta_text = page.inner_text("#btn-start")
        check("1분 만에 우리 아이 식사 유형 찾기" in cta_text, "메인 CTA 문구: %s" % cta_text.strip())

        cta_box = page.eval_on_selector(
            "#btn-start",
            "e => { const b = e.getBoundingClientRect(); return [b.top + window.scrollY, b.bottom + window.scrollY, b.width, b.height]; }")
        check(cta_box[1] <= CTA_BOTTOM_MAX,
              "390×844 첫 화면 안 CTA (top %.0f · bottom %.0f · %dpx 이내)"
              % (cta_box[0], cta_box[1], CTA_BOTTOM_MAX))
        check(cta_box[1] <= 844 and cta_box[0] >= 0,
              "스크롤 없이 CTA 전체가 보임 (bottom %.0f ≤ 844)" % cta_box[1])
        check(cta_box[3] >= 48 and cta_box[2] >= 280,
              "CTA 터치 영역 %.0fx%.0f (높이 48px · 폭 280px 이상)" % (cta_box[2], cta_box[3]))

        intro_chars = len("".join(page.inner_text("#screen-intro").split()))
        check(intro_chars <= INTRO_MAX_CHARS, "인트로 텍스트 %d자 (%d자 이하)" % (intro_chars, INTRO_MAX_CHARS))

        order_ok = page.evaluate("""() => {
             const top = s => document.querySelector(s).getBoundingClientRect().top + window.scrollY;
             return top('#intro-title') < top('#btn-start')
                 && top('#btn-start') < top('#story-problem')
                 && top('#story-problem') < top('#story-solution');
           }""")
        check(order_ok, "순서: 표지 → CTA → 문제 → 해결")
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
            intro_h = page.evaluate("() => document.querySelector('#screen-intro').getBoundingClientRect().height")
            print("  · %dpx 인트로 세로 길이 %.0fpx" % (width, intro_h))
            if width == 390:
                check(INTRO_HEIGHT_MIN <= intro_h <= INTRO_HEIGHT_MAX,
                      "390px 인트로 세로 길이 %.0fpx (%d~%dpx)" % (intro_h, INTRO_HEIGHT_MIN, INTRO_HEIGHT_MAX))
                cta_box = page.eval_on_selector(
                    "#btn-start",
                    "e => { const b = e.getBoundingClientRect(); return [b.top + window.scrollY, b.bottom + window.scrollY]; }")
                check(cta_box[1] <= CTA_BOTTOM_MAX,
                      "390×844 · CTA top %.0f / bottom %.0f (%dpx 이내)"
                      % (cta_box[0], cta_box[1], CTA_BOTTOM_MAX))
            intro_el_overflow = page.evaluate(
                """() => Array.from(document.querySelectorAll('.hero__sub, .scenes__desc, .proof__text, .card p, #btn-start'))
                     .filter(el => el.scrollWidth > el.clientWidth + 1).length""")
            intro_lines = max_paragraph_lines(page, "#screen-intro p")
            check(intro_lines["worst"] <= MAX_PARA_LINES,
                  "%dpx · 인트로 문단 최대 %d줄 (%d줄 이하) %s"
                  % (width, intro_lines["worst"], MAX_PARA_LINES, intro_lines["text"]))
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
                """() => Array.from(document.querySelectorAll('.result-hero, .metrics, .rx__menu, #missions-block, #result-next'))
                     .filter(el => el.scrollWidth > el.clientWidth + 1).length""")
            check(intro_overflow <= 0 and quiz_overflow <= 0 and result_overflow <= 0,
                  "%dpx · 가로 스크롤 없음 (인트로 %d / 질문 %d / 결과 %d)"
                  % (width, intro_overflow, quiz_overflow, result_overflow))
            check(intro_el_overflow == 0 and result_el_overflow == 0,
                  "%dpx · 요소 넘침 0개 (인트로 %d / 결과 %d)"
                  % (width, intro_el_overflow, result_el_overflow))
            result_lines = max_paragraph_lines(page, "#result-body p, #screen-result .next__body")
            check(result_lines["worst"] <= MAX_PARA_LINES,
                  "%dpx · 결과 문단 최대 %d줄 (%d줄 이하) %s"
                  % (width, result_lines["worst"], MAX_PARA_LINES, result_lines["text"]))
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

        # ---------- 5) 밴드 순서 · 지표 바 ----------
        print("\n[5] 결과 밴드 순서 · 지표 바")
        page.click("#options .option")
        page.wait_for_timeout(300)
        page.wait_for_selector("#screen-gate.is-active")
        page.click("#btn-preview")
        page.wait_for_selector("#screen-result.is-active")
        page.wait_for_timeout(900)
        widths_ok = page.evaluate("""() => Array.from(document.querySelectorAll('#metrics-block .bar__track'))
             .every(t => { const f = t.querySelector('.bar__fill');
               const w = f.getBoundingClientRect().width;
               const p = t.getBoundingClientRect().width;
               return w > 0 && w <= p + 1; })""")
        check(widths_ok, "지표 바가 0%에서 실제 값까지 채워짐")
        order_ok = page.evaluate("""() => {
             const top = s => document.querySelector(s).getBoundingClientRect().top + window.scrollY;
             return top('.result-hero') < top('#metrics-block')
                 && top('#metrics-block') < top('#insight-block')
                 && top('#insight-block') < top('#rx-block')
                 && top('#rx-block') < top('#missions-block')
                 && top('#missions-block') < top('#result-next')
                 && top('#result-next') < top('#result-notice');
           }""")
        check(order_ok, "순서: 유형 표지 → 지표 → 오해 → 한 상 → 미션 → 다음 단계 → 알림 안내")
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
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(INDEX)
        page.wait_for_timeout(700)
        intro_c = contrast(page, ["#intro-title", ".display__soft", ".eyebrow", ".hero__sub",
                                  ".scenes__key", ".scenes__desc", ".punch",
                                  ".proof__badge", ".proof__text", ".card__role", ".card p",
                                  ".card h3", "#btn-start", ".fineprint", ".brandmark__name",
                                  ".masthead__sub"])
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
        result_c = contrast(page, ["#result-title", ".result-hero__tag", ".pullquote",
                                   ".bar__name", ".bar__value", ".metrics__hint",
                                   ".myth__title", ".truth__line", ".eyebrow--gap",
                                   ".rx__menu", ".rx__detail", ".rx__sub", ".avoid span",
                                   ".mission__num", ".mission__title", ".mission__desc",
                                   ".next__point-title", ".next__point-meta", ".next__point-desc",
                                   "#result-next .brandcta__title", ".brandcta__sub",
                                   ".notice__desc", ".foot"])
        for sel, r in result_c.items():
            check(r >= 4.5, "결과 대비 %s = %.1f:1" % (sel, r))
        ctx.close()

        # ---------- 8) 스크린샷 ----------
        print("\n[8] 스크린샷")
        os.makedirs(SHOTS, exist_ok=True)
        for width in (320, 390, 1280):
            ctx = browser.new_context(viewport={"width": width, "height": 900}, device_scale_factor=2)
            page = ctx.new_page()
            page.goto(INDEX)
            page.wait_for_timeout(1200)
            if width == 390:
                fold = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
                fpage = fold.new_page()
                fpage.goto(INDEX)
                fpage.wait_for_timeout(1200)
                fpath = os.path.join(SHOTS, "intro-fold-390.png")
                fpage.screenshot(path=fpath)
                print("  · 저장:", fpath)
                fold.close()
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

        # 유형별 결과 캡처(A·E) — 비교용
        for key, picks in (("A", [0, 3, 0, 1, 0, 1, 3, 0, 0, 0]),
                           ("E", [3, 1, 3, 2, 1, 1, 4, 3, 4, 3])):
            ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
            page = ctx.new_page()
            page.goto(INDEX)
            answer_all(page, picks)
            page.click("#btn-preview")
            page.wait_for_selector("#screen-result.is-active")
            page.wait_for_timeout(800)
            path = os.path.join(SHOTS, "result-%s-390.png" % key)
            page.screenshot(path=path, full_page=True)
            print("  · 저장:", path)
            ctx.close()

        browser.close()

    print("\n" + ("실패 %d건: %s" % (len(FAILS), FAILS) if FAILS else "모든 브라우저 검증 통과 ✓"))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(run())
