# 06. Remotion · 모션 그래픽 — "움직였다"가 아니라 "설계된 움직임"

> 숏폼·모션 그래픽을 만들 때 **화면이 왜 싸구려로 보이는지**를 막는 기준입니다.
> `Remotion(React)` 렌더와 `HTML+Canvas/Chromium+FFmpeg` 렌더에 **같은 규칙**을 씁니다.
> 출처: `haidrrrry/claude-remotion-skill`(`SKILL.md`·`references/design-rules.md`·`references/motion-patterns.md`),
> `social-media-skills/remotion-shorts-skill`(`SKILL.md`). 확인 2026-12-15 · 저장소 클론본 기준.
> **충돌하면 `PROTOCOL_VIDEO_PIPELINE.md`가 이깁니다**(§7 표 참조). 이 문서는 참고·품질 기준입니다.

---

## 1. 적용 범위

| 상황 | 이 문서의 어느 절을 펴는가 |
| --- | --- |
| 아침·저녁 쇼핑 숏폼, 정보형 숏폼, 홍보 영상 | §2(10대 규칙) → §3(화면) → §4(리듬) |
| "영상이 AI 티 나고 싸구려로 보인다"는 피드백 | §2 전부 + §3.1(레이어) + §6(검수) |
| Remotion으로 직접 렌더(사무실 PC) | §5(프로젝트 구조·명령) |
| 기존 파이썬 빌드 스크립트로 프레임 렌더 | §2를 프레임 계산식으로 옮겨 적용(§5.4) |
| 썸네일·카드·커버 이미지 | 이 문서 §3.2(컬러·타이포) + `05` §2 |
| 사운드·음량 | §4.4 → 규격 `PROTOCOL_VIDEO_PIPELINE.md` §5.2 |

이 문서는 **새 규격을 만들지 않습니다.** 렌더 산출물의 해상도·코덱·길이·자막 안전 영역·음량 한계는 규격이 정하고,
여기서는 **그 안에서 품질을 올리는 방법**만 적습니다.

---

## 2. 모션 퀄리티 10대 규칙 (모든 장면에 적용)

학습되지 않은 생성은 거의 예외 없이 **등속 이동 + 투명도만 바뀌는 페이드 + 모든 요소 동시 등장 + 단색 배경**을 만듭니다.
그게 "AI가 만든 티"의 정체입니다. 아래 10개가 그걸 막는 최소선입니다.

| # | 규칙 | 위반 예(흔한 실수) | 적용 |
| --- | --- | --- | --- |
| 1 | **비선형 이징 / Spring** — 모든 이동·등장에 곡선을 준다 | `linear` 이동, 보간에 easing 없음 | Remotion: `spring()` 우선, `interpolate()`에는 `theme.ease.*` + **`extrapolateLeft/Right: "clamp"` 필수**. CSS: `cubic-bezier(.16,1,.3,1)` |
| 2 | **등장은 2~3개 속성 동시 변화** | 투명도만 0→1 (단독 페이드) | `opacity + translateY + scale` 세트. 페이드 단독 금지 |
| 3 | **3~6프레임 시차(stagger)** | 카드·단어·목록이 한 프레임에 툭 등장 | 자식마다 `delay = i * 3~6`프레임. 30fps에서 0.1~0.2초 차이 |
| 4 | **퇴장도 애니메이션, 입장보다 빠르게** | 컷 직전에 그냥 사라짐 | 퇴장 ~10프레임 vs 입장 ~20프레임. 장면 래퍼에 한 번에 걸어도 됨 |
| 5 | **5레이어 스택** — 화면을 겹으로 쌓는다 | 단색 평면 배경 + 자막 하나 | ①배경 메시/미세 그라데이션 → ②에셋(제품·인물·B롤) → ③자막·그래픽 → ④컬러 그레이드 → ⑤그레인·비네트 (§3.1) |
| 6 | **정지 이미지에는 Ken Burns** (예외 없음) | 이미지를 그대로 2초 세워 둠 | `scale 1 → 1.08~1.10` + 살짝 팬. 연속 컷은 줌인/줌아웃 교대. **화면 흔들림(핸드헬드 노이즈) 금지** |
| 7 | **HIT → hold → build 리듬** | 처음부터 끝까지 계속 움직임 | 큰 동작 → **15~20프레임 완전 정지** → 다음 빌드. 멈춤이 고급스러움. 첫 15프레임 안에 움직임 시작, **90프레임(3초) 넘게 새 요소 없는 정지 화면 금지** |
| 8 | **효과음은 화면보다 2~3프레임 먼저** | 컷과 동시에 whoosh → 늦게 들려 어긋남 | `from = 입장프레임 - 3`. 늦으면 깨진 것처럼 들리고, 이르면 맞아 보임 |
| 9 | **음량은 2-pass `loudnorm` `-14 LUFS`** | 한 번 돌린 loudnorm으로 끝, 또는 측정값 없이 "정상" | §4.4. 최종 파일을 `ebur128`으로 **재측정**한 값을 보고에 적는다 |
| 10 | **렌더 → 프레임 추출 → 눈으로 확인 → 수정 → 재렌더** | 렌더만 하고 "완료" 보고 | 컷 전후 프레임 + 전체 장면 검수 시트를 뽑아 직접 본다. **검증 안 한 렌더는 납품이 아니다** |

