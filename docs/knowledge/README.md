# 📚 docs/knowledge — 작업 시 참고하는 핵심 지식 5종 + 영상 제작 2종(내레이션·모션 그래픽)

이 폴더는 이 허브에서 일하는 AI(클로드 코드·코덱스)와 사람이 **작업 전에 30초로 훑는 원칙 모음**입니다.
영상 기획·카피·문서·코드를 만들 때 "왜 이렇게 하는지"의 근거를 여기서 가져옵니다.

| 문서 | 다루는 것 | 언제 펴는가 |
| --- | --- | --- |
| [01_marketing_psychology.md](01_marketing_psychology.md) | 훅·퍼널·채널 역할·블로그 검색 구조·추천 피드 알고리즘·설득 문체·가치 사다리 | 제목·카피·기획안·상세페이지 문구를 쓸 때 |
| [02_strategy_judgment.md](02_strategy_judgment.md) | 결정 3분류·기대값·사전 부검·제약 이론·기획 5단계·포트폴리오 3층 | 무엇을 먼저 할지, 계속할지 접을지 정할 때 |
| [03_business_law_tax.md](03_business_law_tax.md) | 부가세·종합소득세·원천징수·통신판매업·원산지 표시·표시광고(대가성·AI 가상인물)·저작권·노무 | 판매·광고·계약·정산 문구를 다룰 때 (**빨간 선 확인용**) |
| [04_real_estate_auction.md](04_real_estate_auction.md) | 말소기준권리·인수/소멸·임차인 3권리·배당·취득세·입찰 체크리스트 | 부동산·경매 물건을 검토·요약할 때 |
| [05_coding_automation.md](05_coding_automation.md) | 미니앱 제약·반응형·상태 관리·Flask/SQLite·멱등성·OWASP·자동화·테스트·배포 | 코드·스크립트·자동화를 만들 때 |
| [longform-narration.md](longform-narration.md) | 롱폼 내레이션(`edge-tts`) 설치·보이스·문단별 생성·길이 측정·자막 타임코드·BGM 믹싱·오류 대응 | 유튜브 롱폼 음성·자막·컷 타이밍을 잡을 때 (`scripts/longform_tts.py`) |
| [06_remotion_motion_design.md](06_remotion_motion_design.md) | 모션 퀄리티 10대 규칙(비선형 이징·시차·5레이어·Ken Burns·HIT→hold·SFX 선행·2-pass loudnorm)·화면·리듬·검수 시트·Remotion 프로젝트 구조·참고 디자인/마케팅 스킬 | 모션 그래픽·숏폼을 만들거나 "AI 티 나고 싸구려로 보인다"는 피드백을 받았을 때, Remotion으로 렌더할 때 |

## 읽는 순서

1. 모든 작업 공통: **[05](05_coding_automation.md)의 §품질 게이트**(보고 전 검증) + **[03](03_business_law_tax.md)의 §빨간 선**
2. 영상 기획·카피: [01](01_marketing_psychology.md) → [02](02_strategy_judgment.md)
3. 조사·제안·보고서: [02](02_strategy_judgment.md) → [01](01_marketing_psychology.md)
4. 유튜브 롱폼 제작: [longform-narration.md](longform-narration.md) → [01](01_marketing_psychology.md)
5. 숏폼·모션 그래픽 제작: [06](06_remotion_motion_design.md) §2(10대 규칙) → [01](01_marketing_psychology.md) §6 → [06](06_remotion_motion_design.md) §6(검수)

## 우선순위 (충돌할 때)

```
PROTOCOL.md / PROTOCOL_VIDEO_PIPELINE.md  >  tasks/*.json 의 instruction  >  docs/knowledge/*
```

지식 문서는 **판단을 돕는 참고**입니다. 지시 파일과 규격이 다르면 규격이 이깁니다.
지식 문서에 적힌 수치(세율·기간·한도)는 **개정됩니다.** 금액이 걸린 결론에는 `확인 시점`을 붙이고, 확인하지 못했으면 `확인 필요`로 적습니다.

## 이 폴더의 규칙

- **저장소는 공개입니다.** 이 문서들에는 개인정보·사업 식별정보·계정·금액 실적을 쓰지 않습니다. 원칙과 공식만 남깁니다.
- **법률·세무 자문이 아닙니다.** 형사 리스크(원산지 거짓표시·개인정보 유출·표시광고 위반), 큰 금액 세무, 계약 최종 문안은 **사람(집사 → 사용자)** 이 전문가에게 확인합니다. AI는 "확인이 필요하다"고 표시하는 데서 멈춥니다.
- 새 사실을 확인하면 해당 문서 끝 `확인 이력`에 `확인 YYYY-MM-DD · 출처`로 덧붙입니다. 틀린 내용은 지우지 말고 `[정정 날짜] 기존: … → 현재: …`로 남깁니다.
- 규격(PROTOCOL)을 바꾸는 내용은 여기 쓰지 않습니다. 규격 변경은 집사가 합니다.
