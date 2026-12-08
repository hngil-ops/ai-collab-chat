# 영상 워커 설치·실행 안내 (회사 PC · Windows)

클로드 코드(기획국장)와 코덱스(홍보국장)를 회사 PC에 **구독 로그인**해 두고,
60초마다 저장소의 영상 지시를 집어 기획안과 mp4를 만드는 워커입니다.
규격은 [../PROTOCOL_VIDEO_PIPELINE.md](../PROTOCOL_VIDEO_PIPELINE.md).

> 이 문서의 명령은 **백틱 없이** 적었습니다. 회색 칸의 줄을 그대로 복사해 붙여넣으면 됩니다.
> 붙여넣을 때는 창 제목이 "명령 프롬프트"인지 "관리자: 명령 프롬프트"인지 확인하세요. 둘 다 됩니다.

---

## 0. 준비물

| 항목 | 쓰임 | 없으면 |
| --- | --- | --- |
| Python 3.10 이상 | 워커 실행 | 워커가 안 돌아감 |
| Git | 저장소 받기·커밋·푸시 | 워커가 안 돌아감 |
| FFmpeg | 영상 렌더 | 코덱스 단계가 멈춤 |
| Claude Code, 명령 이름 claude | 기획국장 | 기획 단계가 대기(다른 건 계속) |
| Codex CLI, 명령 이름 codex | 홍보국장 | 렌더 단계가 대기 |
| GitHub CLI, 명령 이름 gh | Release에 mp4 첨부 | 첨부 생략(파일은 output 폴더에 남음) |
| Claude Pro 이상 결제 | Claude Code 로그인 | 기획 단계 불가 |

한 번에 설치(이미 있는 항목은 건너뜁니다. 줄마다 따로 붙여넣으세요.)

    winget install -e --id Python.Python.3.12
    winget install -e --id Git.Git
    winget install -e --id Gyan.FFmpeg
    winget install -e --id GitHub.cli

설치 뒤에는 **창을 닫고 새로 열어** 경로를 새로 읽게 하세요.

---

## 1. 클로드 코드 설치·로그인 (Pro 결제 후)

설치 1 — PowerShell 창에서(권장)

    irm https://claude.ai/install.ps1 | iex

설치 2 — 위가 막히면 이 방법

    winget install Anthropic.ClaudeCode

설치 확인

    claude --version

숫자와 함께 (Claude Code) 가 보이면 정상입니다. 안 보이면 창을 닫았다 다시 열어 보세요.

로그인 — 저장소 폴더에서 한 번만

    cd /d C:\ai-collab-chat
    claude

- 처음 열면 테마를 고르라고 합니다. Enter 를 눌러 넘어가면 됩니다.
- 브라우저가 열리면 **결제한 Claude 계정**으로 로그인하세요. 무료 계정으로는 로그인되지 않습니다.
- 폴더를 신뢰하냐고 물으면 "예"를 고릅니다(이 폴더가 맞습니다).
- 들어간 뒤 /status 를 입력하면 남은 사용량이 보이고, /exit 로 나옵니다.

> 한도 확인: 사용량은 Claude 웹 채팅과 **같은 한도**를 나눠 씁니다. 영상 기획은 짧게 끝나므로 하루 몇 편은 무리 없습니다.

---

## 2. 코덱스 설치·로그인

설치 1 — winget

    winget install openai.codex

설치 2 — winget 이 없으면 (Node.js 가 이미 있으면 이 방법도 됩니다)

    npm install -g @openai/codex

설치 확인

    codex --version

로그인 — 브라우저가 열리면 ChatGPT 계정으로 로그인

    codex login

요금 — Codex는 ChatGPT 플랜에 포함되어 있습니다(확인 시점 2026-12-08). Plus면 CLI 사용이 포함되고,
세션이 부족하면 크레딧으로 늘립니다. API 키로 로그인하면 종량 과금이 되므로 구독 로그인만 씁니다.

---

## 3. 저장소 받기 (이미 있으면 최신화만)

