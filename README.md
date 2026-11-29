# 우리 아이 식사 유형 진단 테스트 (리드 수집 랜딩)

츄츄클래스 1·2차 녹취록과 츄츄로그(chewchewlog.com)의 철학을 바탕으로 만든 **단일 HTML 리드 수집 페이지**입니다.
인트로 → 6문항 → 리드 입력 → 맞춤 결과(4유형)까지 한 파일에서 동작합니다.

```
chewchew-lead-test/
├── index.html     # 페이지 전체 (HTML + CSS + JS, 외부 라이브러리 없음)
├── validate.py    # 문법·태그·참조 ID 검증 스크립트 (표준 라이브러리로 동작, esprima 가 있으면 JS 문법까지 파싱)
└── README.md
```

- 브라우저에서 `index.html` 을 열면 바로 동작합니다. (Pretendard 웹폰트만 CDN 에서 불러오고, 인터넷이 없으면 시스템 한글 폰트로 표시됩니다.)
- 모바일 우선(최대 520px) 레이아웃 — 크림/아이보리 배경, 세이지 그린·웜 앰버 포인트.

---

## 1. 화면 흐름

| 단계 | 내용 |
| --- | --- |
| 인트로 | 메인 카피 · 서브 카피 · 신뢰 요소 3개 · `우리 아이 유형 찾기` |
| 질문 6개 | 한 화면에 한 문항, 상단 진행률 바, 선택하면 자동으로 다음 문항, 뒤로 가기 가능 |
| 리드 게이트 | 티저 카드(유형명은 블러 처리) + 이름/연락처/연령대(선택) + 알림 수신 동의 |
| 결과 | 유형명 · 한 줄 정의 · 왜 이 결과인지 · 식사 지도 · 실천 팁 3가지 · 츄츄로그 CTA · 알림 신청 완료 안내 · 다시 테스트 |

- 리드 폼 제출 시 **즉시** 결과 화면이 열립니다. 서버 응답을 기다리지 않습니다(웹훅 전송은 백그라운드).
- `입력 없이 결과만 미리 보기` 버튼으로 저장 없이 결과 화면을 확인할 수 있습니다.
- 다시 방문하면 인트로에 `지난번 결과 다시 보기 · ○○형` 링크가 나타납니다(localStorage).

### 결과 유형

| 키 | 이름 | 부제 |
| --- | --- | --- |
| A | 고집 있는 나침반형 | 입맛 파수꾼형 — 편식이 아니라 몸의 1차 파수꾼 |
| B | 착한 순둥이형 | 입맛 보호 주의형 — 칭찬받으려고 참고 먹는 아이 |
| C | 따로국밥 소화력형 | 분리 식사형 — 섞인 그릇보다 따로 담긴 상 |
| D | 에너지 탄수화물·간식형 | 활동 많은 입맛형 — 과자 창고 룰과 식사+디저트 한 상 |

점수는 `QUESTIONS` 배열의 각 선택지 `s` 값으로 계산하며, 동점일 때는 `PRIORITY`(`A → C → B → D`) 순서로 결정합니다.

---

## 2. 로컬에서 확인

```bash
# 그냥 열기
open chewchew-lead-test/index.html      # macOS
# 또는 정적 서버로 열기 (권장)
python3 -m http.server 8080
# → http://localhost:8080/chewchew-lead-test/index.html
```

검증 스크립트:

```bash
python3 chewchew-lead-test/validate.py
```

---

## 3. 배포하기

정적 파일 하나라 어디든 올릴 수 있습니다. **`index.html` 이 루트에 오도록** 올리면 주소가 깔끔합니다.

### Vercel (가장 간단)

1. https://vercel.com/new → `Deploy` → 프로젝트 폴더를 드래그&드롭.
2. Framework Preset: **Other**, Build Command 비움, Output Directory: `.` (또는 `chewchew-lead-test` 폴더를 올렸다면 그 폴더).
3. 배포 후 나온 주소(예: `https://chewchew-test.vercel.app`)를 인스타 프로필·카톡 등에 사용.

CLI 로 하려면:

```bash
npm i -g vercel
cd chewchew-lead-test && vercel --prod
```

### Railway

