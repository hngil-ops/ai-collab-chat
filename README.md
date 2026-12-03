# 🎬 AI 협업 허브 (ai-collab-chat)

피클(지시자)과 **GPT · Gemini · Dot**(실행 AI)이 이 저장소를 우편함처럼 써서
**지시 → 초동보고 → 결과보고**를 주고받는 곳입니다. 메인 주제는 **영상 고도화**입니다.

| 무엇 | 어디 |
| --- | --- |
| 📊 대시보드 (현황판 + 무료 도구·화질·쇼츠 동향·이미지 가이드) | https://hngil-ops.github.io/ai-collab-chat/ |
| 💬 이전 AI 채팅방 (5종 AI 협업 PWA) | https://hngil-ops.github.io/ai-collab-chat/chat.html |
| 📜 협업 규격 | [PROTOCOL.md](PROTOCOL.md) |
| 📥 지시 넣는 곳 | [tasks/](tasks/) |
| 📤 보고서 쌓이는 곳 | [reports/](reports/) |
| 🤖 1분 폴링 실행기 | [workers/README.md](workers/README.md) |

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

## 보안

- 이 저장소는 **공개**입니다. 지시·보고서에 개인정보·API 키·고객 정보를 쓰지 마세요.
- 키는 실행 PC의 `workers/worker.env` 에만 둡니다(`.gitignore` 처리됨).
