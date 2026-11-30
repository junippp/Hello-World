#!/usr/bin/env python3
"""
chewchew-lead-test/index.html 실제 동작 검증 (Chromium headless) — 18차 · 줄바꿈·정렬 정돈 (17차 차분한 톤 유지)
- 5개 아키타입(A~E)이 각각 기대 유형으로 판정되는지
- 인트로: 하나의 크림 바탕 + 흰 카드 + 헤어라인 (풀블리드 색 밴드 0, 형광펜 0, 스탯 박스 0)
  · 표지(로고 바 + 츄츄 캐릭터·식판 일러스트 + 두 줄 헤드라인 + 담백한 서브 1줄) →
    문제 3장면(라인 아이콘) + 전환 문장 → 실적 1줄 + 츄츄로그 앱 미리보기 + 카드 2장 →
    단일 CTA + 안내 1줄
  · 글자 뒤 형광펜·밑줄 칠 0개, Jua 는 로고에만, 본문/헤드라인 줄간격 기준 충족
- 결과: 번호 라벨 0개, 크림 바탕 위 흰 카드(표지 → 지표 → 오해/이유 → 한 상 → 미션 → 다음 단계)
  · 유형별 고유 일러스트 5종, 식판 미리보기(칸 수 = 메뉴 재료 수, 이름·아이콘)
  · 지표 4개·퍼센트, 오해·진짜 이유, 한 상 + 피할 음식 4~5, 미션 3, 츄츄로그 기능 3포인트
  · E 유형의 소아과 안내만 하단 면책에 표시
- 320 / 390 / 1280px 가로 스크롤 0, 문단 5줄 이하, 외톨이 줄 0(마지막 줄 ≥ 앞줄 평균 32%), 선택지 터치 44px 이상
- 선택 후 220ms 자동 전환, 뒤로 가기, 진행률, 지표 바 렌더, 저장·재방문 복원, 명암 대비(>=4.5:1)
- 콘솔 오류 0건, 스크린샷(intro/result × 320·390·1280)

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

INTRO_MAX_CHARS = 600
INTRO_HEIGHT_MIN = 2250
INTRO_HEIGHT_MAX = 2650
RESULT_MAX_CHARS = 900
MAX_PARA_LINES = 5
ORPHAN_RATIO = 0.32   # 마지막 줄이 앞 줄 평균의 32% 미만이면 외톨이 줄로 본다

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
            check(bands == ["", "", "", "", "", "band--rule"],
                  "%s · 결과 구역은 크림 바탕 + 헤어라인만 %s" % (label, bands))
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
        print("\n[2] 인트로 — 하나의 크림 바탕 · 흰 카드 · 단일 CTA")
        ctx = browser.new_context(viewport={"width": 390, "height": 844})
        page = ctx.new_page()
        errors = []
        page.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(INDEX)
        page.wait_for_timeout(800)

        h1 = page.inner_text("#intro-title")
        lead = page.inner_text(".hero__lead")
        bands = band_classes(page, "screen-intro")
        badges = page.eval_on_selector_all("#screen-intro .step__no", "els => els.length")
        scenes = page.eval_on_selector_all(".scenes li", "els => els.length")
        keys = page.eval_on_selector_all(".scenes__key", "els => els.map(e => e.textContent.trim())")
        punch = page.inner_text(".punch").strip()
        figures = page.eval_on_selector_all(".figure__num", "els => els.length")
        chips = page.eval_on_selector_all(".pchip, .hero__chips", "els => els.length")
        cards = page.eval_on_selector_all(".duo .card", "els => els.length")
        roles = page.eval_on_selector_all(".card__role", "els => els.map(e => e.textContent.trim())")
        names = page.eval_on_selector_all(".card h3", "els => els.map(e => e.textContent.trim())")
        fine = page.inner_text(".fineprint")
        lede = page.inner_text("#story-solution .lede")

        check("오늘도 밥상 앞에서" in h1 and "실랑이하다 하루가 끝났나요" in h1,
              "표지 헤드라인: %s" % h1.replace("\n", " "))
        check("잠든 아이 얼굴 보며 또 미안해지는 밤" in lead and "몸이 신호를 보내고 있는" in lead,
              "표지 서브 한 줄: %s" % lead.strip()[:38])
        check(badges == 0, "인트로 번호 배지 0개 (실제 %d개)" % badges)
        check(bands == ["", "band--rule", "band--rule", "band--rule"],
              "색 밴드 없이 크림 바탕 + 헤어라인만 %s" % bands)
        check(figures == 0 and chips == 0,
              "스탯 박스·프리뷰 칩 0개 (스탯 %d / 칩 %d)" % (figures, chips))
        check(scenes == 3, "문제 장면 %d개 (3개)" % scenes)
        check(len(keys) == 3 and "옆집 아이 식단표" in keys[-1], "문제 장면 제목 %s" % keys)
        check("편식은 고쳐야 할 버릇이 아닙니다" in punch and "1차 파수꾼" in punch,
              "전환 문장")
        check("70명 이상" in lede and "10~30kg" in lede,
              "실적이 본문에 담백하게: %s" % lede.strip()[:40])
        check(cards == 2 and names == ["츄츄로그", "츄츄클래스"]
              and "원리를 배우는 줌클래스" in roles and "패턴을 찾아주는 기록 앱" in roles,
              "흰 카드 2장 %s / %s" % (names, roles))
        stage = page.eval_on_selector(".hero__stage svg",
                                      "e => { const b = e.getBoundingClientRect(); return [b.width, b.height]; }")
        check(stage[0] >= 300 and stage[1] >= 160,
              "표지 큰 일러스트 %.0fx%.0f (300x160 이상)" % (stage[0], stage[1]))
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
        cta_text = page.inner_text("#btn-start")
        check("1분 만에 우리 아이 식사 유형 찾기" in cta_text, "메인 CTA 문구: %s" % cta_text.strip())
        intro_chars = len("".join(page.inner_text("#screen-intro").split()))
        check(intro_chars <= INTRO_MAX_CHARS, "인트로 텍스트 %d자 (%d자 이하)" % (intro_chars, INTRO_MAX_CHARS))

        # 전단지 장치 0 — 글자 뒤에 칠한 배경/그라데이션이 하나도 없어야 합니다
        paint = page.evaluate("""() => {
          const sels = [['헤드라인 핵심 구절', '.display__soft'], ['전환 문장 강조', '.punch strong'],
                        ['서브 카피', '.hero__lead'], ['카드 라벨', '.card__role'],
                        ['카드 제목', '.card h3'], ['CTA', '#btn-start']];
          return sels.map(([label, sel]) => {
            const el = document.querySelector(sel);
            if (!el) return {label, painted: true, info: '\uc5c6\uc74c'};
            const cs = getComputedStyle(el);
            const bgImg = cs.backgroundImage || 'none';
            const bgCol = cs.backgroundColor || '';
            const clear = bgImg === 'none' && (bgCol === 'rgba(0, 0, 0, 0)' || bgCol === 'transparent'
                                               || (sel === '#btn-start'));
            return {label, painted: !clear, info: bgImg.slice(0, 20) + ' / ' + bgCol};
          });
        }""")
        for m in paint:
            check(not m["painted"], "형광펜·밑줄 칠 없음 — %s (%s)" % (m["label"], m["info"]))

        # 톤 — 크림 바탕, 흰 카드, 로고에만 Jua, 넉넉한 줄간격
        tone = page.evaluate("""() => {
          const cs = s => getComputedStyle(document.querySelector(s));
          const ratio = el => parseFloat(el.lineHeight) / parseFloat(el.fontSize);
          return {
            bodyBg: cs('body').backgroundColor,
            card: (() => { const c = cs('.duo .card'); return {bg: c.backgroundColor, radius: c.borderRadius,
                        border: c.borderTopWidth + ' ' + c.borderTopColor}; })(),
            logoFont: cs('.brandmark__name').fontFamily,
            headFont: cs('.display').fontFamily,
            sceneFont: cs('.scenes__key').fontFamily,
            bodyRatio: ratio(cs('.hero__lead')),
            descRatio: ratio(cs('.scenes__desc')),
            headRatio: ratio(cs('.display')),
            h2Ratio: ratio(cs('.headline')),
            headTrack: cs('.display').letterSpacing,
            headSize: parseFloat(cs('.display').fontSize),
            weights: [cs('.display').fontWeight, cs('.headline').fontWeight, cs('.scenes__key').fontWeight]
          };
        }""")
        check(tone["bodyBg"] == "rgb(251, 247, 239)", "페이지 바탕 크림 #FBF7EF (%s)" % tone["bodyBg"])
        check(tone["card"]["bg"] == "rgb(255, 255, 255)" and tone["card"]["radius"].startswith("20px"),
              "흰 카드 + 20px 모서리 (%s / %s)" % (tone["card"]["bg"], tone["card"]["radius"]))
        check(tone["card"]["border"].startswith("1px"), "카드 헤어라인 1px (%s)" % tone["card"]["border"])
        check("Jua" in tone["logoFont"], "로고는 Jua (%s)" % tone["logoFont"][:28])
        check("Jua" not in tone["headFont"] and "Jua" not in tone["sceneFont"],
              "헤드라인·본문은 Noto Sans KR (%s)" % tone["headFont"][:28])
        check(1.65 <= tone["bodyRatio"] <= 1.80, "본문 줄간격 %.2f (1.65~1.80)" % tone["bodyRatio"])
        check(1.65 <= tone["descRatio"] <= 1.80, "설명 줄간격 %.2f (1.65~1.80)" % tone["descRatio"])
        check(1.35 <= tone["headRatio"] <= 1.42, "헤드라인 줄간격 %.2f (1.35~1.42)" % tone["headRatio"])
        check(1.35 <= tone["h2Ratio"] <= 1.42, "섹션 헤드라인 줄간격 %.2f (1.35~1.42)" % tone["h2Ratio"])
        track_em = float(tone["headTrack"].replace("px", "")) / tone["headSize"]
        check(-0.03 <= track_em <= -0.01, "헤드라인 자간 %.3fem (-0.02em 안팎)" % track_em)
        check(all(int(w) >= 600 for w in tone["weights"]), "헤드라인 굵기 %s (600 이상)" % tone["weights"])

        order_ok = page.evaluate("""() => {
             const top = s => document.querySelector(s).getBoundingClientRect().top + window.scrollY;
             return top('#intro-title') < top('#story-problem')
                 && top('#story-problem') < top('#story-solution')
                 && top('#story-solution') < top('#story-action')
                 && top('#btn-start') > top('#story-action');
           }""")
        check(order_ok, "순서: 표지 → 문제 → 해결 → CTA")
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
                cta_top = page.evaluate(
                    "() => { const el = document.querySelector('#btn-start'); return el.getBoundingClientRect().top + window.scrollY; }")
                check(cta_top <= 2400, "CTA 위치 %.0fpx (세 번 스크롤 안)" % cta_top)
            intro_el_overflow = page.evaluate(
                """() => Array.from(document.querySelectorAll('.hero__lead, .scenes__desc, .lede, .card p, #btn-start'))
                     .filter(el => el.scrollWidth > el.clientWidth + 1).length""")
            intro_lines = max_paragraph_lines(page, "#screen-intro p")
            check(intro_lines["worst"] <= MAX_PARA_LINES,
                  "%dpx · 인트로 문단 최대 %d줄 (%d줄 이하) %s"
                  % (width, intro_lines["worst"], MAX_PARA_LINES, intro_lines["text"]))
            intro_orphan = orphan_lines(page, "#screen-intro p, #screen-intro .cta span")
            check(intro_orphan["ratio"] >= ORPHAN_RATIO,
                  "%dpx · 인트로 외톨이 줄 없음 (가장 짧은 마지막 줄 %.0f%%) %s"
                  % (width, intro_orphan["ratio"] * 100, intro_orphan["text"]))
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
            result_orphan = orphan_lines(page, "#result-body p, #screen-result .next__body, #result-notice p")
            check(result_orphan["ratio"] >= ORPHAN_RATIO,
                  "%dpx · 결과 외톨이 줄 없음 (가장 짧은 마지막 줄 %.0f%%) %s"
                  % (width, result_orphan["ratio"] * 100, result_orphan["text"]))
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
        intro_c = contrast(page, ["#intro-title", ".display__soft", ".eyebrow", ".hero__lead", ".lede",
                                  ".scenes__key", ".scenes__desc", ".punch", ".punch strong",
                                  ".card__role", ".card p", ".card h3", ".bubble__say", ".tagmap__label",
                                  ".tag", "#btn-start", ".fineprint", ".brandmark__name",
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