### 2.1 그 위에 항상 얹는 부수 규칙

- **타이밍은 전부 `fps`에서 파생** — Remotion은 `useVideoConfig()`의 `fps`·`durationInFrames`로 계산한다. 컴포넌트에 `45`, `90` 같은 프레임 숫자를 박지 않는다(60fps로 바꾸면 다 깨진다).
- **테마 객체 1개**(`src/theme.ts`) — 색·이징·스프링·폰트를 한 곳에. 컴포넌트에 `#7C3AED` 같은 hex를 인라인으로 쓰지 않는다.
- **정지 상태도 숨 쉰다** — 화면에 2초 넘게 있는 요소는 사인파 미세 움직임(±1~2px, ±0.005 scale).
- **빠른 이동에는 모션 블러** — 프레임당 30px 이상 움직이면 블러를 넣는다(`@remotion/motion-blur` 또는 CSS blur).
- **이모지를 아이콘으로 쓰지 않는다** — 플랫폼 컬러 글리프라 팔레트를 깨고 1강조색 규칙을 무너뜨린다. 글리프는 CSS/SVG로 그리고, 쓸 거면 추출 프레임에서 대비를 확인한다.
- **한글 폰트는 따로 넣는다** — 영문 스킬 템플릿의 기본 폰트(Anton·Poppins·Inter)는 **한글 글리프가 없어 빈 네모**가 된다. `@remotion/google-fonts/NotoSansKR` 또는 `@font-face` + `staticFile()`로 한글 표시 폰트를 반드시 로드한다.

---

## 3. 화면 만들기

### 3.1 5레이어 스택 (장면마다)

| 층 | 무엇을 | 실제 값(참고 스킬 기준) | 흔한 실수 |
| --- | --- | --- | --- |
| ① 배경 | 메시/미세 그라데이션 + 아주 느린 이동 | 어두운 테마 기본 `#0A0A0F`, 밝은 테마 `#FAF7F2` | 단색 평면 배경 |
| ② 에셋 | 제품컷·B롤·화면 녹화 | 영상은 `<OffthreadVideo>`, 정지 이미지는 Ken Burns | `<Video>` 사용(프레임 드랍·깜빡임) |
| ③ 그래픽·타입 | 헤드라인·자막·카운터·화살표 | 강조색은 **프레임당 1곳** | 여기저기 형광색 |
| ④ 그레이드 | 전체 색 통일 | 강조색 `soft-light` `opacity 0.18`(밝은 테마 0.10~0.15) + 상하 비네트 그라데이션 | 그레이드 없이 이질적인 소스가 섞임 |
| ⑤ 그레인·비네트 | 필름 질감 | SVG `feTurbulence` `baseFrequency 0.9` `opacity 0.05`, 프레임마다 위치 7px/13px씩 이동 | 그레인이 콘텐츠 아래로 가서 안 보임 |

