# 우리 아이 식사 유형 진단 테스트 (리드 수집 랜딩)

츄츄클래스 1·2차 녹취록과 츄츄로그(chewchewlog.com)의 철학을 바탕으로 만든 **단일 HTML 리드 수집 페이지**입니다.
인트로 → 10문항(3파트) → 리드 입력 → 맞춤 결과(4지표 · 5유형 · 식탁 처방전)까지 한 파일에서 동작합니다.
선택지는 수업 사례에 한정하지 않고, 밥 대신 간식만 먹는 아이·맨밥만 먹는 아이·영상이 있어야 먹는 아이·입이 짧은 아이·기관에 아직 안 가는 아기·식후 반응을 아직 못 본 엄마까지 고를 수 있게 4~5개로 넓혔습니다.

```
chewchew-lead-test/
├── index.html     # 페이지 전체 (HTML + CSS + JS, 외부 라이브러리 없음)
├── validate.py    # 구조·문구·유형 도달 시뮬레이션 검증 (표준 라이브러리, esprima 있으면 JS 문법까지 파싱)
├── browser_test.py # headless Chromium 동작 검증 (5아키타입·3해상도·콘솔 오류)
└── README.md
```

- 브라우저에서 `index.html` 을 열면 바로 동작합니다. (Pretendard 웹폰트만 CDN 에서 불러오고, 인터넷이 없으면 시스템 한글 폰트로 표시됩니다.)
- 모바일 우선(최대 520px) 레이아웃 — 크림/아이보리 배경, 세이지 그린·웜 앰버 포인트.

---

## 1. 화면 흐름

| 단계 | 내용 |
| --- | --- |
| 인트로 | 메인 카피 · 서브 카피 · `우리 아이 유형 찾기` · **왜 츄츄클래스인가요?(70명+ 감량 실적)** · 신뢰 요소 3개 · **이어지는 흐름 3단계** · 하단 `우리 아이 유형 찾기` |
| 질문 10개 (3파트) | 한 화면에 한 문항, 상단 파트 라벨(`1/3 입맛과 식사 방식`)과 진행률 바(`1 / 10`), 선택하면 **220ms** 뒤 자동 전환, 뒤로 가기 가능 |
| 리드 게이트 | 티저 카드(유형명은 블러 처리) + 이름/연락처/연령대(선택) + 알림 수신 동의 |
| 결과 | 유형명 · 한 줄 정의 · **4지표 바 차트** · **반전 인사이트(엄마가 가장 많이 하는 오해)** · 결과 원리 · **오늘 저녁 식탁 처방전** · **관찰 미션 3가지** · 식사 지도 · 실천 팁 3가지 · **이 결과 다음에는?(프로그램 안내 카드 3개 · 츄츄로그 링크)** · 알림 신청 완료 안내 · 다시 테스트 |

- 리드 폼 제출 시 **즉시** 결과 화면이 열립니다. 서버 응답을 기다리지 않습니다(웹훅 전송은 백그라운드).
- `입력 없이 결과만 미리 보기` 버튼으로 저장 없이 결과 화면을 확인할 수 있습니다.
- 다시 방문하면 인트로에 `지난번 결과 다시 보기 · ○○형` 링크가 나타납니다(localStorage). 저장된 답변이 10문항과 맞지 않으면(구버전 기록) 링크를 숨깁니다.

### 앞뒤 프로그램 소개

“다짜고짜 유형 테스트”로 보이지 않도록, 테스트 앞뒤에 프로그램 소개를 두었습니다.