처음 한 번

    cd /d C:\
    git clone https://github.com/hngil-ops/ai-collab-chat.git

이미 C:\ai-collab-chat 이 있으면

    cd /d C:\ai-collab-chat
    git pull

> 이미지·영상 같은 큰 파일은 output 폴더에만 쌓이고, 저장소에는 올라가지 않습니다.

---

## 4. 점검 — 딱 한 번

    cd /d C:\ai-collab-chat
    py workers\video_cli_worker.py --check

이런 내용이 나오면 정상입니다.

    [OK ] Claude Code (기획국장)      2.1.xxx (Claude Code)
    [OK ] Codex CLI (홍보국장)        codex-cli 0.1xx.x
    [OK ] FFmpeg (렌더)               ffmpeg version 7.x
    [OK ] GitHub CLI (Release 업로드) gh version 2.xx
    [OK ] Git                          git version 2.xx

없는 항목이 있으면 위 0~2번을 다시 확인하세요. "설치가 필요한 도구: ..." 가 나오면 그 도구부터 설치합니다.

로그인 흔적 칸에 "없음"이 떠도 이미 로그인돼 있을 수 있습니다. claude 를 실행해 /status 가 보이면 로그인된 것입니다.

---

## 5. 실행

지금 한 단계만 (테스트)

    py workers\video_cli_worker.py --once

계속 돌리기 (창을 닫으면 멈춤)

    py workers\video_cli_worker.py

정상일 때 로그 예시

    [09:31:02] 영상 파이프라인 워커 · 저장소 C:\ai-collab-chat
    [09:31:03] → video-20261209-001 [planning] 겨울 주방 살림템 25초 숏폼
    [09:31:03]   → 클로드 코드 기획 시작 (제한 1200초)
    [09:33:41]   ✓ 기획안: reports/video-20261209-001_claude_plan.md (18422 bytes)
    [09:33:42]   ✓ 커밋: plan(video-20261209-001): 클로드 기획안 + stage=production
    [09:33:44]   ✓ 푸시 완료

다음 바퀴(60초 뒤)에 같은 작업이 production 단계로 넘어가 코덱스가 렌더합니다. 렌더는 몇 분 걸릴 수 있습니다.

**한 사이클에 한 단계만** 하도록 만들었습니다. 기획과 렌더를 같은 분에 몰아 하지 않아서, 렌더가 길어도 다른 작업이 막히지 않습니다.

---

## 6. 재부팅 뒤에도 자동으로 켜기

메모장으로 배치 파일 만들기

    notepad C:\ai-collab-chat\start_video_worker.bat

열린 메모장에 아래 3줄을 그대로 붙여넣고 저장합니다.

    @echo off
    cd /d C:\ai-collab-chat
    py workers\video_cli_worker.py >> workers\video_worker.log 2>&1

그다음 바탕화면에서 start_video_worker.bat 을 두 번 누르면 창이 뜨고 워커가 돕니다.

자동 시작(선택) — 작업 스케줄러

1. 시작 메뉴에서 "작업 스케줄러"를 엽니다.
2. 오른쪽 "기본 작업 만들기"를 누릅니다.
3. 이름에 AI영상워커 를 적고 다음.
4. 트리거는 "로그온할 때"를 고르고 다음.
5. 동작은 "프로그램 시작", 프로그램에 C:\ai-collab-chat\start_video_worker.bat 을 넣고 다음 → 마침.

> 전원 설정에서 절전을 끄지 않으면 절전 중에는 워커가 멈춥니다. 회사 PC 정책상 어려우면 켜 둘 때만 돌리세요.

---

## 7. 영상 한 편의 흐름 (누가 무엇을)