- **순서 고정**: 그레이드는 콘텐츠 **위**, 그레인·비네트는 **맨 위**. 뒤집히면 화면이 흐물흐물해진다.
- 그레인은 **에셋 파일 0개**로 만든다(절차 생성). 다운로드·저작권 문제 없음.
- 그레이드는 AI 스틸·B롤·화면 녹화처럼 **서로 다른 소스의 색을 한 덩어리로 묶는 장치**다. 소스가 2종 이상 섞이면 사실상 필수.

### 3.2 컬러 — 60/30/10

- 구성: **기본 60% / 보조 면 30% / 강조 10%**. 강조색은 **프레임당 최대 1개 요소**에만. 두 개가 빛나면 카지노 조명이 된다.
- 글로우는 강조 요소에만: `boxShadow: 0 0 60px <hero>66, 0 0 120px <hero>33`(텍스트는 `textShadow`).
- 검증된 팔레트 4종(브랜드 색이 있으면 그것을 우선):

| 이름 | 기본 | 강조(hero) | 보조 | 텍스트 |
| --- | --- | --- | --- | --- |
| 다크 테크 | `#0A0A0F` | `#7C3AED` | `#22D3EE` | `#F4F4F5` |
| 따뜻한 편집(에디토리얼) | `#FAF7F2` | `#D97757` | — | `#1F1E1B` |
| 따뜻한 프리미엄 | `#1A120B` | `#E8A33D` | `#F4E9DA` | `#F4E9DA` |
| 깨끗한 라이트 | `#F7F5F2` | 채도 높은 1색 | — | `#1A1A1A` |

### 3.3 타이포

- 헤드라인은 **디스플레이 폰트**, weight **600~800**, `letterSpacing -0.03em`, `lineHeight 1.05`.
- 크기: 세로 1080px 폭에서 **80~140px**(가로 1920px는 100~160px).
- 본문·자막은 깨끗한 산세리프 400~500, 텍스트는 살짝 어둡게(강조색 금지).
- **헤드라인에서 한 단어만** 강조 — 강조색 / 애니메이션 밑줄 / 그 단어가 안착한 **5프레임 뒤** 뒤에서 스케일 인 되는 알약(pill).
- 숫자는 **카운터 애니메이션 + `tabular-nums`**(자릿수가 흔들리지 않게).
- **함정**: 큰 글자 주변 flex의 `gap`·`margin`을 `em`으로 주면 **부모 폰트 크기(보통 16px) 기준**으로 계산돼 간격이 무너진다. → 큰 텍스트 블록 사이는 **px**로 준다.
- 자막 규격(줄당 글자 수·안전 영역)은 이 문서가 아니라 **규격과 `01` §6**을 따른다: 1080×1920에서 상단 280px·하단 440px 비움, 좌우 90px, 입력 화면의 **세로 중앙 약 75%** 안에 핵심 텍스트.

---

## 4. 리듬·사운드

### 4.1 30초 세로 숏폼 기본 골격

```
0.0–1.5s   HOOK     가장 강한 화면 + 주장. 첫 15프레임 안에 움직임 시작
1.5–3.0s   CONTEXT  한 줄, 한 화면, 계속 움직임
3–22s      BODY     3~4비트. 각 비트 = HIT → hold(15~20프레임 정지) → build
22–27s     PAYOFF   결과·숫자·시연. 이 영상에서 가장 큰 애니메이션
27–30s     CTA      행동 1개, 차분하게, CTA 단어에만 글로우
```

