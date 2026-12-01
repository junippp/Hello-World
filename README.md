# 아이의 식사를 보는 법 — 리드 수집 페이지

츄츄클래스 × 츄츄로그가 아이의 식사를 **고칠 습관이 아니라 읽어 볼 신호**로 보는 관점을 담은 단일 HTML 페이지입니다.
한 편의 글로 읽히는 인트로 → 10문항 → 이름·연락처 → 관찰 노트(결과)까지, 한 파일에서 동작합니다.

```
chewchew-lead-test/
├── index.html      # 페이지 전체 (HTML + CSS + JS, 외부 라이브러리 없음)
├── browser_test.py # headless Chromium 동작 검증 (아키타입 6종 · 3해상도 · 대비 · 스크린샷)
├── validate.py     # 구조·문구·타이포·판정 시뮬레이션 검증 (표준 라이브러리)
└── README.md
```

- 브라우저에서 `index.html` 을 열면 바로 동작합니다. 외부 이미지·외부 스크립트가 없고, 글꼴만 구글 폰트에서 **Noto Sans KR(300·400·500·700)** 을 받습니다. 인터넷이 없으면 시스템 한글 글꼴로 표시됩니다.
- 파일 하나(약 86KB)라 GitHub raw·htmlpreview 같은 정적 경로에 그대로 올려도 깨지지 않습니다. 그림은 전부 인라인 SVG라 외부 이미지가 깨질 일이 없습니다.

---

## 1. 읽는 순서

| 단계 | 내용 |
| --- | --- |
| 인트로 | **세이지 표지**(로고 줄 · `아이의 식사를 보는 법` · 제목 `밥을 밀어내는 아이 앞에서` · 한 줄 리드 · **한 상 일러스트**) → 에세이 5문단 → 인용 문장 `백 명의 아이가 있다면 백 개의 몸이 있습니다` → **01 이렇게 살펴봅니다**(심볼이 붙은 네 방향 소프트 카드 2×2) → **02 손에 남는 것**(관찰 노트 미리보기 카드 · 츄츄클래스·츄츄로그) → CTA 1개 → 콜로폰 |
| 질문 10개 (3파트) | 한 화면에 한 문항. 위에 `←`(이전) · 파트 이름 · 1px 진행선 · `3 / 10`. 선택지는 헤어라인으로 나뉜 목록, 고르면 점이 채워지고 **220ms** 뒤 다음 문항 |
| 리드 | 분석이 끝나면 유형 이름을 먼저 보여 주고(`나침반형`), 이름·연락처·아이 나이(선택)와 동의를 받아 노트를 엽니다 |
| 관찰 노트(결과) | 유형 표지(라벨 `유형 A · 입맛 파수꾼` · 이름 · 한 줄 · **유형별 컬러 심볼** · 기록자·날짜) → **01 지금의 식탁**(흔히 하는 말 → 이유 두 문단) → **02 네 가지 지표**(라운드 트랙 + 지표별 색) → **03 오늘의 한 상**(4칸 식판 · 원리 · 당분간 피할 것) → **04 이번 주에 지켜볼 세 가지**(넘버링 카드) → 마무리 인용 → `츄츄로그에서 기록 이어가기` → 면책 |

- 폼을 제출하면 **즉시** 결과가 열립니다(웹훅 전송은 백그라운드). `입력 없이 결과만 보기`로 저장 없이 확인할 수 있습니다.
- 다시 방문하면 인트로 아래에 `지난번에 본 결과 다시 보기 · 나침반형` 링크가 생깁니다(localStorage). 저장된 답변이 10문항과 맞지 않으면 링크를 숨깁니다.
- 결과의 `기록자` 줄은 입력한 이름을 그대로 씁니다 — `서윤이의 식사 관찰 노트 · 2026년 12월 1일`.

---

## 2. 디자인 원칙 (20차 · 에디토리얼 글 + 브랜드 비주얼)

