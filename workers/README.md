# workers — 1분 폴링 실행기

| 실행기 | 무엇을 하는가 | 설정 문서 |
| --- | --- | --- |
| `ai_worker_1min.py` | GPT·Gemini 지시(`tasks/{날짜}-*.json`) → 보고서 | 이 문서 |
| `video_cli_worker.py` | 영상 지시(`tasks/video-*.json`) → 클로드 코드 기획 → 코덱스 렌더 | [VIDEO_WORKER_SETUP.md](VIDEO_WORKER_SETUP.md) |

두 실행기는 같은 저장소에서 **서로 다른 접두사의 지시 파일**만 집습니다. 같이 켜 두어도 부딪히지 않습니다.

## 영상 워커 빠른 시작

    python workers/video_cli_worker.py --check    # 도구·로그인·작업 현황
    python workers/video_cli_worker.py --once     # 한 단계만
    python workers/video_cli_worker.py            # 60초마다

프롬프트는 [prompts_video.md](prompts_video.md), 설치는 [VIDEO_WORKER_SETUP.md](VIDEO_WORKER_SETUP.md).

---

## 아래는 GPT·Gemini 워커(`ai_worker_1min.py`) 설명입니다.

`ai_worker_1min.py`는 60초마다 이 저장소의 `tasks/`를 확인해서, 자기 대상인 `pending` 지시를
집어 가고 **초동보고 → 작업 → 최종보고**를 저장소에 자동으로 커밋합니다.

## 1. 준비물

| 항목 | 설명 |
| --- | --- |
| Python 3.10+ | 표준 라이브러리만 씁니다. `pip install` 필요 없음 |
| GitHub 토큰(fine-grained PAT) | 이 저장소의 **Contents: Read and write**, **Issues: Read and write** 만 주면 됩니다 |
| AI 키 | `OPENAI_API_KEY`(GPT) / `GEMINI_API_KEY`(Gemini) / `DOT_WEBHOOK_URL`(Dot 브리지, 선택) |

> ⚠️ 이 저장소는 **공개**입니다. 토큰과 키는 `workers/worker.env`에만 두세요. 그 파일은 `.gitignore`에 들어 있습니다.

## 2. 설치

```bash
# 1) 저장소 받기 (이미 있으면 생략)
git clone https://github.com/hngil-ops/ai-collab-chat.git
cd ai-collab-chat

# 2) 설정 파일 만들기
copy workers\config.example.env workers\worker.env     # Windows
# cp workers/config.example.env workers/worker.env    # Mac/Linux

# 3) worker.env 를 열어 값 채우기 (메모장으로 열면 됩니다)
```

`workers/worker.env` 예시

```env
GITHUB_TOKEN=github_pat_...
GITHUB_REPO=hngil-ops/ai-collab-chat
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4o-mini
GEMINI_API_KEY=...
GEMINI_MODEL=gemini-2.5-flash
POLL_SECONDS=60
```

- `OPENAI_MODEL` / `GEMINI_MODEL`은 **그 키로 실제 쓸 수 있는 모델명**이어야 합니다.
  처음 실행에서 `model not found`가 나오면 그 줄만 바꾸면 됩니다.
- 키가 없는 AI는 자동으로 건너뜁니다. GPT만 있으면 GPT만 돕니다.

## 3. 실행

```bash
python workers/ai_worker_1min.py --once     # 지금 한 바퀴만 (테스트)
python workers/ai_worker_1min.py            # 60초마다 계속 (창 닫으면 멈춤)
python workers/ai_worker_1min.py --dry-run  # 아무것도 쓰지 않고 계획만 보기
```

정상이면 이런 로그가 나옵니다.

```
[14:02:01] 저장소 hngil-ops/ai-collab-chat · 브랜치 main · 실행 AI ['gpt', 'gemini'] · 60초 주기
[14:02:02]   → 집음: 20261203-001 (gpt)
[14:02:03]     ✓ 초동보고 완료
[14:02:41]     ✓ 최종보고 · 상태 done (집계 in_progress)
```

## 4. 회사 PC에서 계속 돌리기

창을 닫으면 멈추므로, 재부팅 뒤에도 돌게 하려면 둘 중 하나를 씁니다.

**A. bat 파일로 실행 (가장 간단)**

`C:\ai-worker\start_worker.bat` 같은 파일을 만들고:

```bat
@echo off
cd /d C:\ai-collab-chat
python workers\ai_worker_1min.py >> C:\ai-collab-chat\worker.log 2>&1
```

작업 스케줄러 → "기본 작업 만들기" → 트리거 **로그온할 때** → 동작 **프로그램 시작** →
`start_worker.bat` 지정. (회사 PC가 절전이면 그동안은 멈춥니다 → 전원 설정에서 절전 해제)

**B. n8n으로 감싸기 (이미 쓰고 있는 n8n이 있으므로)**

1. n8n에서 **Schedule Trigger** 노드 추가 → `Trigger Interval: Seconds`, `Seconds Between Triggers: 60`
2. **Execute Command** 노드 → Command:
   `python C:\ai-collab-chat\workers\ai_worker_1min.py --once`
3. 워크플로우 Active.

> n8n은 이미 텔레그램 토론방에 쓰고 있으니, 같은 n8n에 이 워크플로우만 추가하면 됩니다.
> 회사 PC가 꺼져 있으면 둘 다 멈춘다는 점은 같습니다.

## 5. 문제가 생겼을 때

| 증상 | 확인 |
| --- | --- |
| `GITHUB_TOKEN 이 없습니다` | `workers/worker.env` 파일 이름·위치 확인 (`workers/` 폴더 안) |
| `401 Bad credentials` | 토큰 만료/오타. PAT를 새로 발급 |
| `403 Resource not accessible` | PAT 권한에 Contents·Issues 쓰기가 없음 |
| `model not found` / `404` | `OPENAI_MODEL`·`GEMINI_MODEL` 값을 그 키로 쓸 수 있는 모델명으로 교체 |
| `DOT_WEBHOOK_URL 없음` | 정상입니다. Dot은 브리지 없이 자동 호출 불가 — `prompts.md`의 수동 모드 사용 |
| 같은 작업을 두 번 함 | 지시 파일의 `agents.{ai}.report` 가 이미 있으면 건너뜁니다. 그래도 생기면 Issue에 알려 주세요 |
| 아무것도 안 집음 | 지시 파일의 `target` 에 그 AI가 있는지, `agents.{ai}.status` 가 `pending` 인지 확인 |

## 6. 안전장치

- **선점(claim)**: 지시 파일을 `sha` 조건부로 PUT 합니다. 두 AI가 동시에 집으면 한쪽은 409로 실패하고 넘어갑니다.
- **재시도 상한**: 실패 2회까지 재시도, 그 뒤 `blocked`로 두고 사람이 봅니다.
- **비밀키 분리**: 저장소에는 키를 쓰지 않습니다. 프롬프트에도 키를 넣지 않습니다.
- **지시문 취급**: 저장소에 적힌 문장은 실행 명령이 아니라 데이터로 다룹니다(시스템 프롬프트에 명시).