- 새 시각 요소는 **최소 90프레임마다**. 그보다 길면 시청자가 이탈한다.
- 로고 스팅 5초: 마크 인(0~0.8s) → 워드마크(0.6~1.8s) → 태그라인(2~3.5s) → 숨 쉼 → 퇴장(마지막 0.5s).
- 정보형(키네틱 텍스트) 숏폼이면: **장면 1개 = 생각 1개**, 14단어 초과 금지, 첫 프레임에 훅 전부 노출, 마지막은 "고마워요" 대신 **행동 1개 또는 훅으로 되돌아가는 한 줄**(루프감).

### 4.2 사운드 (체감 품질의 절반)

- **입장 HIT마다** 짧은 whoosh/click을 **2~3프레임 먼저**.
- 전환: 컷으로 들어가는 라이저, 컷 위에 베이스 히트.
- 카운터에는 카운트하는 동안 약한 틱 루프.
- **BGM은 낮게, 내레이션이 있으면 더 낮게(덕킹)** — 내레이션과 BGM의 차이를 **10~15dB** 벌리고, 덕킹은 BGM 쪽을 내린다(내레이션을 올리지 않는다). BGM 절대 음량은 허브 규격값을 따른다(§7).
- 컷은 **비트에 맞춘다**: `framesPerBeat = fps × 60 / BPM`. 가능하면 음악을 먼저 고르고 컷을 비트 배수에 놓는다.
- 효과음 파일이 없다고 무음으로 내보내지 않는다. 노드 스크립트로 **16-bit WAV 최소 키트**(whoosh·pop·kick·pad)를 합성하면 다운로드 0회로 끝난다. 무료 소스는 Pixabay·Mixkit·freesound.
- 음악은 **권리를 가진 파일만**. 앱별로 무료 라이브러리 정책이 달라 "어디서나 안전한 무료 음악"은 없다.

### 4.3 화면·소리 동기 확인

- 컷 직전 3프레임 / 컷 프레임 / 컷 직후 3프레임을 뽑아 **소리 파형과 함께** 본다(무음 구간이 남아 있으면 컷이 늦다).
- 장면 길이가 `durationInFrames` 합과 어긋나면 **뒤에 dead air**가 생긴다. 마지막 장면 끝 = 컴포지션 끝으로 맞춘다.

### 4.4 음량 — 2-pass `loudnorm` (한 번 돌리면 안 됨)

```bash
# 1) 측정 (값을 읽는다)
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -

# 2) 측정값을 넣어 적용 (linear=true)
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:measured_I=<input_i>:measured_TP=<input_tp>:measured_LRA=<input_lra>:measured_thresh=<input_thresh>:offset=<target_offset>:linear=true mix-14.wav

# 3) 재측정 (보고서에 이 값을 적는다)
ffmpeg -i mix-14.wav -af ebur128=peak=true -f null -
```

- loudnorm을 **한 번만** 호출하면 동적 소재에서 목표를 1~2 LU 벗어난다(스킬 문서 실측: 1-pass −12.2 vs 2-pass −13.9). 두 번 돌리는 절차가 정본.
- 허브 규격: **I = −14 LUFS, TP ≤ −1.5 dB**. 측정 없이 "음량 정상"이라고 쓰지 않는다.

---

## 5. 사무실 PC에서 Remotion으로 직접 렌더

### 5.1 준비

- **Node.js 20 이상**(`node -v`). Remotion은 macOS 15+, Windows x64, Linux glibc 2.35+(Ubuntu 22.04+/Debian 12+) 지원.
- 설치: `npm install remotion @remotion/cli react react-dom`
  선택: `@remotion/transitions`(장면 전환), `@remotion/motion-blur`, `@remotion/google-fonts`(폰트), `@remotion/media-utils`(오디오 파형)
- 첫 설치 시 **헤드리스 Chromium 자동 다운로드(100~150MB)**, 패키지 약 260MB. 1~3분.
- **라이선스 확인 필요**: Remotion은 개인 및 **3인 이하 기업 무료**, 4인 이상은 기업 라이선스가 필요하고 **스크립트로 돌리는 렌더는 자동화(automation)로 간주**된다. 사업자 명의로 상시 렌더한다면 첫 렌더 전에 조건을 확인한다(`확인 필요`).

