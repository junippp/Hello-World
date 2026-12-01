#!/usr/bin/env python3
"""
chewchew-lead-test/index.html 실제 동작 검증 (Chromium headless) — 20차 · 브랜드 비주얼 복원
- 6개 아키타입이 각각 기대 유형으로 판정되는지, 게이트·리드 제출·결과 복원까지
- 인트로: 세이지 표지 + 표지 일러스트 + 에세이 + 인용 + 01 네 방향 카드 + 02 미리보기 카드 + CTA 1개
  · 일러스트 도형 수, 축 심볼 4개, 미리보기 4칸·막대, 가짜 앱 목업·원색 배지·형광펜 0개
  · 큰 제목 300 무게, 본문 16.5px/1.9
- 결과: 유형 표지(라벨·이름·한 줄·그림·기록자) → 01 지금의 식탁 → 02 네 가지 지표
  → 03 오늘의 한 상 → 04 이번 주에 지켜볼 세 가지 → 마무리 인용 → 기록 이어가기 → 콜로폰
  · 유형별 컬러 심볼 5종, 지표 4개(라운드 트랙), 4칸 식판(3~4품 + 빈 칸), 피할 것 4~5, 관찰 3개
- 320 / 390 / 1280px 가로 스크롤 0, 문단 8줄 이하, 외톨이 줄 0, 선택지 터치 44px 이상
- 선택 후 220ms 자동 전환, 뒤로 가기, 진행률, 지표 바, localStorage 복원, 명암 대비(>=4.5:1)
- 콘솔 오류 0건, 스크린샷(intro/result × 320·390·1280)

사용법:
  python3 chewchew-lead-test/browser_test.py
"""
import os
import re
import sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = "file://" + os.path.join(HERE, "index.html")
SHOTS = os.path.normpath(os.path.join(HERE, "..", "chewchew-shots"))

DEPS = os.path.normpath(os.path.join(HERE, "..", ".cache", "chromedeps", "usr", "lib", "x86_64-linux-gnu"))
if os.path.isdir(DEPS):
    os.environ["LD_LIBRARY_PATH"] = DEPS + (
        ":" + os.environ["LD_LIBRARY_PATH"] if os.environ.get("LD_LIBRARY_PATH") else ""
    )

TYPE_INFO = {
    "A": {"label": "입맛 파수꾼", "name": "나침반형", "menu": 4, "avoid": 5},
    "B": {"label": "입맛 보호 주의", "name": "순응형", "menu": 4, "avoid": 5},
    "C": {"label": "따로 담긴 상", "name": "분리형", "menu": 4, "avoid": 5},
    "D": {"label": "간식과 단맛", "name": "재정렬형", "menu": 4, "avoid": 5},
    "E": {"label": "작은 식욕", "name": "탐색형", "menu": 3, "avoid": 5},
}

ARCHETYPES = [
    ("A · 거절·편식", [0, 3, 0, 1, 0, 1, 3, 0, 0, 0], "A"),
    ("B · 잘 먹음·체중", [4, 4, 1, 1, 0, 0, 1, 2, 1, 2], "B"),
    ("C · 분리·소화", [0, 3, 2, 1, 0, 1, 3, 0, 0, 4], "C"),
    ("D · 간식·단맛", [2, 2, 4, 0, 2, 2, 2, 2, 3, 1], "D"),
    ("D · 맨밥만", [1, 1, 4, 0, 0, 1, 3, 2, 0, 1], "D"),
    ("E · 입 짧음", [3, 1, 3, 2, 1, 1, 4, 3, 4, 3], "E"),
]

INTRO_MIN_CHARS = 550      # 인트로 에세이가 한 편의 글로 읽힐 만큼은 되어야 한다
RESULT_MAX_CHARS = 1300
MAX_PARA_LINES = 8
ORPHAN_RATIO = 0.28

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
        page.wait_for_timeout(280)


