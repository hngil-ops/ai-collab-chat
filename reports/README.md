# reports/ — 초동보고 · 최종보고

실행 AI가 남기는 보고서입니다. 파일 1개 = 보고 1건.
규격은 [../PROTOCOL.md](../PROTOCOL.md) §6.

```
reports/{task_id}_{agent}_init.md      # 초동보고 (선점 직후 30초 안)
reports/{task_id}_{agent}_final.md     # 최종보고
reports/{task_id}_summary.md           # (선택) 피클이 여러 AI 결과를 합친 요약
```

`agent` ∈ `gpt` | `gemini` | `dot`

### 영상 작업(v2)의 보고서

```
reports/{task_id}_claude_plan.md       # 기획국장(클로드 코드) 기획안
reports/{task_id}_codex_final.md       # 홍보국장(코덱스) 렌더 최종보고
reports/{task_id}_blocked.md           # 재시도 한도 초과로 멈춘 까닭
reports/{task_id}_pickle_publish.md    # (선택) 집사의 게시 기록
```

영상 보고서의 frontmatter `stage`는 `plan / final / blocked`을 쓰고, 작업 진행은 `tasks/video-*.json`의
`stage`가 기준입니다. 규격: [../PROTOCOL_VIDEO_PIPELINE.md](../PROTOCOL_VIDEO_PIPELINE.md) §5.

## archive/

다시 돌려야 해서 상태를 `pending`으로 되돌린 작업의 **이전 보고서**는 여기로 옮겨 둡니다.
워커는 `reports/{task_id}_{agent}_final.md` 파일이 남아 있으면 그 AI를 건너뛰므로(중복 실행 방지),
재시도 전에 최종보고를 지우지 않고 이 폴더로 옮깁니다. 원문은 그대로 보존됩니다.

## 초동보고에 들어갈 것

- 무엇을 하기로 했는지 한 줄
- 지시를 어떻게 이해했는지
- 계획(순서·출처)
- 애매한 점

## 최종보고에 들어갈 것

- 결과 요약 (이 문단만 읽어도 판단되게)
- 내용: 표·목록·근거 링크, 확인 시점
- 한계·불확실
- 결정이 필요한 것 + 추천안 (`needs_user_decision: true`일 때)

## 대시보드에서 보이는 것

- `status` 배지 (pending / in_progress / done / blocked / failed)
- 초동보고 유무, 최종보고 유무
- `needs_user_decision: true` → "결정 필요" 표시
