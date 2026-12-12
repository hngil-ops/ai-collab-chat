# 롱폼 내레이션(TTS) 표준 가이드 — `edge-tts` + ffmpeg

유튜브 **롱폼**(수 분~수십 분) 영상의 내레이션을 만들 때 쓰는 표준 절차입니다.
"내레이션 도구를 못 찾겠다"에서 멈추지 않고, **설치 확인 → 문단별 음성 생성 → 실제 길이 측정 → 자막·컷 타이밍 → 믹싱**까지 한 번에 끝내는 것이 목표입니다.

> **지위**: 이 문서는 `docs/knowledge/`의 **참고 지식**입니다. 규격이 아닙니다.
> 음량(I=-14 LUFS, TP≤-1.5dB), 자막 안전 영역, 영상 스펙은 `PROTOCOL_VIDEO_PIPELINE.md` §5.2가 이깁니다.
> 이 문서의 명령·버전·수치는 **2026-12-12에 실제로 실행해 확인**한 것입니다(끝의 `확인 이력` 참조).

---

## 0. 한눈에 — 5단계

```
① 스크립트 → 문단(=장면) 단위로 나눈 .txt
② 문단마다 edge-tts → seg_001.mp3 + seg_001.srt
③ 문단마다 ffprobe로 실제 길이(초) 측정 → timing.json
④ 측정 길이에 맞춰 영상 컷 배치 + 자막 타임코드(오프셋 누적)
⑤ ffmpeg로 BGM 믹싱 + loudnorm(I=-14, TP≤-1.5)
```

②~⑤는 이 저장소의 **`scripts/longform_tts.py`** 가 그대로 수행합니다.

```bash
python scripts/longform_tts.py script.txt --outdir build \
  --voice ko-KR-HyunsuMultilingualNeural --rate +12% \
  --bgm assets/bgm/ambience.mp3 --bgm-vol 0.09
```

산출물: `build/seg_00N.mp3·.srt`, `build/voice.mp3`, `build/narration.srt`, `build/timing.json`, `build/voice_mix.m4a`

---

## 1. 설치·확인 (먼저 3줄 진단)

무엇이 없는지부터 확인합니다. **설치돼 있다고 가정하고 명령부터 실행하지 않습니다.**

```bash
python --version                 # 3.9+ (검증: 3.12)
pip install edge-tts             # 검증: 7.3.1
pip install imageio-ffmpeg       # ffmpeg가 PATH에 없을 때만(대체용)
```

| 확인 항목 | 명령 | 정상 출력 예 |
| --- | --- | --- |
| edge-tts (CLI) | `edge-tts --version` | `7.3.1` |
| edge-tts (모듈) | `python -m edge_tts --version` | `7.3.1` |
| 한국어 보이스 | `python -m edge_tts -l` | `ko-KR-InJoonNeural` 등 3종(아래 표) |
| ffmpeg | `ffmpeg -version` | `ffmpeg version 9.0.2 …` |
| ffprobe | `ffprobe -version` | `ffprobe version …` |

- **`edge-tts` 명령을 못 찾는다**(`'edge-tts' is not recognized`, `command not found`) → **`python -m edge_tts`** 로 바꿉니다. 설치는 됐는데 Scripts 폴더가 PATH에 없는 경우가 대부분입니다.
- **`python`이 없다** → Windows는 `py -m edge_tts`(런처)도 같은 방식으로 쓸 수 있습니다.
- **ffprobe가 없다** → 길이는 `ffmpeg -hide_banner -i 파일.mp3`의 `Duration:` 줄로 읽을 수 있습니다(검증: 두 방법 모두 `00:00:05.18` 동일).
  `imageio-ffmpeg`는 **ffmpeg만 포함하고 ffprobe는 없습니다.** 경로는 `python -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())"`.
- **인터넷 필요**: `edge-tts`는 Microsoft Edge의 **온라인** TTS 서비스입니다(API 키 불필요, 오프라인 불가). 사내망·VPN에서 막히면 `--proxy` 옵션 또는 네트워크 정책 확인이 먼저입니다.

---

## 2. 한국어 뉴럴 보이스 (롱폼 권장)

`python -m edge_tts -l` 결과에서 `ko-KR`은 현재 **3종**입니다(검증 2026-12-12).

| 보이스 | 성별·성격(목록 표기) | 롱폼에서 쓰는 자리 | 권장 `--rate` |
| --- | --- | --- | --- |
| `ko-KR-HyunsuMultilingualNeural` | 남 · Friendly/Positive | **다큐·해설형 본편**(정보 전달·차분한 신뢰) | `+10%` ~ `+15%` |
| `ko-KR-InJoonNeural` | 남 · Friendly/Positive | 차분한 남성 톤, 리뷰·비교형 | `+10%` ~ `+15%` |
| `ko-KR-SunHiNeural` | 여 · Friendly/Positive | 밝은 여성 톤, 생활·정보형 | `+10%` ~ `+12%` |

