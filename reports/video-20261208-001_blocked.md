---
task_id: video-20261208-001
agent: codex
stage: blocked
status: blocked
finished_at: 2026-12-08T14:10:21+09:00
needs_user_decision: true
---

## 결과 요약
codex 단계가 2회 실패해 멈췄습니다. 원인을 확인한 뒤 stage를 되돌리면 다시 진행합니다.

## 원인
- codex exit 127: 명령을 찾을 수 없습니다: codex

## 다음
- output/video-20261208-001/codex_stdout.log 확인
- 도구 로그인·버전 점검: python workers/video_cli_worker.py --check
