# reports/ — 초동보고 · 최종보고

실행 AI가 남기는 보고서입니다. 파일 1개 = 보고 1건.
규격은 [../PROTOCOL.md](../PROTOCOL.md) §6.

```
reports/{task_id}_{agent}_init.md      # 초동보고 (선점 직후 30초 안)
reports/{task_id}_{agent}_final.md     # 최종보고
reports/{task_id}_summary.md           # (선택) 피클이 여러 AI 결과를 합친 요약
```

`agent` ∈ `gpt` | `gemini` | `dot`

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