- **인트로 — 왜 츄츄클래스인가요?**: 굶거나 억지로 운동하지 않고 70명 이상의 성인이 10~30kg 이상 감량에 성공한 ‘내 몸에 맞는 식사 찾기’ 노하우를 아이의 식탁으로 옮겼다는 실적 카드(70명+ · 10~30kg+ · 1·2차) + 아포아 스튜디오 표기.
- **인트로 — 이 테스트의 관점 / 이어지는 흐름**: 기존 신뢰 요소 3개에 라벨을 달고, ① 1분 진단 → ② 츄츄로그 기록 → ③ 츄츄클래스 코칭 3단계 카드를 이어 붙였습니다.
- **인트로 하단 CTA**: 스크롤을 끝까지 내려도 바로 시작할 수 있게 `우리 아이 유형 찾기` 버튼을 한 번 더 둡니다(`#btn-start-2`, 첫 화면 버튼과 같은 동작).
- **결과 하단 — 이 결과 다음에는?**: 프로그램 안내 카드 3개. ① 츄츄로그(식사 기록 앱 · 30일 챌린지, 츄츄 플러스 월 29,000원 상당 한 달 혜택 안내 + `chewchewlog.com` 링크) ② 츄츄클래스(1·2차 줌 코칭 · 단톡방 Q&A, 모집 소식 알림 대기) ③ 입문 전자책(출간 준비 중). 실제 발송·결제 백엔드가 아직 없으므로 ②·③은 ‘알림/준비 중’ 안내로만 두고 확정·결제 약속은 쓰지 않습니다.

### 파트 구성

| 파트 | 문항 | 내용 |
| --- | --- | --- |
| 1/3 입맛과 식사 방식 | Q1~Q3 | 식사 구성(맨밥·간식 우선 포함) · 주력 식품 · 낯선 음식 반응 |
| 2/3 하루 리듬과 간식·몸 반응 | Q4~Q8 | 아침 식욕 · 식탁 착석(영상·떠먹이기) · 단맛/양념 · 간식 습관 · 식후 몸 반응 |
| 3/3 아플 때와 엄마의 고민 | Q9~Q10 | 아플 때 식사 태도 · 지금 가장 큰 고민 |

### 4가지 식사 성향 지표

결과 화면 상단의 바 차트는 응답을 네 축으로 환산해 0~100%로 보여 줍니다. 좋고 나쁨이 아니라, 지금 식탁에서 무엇을 먼저 볼지 알려 주는 값입니다.

| 지표 | 뜻 | 높을수록 |
| --- | --- | --- |
| 입맛 파수꾼 민감도 | 혀라는 1차 파수꾼이 또렷하게 작동하는 정도 | 싫은 것을 싫다고 말하고 단순한 맛을 편해함 |
| 소화·분리 필요도 | 단순하게 나눠 담은 한 상이 필요한 정도 | 섞인 음식·복합 양념 뒤에 몸이 버거워함 |
| 간식·단맛 의존도 | 과자 창고·단맛·맨밥 관리가 필요한 정도 | 과자·음료·맨밥을 먼저 찾고 금방 배고파함 |
| 식탁 주도권 균형 | 아이가 눈치 보지 않고 자기 식사를 고르는 정도 | 뭐 먹을지 아이가 정하고, 어른은 차리기만 함 |

각 지표는 문항별 선택지의 `m`(0~3) 값을 합산하고, 문항별 최댓값 합계로 나눠 퍼센트로 환산합니다(`computeMetrics`, `METRIC_MAX`). 구간은 0~33 낮음 · 34~66 중간 · 67~100 높음이며, 구간마다 다른 해설 문장이 붙습니다. 네 축이 모두 34% 미만이면(아직 특정 성향이 두드러지지 않는 경우) 해설 앞에 ‘식사 리듬을 먼저 보자’는 안내가 붙습니다.

### 결과 유형

| 키 | 이름 | 부제 |
| --- | --- | --- |
| A | 고집 있는 나침반형 | 입맛 파수꾼형 — 편식이 아니라 몸의 1차 파수꾼 |
| B | 착한 순둥이형 | 입맛 보호 주의형 — 칭찬받으려고 참고 먹는 아이 |
| C | 따로국밥 소화력형 | 분리 식사형 — 섞인 그릇보다 따로 담긴 상 |
| D | 간식·단맛·맨밥 의존형 | 입맛 재정렬형 — 과자 창고 1~2개 룰과 배고픔을 찍는 시간 |
| E | 입 짧은 소식·탐색형 | 배고픔 기다림형 — 억지로 더 먹이지 않고 기다리는 식탁 |