18차 버전은 색을 뺐는데도 여전히 전단지처럼 읽혔습니다. 원인은 카드·아이콘 배지·앱 목업·알약 버튼이라는 **템플릿 구조**와, 후킹 질문·감량 실적·퍼널 문구라는 **광고 문법**이었습니다. 19차는 둘 다 걷어내고 츄츄로그 칼럼(`chewchewlog.com/column`)과 `nyamnyamlog`·`senterra-v2` 의 문체·여백을 기준으로 다시 지었습니다.

그랬더니 이번에는 **글이 남고 그림이 전부 사라져** "디자인 요소가 다 빠졌다"는 피드백을 받았습니다. 20차는 **글은 19차 그대로** 두고, 그림·카드·색만 브랜드의 결로 다시 얹은 판입니다. 기준은 하나입니다 — *전단지처럼 보이지 않으면서, 글이 아닌 것도 말하게 할 것.*

| 항목 | 19차 | 20차 |
| --- | --- | --- |
| 표지 | 제목·리드 + 42px 1px 선 그림 한 점 | **위에서 내려다본 한 상 일러스트**(밥그릇·반찬·국·컵·허브·젓가락, 세이지 린넨) — 다층 도형 + 그림자 필터 + 종이 질감 패턴 |
| 01 네 방향 | 헤어라인 목록 | **심볼이 붙은 소프트 카드 2×2** (크림 서피스 · 1px 보더 · 4px 라운드), 축마다 다른 작은 그림 |
| 02 남는 것 | 문단 두 개 | 문단 + **관찰 노트 미리보기 카드**(4칸 미니 식판 · 3줄 지표 막대 · 캡션). 가짜 앱 목업 아님 |
| 유형 표지 | 1px 선 아이콘 5종(단색) | **컬러 심볼 5종** — 나침반·구름·식판·단지·새싹, 크림·올리브·세이지·테라코타 레이어 |
| 지표 | 2px 검은 선 | **8px 라운드 트랙 + 지표별 색**(올리브 · 세이지 · 테라코타 · 샌드), 값 옆 `/ 100` |
| 한 상 | 점 목록 4줄 | **4칸 식판 다이어그램** — 칸마다 음식 그림 + 자리 이름(밥·주찬·곁들임·과일) + 메뉴. E 유형은 빈 칸을 그대로 둠 |
| 04 관찰 | 번호 + 헤어라인 | **넘버링 카드 3장** (크림 서피스 · 1px 보더) |
| 금지 유지 | — | 형광펜 · `70명+` 스탯 박스 · 원색 원형 배지 · 가짜 앱 목업 · 알약 버튼 · 광고 문구 · 그라데이션 |


| 항목 | 18차 | 19차 |
| --- | --- | --- |
| 구조 | 표지 → 문제 카드 3장면 → 해결 카드 2장 + 앱 목업 → CTA 박스 | 표지 → 에세이 → 인용 → 01 관찰의 네 방향 → 02 남는 것 → CTA → 콜로폰 |
| 글 | 후킹 질문 `오늘도 밥상 앞에서 실랑이하다…`, `70명 10~30kg`, `1분 만에` | 담담한 안내문. 감정을 자극하지 않고, 아이의 몸 반응을 관찰 대상으로 제시 |
| 제목 | Noto Sans KR 700 · 32~41px | **300 무게 · 31~52px · 자간 -0.035em** (칼럼과 같은 결) |
| 바탕 | 크림 `#FBF7EF` + 흰 카드 20px + 그림자 | 종이 `#FBFAF4` + 세이지 표지 `#E8EBDF` 한 겹. 카드 없음, 경계는 1px 헤어라인과 56~88px 여백 |
| 버튼 | 짙은 올리브 알약(999px) | 잉크 `#1E1D18` 직각(2px) 버튼 1개 |
| 결과 | 흰 카드 6장 + 식판 아이콘 + 음식 칩 | 노트 네 장(01~04) — 지표는 2px 선, 메뉴는 목록, 피할 것은 `·`로 이은 한 줄, 관찰은 01·02·03 |
| 그림 | 츄츄 캐릭터·식판 일러스트·TYPE 배지 | 19차: 유형 표지의 **1px 선 그림**만 → 20차: 표지 일러스트 · 축 심볼 4 · 유형 심볼 5 · 식판 그림 9종 (전부 인라인 SVG, 외부 이미지 0) |