Railway 는 기본적으로 서버 프로세스를 기대하므로, 정적 파일을 서빙하는 아주 작은 설정을 함께 올립니다.

1. `chewchew-lead-test/package.json` 파일을 만듭니다.

```json
{
  "name": "chewchew-lead-test",
  "private": true,
  "scripts": { "start": "npx --yes serve -l $PORT ." }
}
```

2. Railway → **New Project → Deploy from GitHub repo** (또는 `railway up` CLI) 로 폴더를 올립니다.
3. Settings → **Networking → Generate Domain** 으로 공개 주소를 만듭니다.

> 팁: Railway 대신 Netlify(드래그&드롭), GitHub Pages, Cloudflare Pages 도 같은 방식으로 됩니다. 커스텀 도메인을 쓴다면 `chewchewlog.com/test` 같은 하위 경로보다 `test.chewchewlog.com` 같은 서브도메인을 권합니다(상대 경로만 써서 어디서든 동작합니다).

---

## 4. 리드 수집 연결

`index.html` 상단의 **0. 연동 설정** 블록만 고치면 됩니다.

```js
const LEAD_WEBHOOK_URL = ""; // ← 여기에 주소를 넣으면 전송 시작
```

비워 두면 리드가 브라우저 `localStorage` 에만 저장됩니다(지금 그대로도 전체 흐름 테스트 가능).
값을 넣으면 제출 시 아래 JSON 을 `POST` 합니다.

### 전송되는 데이터

```json
{
  "submittedAt": "2026-11-29T01:22:31.004Z",
  "name": "서윤이",
  "contact": "hello@example.com",
  "contactType": "email",
  "ageBand": "3-5",
  "consentNotice": true,
  "resultKey": "A",
  "resultName": "고집 있는 나침반형",
  "resultAlias": "입맛 파수꾼형",
  "scores": { "A": 9, "B": 3, "C": 4, "D": 2 },
  "answers": [
    { "q": 1, "question": "우리 아이는 밥을 어떻게 먹나요?", "answer": "밥과 반찬을 따로따로, 순서대로 먹어요" }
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
- 전송에 실패하면 `chewchew-lead-test.pending.v1` 에 쌓아 두고, 다음 방문 때 자동 재전송합니다.
- 저장 키: `chewchew-lead-test.lead.v1`(최근 20건), `chewchew-lead-test.last`(마지막 결과).

### 방법 A. Google Apps Script + Google Sheets (무료, 추천)

1. 새 Google 스프레드시트 → **확장 프로그램 → Apps Script**.
2. 아래 코드를 붙여 넣고 저장.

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
        "유형", "유형부제", "점수", "답변", "유입경로", "동의"
      ]);
    }

    sheet.appendRow([
      new Date(),
      data.name || "",
      data.contact || "",
      data.contactType || "",
      data.ageBand || "",
      data.resultName || "",
      data.resultAlias || "",
      JSON.stringify(data.scores || {}),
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

3. **배포 → 새 배포 → 유형: 웹 앱**, 실행 계정: **나**, 액세스 권한: **모든 사용자** → 배포.
4. 나온 웹 앱 URL(`https://script.google.com/macros/s/.../exec`)을 `LEAD_WEBHOOK_URL` 에 넣습니다.
5. 페이지에서 한 번 제출해 시트에 행이 들어오는지 확인합니다. 코드를 고치면 **배포 관리 → 수정 → 새 버전**으로 다시 배포해야 반영됩니다.

> 스프레드시트에 쌓인 리드를 메일로 받고 싶다면 Apps Script 의 `MailApp.sendEmail(...)` 을 `doPost` 끝에 추가하면 됩니다.

### 방법 B. Formspree

1. https://formspree.io 에서 폼을 만들고 엔드포인트(`https://formspree.io/f/abcdwxyz`)를 복사.
2. `LEAD_WEBHOOK_URL` 에 그대로 넣습니다. (`formspree.io` 가 들어 있으면 JSON 으로 전송합니다.)

### 방법 C. 자체 서버 API

```js
// 예: POST /api/leads
app.post("/api/leads", express.json(), async (req, res) => {
  const lead = req.body;            // 위 JSON 스키마
  await db.leads.insert(lead);      // DB·CRM·메일 알림 등
  res.json({ ok: true });
});
```

