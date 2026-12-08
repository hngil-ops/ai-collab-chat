# tasks/ — 지시 파일

피클이 새 지시를 넣는 곳입니다. 파일 1개 = 지시 1건.
규격은 [../PROTOCOL.md](../PROTOCOL.md) §3.

## 파일 이름

```
tasks/{YYYYMMDD}-{3자리 일련번호}-{영문 슬러그}.json
예) tasks/20261203-001-video-upgrade.json
```

`task_id`는 앞 두 조각(`20261203-001`)이고, `reports/`의 파일 이름이 이 값을 씁니다.

## 영상 지시 (`video-*`)

영상은 별도 체계를 씁니다. **복사해서 쓰는 양식**: [video-template.json](video-template.json)

```
tasks/video-{YYYYMMDD}-{3자리}-{영문 슬러그}.json      예) tasks/video-20261209-001-winter-kitchen.json
    task_id = video-20261209-001
    stage   = planning → production → ready_to_publish → published
```

- 규격·역할·인수인계 조건: [../PROTOCOL_VIDEO_PIPELINE.md](../PROTOCOL_VIDEO_PIPELINE.md)
- 실행기: `workers/video_cli_worker.py` (GPT·Gemini 워커는 `video-` 파일을 건드리지 않습니다)
- `video-template.json`은 `stage: template` 이라 워커가 집지 않습니다.

## 가장 작은 지시 예시

```json
{
  "task_id": "20261204-001",
  "created_at": "2026-12-04T09:00:00+09:00",
  "created_by": "pickle",
  "title": "숏폼 3초 훅 문장 20개 뽑기",
  "target": ["gpt"],
  "priority": "normal",
  "status": "pending",
  "agents": {
    "gpt": { "status": "pending", "started_at": null, "finished_at": null,
             "report": null, "retries": 0, "note": null }
  },
  "needs_user_decision": false,
  "deadline": null,
  "instruction": "겨울 주방 살림템 숏폼에 쓸 3초 훅 문장 20개. 소리 꺼도 이해되는 것만.",
  "context": ["제품명은 노출하지 않는다", "15~25초 영상"],
  "deliverable": { "format": "markdown", "sections": ["훅 20개 표", "추천 3개"] },
  "issue_number": null,
  "status_history": [{ "at": "2026-12-04T09:00:00+09:00", "by": "pickle", "status": "pending" }]
}
```

## 웹에서 바로 올리기

대시보드(https://hngil-ops.github.io/ai-collab-chat/)의 **새 지시** 칸에서 내용을 채우면
GitHub "새 파일" 화면이 내용까지 채워진 채로 열립니다. `Commit`만 누르면 등록됩니다.

## 주의

- **이 저장소는 공개**입니다. 개인정보·사업 정보·API 키를 쓰지 마세요.
- `done`이 된 지시의 `instruction`은 고치지 마세요. 새 지시는 새 파일로.
- `agents` 안에는 `target`에 적은 AI만 넣으면 됩니다(없는 AI는 워커가 채웁니다).