- **팔레트**: `--paper #FBFAF4` · `--paper-3 #FFFDF7`(카드) · `--ink #1E1D18` · `--muted #6F6D63` · `--line #DDD8CA` · `--sage #E8EBDF` · `--olive #5C6A46` · `--sand #E7DAC2` · `--butter #E3C98F` · `--terra #C67D53`. 색은 그림과 지표 막대에만 쓰고, 글자는 잉크와 muted 두 단계로 유지합니다.
- **타이포**: 본문 16.5px(600px 이상 17px) / 줄간격 1.9, 라벨 10.5~11px 자간 .13~.16em, 섹션 제목 20px 500.
- **줄바꿈**: `word-break:keep-all` + `overflow-wrap:break-word` 로 어절을 보존하고, 짧은 문장·제목은 `text-wrap:balance`, 긴 문단과 작은 안내문은 `text-wrap:pretty`, 본문 폭은 33em(약 32~33자/줄). 모바일에서만 의미 단위로 끊는 `br.only-m` 유틸은 그대로 남겨 두었습니다.
- **대비**: 본문·라벨·작은 글자 모두 4.5:1 이상(검증 7번). muted 를 `#6F6D63` 으로 잡아 종이 바탕 위 5.0:1.

---

## 3. 로컬에서 확인

```bash
# 그냥 열기
open chewchew-lead-test/index.html

# 또는 정적 서버로 열기
python3 -m http.server 8080
# → http://localhost:8080/chewchew-lead-test/index.html
```

검증:

```bash
python3 chewchew-lead-test/validate.py      # 구조·문구·타이포·판정
python3 chewchew-lead-test/browser_test.py  # 실제 브라우저 동작·레이아웃·대비
```

---

## 4. 배포

파일 하나라 어디든 올릴 수 있습니다. **`index.html` 이 루트에 오도록** 올리면 주소가 깔끔합니다.

- **정적 호스팅**: Vercel(프로젝트 폴더 드래그&드롭, Framework: Other, Output: `.`), Netlify, Cloudflare Pages.
- **GitHub**: 현재 연결된 GitHub 앱에는 `pages`·`administration` 권한이 없어 Pages 를 켤 수 없습니다. 대신 공개 저장소에 올린 뒤 아래 주소로 열 수 있습니다.

```
https://htmlpreview.github.io/?https://raw.githubusercontent.com/<owner>/<repo>/<branch>/index.html
```

- 커스텀 도메인을 붙인다면 `chewchewlog.com/test` 같은 하위 경로보다 `test.chewchewlog.com` 서브도메인을 권합니다(모든 경로가 상대 경로라 어디서든 동작합니다).

---

## 5. 리드 수집 연결

`index.html` 의 **0. 연동 설정** 블록만 고치면 됩니다.

```js
const LEAD_WEBHOOK_URL = ""; // ← 여기에 주소를 넣으면 전송 시작
```

비워 두면 리드가 브라우저 `localStorage` 에만 저장됩니다(지금 그대로도 전체 흐름 테스트 가능).
값을 넣으면 제출 시 아래 JSON 을 `POST` 합니다.