- CORS 를 허용해야 합니다: `Access-Control-Allow-Origin: https://내-도메인` (프리플라이트가 오므로 `OPTIONS` 도 응답).
- 카카오 알림톡·문자 발송은 서버에서 `contactType` 을 보고 분기하면 됩니다(이 페이지는 발송하지 않습니다).

---

## 5. 문구·디자인 바꾸기

| 바꾸고 싶은 것 | 위치 |
| --- | --- |
| 질문·선택지·점수 | `index.html` 의 `const QUESTIONS = [...]` |
| 결과 유형 문구(요약·원리·지도·팁) | `const TYPES = {...}` |
| 인트로 카피·신뢰 요소 | `<section id="screen-intro">` |
| 색상 | `<style>` 상단 `:root` 의 `--cream`, `--sage`, `--amber` 등 |
| 츄츄로그 링크 | `<a class="brandcta" href="https://chewchewlog.com">` |
| 개인정보 동의 문구 | `.consent` 안의 `<span>` |

- 유형을 추가하려면 `TYPES` 에 항목을 추가하고 `PRIORITY` 와 각 선택지 `s` 에 키를 넣으면 됩니다. `typeArt()` 에 그림을 추가하면 결과 상단 아이콘도 바뀝니다.
- 결과 공유용 OG 이미지가 필요하면 `<head>` 의 `og:image` 를 추가하세요(현재는 없음).

---

## 6. 검증

```bash
python3 chewchew-lead-test/validate.py
```

확인하는 것:

- 태그 열림/닫힘 짝, 중복 `id`, 중첩 오류
- `<script>` 안 JavaScript 문법(esprima 가 있으면 파싱, 없으면 괄호·문자열·템플릿 균형 검사)
- `<style>` 중괄호 균형
- JS 가 참조하는 모든 `id` 가 HTML 에 존재하는지
- 필수 카피(메인/서브 카피, 4개 유형명, `LEAD_WEBHOOK_URL`) 존재 여부
- `button` 의 `type`, `a` 의 `href` 등 기본 접근성 속성

> `pip install esprima` 를 해 두면 JS 문법을 정확히 파싱해 검사합니다(없어도 통과/실패 판정은 동작).

### 실제 동작 확인 기록 (2026-11-29, Chromium headless)

| 항목 | 결과 |
| --- | --- |
| 390px · 320px · 1280px 레이아웃 | 가로 스크롤 없음(`scrollWidth = viewport`) |
| 질문 6개 → 게이트 → 결과 | 정상 진행, 결과 유형 계산 일치 |
| 빈 제출 / 잘못된 이메일 | 필드별 오류 문구 표시 |
| 미리보기 | 리드 저장 없이 결과 표시, 안내 문구가 '미리보기'로 바뀜 |
| localStorage | `chewchew-lead-test.lead.v1` · `.last` 저장, 재방문 시 '지난 결과 다시 보기' 노출 |
| 웹훅 200 | `POST` 1건, `Content-Type: text/plain`, JSON 스키마 일치 |
| 웹훅 500 | 결과 화면은 그대로 열리고, 실패 건이 `pending` 에 쌓임 |

---

## 7. 오픈 전 체크리스트

- [ ] 실제 도메인에서 모바일(iOS Safari / Android Chrome)로 인트로→결과까지 한 번 통과
- [ ] `LEAD_WEBHOOK_URL` 연결 후 제출 → 시트/서버에 1건 들어오는지 확인
- [ ] 개인정보 수집·이용 동의 문구를 실제 운영 정책(보관 기간, 파기, 문의처)에 맞게 보완
- [ ] `츄츄클래스·전자책 알림 신청 완료` 문구가 실제 발송 계획과 맞는지 확인
- [ ] 결과 하단의 `의학적 진단이 아닙니다` 문구 유지
- [ ] 인스타 프로필 링크에 `?utm_source=instagram&utm_medium=profile` 같은 UTM 붙이기(유입경로가 리드에 함께 저장됩니다)

> 이 페이지는 아이를 진단하는 검사가 아니라 관찰을 돕는 도구입니다. 성장·소화·알레르기 문제가 의심되는 경우 소아과 상담을 안내해 주세요.