def orphan_lines(page, selector):
    """문단마다 마지막 줄이 앞 줄들에 비해 지나치게 짧은 곳(외톨이 줄)을 찾는다."""
    return page.evaluate("""(sel) => {
        let worst = { ratio: 9, text: "" };
        document.querySelectorAll(sel).forEach(el => {
            if (el.offsetParent === null) return;
            const range = document.createRange();
            range.selectNodeContents(el);
            const rects = Array.from(range.getClientRects()).filter(r => r.width > 0 && r.height > 0);
            const tops = [];
            rects.forEach(r => { if (!tops.some(t => Math.abs(t - r.top) <= 2)) tops.push(r.top); });
            if (tops.length < 2) return;
            const counts = tops.map(() => 0);
            const tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT);
            let tn;
            while ((tn = tw.nextNode())) {
                const s = tn.nodeValue;
                for (let i = 0; i < s.length; i++) {
                    if (!s[i].trim()) continue;
                    const rr = document.createRange();
                    rr.setStart(tn, i); rr.setEnd(tn, i + 1);
                    const box = rr.getClientRects()[0];
                    if (!box) continue;
                    let best = 0, bd = 1e9;
                    tops.forEach((t, k) => { const d = Math.abs(box.top - t); if (d < bd) { bd = d; best = k; } });
                    counts[best]++;
                }
            }
            const head = counts.slice(0, -1);
            const avg = head.reduce((a, b) => a + b, 0) / Math.max(head.length, 1);
            const ratio = counts[counts.length - 1] / Math.max(avg, 1);
            if (ratio < worst.ratio) worst = { ratio: ratio, text: el.textContent.trim().slice(0, 34) };
        });
        return worst;
    }""", selector)