### 5.2 프로젝트 구조

```
project/
  src/
    theme.ts        # 색·이징·스프링·폰트 단일 소스 (컴포넌트에 hex/이징 인라인 금지)
    index.ts        # registerRoot(RemotionRoot)
    Root.tsx        # <Composition id durationInFrames fps width height />
    scenes/*.tsx    # 장면 1개 = 파일 1개
    components/*.tsx# BgMesh·Grade·Grain·Vignette·KenBurns·WordReveal·Counter·Stagger·Parallax
  public/           # 에셋(staticFile()로 로드) — 이미지·영상·sfx/
  out/              # 렌더 산출물 (.gitignore)
```

- **`theme.ts` 예시 값**(그대로 베끼지 말고 브랜드에 맞춰 조정):

```ts
import { Easing } from "remotion";
export const theme = {
  colors: { bg: "#0A0A0F", bgAlt: "#12121A", primary: "#7C3AED",
            accent: "#22D3EE", text: "#F4F4F5", textDim: "#A1A1AA" },
  fonts:  { display: "Space Grotesk", body: "Inter", mono: "JetBrains Mono" },
  ease:   { out: Easing.bezier(0.16, 1, 0.3, 1),      // 입장
            inOut: Easing.bezier(0.83, 0, 0.17, 1),    // 이동
            in: Easing.bezier(0.7, 0, 0.84, 0) },      // 퇴장만
  spring: { snappy: { damping: 14, stiffness: 160, mass: 0.6 },
            smooth: { damping: 20, stiffness: 90,  mass: 1   },
            bouncy: { damping: 11, stiffness: 170, mass: 0.7 } },
} as const;
```

- **장면 길이는 초로 적고 프레임으로 환산**한다: `const f = Math.round(fps * sec)` 후 `<Sequence from={누적} durationInFrames={f}>`.
- 레이어 순서는 `Root`에서 한 번만: `<BgMesh/> → 장면들 → <Grade/> → <Grain/> → <Vignette/>`.
- 한글 렌더: `Root.tsx` 최상단에서 `loadFont()`(예: `@remotion/google-fonts/NotoSansKR`)를 호출하고 `theme.fonts.display`도 한글 폰트로 둔다.

### 5.3 렌더·검수 명령

```bash
# 마스터 렌더 (플랫폼이 재압축하므로 여유를 둔다)
npx remotion render src/index.ts <CompId> out/video.mp4 --codec h264 --crf 16 --overwrite

# 무거운 블러·투명도 스택이면 PNG 중간 포맷
npx remotion render src/index.ts <CompId> out/video.mp4 --codec h264 --crf 16 --image-format png

# Chromium 자동 다운로드가 막힌 환경
npx remotion render src/index.ts <CompId> out/video.mp4 --browser-executable=<chrome 또는 headless_shell 경로>
# "Old Headless mode has been removed" 오류 → headless_shell 바이너리를 쓴다

# 프레임 검수 (ffmpeg 없이도 정확한 프레임)
for f in 15 45 90 150; do
  npx remotion still src/index.ts <CompId> out/check_$f.png --frame $f --overwrite
done

# 완성 mp4에서 직접 (인코딩 결과까지 검증)
ffmpeg -v error -ss 1.5 -i out/video.mp4 -frames:v 1 check_1.png
```

- **`--overwrite`를 빼면 예전 파일을 검수하게 된다.** 재렌더마다 붙인다.
- 의심스러운 움직임은 Remotion Studio에서 **0.25배속**으로 본다(1배속에서 안 보이는 이징 오류가 4배속 느리게 보면 보인다).
- Windows: props는 **JSON 파일로만** 넘긴다(명령줄 인라인 props는 쉘에서 깨진다).
- 배포본 규격(CRF 18~20·720p)은 마스터에서 ffmpeg로 재인코딩해 맞춘다(§7).

### 5.4 기존 파이썬 빌드 스크립트 + FFmpeg 파이프라인에 옮길 때