점수는 `QUESTIONS` 배열의 각 선택지 `s` 값으로 계산하며, 동점일 때는 `PRIORITY`(`A → C → B → D → E`) 순서로 결정합니다.

### 유형별 인사이트 블록

다섯 유형 모두 아래 세 블록을 각각 다른 내용으로 갖습니다(`TYPES` 의 `misconception` · `prescription` · `missions`).

- **반전 인사이트 — 엄마가 가장 많이 하는 오해**: 녹취록의 날카로운 통찰을 한 문단으로. (예: 순둥이형 “잘 먹는 게 20대엔 독이 될 수 있다”, 나침반형 “편식은 몸을 지키는 1차 파수꾼”, 분리형 “비벼먹기 거부는 소화 효소 부담을 줄이는 본능”, 간식형 “억누르면 음식의 한이 쌓인다 + 밥 먹어야 간식 주는 조건의 함정 + 엄마 표정 관리”, 소식형 “한 입 더 먹이면 내 배고픔보다 엄마 불안이 먼저 + 밥·김·계란 삼각형 + 체중 정체 시 소아과 기준”)
- **오늘 저녁 식탁 처방전**: 음식물 쓰레기통 원리(한 끼에 단백질 하나, 섞지 않기)와 밥·김·계란 삼각형을 적용한 한 상 예시 + 피해야 할 음식 칩(돼지갈비·떡갈비·동그랑땡·어묵·액상과당 등).
- **이번 주 츄츄로그 관찰 미션 3가지**: 변의 색·냄새, 식후 트림·컨디션, “먹기 싫으면 안 먹어도 돼” 역할 분담처럼 실제로 기록할 단서.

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
  "scores": { "A": 14, "B": 4, "C": 18, "D": 2, "E": 0 },
  "metrics": { "guard": 76, "digest": 88, "snack": 12, "agency": 62 },
  "answers": [
    { "q": 1, "part": 1, "partName": "입맛과 식사 방식", "question": "우리 아이는 밥을 어떻게 먹나요?", "answer": "밥·국·반찬을 따로따로, 순서대로 먹어요" }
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
| 파트 이름·개수 | `const PARTS = [...]` (문항의 `part` 번호와 맞춰야 합니다) |
| 질문·선택지·점수 | `index.html` 의 `const QUESTIONS = [...]` — `s`(유형 점수)와 `m`(4지표 점수)를 함께 적습니다 |
| 지표 이름·구간 해설 | `const METRICS = [...]` (`levels` 세 단계 문장) |
| 결과 유형 문구(요약·오해·처방전·미션·원리·지도·팁) | `const TYPES = {...}` |
| 인트로 카피·신뢰 요소 | `<section id="screen-intro">` |
| 인트로 프로그램 소개(실적 수치·3단계 흐름) | `<section class="why">` · `<section class="flow">` |
| 결과 하단 프로그램 안내 카드 | `<section class="prog" id="result-program">` |
| 색상 | `<style>` 상단 `:root` 의 `--cream`, `--sage`, `--amber` 등 |
| 츄츄로그 링크 | `<a class="brandcta" href="https://chewchewlog.com">` |
| 개인정보 동의 문구 | `.consent` 안의 `<span>` |

- 유형을 추가하려면 `TYPES` 에 항목을 추가하고 `PRIORITY` 와 각 선택지 `s` 에 키를 넣으면 됩니다. `typeArt()` 에 그림을 추가하면 결과 상단 아이콘도 바뀝니다.
- 결과 공유용 OG 이미지가 필요하면 `<head>` 의 `og:image` 를 추가하세요(현재는 없음).

---

## 6. 검증

```bash
python3 chewchew-lead-test/validate.py          # 구조·문구·유형 도달 시뮬레이션
python3 chewchew-lead-test/browser_test.py      # 실제 브라우저 동작 (playwright + chromium)
```

확인하는 것:

- 태그 열림/닫힘 짝, 중복 `id`, 중첩 오류
- `<script>` 안 JavaScript 문법(esprima 가 있으면 파싱, 없으면 괄호·문자열·템플릿 균형 검사)
- `<style>` 중괄호 균형
- JS 가 참조하는 모든 `id` 가 HTML 에 존재하는지
- 설문 구조: 문항 10개 · 3파트(1/3~3/3 각각 최소 1문항) · 지표 4개 · 유형 5개
- 모든 선택지에 `s`(유형 점수)와 `m`(지표 점수)가 함께 있는지, 네 지표 키(`guard`·`digest`·`snack`·`agency`)가 문항에 쓰였는지
- 다섯 유형 모두 `misconception`(반전 인사이트) · `prescription`(식탁 처방전) · `missions`(관찰 미션) · `focus`(지표 해설) 블록을 갖는지
- 문항마다 선택지가 4~6개인지, 모든 선택지에 `s`·`m` 이 있는지
- 커버리지 문구(맨밥·간식만·영상·몇 숟가락·채소 거부·기관 전 아기·식후 반응 모름·큰 문제 없음)가 선택지에 있는지
- 유형 점수 시뮬레이션: 아키타입 6종과 무작위 6만 조합에서 A~E 가 모두 도달하는지(지표 최댓값도 함께 출력)
- 필수 카피(메인/서브 카피, 5개 유형명, 지표·처방전·미션 섹션 제목, `LEAD_WEBHOOK_URL`) 존재 여부
- 앞·뒤 프로그램 소개: 인트로의 ‘왜 츄츄클래스인가요?’ 실적 문구(70명 이상 · 10~30kg · 아포아 스튜디오), 3단계 흐름(1분 진단·츄츄로그 기록·츄츄클래스 코칭), CTA 버튼 2개와 순서(첫 CTA → 소개 → 하단 CTA), 결과 하단 카드 3개(츄츄로그 30일 챌린지·츄츄 플러스 29,000원·츄츄클래스·전자책), 결과 화면 순서(본문 → 프로그램 안내 → 츄츄로그 링크 → 알림 신청 안내)
- `button` 의 `type`, `a` 의 `href` 등 기본 접근성 속성

> `pip install esprima` 를 해 두면 JS 문법을 정확히 파싱해 검사합니다(없어도 통과/실패 판정은 동작).

### 실제 동작 확인 기록 (2026-11-29 4차 · 앞뒤 프로그램 소개, Chromium headless)

`validate.py` 통과 + `browser_test.py` 전 항목 통과.

| 항목 | 결과 |
| --- | --- |
| 인트로 소개 | 320·390px 모두 ‘왜 츄츄클래스인가요?’ + 70명 실적 문구 · 지표 3개 · 3단계 흐름(`1분 진단`/`츄츄로그 기록`/`츄츄클래스 코칭`) 렌더 |
| 인트로 순서 | 첫 CTA → 소개 섹션 → 하단 CTA(`#btn-start-2`) → 질문 화면 진입 |
| 결과 하단 카드 | 카드 3개(츄츄로그 · 30일 챌린지 / 츄츄클래스 / 입문 전자책), 대기 안내 `모집 소식 알림` · `출간 준비 중`, 츄츄로그 링크 `https://chewchewlog.com` |
| 결과 화면 순서 | 결과 본문 → 프로그램 안내 → 츄츄로그 링크 → 알림 신청 안내 |
| 레이아웃 | 320 · 390 · 1280px 가로 스크롤 0, 소개 섹션 요소 넘침 0 |
| 콘솔 오류 | 0건 |
| 스크린샷 | `chewchew-shots/intro-program-390.png` · `intro-full-390.png` · `result-program-390.png` (320px 쌍둥이 포함) |

### 실제 동작 확인 기록 (2026-11-29 3차 · 선택지 확장 + 5유형, Chromium headless 159)

`validate.py` 통과 + `browser_test.py` 전 항목 통과.

| 항목 | 결과 |
| --- | --- |
| 390px · 320px · 1280px 레이아웃 | 가로 스크롤 없음(인트로·질문·결과 모두 `scrollWidth = viewport`), 선택지 텍스트 넘침 0개, 선택지 최소 높이 53.8px |
| 10문항 흐름 | 문항마다 선택지 5개, Q1→Q10 파트 라벨(`1/3`·`2/3`·`3/3`), 진행률 `1 / 10`~`10 / 10`, 게이트 도달 정상 |
| 선택→전환 | 120ms 시점엔 같은 문항, 220ms 뒤 다음 문항(자동 전환) |
| 뒤로 가기 | 게이트에서 Q10 복귀 시 이전 선택 유지, 같은 답을 다시 고르면 게이트로 재진입 |
| 4지표 바 차트 | 4개 모두 렌더, 표시값과 바 폭 일치(0~100%), 구간 해설 문구 표시 |
| 유형 판정 | 아키타입 6종(A·B·C·D간식·D맨밥·E) 각각 기대 유형으로 판정 — 파수꾼/분리/간식/소식 우세 확인 |
| 5유형 결과 렌더 | A~E 각각 결과 화면 렌더, 미션 3개·피할 음식 5개·오해 콜아웃·처방전 문구 표시 |
| 결과 블록 | 8개 섹션(요약·지표·해설·반전 인사이트·원리·처방전·미션·지도·팁) 모두 렌더 |
| 콘솔 오류 | 0건 (아키타입 6회 × 콘솔 error/pageerror 수집) |
| 유형 분포(무작위 6만 조합) | A 11.8% · B 27.4% · C 14.2% · D 30.7% · E 16.0% — 다섯 유형 모두 도달 |
| localStorage | `chewchew-lead-test.lead.v1`(답변 10개·지표 4개 포함) · `.last.v3` 저장. 폼 제출 후 새로고침하면 '지난번 결과 다시 보기 · 입 짧은 소식·탐색형'이 뜨고, 누르면 유형·지표가 그대로 복원 |
| 배포 링크 | htmlpreview 테스트 링크에서 인트로 → 10문항 → 게이트 → 결과(E)까지 320·390·1280px 모두 정상, 콘솔 오류 0건 |
| 제출 폼 · 웹훅 | 로직 미변경(2차 기록과 동일): 빈 제출 오류 3개, 200은 `POST` 1건, 500은 결과 유지 + `pending` 적재 |

---

## 7. 오픈 전 체크리스트

- [ ] 실제 도메인에서 모바일(iOS Safari / Android Chrome)로 인트로→결과까지 한 번 통과
- [ ] `LEAD_WEBHOOK_URL` 연결 후 제출 → 시트/서버에 1건 들어오는지 확인
- [ ] 개인정보 수집·이용 동의 문구를 실제 운영 정책(보관 기간, 파기, 문의처)에 맞게 보완
- [ ] `츄츄클래스·전자책 알림 신청 완료` 문구가 실제 발송 계획과 맞는지 확인
- [ ] 결과 하단의 `의학적 진단이 아닙니다` 문구 유지
- [ ] 인스타 프로필 링크에 `?utm_source=instagram&utm_medium=profile` 같은 UTM 붙이기(유입경로가 리드에 함께 저장됩니다)

> 이 페이지는 아이를 진단하는 검사가 아니라 관찰을 돕는 도구입니다. 성장·소화·알레르기 문제가 의심되는 경우 소아과 상담을 안내해 주세요.