```json
{
  "submittedAt": "2026-12-01T02:10:11.004Z",
  "name": "서윤이",
  "contact": "hello@example.com",
  "contactType": "email",
  "ageBand": "3-5",
  "consentNotice": true,
  "resultKey": "A",
  "resultName": "나침반형",
  "resultLabel": "입맛 파수꾼",
  "scores": { "A": 19, "B": 4, "C": 15, "D": 0, "E": 0 },
  "metrics": { "guard": 94, "digest": 94, "snack": 0, "agency": 65 },
  "answers": [
    { "q": 1, "part": 1, "partName": "입맛과 식사 방식", "question": "우리 아이는 밥을 어떻게 먹나요?", "answer": "밥과 국, 반찬을 따로따로 순서대로 먹어요" }
  ],
  "source": {
    "referrer": "https://l.instagram.com/",
    "path": "/",
    "utm_source": "instagram",
    "utm_medium": "story",
    "utm_campaign": "chewchew_test",
    "utm_content": ""
  },
  "page": "chewchew-lead-test"
}
```

- `Content-Type` 은 **Google Apps Script 면 `text/plain`**, **Formspree 면 `application/json`** 으로 자동 선택됩니다.
- 전송에 실패하면 `chewchew-lead-test.pending.v1` 에 쌓아 두고 다음 방문 때 다시 보냅니다.
- 저장 키: `chewchew-lead-test.lead.v1`(최근 20건), `chewchew-lead-test.last.v4`(마지막 결과·이름).

### 방법 A. Google Apps Script + Google Sheets (무료)

1. 새 스프레드시트 → **확장 프로그램 → Apps Script**.
2. 아래를 붙여 넣고 저장.

```js
const SHEET_NAME = "leads";

function doPost(e) {
  const lock = LockService.getScriptLock();
  lock.waitLock(30000);
  try {
    const data = JSON.parse(e.postData.contents);
    const ss = SpreadsheetApp.getActiveSpreadsheet();
    const sheet = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);

    if (sheet.getLastRow() === 0) {
      sheet.appendRow([
        "접수시각", "이름", "연락처", "연락수단", "연령대",
        "유형", "유형라벨", "점수", "지표", "답변", "유입경로", "동의"
      ]);
    }

    sheet.appendRow([
      new Date(),
      data.name || "",
      data.contact || "",
      data.contactType || "",
      data.ageBand || "",
      data.resultName || "",
      data.resultLabel || "",
      JSON.stringify(data.scores || {}),
      JSON.stringify(data.metrics || {}),
      (data.answers || []).map(function (a) { return a.q + ". " + a.answer; }).join(" / "),
      JSON.stringify(data.source || {}),
      data.consentNotice ? "Y" : "N"
    ]);

    return ContentService
      .createTextOutput(JSON.stringify({ ok: true }))
      .setMimeType(ContentService.MimeType.JSON);
  } finally {
    lock.releaseLock();
  }
}
```

3. **배포 → 새 배포 → 유형: 웹 앱**, 실행 계정: 나, 액세스 권한: 모든 사용자 → 배포.
4. 나온 URL(`https://script.google.com/macros/s/.../exec`)을 `LEAD_WEBHOOK_URL` 에 넣습니다.
5. 한 번 제출해 시트에 행이 들어오는지 확인합니다. 코드를 고치면 **배포 관리 → 수정 → 새 버전**으로 다시 배포해야 반영됩니다.

### 방법 B. Formspree

1. https://formspree.io 에서 폼을 만들고 엔드포인트(`https://formspree.io/f/abcdwxyz`)를 복사.
2. `LEAD_WEBHOOK_URL` 에 그대로 넣습니다(`formspree.io` 가 들어 있으면 JSON 으로 전송).

### 방법 C. 자체 서버 API

```js
// 예: POST /api/leads
app.post("/api/leads", express.json(), async (req, res) => {
  const lead = req.body;            // 위 JSON 스키마
  await db.leads.insert(lead);
  res.json({ ok: true });
});
```

- CORS 를 허용해야 합니다: `Access-Control-Allow-Origin: https://내-도메인` (`OPTIONS` 도 응답).
- 문자·알림톡 발송은 서버에서 `contactType` 을 보고 분기하면 됩니다(이 페이지는 발송하지 않습니다).

