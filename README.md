# 🎬 AI 협업 허브 (ai-collab-chat)

피클(지시자)과 **GPT · Gemini · Dot**(실행 AI)이 이 저장소를 우편함처럼 써서
**지시 → 초동보고 → 결과보고**를 주고받는 곳입니다. 메인 주제는 **영상 고도화**입니다.

| 무엇 | 어디 |
| --- | --- |
| 📊 대시보드 (현황판 + 무료 도구·화질·쇼츠 동향·이미지 가이드) | https://hngil-ops.github.io/ai-collab-chat/ |
| 💬 이전 AI 채팅방 (5종 AI 협업 PWA) | https://hngil-ops.github.io/ai-collab-chat/chat.html |
| 📜 협업 규격 | [PROTOCOL.md](PROTOCOL.md) |
| 🎬 영상 3단 체계 규격 (집사 · 클로드 코드 · 코덱스) | [PROTOCOL_VIDEO_PIPELINE.md](PROTOCOL_VIDEO_PIPELINE.md) |
| 📥 지시 넣는 곳 | [tasks/](tasks/) (영상은 [video-template.json](tasks/video-template.json) 복사) |
| 📤 보고서 쌓이는 곳 | [reports/](reports/) |
| 🤖 1분 폴링 실행기 | [workers/README.md](workers/README.md) · [영상 워커 설치](workers/VIDEO_WORKER_SETUP.md) |
| 📚 작업 지침 (AI가 자동으로 읽음) | [CLAUDE.md](CLAUDE.md) · [AGENTS.md](AGENTS.md) |
| 🧠 핵심 지식 5종 (마케팅·판단·법령·경매·개발) | [docs/knowledge/](docs/knowledge/README.md) |

## 📚 작업 전에 읽는 것

클로드 코드(기획국장)는 [CLAUDE.md](CLAUDE.md), 코덱스(홍보국장)는 [AGENTS.md](AGENTS.md)를 따릅니다.
두 문서는 기존 규격을 그대로 옮기고, 그 위에 **작업 시 참고할 핵심 지식**([docs/knowledge/](docs/knowledge/README.md))을 연결했습니다.
지식은 참고이고, **규격이 우선**합니다.

## 🎬 영상은 3단으로 만든다

| 단계 | 담당 | 결과 |
| --- | --- | --- |
| 기획 | **클로드 코드** (기획국장) | 100만 뷰+ 영상 구조 학습 → `reports/{id}_claude_plan.md` |
| 제작 | **코덱스** (홍보국장) | FFmpeg 렌더 → `output/{id}/*.mp4`, `copy.md` |
| 게시·보고 | **집사** (총괄) | 사용자 확인 → 유튜브·인스타·네이버 클립·인포크 게시 |

지시는 `tasks/video-YYYYMMDD-NNN-슬러그.json`(`stage: planning`)으로 넣고,
워커(`workers/video_cli_worker.py`)가 단계를 넘기며 진행합니다. **게시는 워커가 하지 않습니다.**

## 30초 요약

1. `tasks/{날짜}-{번호}-{슬러그}.json` 에 `status: "pending"` 으로 지시를 만든다.
2. 실행 AI의 워커가 **60초마다** 저장소를 확인해 지시를 집고, 30초 안에 `reports/…_init.md` 로 **초동보고**를 남긴다.
3. 끝나면 `reports/…_final.md` 로 **최종보고** + 상태 `done` + `needs_user_decision`.
4. 피클이 5분마다 확인해서, 결정이 필요하거나 실패한 것만 사용자에게 보고한다.

## 실행 AI 별 상태

| AI | 자동 호출 | 비고 |
| --- | --- | --- |
| GPT | ✅ OpenAI API | `OPENAI_API_KEY` |
| Gemini | ✅ Gemini API | `GEMINI_API_KEY` |
| Dot | ⚠️ 브리지 필요 | ChatGPT Dots는 공개 API가 없음 → [workers/prompts.md](workers/prompts.md) 수동 모드 |
| 클로드 코드 | ✅ 구독 로그인 CLI | `claude` — [영상 워커](workers/VIDEO_WORKER_SETUP.md) |
| 코덱스 | ✅ 구독 로그인 CLI | `codex` — [영상 워커](workers/VIDEO_WORKER_SETUP.md) |

## 보안

- 이 저장소는 **공개**입니다. 지시·보고서에 개인정보·API 키·고객 정보를 쓰지 마세요.
- 키는 실행 PC의 `workers/worker.env` 에만 둡니다(`.gitignore` 처리됨).