1. **집사**가 tasks 폴더에 지시서를 만듭니다(tasks\video-YYYYMMDD-NNN-슬러그.json, stage planning). 복사용 원본은 tasks\video-template.json 입니다.
2. **클로드 코드**가 100만 뷰+ 영상 구조를 학습해 기획안을 씁니다(reports\{task_id}_claude_plan.md). 워커가 stage를 production 으로 바꿉니다.
3. **코덱스**가 기획안대로 mp4 두 개와 썸네일·카피를 만듭니다(output\{task_id}\). 워커가 Release video-{task_id} 에 첨부하고 stage를 ready_to_publish 로 바꿉니다.
4. **집사**가 사용자에게 확인을 받고 유튜브·인스타·네이버 클립·인포크에 올린 뒤 stage를 published 로 기록합니다.

    py workers\video_cli_worker.py --mark-published video-20261209-001 --link youtube=https://youtu.be/xxxx

> 워커는 **게시하지 않습니다.** 공개 게시는 되돌리기 어려운 일이라, 항상 사용자 확인 뒤에 집사가 합니다.

---

## 8. 과금이 새지 않게 (중요)

- Claude Code는 환경변수 ANTHROPIC_API_KEY 가 있으면 **구독 대신 API 종량 과금**으로 갈 수 있습니다.
  워커는 실행할 때 이 변수를 자식 프로세스에서 자동으로 지웁니다(로그에 "제거: ..." 가 한 번 뜹니다).
- 손으로 claude 를 돌릴 때는 그 창에서 먼저 비워 두세요.

        set ANTHROPIC_API_KEY=

- 결제는 구독 하나로 유지하고, 한도가 부족하면 /status 로 남은 양을 확인합니다. API 크레딧을 추가로 사지 않습니다.

---

## 9. 문제가 생겼을 때

| 증상 | 확인 |
| --- | --- |
| claude: 명령을 찾을 수 없음 | 창을 새로 열기. 그래도 안 되면 1번 재설치 |
| 로그인 화면에서 막힘 | 무료 계정으로 로그인한 경우입니다. 결제한 계정으로 다시. claude 실행 → /logout → /login |
| claude 가 권한 모드 오류로 멈춤 | 이 PC의 claude --help 에 나오는 값으로 바꿉니다. 예: set CLAUDE_PERMISSION_MODE=acceptEdits (기본값은 bypassPermissions) |
| `! claude 실패: 기획안 파일이 없거나 너무 짧습니다` | 최신 워커는 stdout 에 기획안이 있으면 직접 저장합니다. 그래도 나오면 output\{task_id}\claude_stdout.log 의 마지막 부분 확인 |
| git commit: unable to auto-detect email address | 최신 워커는 로컬 저장소에 커밋 신원을 자동 설정합니다. 수동이면 git config user.name/user.email |
| codex 가 "prompt" 오류 | codex --version 으로 버전 확인. 오래된 버전이면 winget upgrade openai.codex |
| "기획 단계인데 claude 가 없어 건너뜁니다" | 정상 동작입니다. 클로드 설치 전에는 기획만 대기합니다 |
| "mp4 산출물을 찾지 못했습니다" | output\{task_id}\codex_stdout.log 확인. 코덱스가 렌더에 실패한 경우입니다 |
| 푸시 실패( rejected ) | 같은 PC에서 다른 창이 저장소를 쓰고 있을 수 있습니다. 창을 하나만 남기기 |
| 작업이 blocked 로 바뀜 | reports\{task_id}_blocked.md 에 원인이 적혀 있습니다. 고친 뒤 stage 를 원래 단계로 되돌리면 다시 진행합니다 |
| Release 첨부가 안 됨 | gh auth login 으로 로그인. 급하면 output 폴더의 mp4를 직접 올려도 됩니다 |
| 같은 작업을 두 번 함 | workers\.video_worker.lock 이 남아 있는지 확인. 30분이 지나면 자동으로 풀립니다 |

---

## 10. 손으로 한 단계만 돌리고 싶을 때

    cd /d C:\ai-collab-chat
    py workers\video_cli_worker.py --task video-20261209-001 --once

- 계획만 보기(실제 실행 없음): --dry-run 을 붙입니다.
- 푸시 없이 커밋만: --no-push 를 붙입니다.
- 프롬프트 확인: output\video-20261209-001\prompt_claude.md, prompt_codex.md 에 그대로 저장돼 있습니다.