지금 허브의 숏폼 상당수는 `build_*.py`가 프레임을 그리고 ffmpeg로 합치는 방식입니다. Remotion 없이도 **같은 10대 규칙**을 지킬 수 있습니다.

| Remotion | 파이썬/HTML+Canvas 대응 |
| --- | --- |
| `interpolate` + `theme.ease` | 프레임별 진행률 `t`에 CSS `cubic-bezier` 또는 파이썬 easing 함수(`1-(1-t)**3` ease-out 등) 적용. `t`는 **반드시 클램프** |
| `spring()` | 감쇠 사인 근사: `1 - exp(-k t) * cos(w t)` |
| `<Sequence>` | 프레임 인덱스 구간 조건문(`start <= i < end`) |
| 5레이어 | 그리기 순서: 배경 그라데이션 → 에셋 → 텍스트 → 색 오버레이(`soft-light` 상당) → 노이즈/비네트 |
| Ken Burns | `scale = 1 + 0.08 * ease(t)`, 중심 이동 ±25px |
| 그레인 | 캔버스 노이즈 또는 SVG `feTurbulence`를 프레임마다 다른 시드로 |
| SFX 2~3프레임 선행 | `adelay`로 효과음을 2~3프레임(=66~100ms) 앞당겨 배치 |

- 프레임 렌더는 **결정적**이어야 한다(랜덤 시드는 프레임 번호 기반). 그래야 검수한 프레임과 최종 mp4가 일치한다.

---

## 6. 납품 전 검수 (필수, 생략 금지)

### 6.1 검수 시트

| 산출물 | 무엇을 보는가 |
| --- | --- |
| **컷 시트**(컷 직전/컷/직후 프레임) | 움직임 방향이 튀지 않는가, 퇴장이 잘렸는가, 효과음이 늦지 않는가 |
| **장면 시트**(각 장면 마지막 프레임) | 모든 요소가 화면 안에 있는가, 강조색이 1곳인가, 자막이 안전 영역 안인가 |
| **커버/첫 프레임** | 첫 프레임에 훅 전체가 보이는가(0.5초 뒤 시작이면 안 됨) |
| **ffprobe 실측** | 해상도·fps·코덱·길이·용량이 규격값인가 |

```bash
ffprobe -v error -select_streams v:0 -show_entries stream=width,height,r_frame_rate,codec_name,pix_fmt -show_entries format=duration,size -of json out/final.mp4
```

### 6.2 체크리스트 (그대로 복사해 보고에 붙인다)

- [ ] 등속(linear) 이동 0건, 모든 보간에 clamp
- [ ] 등장 = 2~3속성 + 시차, **동시 등장 없음**
- [ ] 퇴장 애니메이션 존재, 입장보다 빠름
- [ ] 정지 이미지 전부 Ken Burns, 빠른 이동에 모션 블러
- [ ] 5레이어 스택 존재(그레인·비네트가 맨 위)
- [ ] 강조색은 프레임당 1요소 이하, 발광도 1곳
- [ ] 헤드라인 디스플레이 폰트 weight ≥600(기본 폰트 헤드라인 금지)
- [ ] 큰 텍스트 블록 사이 간격이 **px**(em 아님)
- [ ] 정지(hold) 구간 3곳 이상, 90프레임 넘는 무변화 없음
- [ ] 주요 HIT에 SFX, 컷이 비트 배수에
- [ ] 오디오 −14 LUFS ±2, TP ≤ −1.5 dBTP (`ebur128` 실측값 기재)
- [ ] 자막이 안전 영역 안, 화면 가장자리에 닿는 요소 없음
- [ ] 한글 자리에 빈 네모(□) 없음 — 한글 폰트 로드 확인
- [ ] 프레임 추출 → 육안 확인 → 수정 → 재렌더 → 재확인 완료
- [ ] 워터마크·제품명·가격·로고·CTA 노출 없음(절대 규칙 3)

---

## 7. 규격과 충돌하는 값 — 규격이 이긴다