def max_paragraph_lines(page, selector):
    return page.evaluate("""(sel) => {
        const lh = el => parseFloat(getComputedStyle(el).lineHeight) || 0;
        let worst = 0, text = "";
        document.querySelectorAll(sel).forEach(el => {
            if (el.offsetParent === null) return;
            if (el.closest('.menu') || el.closest('.metrics')) return;
            const h = el.getBoundingClientRect().height;
            const l = Math.round(h / lh(el));
            if (l > worst) { worst = l; text = el.textContent.trim().slice(0, 26); }
        });
        return { worst: worst, text: text };
    }""", selector)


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
        const bg = el => {
            let n = el, stack = [];
            while (n) {
                const p = parse(getComputedStyle(n).backgroundColor);
                if (p.a > 0) { stack.push(p); if (p.a >= 1) break; }
                n = n.parentElement;
            }
            let base = { r: 251, g: 250, b: 244 };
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


def plain_len(text):
    return len(re.sub(r"\s+", "", text))


def run():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        print("Chromium:", browser.version)

        # ---------- 1) 아키타입별 끝까지 ----------
        print("\n[1] 아키타입 6종 — 인트로 → 10문항 → 게이트 → 결과")
        arts = set()
        for label, picks, key in ARCHETYPES:
            info = TYPE_INFO[key]
            ctx = browser.new_context(viewport={"width": 390, "height": 844})
            page = ctx.new_page()
            errors = []
            page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.goto(INDEX)
            page.wait_for_timeout(500)

            answer_all(page, picks)
            page.wait_for_selector("#screen-gate.is-active")
            gate_name = page.inner_text("#gate-title").strip()
            check(gate_name == info["name"], "%s → 게이트 유형 '%s'" % (label, gate_name))

            page.fill("#lead-name", "서윤이")
            page.fill("#lead-contact", "soyun@example.com")
            page.check("#lead-consent")
            page.click("#btn-submit")
            page.wait_for_selector("#screen-result.is-active", timeout=6000)
            page.wait_for_timeout(700)

            kicker = page.inner_text("#result-kicker").strip()
            title = page.inner_text("#result-title").strip()
            line = page.inner_text("#result-line").strip()
            quote = page.inner_text("#result-quote").strip()
            owner = page.inner_text("#result-owner").strip()
            art = page.inner_html("#result-art")
            arts.add(art)

            check(kicker == "유형 %s · %s" % (key, info["label"]),
                  "%s · 표지 라벨 '%s'" % (label, kicker))
            check(title == info["name"], "%s · 유형 이름 '%s'" % (label, title))
            check(bool(line) and len(line) < 30, "%s · 한 줄 '%s'" % (label, line))
            check(bool(quote) and len(quote) < 45, "%s · 마무리 인용 '%s'" % (label, quote))
            check("서윤이의 식사 관찰 노트" in owner and "년" in owner,
                  "%s · 기록자 줄 '%s'" % (label, owner))
            check("<svg" in art and art.count('fill="#') >= 3, "%s · 컬러 심볼(%d 레이어)" % (label, art.count('fill="#')))

            nums = page.eval_on_selector_all(
                "#result-body .section__num", "els => els.map(e => e.textContent.trim())")
            titles = page.eval_on_selector_all(
                "#result-body .section__title", "els => els.map(e => e.textContent.trim())")
            check(nums == ["01", "02", "03", "04"], "%s · 장 번호 %s" % (label, nums))
            check(titles == ["지금의 식탁", "네 가지 지표", "오늘의 한 상", "이번 주에 지켜볼 세 가지"],
                  "%s · 장 제목 %s" % (label, titles))

            metric_names = page.eval_on_selector_all(
                ".metric__name", "els => els.map(e => e.textContent.trim())")
            metric_values = page.eval_on_selector_all(
                ".metric__value", "els => els.map(e => e.textContent.trim())")
            check(len(metric_names) == 4 and len(metric_values) == 4,
                  "%s · 지표 4개 (%s)" % (label, ", ".join(metric_names)))
            check(all(v.isdigit() and 0 <= int(v) <= 100 for v in metric_values),
                  "%s · 지표 값 %s" % (label, metric_values))

            cells = page.eval_on_selector_all(
                ".tray__cell", "els => els.map(e => e.className.indexOf('is-empty') < 0)")
            names = page.eval_on_selector_all(
                ".tray__cell .tray__name", "els => els.map(e => e.textContent.trim())")
            filled = [n for n, ok in zip(names, cells) if ok]
            check(len(cells) == 4 and len(filled) == info["menu"],
                  "%s · 식판 4칸 · 한 상 %d품 %s" % (label, len(filled), filled))
            check(page.eval_on_selector_all(".tray__cell .tray__art svg", "els => els.length") == info["menu"],
                  "%s · 식판 칸마다 그림 %d개" % (label, info["menu"]))
            avoid = page.inner_text(".avoid")
            n_avoid = len([x for x in re.split(r"\s*·\s*", avoid.split("당분간 피할 것")[-1].strip()) if x])
            check(n_avoid == info["avoid"], "%s · 피할 것 %d개" % (label, n_avoid))
            if page.eval_on_selector_all(".avoid span:not(.avoid__label)", "els => els.length") > 0:
                check(False, "%s · 피할 것이 칩(<span>)으로 남아 있음" % label)

            obs = page.eval_on_selector_all(".obs li", "els => els.length")
            obs_desc = page.eval_on_selector_all(".obs__d", "els => els.length")
            check(obs == 3 and obs_desc == 3, "%s · 관찰 3개(설명 포함)" % label)

            safety_visible = page.is_visible("#result-safety")
            safety_text = page.inner_text("#result-safety") if safety_visible else ""
            if key == "E":
                check(safety_visible and "소아과" in safety_text,
                      "%s · 소아과 안내 표시 (%s)" % (label, safety_text[:18]))
            else:
                check(not safety_visible, "%s · 소아과 안내 숨김" % label)

            link = page.get_attribute(".nextblock a.textlink", "href")
            check(link == "https://chewchewlog.com/", "%s · 츄츄로그 링크" % label)
            notice = page.inner_text("#result-notice")
            check("알림 신청이 완료되었습니다" in notice, "%s · 알림 완료 문구" % label)

            result_text = page.inner_text("#screen-result")
            check(plain_len(result_text) <= RESULT_MAX_CHARS,
                  "%s · 결과 글자 수 %d (%d 이하)" % (label, plain_len(result_text), RESULT_MAX_CHARS))
            check(not errors, "%s · 콘솔 오류 0건 %s" % (label, errors or ""))
            ctx.close()

        check(len(arts) == 5, "5유형 그림이 모두 다름 (%d/5 고유)" % len(arts))

        # ---------- 2) 인트로 구조와 톤 ----------
        print("\n[2] 인트로 — 에세이 · 여백 · 단일 CTA")
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(INDEX)
        page.wait_for_timeout(900)

        check(page.inner_text("#intro-title").strip() == "밥을 밀어내는\n아이 앞에서"
              or "밥을 밀어내는" in page.inner_text("#intro-title"),
              "표지 제목 '%s'" % page.inner_text("#intro-title").replace("\n", " "))
        lede = page.inner_text(".cover .lede")
        check("아이의 몸이 무엇을 말하는지" in lede, "표지 리드 '%s'" % lede[:30])
        pull = page.inner_text(".pull")
        check("백 명의 아이가 있다면" in pull and "백 개의 몸" in pull, "인용 문장 '%s'" % pull[:24])
        check(page.inner_text("#s1-title").strip() == "이렇게 살펴봅니다", "01 제목")
        check(page.inner_text("#s2-title").strip() == "손에 남는 것", "02 제목")

        axes = page.eval_on_selector_all(".axis dt", "els => els.map(e => e.textContent.trim())")
        check(axes == ["입맛의 민감도", "소화와 분리", "간식과 단맛", "식탁의 주도권"],
              "관찰의 네 방향 %s" % axes)
        n_prose = page.eval_on_selector_all(".prose p", "els => els.length")
        check(n_prose >= 4, "에세이 %d문단" % n_prose)

        cta = page.eval_on_selector_all(
            "button:visible, a.btn:visible", "els => els.map(e => e.textContent.trim())")
        check(len(cta) == 1 and "열 가지 질문 시작하기" in cta[0], "보이는 버튼 1개 · '%s'" % cta[0])
        check("약 1분 걸립니다" in page.inner_text(".footnote"), "CTA 안내 '%s'" % page.inner_text(".footnote"))
        check("의학적 진단이 아닙니다" in page.inner_text(".footnote"), "진단 아님 고지")

        opener = page.inner_text("#screen-intro")
        for bad in ("오늘도", "실랑이", "70명", "10~30kg", "1분 만에", "!"):
            check(bad not in opener, "인트로에 '%s' 없음" % bad)
        check(plain_len(opener) >= INTRO_MIN_CHARS,
              "인트로 글자 수 %d (%d 이상)" % (plain_len(opener), INTRO_MIN_CHARS))

        junk = page.evaluate("""() => ({
            cards: document.querySelectorAll('.card').length,
            chips: document.querySelectorAll('.tag, .pchip').length,
            mocks: document.querySelectorAll('.appmock, .figure, .figure__num').length,
            icons: document.querySelectorAll('.scene__ic, .next__point-ic').length,
            imgs: document.querySelectorAll('img').length,
            pills: Array.from(document.querySelectorAll('button, a')).filter(el => {
                const r = getComputedStyle(el).borderRadius;
                return r && parseFloat(r) >= 40 && el.className && el.className.indexOf('textlink') < 0;
            }).length,
            radius: getComputedStyle(document.querySelector('#btn-start')).borderRadius
        })""")
        check(junk["cards"] == 0 and junk["chips"] == 0 and junk["mocks"] == 0 and junk["icons"] == 0,
              "구식 카드 %d · 칩 %d · 가짜 목업 %d · 원형 배지 %d (모두 0)"
              % (junk["cards"], junk["chips"], junk["mocks"], junk["icons"]))
        check(junk["imgs"] == 0, "외부 이미지 없음 (인라인 일러스트만)")

        visual = page.evaluate("""() => {
            const hero = document.querySelector('.hero-art svg');
            const axes = document.querySelectorAll('.axis__art svg');
            const prev = document.querySelector('.preview');
            const prevCells = document.querySelectorAll('.preview__cell');
            const prevBars = document.querySelectorAll('.preview__bar i');
            const box = hero ? hero.getBoundingClientRect() : { width: 0, height: 0 };
            return {
                heroShapes: hero ? hero.querySelectorAll('path, ellipse, circle, rect').length : 0,
                heroW: Math.round(box.width), heroH: Math.round(box.height),
                heroFills: hero ? hero.innerHTML.split('fill=\"#').length - 1 : 0,
                axes: axes.length,
                preview: !!prev, prevCells: prevCells.length, prevBars: prevBars.length,
                axisBg: axes.length ? getComputedStyle(axes[0].closest('.axis')).backgroundColor : ''
            };
        }""")
        check(visual["heroShapes"] >= 24, "표지 일러스트 도형 %d개 (24개 이상)" % visual["heroShapes"])
        check(visual["heroW"] >= 280 and visual["heroH"] >= 140,
              "표지 일러스트 크기 %d×%dpx" % (visual["heroW"], visual["heroH"]))
        check(visual["heroFills"] >= 12, "표지 일러스트 채색 %d면" % visual["heroFills"])
        check(visual["axes"] == 4, "네 방향 심볼 %d개" % visual["axes"])
        check(visual["axisBg"] == "rgb(255, 253, 247)", "축 카드 서피스 %s" % visual["axisBg"])
        check(visual["preview"] and visual["prevCells"] == 4 and visual["prevBars"] == 3,
              "미리보기 카드 4칸·막대 3줄")
        check(junk["pills"] == 0 and float(junk["radius"].replace("px", "")) <= 4,
              "알약 버튼 없음 (모서리 %s)" % junk["radius"])

        tone = page.evaluate("""() => {
            const cs = s => getComputedStyle(document.querySelector(s));
            const ratio = el => parseFloat(el.lineHeight) / parseFloat(el.fontSize);
            const cover = cs('.cover');
            return {
                bodyBg: cs('body').backgroundColor,
                coverBg: cover.backgroundColor,
                paper: cs('body').color,
                bodySize: parseFloat(cs('body').fontSize),
                bodyRatio: ratio(cs('.prose p')),
                headWeight: cs('.display').fontWeight,
                headRatio: ratio(cs('.display')),
                headTrack: parseFloat(cs('.display').letterSpacing) / parseFloat(cs('.display').fontSize),
                headSize: parseFloat(cs('.display').fontSize),
                sectionWeight: cs('.section__title').fontWeight,
                kickerTrack: cs('.kicker').letterSpacing,
                font: cs('body').fontFamily,
                keepAll: cs('body').wordBreak,
                wrap: cs('.pull').textWrap || cs('.pull').textWrapStyle,
                wrapBody: cs('.prose p').textWrap || cs('.prose p').textWrapStyle
            };
        }""")
        check(tone["bodyBg"] == "rgb(251, 250, 244)", "종이 바탕 #FBFAF4 (%s)" % tone["bodyBg"])
        check(tone["coverBg"] == "rgb(232, 235, 223)", "세이지 표지 #E8EBDF (%s)" % tone["coverBg"])
        check(tone["headWeight"] == "300", "큰 제목 300 무게 (%s)" % tone["headWeight"])
        check(tone["headSize"] >= 30, "큰 제목 크기 %.0fpx (30px 이상)" % tone["headSize"])
        check(1.36 <= tone["headRatio"] <= 1.48, "제목 줄간격 %.2f (1.36~1.48)" % tone["headRatio"])
        check(-0.045 <= tone["headTrack"] <= -0.02, "제목 자간 %.3fem" % tone["headTrack"])
        check(16.0 <= tone["bodySize"] <= 17.5, "본문 크기 %.1fpx" % tone["bodySize"])
        check(1.85 <= tone["bodyRatio"] <= 2.0, "본문 줄간격 %.2f (1.85 이상)" % tone["bodyRatio"])
        check(tone["keepAll"] == "keep-all", "어절 보존 word-break:%s" % tone["keepAll"])
        check("Noto Sans KR" in tone["font"] and "Jua" not in tone["font"], "글꼴 Noto Sans KR")
        check(int(tone["sectionWeight"]) <= 600, "섹션 제목 굵기 %s (600 이하)" % tone["sectionWeight"])
        check("balance" in (tone["wrap"] or ""), "제목·인용 text-wrap:%s" % tone["wrap"])
        check("pretty" in (tone["wrapBody"] or ""), "본문 text-wrap:%s" % tone["wrapBody"])
        check(not errors, "인트로 콘솔 오류 0건 %s" % (errors or ""))

        page.screenshot(path=os.path.join(SHOTS, "intro-full-390.png"), full_page=True)
        page.screenshot(path=os.path.join(SHOTS, "intro-fold-390.png"))
        ctx.close()

        # ---------- 3) 레이아웃 3종 ----------
        print("\n[3] 레이아웃 320 / 390 / 1280px")
        for width in (320, 390, 1280):
            ctx = browser.new_context(viewport={"width": width, "height": 900})
            page = ctx.new_page()
            page.goto(INDEX)
            page.wait_for_timeout(500)
            intro_overflow = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            intro_h = page.evaluate("() => document.querySelector('#screen-intro').getBoundingClientRect().height")
            print("  · %dpx 인트로 세로 길이 %.0fpx" % (width, intro_h))
            intro_lines = max_paragraph_lines(page, "#screen-intro p")
            check(intro_lines["worst"] <= MAX_PARA_LINES,
                  "%dpx · 인트로 문단 최대 %d줄 (%d줄 이하) %s"
                  % (width, intro_lines["worst"], MAX_PARA_LINES, intro_lines["text"]))
            intro_orphan = orphan_lines(page, "#screen-intro p, #screen-intro .pull")
            check(intro_orphan["ratio"] >= ORPHAN_RATIO,
                  "%dpx · 인트로 외톨이 줄 없음 (가장 짧은 마지막 줄 %.0f%%) %s"
                  % (width, intro_orphan["ratio"] * 100, intro_orphan["text"]))

            page.click("#btn-start")
            page.wait_for_selector("#screen-quiz.is-active")
            quiz_overflow = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            min_h = page.evaluate(
                """() => Math.min(...Array.from(document.querySelectorAll('#options .option'))
                     .map(el => el.getBoundingClientRect().height))""")
            opt_overflow = page.evaluate(
                """() => Array.from(document.querySelectorAll('#options .option'))
                     .filter(el => el.scrollWidth > el.clientWidth + 1).length""")
            for _ in range(10):
                page.wait_for_selector("#screen-quiz.is-active")
                page.click("#options .option")
                page.wait_for_timeout(260)
            page.wait_for_selector("#screen-gate.is-active")
            page.screenshot(path=os.path.join(SHOTS, "gate-%d.png" % width), full_page=True)
            page.click("#btn-preview")
            page.wait_for_selector("#screen-result.is-active")
            page.wait_for_timeout(700)
            result_overflow = page.evaluate(
                "() => document.documentElement.scrollWidth - document.documentElement.clientWidth")
            el_overflow = page.evaluate(
                """() => Array.from(document.querySelectorAll('#screen-result p, #screen-result li, #screen-result h2, #screen-result .quote'))
                     .filter(el => el.scrollWidth > el.clientWidth + 1).length""")
            check(intro_overflow <= 0 and quiz_overflow <= 0 and result_overflow <= 0,
                  "%dpx · 가로 스크롤 없음 (인트로 %d / 질문 %d / 결과 %d)"
                  % (width, intro_overflow, quiz_overflow, result_overflow))
            check(el_overflow == 0, "%dpx · 텍스트 넘침 0개" % width)
            result_lines = max_paragraph_lines(page, "#screen-result p")
            check(result_lines["worst"] <= MAX_PARA_LINES,
                  "%dpx · 결과 문단 최대 %d줄 (%d줄 이하) %s"
                  % (width, result_lines["worst"], MAX_PARA_LINES, result_lines["text"]))
            result_orphan = orphan_lines(page, "#screen-result p, #screen-result .quote")
            check(result_orphan["ratio"] >= ORPHAN_RATIO,
                  "%dpx · 결과 외톨이 줄 없음 (가장 짧은 마지막 줄 %.0f%%) %s"
                  % (width, result_orphan["ratio"] * 100, result_orphan["text"]))
            check(min_h >= 44, "%dpx · 선택지 최소 높이 %.1fpx (터치 44px 이상)" % (width, min_h))
            check(opt_overflow == 0, "%dpx · 선택지 텍스트 넘침 %d개" % (width, opt_overflow))
            page.goto(INDEX)
            page.wait_for_timeout(400)
            page.screenshot(path=os.path.join(SHOTS, "intro-full-%d.png" % width), full_page=True)
            if width == 390:
                page.goto(INDEX)
                page.wait_for_timeout(400)
                page.screenshot(path=os.path.join(SHOTS, "intro-full-390.png"), full_page=True)
                page.screenshot(path=os.path.join(SHOTS, "result-full-390.png"), full_page=True)
            ctx.close()

        # 390 결과 전체 스크린샷은 게이트→결과 흐름에서 한 번 더 남긴다
        ctx = browser.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2)
        page = ctx.new_page()
        page.goto(INDEX)
        answer_all(page, ARCHETYPES[0][1])
        page.wait_for_selector("#screen-gate.is-active")
        page.click("#btn-preview")
        page.wait_for_selector("#screen-result.is-active")
        page.wait_for_timeout(900)
        page.screenshot(path=os.path.join(SHOTS, "result-full-390.png"), full_page=True)
        page.screenshot(path=os.path.join(SHOTS, "result-fold-390.png"))
        ctx.close()

        # ---------- 4) 흐름 · 진행률 · 뒤로 가기 ----------
        print("\n[4] 10문항 흐름 · 진행률 · 뒤로 가기")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(INDEX)
        page.click("#btn-start")
        labels, parts = [], []
        for _ in range(10):
            labels.append(page.inner_text("#progress-label").strip())
            parts.append(page.inner_text("#part-name").strip())
            page.click("#options .option")
            page.wait_for_timeout(280)
        check(labels[0] == "1 / 10" and labels[-1] == "10 / 10", "진행률 %s ~ %s" % (labels[0], labels[-1]))
        check(parts[0] == "입맛과 식사 방식" and parts[-1] == "아픈 날, 그리고 지금의 고민",
              "파트 라벨 %s ~ %s" % (parts[0], parts[-1]))
        page.wait_for_selector("#screen-gate.is-active")
        page.click("#btn-gate-back")
        page.wait_for_selector("#screen-quiz.is-active")
        back_num = page.inner_text("#q-num")
        selected = page.eval_on_selector_all("#options .option.is-selected", "els => els.length")
        check(back_num == "질문 10" and selected == 1, "게이트에서 돌아오면 질문 10 · 이전 선택 유지")

        # 자동 전환 시간
        page.click("#options .option")
        page.wait_for_timeout(90)
        still_q10 = page.is_visible("#screen-quiz.is-active") and page.inner_text("#q-num") == "질문 10"
        marked = page.eval_on_selector_all(".option.is-selected", "els => els.length")
        page.wait_for_timeout(400)
        gate_now = page.is_visible("#screen-gate.is-active")
        check(marked == 1 and gate_now, "선택 표시 후 약 220ms 뒤 자동 전환 (90ms 시점 유지=%s)" % still_q10)
        ctx.close()

        # ---------- 5) 저장 · 재방문 복원 ----------
        print("\n[5] localStorage 저장 · 재방문 복원")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(INDEX)
        answer_all(page, ARCHETYPES[5][1])
        page.fill("#lead-name", "테스트")
        page.fill("#lead-contact", "010-1234-5678")
        page.check("#lead-consent")
        page.click("#btn-submit")
        page.wait_for_selector("#screen-result.is-active", timeout=6000)
        saved = page.evaluate(
            "() => JSON.parse(localStorage.getItem('chewchew-lead-test.last.v4') || 'null')")
        check(saved and saved["resultKey"] == "E", "제출 결과가 .last.v4 에 E 유형으로 저장")
        check(saved and saved["name"] == "테스트" and saved["contactType"] == "phone", "이름·연락처 유형 저장")
        page.reload()
        page.wait_for_timeout(400)
        check(page.is_visible("#btn-resume"), "재방문 시 '지난번 결과 다시 보기' 노출")
        resume_label = page.inner_text("#btn-resume")
        check("탐색형" in resume_label, "복원 버튼 문구 '%s'" % resume_label)
        page.click("#btn-resume")
        page.wait_for_selector("#screen-result.is-active")
        page.wait_for_timeout(400)
        check(page.inner_text("#result-title").strip() == "탐색형", "복원된 결과 유형 일치")
        check("테스트의 식사 관찰 노트" in page.inner_text("#result-owner"), "복원된 기록자 이름 유지")
        ctx.close()

        # ---------- 6) 리드 폼 검증 ----------
        print("\n[6] 리드 폼 — 필수값 · 동의")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(INDEX)
        answer_all(page, ARCHETYPES[0][1])
        page.wait_for_selector("#screen-gate.is-active")
        page.click("#btn-submit")
        page.wait_for_timeout(200)
        check(page.is_visible("#err-name") and page.is_visible("#err-contact") and page.is_visible("#err-consent"),
              "빈 제출 → 세 가지 안내 표시")
        page.fill("#lead-name", "서윤이")
        page.fill("#lead-contact", "not-an-email")
        page.click("#btn-submit")
        page.wait_for_timeout(200)
        check(page.is_visible("#err-contact"), "잘못된 연락처 → 안내 표시")
        page.fill("#lead-contact", "soyun@example.com")
        page.click("#btn-submit")
        page.wait_for_timeout(200)
        check(page.is_visible("#err-consent") and page.is_visible("#screen-gate"), "동의 없이는 결과가 열리지 않음")
        page.check("#lead-consent")
        page.click("#btn-submit")
        page.wait_for_selector("#screen-result.is-active", timeout=6000)
        check(True, "동의 후 결과 화면 열림")
        ctx.close()

        # ---------- 7) 명암 대비 ----------
        print("\n[7] 명암 대비 (4.5:1 이상)")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        page.goto(INDEX)
        page.wait_for_timeout(700)
        intro_c = contrast(page, ["#intro-title", ".cover .lede", ".kicker", ".issue", ".wordmark",
                                  ".prose p", ".pull", ".section__num", ".section__title",
                                  ".axis dt", ".axis dd", ".preview__label", ".preview__note",
                                  ".preview__cap", ".action__title", "#btn-start",
                                  ".footnote", ".colophon", "a.inline"])
        for sel, r in intro_c.items():
            check(r >= 4.5, "인트로 대비 %s = %.1f:1" % (sel, r))
        answer_all(page, ARCHETYPES[0][1])
        page.wait_for_selector("#screen-gate.is-active")
        gate_c = contrast(page, ["#gate-title", ".gate .lede", ".field label", ".fieldhint",
                                 ".input", ".consent", "#btn-preview"])
        for sel, r in gate_c.items():
            check(r >= 4.5, "게이트 대비 %s = %.1f:1" % (sel, r))
        page.click("#btn-preview")
        page.wait_for_selector("#screen-result.is-active")
        page.wait_for_timeout(1500)
        result_c = contrast(page, ["#result-title", "#result-line", "#result-owner", ".myth",
                                   ".section__num", ".section__title", ".metric__name",
                                   ".metric__value", ".metric__unit", ".metrics__hint", ".tray__slot",
                                   ".tray__name", ".principle", ".avoid", ".avoid__label",
                                   ".obs__n", ".obs__t", ".obs__d",
                                   ".quote", "#result-notice", ".colophon", ".nextblock a"])
        for sel, r in result_c.items():
            check(r >= 4.5, "결과 대비 %s = %.1f:1" % (sel, r))
        bars = page.evaluate("""() => Array.from(document.querySelectorAll('.metric__fill'))
             .map(f => [Number(f.dataset.width), Math.round(f.getBoundingClientRect().width)])""")
        track_w = page.evaluate("() => Math.round(document.querySelector('.metric__track').getBoundingClientRect().width)")
        check(all(abs(w - tw_val / 100 * track_w) <= 5 for tw_val, w in bars),
              "지표 바가 값 너비로 렌더됨 %s (트랙 %dpx)" % (bars, track_w))
        ctx.close()

        browser.close()

    print("\n스크린샷:", SHOTS)
    if FAILS:
        print("\n실패 %d건:" % len(FAILS))
        for f in FAILS:
            print("  ✗ " + f)
        return 1
    print("\n브라우저 검증 통과 ✓")
    return 0


if __name__ == "__main__":
    sys.exit(run())