---

## 6. 문구·디자인 바꾸기

| 바꾸고 싶은 것 | 위치 |
| --- | --- |
| 표지 제목·리드 | `#screen-intro` 의 `.display`(제목) · `.cover .lede`(리드) |
| 에세이 본문 | `.prose` 안의 `<p>` 들 (5문단, 합계 760자 이하 유지) |
| 인용 문장 | `.pull` — 모바일에서만 줄을 바꾸는 `<br class="only-m" />` |
| 관찰의 네 방향 | `#s1-title` 아래 `.axes` 의 `.axis` (dt·dd) |
| 결과·프로그램 안내 | `#s2-title` 아래 문단 |
| CTA 문구·안내 | `#btn-start` · `.footnote` |
| 파트 이름 | `const PARTS = [...]` (문항의 `part` 번호와 맞춰야 합니다) |
| 질문·선택지·점수 | `const QUESTIONS = [...]` — `s`(유형 점수) `m`(4지표 점수) |
| 지표 이름 | `const METRICS = [...]` (`key` · `name`) |
| 유형 문구 | `const TYPES = {...}` — `label`(파수꾼 등) · `name`(나침반형) · `line` · `myth` · `reason`(두 문단) · `quote` · `menu`(3~4가지) · `principle` · `avoid`(4~5개) · `observations`(3개) · E 만 `safety` |
| 유형 선 그림 | `const ART = {...}` — 64×64 viewBox, `stroke-width="1"` |
| 결과 장 구성 | `renderReading()` · `renderMetrics()` · `renderTable()` · `renderObservations()` · `renderResult()` |
| 색·글꼴·본문 폭 | `<style>` 상단 `:root` (`--paper` `--ink` `--sage` `--measure` `--font-body`) |
| 츄츄로그 링크 | `.nextblock a.textlink` 와 인트로의 `a.inline` |
| 동의 문구 | `.consent` 안의 `<span>` |

- 유형을 추가하려면 `TYPES` 에 항목을 넣고 `PRIORITY`·각 선택지 `s` 에 키를 더하면 됩니다. 그림은 `ART` 에 새 키를 추가하고 `art` 로 고릅니다.
- 결과 카피는 한 유형 560자 이하, 한 문장 64자 이하로 유지하도록 검증이 막아 둡니다(`validate.py`).

---

## 7. 검증

`validate.py` (정적)

- HTML 태그 균형·중복 id·`<style>` 중괄호·`<script>` 문법(esprima 있으면 파싱)
- JS 가 참조하는 id 가 실제로 있는지
- 10문항·3파트·4지표·5유형, 선택지마다 `s`·`m`, 아키타입 6종 판정, 무작위 6만 조합 분포
- 인트로 구조(표지 → 에세이 → 인용 → 01 → 02 → CTA → 콜로폰)와 카피, CTA 1개
- 유형별 필드·문장 길이·중복 문장, E 만 소아과 안내
- **전단지·광고 문법 0**: 원색 원형 배지·가짜 앱 목업·칩·스탯 박스·그라데이션·알약 버튼·`70명`·`10~30kg`·`1분 만에`·`오늘도`·느낌표 금지
- **비주얼 요소**: 표지 일러스트 도형 24개 이상·채색 12면 이상, 축 심볼 4개, 미리보기 4칸+막대 3줄, 유형 심볼마다 채색 3면 이상·96×96, 식판 5유형 각 4칸·그림 7종 이상
- 타이포 토큰(`#FBFAF4` `#1E1D18` `#E8EBDF`), 제목 300 무게, 본문 16.5px/1.9, keep-all·balance·pretty

`browser_test.py` (Chromium)