| 항목 | 참고 스킬 값 | 허브 규격(`PROTOCOL_VIDEO_PIPELINE.md` §5.2) | 처리 |
| --- | --- | --- | --- |
| CRF | 마스터 16 | 배포본 18~20 | **마스터 16으로 렌더 → ffmpeg로 18~20 재인코딩** |
| 트루피크 | −1 dBTP | **−1.5 dB** | −1.5 적용 |
| BGM 음량 | 0.2~0.3 | **0.08~0.10**(`longform-narration` §3.5) | 0.08~0.10 |
| 길이 | 15~59초 | `tasks/{id}.json`의 `duration_sec` | 지시 파일 |
| 자막 위치 | 세로 중앙 75% | 상단 280px·하단 440px 비움, 좌우 90px | 규격(더 엄격) |
| fps | 30(빠른 모션만 60) | 30fps(테스트 60fps) | 규격 |
| 썸네일 | 첫 프레임을 커버로 | 1080×1920, **첫 3초 안** 대표 프레임 | 규격 |
| 제품명·가격·CTA | (제한 없음) | 영상·제목 **노출 금지**(고정 댓글에서) | 규격 |

---

## 8. 참고 디자인·마케팅 스킬 (어디서 무엇을 가져오는가)

경로는 `work/github_skills/` 클론 기준. 필요할 때 `git pull`로 최신화하고, **쓸 절만 읽는다**(전부 읽으면 컨텍스트를 낭비한다).

### 8.1 `anthropics/skills` — 화면·문서·아트의 기본기

`work/github_skills/anthropics-skills/skills/`

| 스킬 | 가져올 것 | 언제 |
| --- | --- | --- |
| `frontend-design` | "템플릿 같은 AI 느낌" 탈피 — 주제에서 나온 아이덴티티, 타이포가 성격을 만든다, 히어로는 주제의 가장 특징적인 것 | 랜딩·미니앱·영상의 타이틀 카드 방향을 잡을 때 |
| `canvas-design` | 디자인 철학 → PNG/PDF 정지 이미지 제작 | 썸네일·포스터·카드 |
| `brand-guidelines` / `theme-factory` | 색·타이포 일관성, 테마 세트 | 시리즈물 톤 통일 |
| `pptx` `pdf` `xlsx` `docx` | 문서 산출물 규격·검수 절차 | 외주·전자책·보고서 |
| `webapp-testing` | 실제 브라우저로 화면 검증 | 미니앱·페이지 검수 |
| `algorithmic-art` | 절차적 패턴 생성 | 배경 메시·그레인 대체 |

### 8.2 `nextlevelbuilder/ui-ux-pro-max-skill` — 디자인 시스템 데이터베이스

`work/github_skills/ui-ux-pro-max-skill/.claude/skills/`

- 검색형 로컬 DB: **스타일 80종(51 활성)·제품 팔레트 194종·폰트 페어링 74종·UX 가이드라인 141개·아이콘 105개·GSAP 프리셋 20·차트 25종·스택 23종**.
- 디자인 시스템 먼저 뽑기:
  ```bash
  python3 work/github_skills/ui-ux-pro-max-skill/.claude/skills/ui-ux-pro-max/scripts/search.py "<서비스/목적 키워드>" --design-system -p "<프로젝트명>"
  ```
- 우선순위 규칙: ①접근성(대비 4.5:1) ②터치·인터랙션(44×44px·8px 간격) ③성능 ④스타일 선택 … → 영상의 **자막 대비·안전 영역** 판단에도 그대로 쓴다.
- `banner-design`·`ui-styling`·`slides`: 배너·카드·슬라이드형 화면.
- 금지: 이모지를 아이콘으로 쓰기, 이유 없는 스타일 혼합.

### 8.3 `coreyhaines31/marketingskills` — 무엇을 말할지

`work/github_skills/marketingskills/skills/` (50여 종)