- 롱폼은 **한 편에 한 보이스**를 씁니다(중간에 성별이 바뀌면 이탈).
- `--rate`는 **반드시 `%`까지** 붙입니다: `--rate=+12%`. `--rate 12`처럼 쓰면 `Invalid rate '+12'` 오류가 납니다(검증). 기본값은 `+0%`로 느리게 느껴지므로 **+10% 이상**을 권장합니다.
- `--pitch`는 기본 `+0Hz` 유지. 감정 연기는 `--pitch=+0Hz` 그대로 두고 **문장부호·문단 길이**로 만드는 편이 안정적입니다.

---

## 3. 롱폼 제작 절차

### 3.1 스크립트 작성 규칙 (`script.txt`)

- **한 문단 = 한 장면(컷)**. 문단은 **빈 줄**로 구분합니다. `# 제목` 같은 마크다운 제목 줄은 장면 라벨로 보고 **읽지 않고 건너뜁니다**.
- 한 문단은 **1~3문장, 60~150자**가 읽기 좋습니다. 문단이 길면 컷 타이밍을 잡을 수 없고, 생성도 느려집니다.
- 숫자·영문은 한국어 발음으로 읽도록 **한글 표기**를 권장: `5kg` → `오 킬로`, `2026` → `이천이십육`, `AI` → `에이아이`.
- BOM·CRLF(Windows 메모장 저장)도 그대로 읽습니다(검증).
- 참고 실측: **2,480자를 한 번에** 넣으면 6분 23초 분량이 나오고 생성에 **1분 이상** 걸립니다(60초 제한 안에 끝나지 않음, 280초 안에 완료). 그래서 **문단 분할이 속도·타이밍 둘 다에 유리**합니다.

### 3.2 문단별 생성 (수동으로 할 때)

```bash
python -m edge_tts --file p1.txt --voice ko-KR-HyunsuMultilingualNeural \
  --rate=+12% --write-media p1.mp3 --write-subtitles p1.srt --no-progress
```

- `--file`(파일 입력)을 씁니다. `--text`에 한글을 긴 문자열로 직접 넣으면 Windows 콘솔 인코딩(cp949)에서 깨질 수 있습니다.
- 파일은 **UTF-8(서명 없이)** 로 저장합니다. 서브프로세스로 부를 때는 **리스트 인자**(`["python","-m","edge_tts",...]`)로 넘기고 `shell=True`를 쓰지 않습니다.
- 결과 mp3는 **24kHz·모노·48kbps**입니다(검증). 다르게 뽑으려면 ffmpeg로 변환합니다.

### 3.3 실제 길이 측정 → 컷 타이밍

```bash
ffprobe -v error -show_entries format=duration -of csv=p=0 p1.mp3
# 5.184
```

- **측정값으로만** 컷을 배치합니다. 글자 수로 추정하지 않습니다(같은 글자수라도 쉼·숫자에서 10~20% 차이).
- 문단 사이 **무음 0.3~0.4초**를 넣으면 호흡이 생깁니다. 스크립트 기본값 `--gap 0.35`.
- 이어 붙인 뒤 누적 오프셋 = `앞 문단 길이 합 + (문단 수-1) × gap`. `-c copy`(mp3 복사)로 붙이면 frame 단위 어긋남이 생기므로 **concat 필터로 재인코딩**합니다(검증: 계획 20.028초 → 실측 20.028초, 오차 0).

### 3.4 자막 타임코드

- `--write-subtitles`가 **문장 단위 SRT**를 실제 음성 타임라인으로 만들어 줍니다(검증). 자막 시간을 손으로 계산할 필요가 없습니다.
- 문단별 SRT를 이어 붙일 때는 **문단 시작 오프셋을 더하고 번호를 다시 매깁니다**(`scripts/longform_tts.py`가 `narration.srt`로 처리).
- 롱폼 자막은 한 줄 **20~25자**, 화면당 2줄 이내로 다시 끊는 것이 읽기 좋습니다(영상 자막 규격·안전 영역은 `01` §6 및 `PROTOCOL_VIDEO_PIPELINE.md` §5.2).
- `[숫자]`·`(괄호)`·`#` 같은 기호는 자막에서 지우고 의미로 바꿉니다.

### 3.5 음성 + 앰비언스 BGM 믹싱

```bash
ffmpeg -y -i voice.mp3 -stream_loop -1 -i bgm.mp3 -filter_complex \
 "[1:a]volume=0.09,afade=t=in:st=0:d=1.5[bg];\
  [0:a][bg]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[m];\
  [m]loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=-2dB:level=false[a]" \
 -map "[a]" -ar 48000 -c:a aac -b:a 128k out.m4a
```