- 아키타입 6종이 각각 기대 유형으로 판정되고, 게이트→리드→노트 끝까지 렌더 (유형 라벨·이름·한 줄·인용·기록자·장 번호·장 제목·지표 4·메뉴·피할 것·관찰 3·E 소아과 안내·링크)
- 인트로: 보이는 버튼 1개, 구식 카드·칩·가짜 목업·원형 배지 0, 알약 버튼 없음, 세이지 표지, 300 무게 제목, 본문 1.9, 금지 문구 0, 글자 수
- 비주얼: 표지 일러스트 도형·크기·채색 면, 축 카드 서피스, 미리보기 4칸·막대 3줄, 유형 심볼 5종 고유, 식판 4칸·그림 수
- 320·390·1280px: 가로 스크롤 0, 텍스트 넘침 0, 문단 8줄 이하, 외톨이 줄 없음(마지막 줄 ≥ 앞줄 평균 28%), 선택지 터치 44px 이상
- 220ms 자동 전환, 뒤로 가기·선택 유지, 진행률 `1 / 10`~`10 / 10`, localStorage 복원, 폼 검증, 대비 4.5:1 이상
- 스크린샷: `chewchew-shots/intro-full-390.png` · `result-full-390.png` (320·1280 포함)

---

## 8. 오픈 전 체크리스트

- [ ] 실제 도메인에서 iOS Safari·Android Chrome 으로 인트로→노트까지 한 번 통과
- [ ] `LEAD_WEBHOOK_URL` 연결 후 제출 → 시트/서버에 1건 들어오는지 확인
- [ ] 개인정보 수집·이용 동의 문구를 실제 운영 정책(보관 기간, 파기, 문의처)에 맞게 보완
- [ ] `알림 신청이 완료되었습니다` 문구가 실제 발송 계획과 맞는지 확인
- [ ] 결과 하단의 `의학적 진단이 아닙니다` 문구 유지
- [ ] 인스타 프로필 링크에 `?utm_source=instagram&utm_medium=profile` 같은 UTM 붙이기(유입경로가 리드에 함께 저장됩니다)

> 이 페이지는 아이를 진단하는 검사가 아니라 관찰을 돕는 도구입니다. 성장·소화·알레르기 문제가 의심되면 소아과 상담을 안내해 주세요.

---

## 9. 버전 기록

| 차수 | 커밋 | 무엇을 했나 |
| --- | --- | --- |
| 1~10 | — | 10문항·5유형·4지표·리드 게이트 뼈대, 카피 압축, 초압축 미니멀 |
| 11~14 | `6b14ad7`…`a9a7a25` | 4단계 인트로·6블록 결과 복원, 츄츄로그 디자인 토큰 이식, 비주얼 강화(캐릭터·식판·앱 미리보기) |
| 15~16 | `b513e19` `3da2fb2` | 1초 스캔 압축과 흐름 복원, 핵심 구절 형광펜 |
| 17~18 | `3130c70` `2fe798b` | 색 밴드·형광펜·스탯 박스 제거, 크림 단일 바탕 + 흰 카드, 줄바꿈·정렬 정돈 |
| 19 | `447d2c0` | **전단지 문법 탈피**: 카드·아이콘 배지·앱 목업·칩·알약 버튼 제거, 세이지 표지 + 종이 바탕 + 300 무게 제목의 에디토리얼 저널, 카피 전면 재작성(에세이·관찰 노트), 유형 표지는 1px 선 그림, 결과는 01~04 장으로 구성 |
| **20** | (이번 커밋) | **브랜드 비주얼 복원**: 19차 글·문항·유형 카피는 그대로 두고, 표지 한 상 일러스트 · 축 카드 2×2 · 관찰 노트 미리보기 카드 · 컬러 유형 심볼 5종 · 라운드 지표 바 · 4칸 식판 · 넘버링 카드로 시각 요소를 다시 채움. 전단지 문법(형광펜·실적 숫자·원색 배지·앱 목업·광고 문구)은 계속 0. 인트로 2,948px · 결과 2,917px (390px 기준) |