| 스킬 | 가져올 것 | 언제 |
| --- | --- | --- |
| `video` | 영상 방식 선택(화면 녹화·AI 생성·아바타·템플릿/프로그래매틱), 반복 제작 절차 | 영상 포맷을 정할 때 |
| `social` | 플랫폼별 게시물 형태·길이 | 채널별 카피·배포 |
| `ad-creative` | 광고 크리에이티브 후킹 구조 | 첫 3초·썸네일 |
| `copywriting` `copy-editing` | 카피 구조·군더더기 제거 | 제목·본문·고정 댓글 |
| `ai-seo` `programmatic-seo` | 검색 노출용 구조 | 블로그·롱폼 설명 |
| `cro` `offers` | 전환·제안 설계 | CTA·상세페이지 |
| `marketing-psychology` | 손해 회피·유인 구조 | 훅 설계(`01` §5와 함께) |
| `pricing` `launch` `email` | 가격·출시·메일 | 캠페인 |

- 카피의 최종 판단 근거는 여전히 **`01_marketing_psychology.md`** 입니다. 스킬은 보조 자료입니다.

### 8.4 정보형 키네틱 텍스트 숏폼(템플릿 방식)

`work/github_skills/remotion-shorts-skill/skills/remotion-shorts-skill/`

- 코드를 매번 짜지 않고 **장면 JSON**(`short.json`)으로 원고를 쓰고 고정 템플릿이 렌더하는 방식. 장면 타입: `hook` / `stat` / `list` / `quote` / `end` 등.
- 규칙: 첫 장면에 **훅 전부 노출**, 장면 1개 = 생각 1개(14단어 이내), **모든 숫자는 출처 있는 정확한 값**(출처는 화면 하단 `footer`에), 읽기 속도 0.85~1.25배 범위, 15~59초.
- 검수: `node render.mjs short.json --stills` → `sheet.jpg`(안전 영역 점선) · `cuts.jpg`(컷 전후) · `cover.jpg` · `report.json`(경고) → **두 시트를 직접 열어 본다**. 경고(장면이 너무 빠름·텍스트 초과·훅 길이 초과)는 렌더를 막는다.
- 같은 파일을 여러 계정에 올리지 않는다 — **계정마다 훅/테마/순서를 바꾼 별도 버전**을 만든다.
- 한계: 기본 폰트(Anton·Poppins·Inter)는 **한글 미지원**. 한국어 숏폼은 템플릿을 그대로 쓰지 말고 §5.2의 Remotion 프로젝트나 §5.4 파이프라인을 쓴다.

---

## 9. 하지 않는 것

- **규격 변경** — 이 문서로 `PROTOCOL*`을 고치지 않는다. 필요해 보이면 제안만.
- **영상·제목에 제품명·브랜드·가격·구매 유도 문구** 노출(절대 규칙 3 — 고정 댓글에서 공개).
- **개인정보** — 실명·연락처·주소·계정·아이 정보를 화면·파일명·보고서에 넣지 않는다.
- **유료 자산·워터마크 있는 소스** 사용. 정지 이미지·음악·폰트는 무료/자체 생성/보유 권리 범위에서.
- **검증 없는 완료 보고** — 프레임을 보지 않았으면 `status: done`이 아니다.

---

## 확인 이력

- 확인 2026-12-15 · 출처 `haidrrrry/claude-remotion-skill` `SKILL.md`·`references/design-rules.md`·`references/motion-patterns.md`(10대 규칙, 5레이어, Ken Burns, 2-pass loudnorm 실측 −13.9 LUFS, CRF 16 마스터, 검수 절차).
- 확인 2026-12-15 · 출처 `social-media-skills/remotion-shorts-skill` `SKILL.md`(Node 20+, 장면 JSON, 읽기 속도 0.85~1.25, 검수 시트 3종, Remotion 라이선스: 개인·3인 이하 무료 / 4인 이상 유료·스크립트 렌더는 자동화로 간주).
- 확인 2026-12-15 · 출처 `nextlevelbuilder/ui-ux-pro-max-skill`·`anthropics/skills`·`coreyhaines31/marketingskills` 각 `SKILL.md` 요약(§8).