- **BGM 볼륨 0.08~0.10**(원본이 큰 음원이면 0.06까지). 0.1을 넘으면 말소리가 묻힙니다.
- `normalize=0`을 빼면 amix가 입력을 자동으로 줄여 **내레이션이 작아집니다.** 반드시 넣습니다.
- `loudnorm` 단일 패스는 **TP를 살짝 넘길 수 있습니다**(검증: 목표 -1.5dB인데 -1.42dB). 뒤에 `alimiter=limit=-2dB`를 붙이면 -1.90dB로 들어옵니다(검증). 최종 파일은 `loudnorm … print_format=json`으로 **한 번 더 재서** `input_i`가 -14±1, `input_tp`≤-1.5인지 확인합니다.
- BGM은 음성보다 **1~2초 일찍 페이드인**하고 마지막 2초 페이드아웃. 시작 0.3초는 무음(규격).
- `-stream_loop -1`은 BGM이 짧을 때 반복합니다. 길이는 `-t {음성 길이}`로 자릅니다.

### 3.6 검증 게이트(보고 전 필수)

| 항목 | 통과 기준 | 확인 방법 |
| --- | --- | --- |
| 문단 수 | 스크립트 문단 수 = 생성된 `seg_*.mp3` 수 | `ls build/seg_*.mp3` |
| 길이 | `voice_mix.m4a` 길이 = `timing.json.total_sec` ±0.2초 | `ffprobe` |
| 음량 | `-14 LUFS ±1`, `TP ≤ -1.5dB` | `loudnorm print_format=json` |
| 자막 | 마지막 자막 끝 ≤ 오디오 길이, 시간 역전 없음 | `narration.srt` 육안 |
| 말소리 | BGM 아래에서 또렷함(0.08~0.10) | 30초 들어보기 |
| 금지 | 제품명·가격·CTA가 내레이션에 없음 | 원고 대조 |

"파일이 생겼다"는 완료가 아닙니다. **위 표를 실측으로 채운 뒤** `status: done`입니다.

---

## 4. 흔한 오류와 대응

| 증상 | 원인 | 대응 |
| --- | --- | --- |
| `'edge-tts' is not recognized` / `command not found` | 스크립트 폴더가 PATH에 없음 | **`python -m edge_tts`** 로 실행, 또는 `py -m edge_tts` |
| `Invalid rate '+12'` | `%` 누락 | `--rate=+12%` |
| `Invalid voice '…'` | 보이스 이름 오타·미지원 | `python -m edge_tts -l` 결과에서 복사 |
| 생성이 수십 초~수 분 멈춘 듯 | 한 요청에 너무 긴 텍스트 / 네트워크 지연 | 문단(60~150자)으로 쪼개 호출, 3회 지수 백오프 |
| `403`, `Invalid response status`, `NoAudioReceived` | 일시적 서비스 거부·토큰 만료 | 1~2초 대기 후 1회 재시도, 계속되면 문단 쪼개기·시간대 변경 |
| 한글 경로·콘솔에서 글자 깨짐 | Windows cp949 | 원고를 **UTF-8 `.txt`** 로 저장→`--file`, 파이썬 `subprocess` **리스트 인자**, 필요 시 `set PYTHONIOENCODING=utf-8` / `chcp 65001` |
| `ffmpeg` 없음 | PATH 미등록 | `pip install imageio-ffmpeg` 후 경로를 `-i` 대신 절대경로로 호출(ffprobe는 없음 → `ffmpeg -i`의 `Duration:` 사용) |
| 이어붙인 음성 길이가 0.1초씩 어긋나거나 dts 경고가 납니다 | mp3 frame 패딩(`-c copy`) | `-f concat -c copy` 대신 **concat 필터로 재인코딩**(`scripts/longform_tts.py` 기본), 자막도 실측값 기준으로 생성 |
| 내레이션이 BGM에 묻힘 | `normalize` 누락·BGM 볼륨 과다 | `normalize=0` + `volume=0.08~0.10` |
| 피크가 -1.5dB 초과 | loudnorm 단일 패스 오버슈트 | `alimiter=limit=-2dB` 추가 후 재측정 |

---

## 5. 하지 않는 것

- 보이스 클론·유료 TTS 키를 이 저장소에 넣지 않습니다(공개 저장소).
- 생성한 음성 원본을 저장소 `output/`에 커밋하지 않습니다(Release 첨부·`output/`은 `.gitignore`).
- 감정 과장을 위해 `--rate`를 +20% 이상 올리지 않습니다(롱폼은 피로도가 먼저 옵니다).

---

## 확인 이력

- 확인 2026-12-12 · 실행 환경: Python 3.12, `edge-tts 7.3.1`, `ffmpeg 9.0.2`, Linux. 확인한 것: ① `python -m edge_tts -l`의 `ko-KR` 3종 이름·성별 표기 ② 출력 mp3가 24kHz·모노·48kbps ③ `--write-subtitles`가 문장 단위 SRT 생성 ④ 문단 3개를 concat 필터로 이어붙였을 때 계획 20.028초 = 실측 20.028초(오차 0) — `-c copy`로 붙이면 20.144초로 0.116초 어긋남 ⑤ `loudnorm` 단일 패스 TP -1.42dB → `alimiter=limit=-2dB` 추가 시 -1.81~-1.95dB ⑥ `imageio-ffmpeg` 바이너리의 `ffmpeg -i`로도 `Duration:` 확인 가능(ffprobe 미포함) ⑦ 2,480자 단일 요청 = 6분 23초 오디오, 생성 60초 초과.
