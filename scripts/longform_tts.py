#!/usr/bin/env python3
"""longform_tts.py — 롱폼 내레이션(edge-tts) + 자막 + 믹싱 한 번에.

표준 절차는 docs/knowledge/longform-narration.md 를 따른다.

사용 예
    python scripts/longform_tts.py script.txt --outdir build --voice ko-KR-HyunsuMultilingualNeural --rate +12%
    python scripts/longform_tts.py script.txt --outdir build --bgm bgm.mp3 --bgm-vol 0.09

    --rate 는 "+12%", "12", "+12" 모두 받는다(% 자동 보정).
    ffprobe 가 없으면 ffmpeg 의 Duration 줄로 길이를 읽는다.

입력 script.txt: 문단은 빈 줄로 구분. 한 문단 = 한 장면/한 컷. "# 제목" 줄은 읽지 않는다.
산출물(build/):
    seg_001.mp3 seg_001.srt ...  문단별 음성·자막
    voice.mp3                    문단 사이 무음 간격을 넣어 이어 붙인 내레이션
    narration.srt                전체 타임코드 자막(오프셋 반영)
    timing.json                  문단별 시작/길이(초) — 영상 컷 편집에 그대로 사용
    voice_mix.m4a                BGM 믹싱 + loudnorm(I=-14, TP<=-1.5)(--bgm 줄 때만)
"""
import argparse
import json
import os
import re
import subprocess
import sys


def shutil_which(exe: str):
    from shutil import which
    return which(exe)


def run(cmd: list) -> str:
    """리스트 인자로 실행(Windows 한글 경로·인코딩 깨짐 방지)."""
    p = subprocess.run(cmd, capture_output=True)
    if p.returncode != 0:
        sys.stderr.write((p.stderr or b"").decode("utf-8", "replace")[-3000:])
        raise SystemExit(f"명령 실패: {' '.join(cmd[:4])} ...")
    return (p.stdout or b"").decode("utf-8", "replace")


def duration(path: str) -> float:
    """길이(초). ffprobe 우선, 없으면 ffmpeg -i 의 Duration 줄."""
    if shutil_which("ffprobe"):
        out = run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                   "-of", "csv=p=0", path]).strip()
        return round(float(out), 3)
    ff = shutil_which("ffmpeg")
    if not ff:
        raise SystemExit("ffmpeg/ffprobe 를 찾을 수 없습니다. PATH 등록 또는 pip install imageio-ffmpeg.")
    p = subprocess.run([ff, "-hide_banner", "-i", path], capture_output=True)
    text = (p.stderr or b"").decode("utf-8", "replace")
    m = re.search(r"Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)", text)
    if not m:
        raise SystemExit(f"길이를 읽지 못했습니다: {path}")
    h, mi, sec = int(m.group(1)), int(m.group(2)), float(m.group(3))
    return round(h * 3600 + mi * 60 + sec, 3)


def read_paragraphs(path: str) -> list:
    with open(path, encoding="utf-8-sig") as f:
        raw = f.read()
    # 마크다운 제목 줄(# ...)은 장면 라벨로 보고 읽지 않는다
    raw = "\n".join(l for l in raw.replace("\r\n", "\n").split("\n")
                     if not re.match(r"^\s{0,3}#{1,6}\s", l))
    blocks = re.split(r"\n\s*\n", raw)
    paras = []
    for b in blocks:
        b = b.replace("\n", " ").strip()
        b = re.sub(r"^[-*+]\s+", "", b)                 # 목록 기호 제거
        if b:
            paras.append(b)
    if not paras:
        raise SystemExit("script.txt 에 문단이 없습니다. 문단은 빈 줄로 구분하세요.")
    return paras


def parse_srt(path: str) -> list:
    """[(start_sec, end_sec, text)]"""
    with open(path, encoding="utf-8-sig") as f:
        body = f.read().replace("\r\n", "\n")
    cues = []
    for block in re.split(r"\n\s*\n", body.strip()):
        lines = [l for l in block.split("\n") if l.strip()]
        if len(lines) < 2:
            continue
        m = re.search(r"(\d+):(\d+):(\d+)[,.](\d+)\s*-->\s*(\d+):(\d+):(\d+)[,.](\d+)", lines[1])
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        start = g[0] * 3600 + g[1] * 60 + g[2] + g[3] / 1000
        end = g[4] * 3600 + g[5] * 60 + g[6] + g[7] / 1000
        cues.append((start, end, " ".join(lines[2:])))
    return cues


def fmt_ts(sec: float) -> str:
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("script")
    ap.add_argument("--outdir", default="build")
    ap.add_argument("--voice", default="ko-KR-HyunsuMultilingualNeural")
    ap.add_argument("--rate", default="+12%")
    ap.add_argument("--pitch", default="+0Hz")
    ap.add_argument("--gap", type=float, default=0.35, help="문단 사이 무음(초)")
    ap.add_argument("--bgm", default=None, help="앰비언스 BGM 파일(없으면 건너뜀)")
    ap.add_argument("--bgm-vol", type=float, default=0.09, help="BGM 볼륨 0.06~0.12 권장")
    ap.add_argument("--lufs", default="-14")
    ap.add_argument("--endpad", type=float, default=0.8, help="마지막 문단 뒤 여운(초)")
    a = ap.parse_args()

    if not shutil_which("ffmpeg"):
        raise SystemExit("ffmpeg 를 찾을 수 없습니다. PATH에 추가하거나 pip install imageio-ffmpeg 하세요.")

    os.makedirs(a.outdir, exist_ok=True)
    paras = read_paragraphs(a.script)
    rate = a.rate.strip()
    if not rate.startswith(("+", "-")):
        rate = "+" + rate
    if not rate.endswith("%"):
        rate += "%"

    # 1) 문단별 음성 + 자막
    segs, cues_all, cursor = [], [], 0.0
    for i, text in enumerate(paras, 1):
        tag = f"seg_{i:03d}"
        txt = os.path.join(a.outdir, tag + ".txt")
        mp3 = os.path.join(a.outdir, tag + ".mp3")
        srt = os.path.join(a.outdir, tag + ".srt")
        with open(txt, "w", encoding="utf-8", newline="\n") as f:
            f.write(text + "\n")
        run([sys.executable, "-m", "edge_tts", "--file", txt, "--voice", a.voice,
             f"--rate={rate}", f"--pitch={a.pitch}",
             "--write-media", mp3, "--write-subtitles", srt, "--no-progress"])
        d = duration(mp3)
        segs.append(mp3)
        for s, e, t in parse_srt(srt):
            cues_all.append((s + cursor, e + cursor, t))
        print(f"[{i:03d}] {d:6.2f}s  {text[:40]}")
        cursor += d + a.gap
        if i < len(paras):
            segs.append(None)  # 무음 자리표시

    total = round(cursor - a.gap + a.endpad, 3)

    # 2) 무음 파일 + 이어 붙이기
    gapfile = os.path.join(a.outdir, "_gap.mp3")
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "anullsrc=r=24000:cl=mono", "-t", f"{a.gap:.3f}",
         "-c:a", "libmp3lame", "-b:a", "48k", gapfile])
    endfile = os.path.join(a.outdir, "_end.mp3")
    run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
         "-i", "anullsrc=r=24000:cl=mono", "-t", f"{a.endpad:.3f}",
         "-c:a", "libmp3lame", "-b:a", "48k", endfile])

    files = [os.path.abspath(s or gapfile) for s in segs] + [os.path.abspath(endfile)]
    voice = os.path.join(a.outdir, "voice.mp3")
    cmd = ["ffmpeg", "-y", "-v", "error"]
    for f in files:
        cmd += ["-i", f]
    chain = "".join(f"[{i}:a]" for i in range(len(files)))
    cmd += ["-filter_complex", f"{chain}concat=n={len(files)}:v=0:a=1[a]",
            "-map", "[a]", "-c:a", "libmp3lame", "-b:a", "96k", voice]
    run(cmd)

    # 3) 자막 합치기(오프셋 반영) + timing.json
    with open(os.path.join(a.outdir, "narration.srt"), "w", encoding="utf-8") as f:
        for n, (s, e, t) in enumerate(cues_all, 1):
            f.write(f"{n}\n{fmt_ts(s)} --> {fmt_ts(e)}\n{t}\n\n")

    timing = {"voice": a.voice, "rate": rate, "gap_sec": a.gap,
              "total_sec": duration(voice),
              "plan_total_sec": total,
              "segments": []}
    cur = 0.0
    for i, s in enumerate([x for x in segs if x], 1):
        d = duration(s)
        timing["segments"].append({"index": i, "start": round(cur, 3),
                                   "end": round(cur + d, 3), "dur": d,
                                   "text": paras[i - 1]})
        cur += d + a.gap
    with open(os.path.join(a.outdir, "timing.json"), "w", encoding="utf-8") as f:
        json.dump(timing, f, ensure_ascii=False, indent=2)

    # 4) BGM 믹싱 + 음량 정규화
    if a.bgm:
        if not os.path.exists(a.bgm):
            raise SystemExit(f"BGM 파일이 없습니다: {a.bgm}")
        mix = os.path.join(a.outdir, "voice_mix.m4a")
        filt = (f"[1:a]volume={a.bgm_vol},afade=t=in:st=0:d=1.5[bg];"
                f"[0:a][bg]amix=inputs=2:duration=first:dropout_transition=0:normalize=0[m];"
                f"[m]loudnorm=I={a.lufs}:TP=-1.5:LRA=11,alimiter=limit=-2dB:level=false[a]")
        run(["ffmpeg", "-y", "-v", "error", "-i", voice,
             "-stream_loop", "-1", "-i", a.bgm,
             "-filter_complex", filt, "-map", "[a]",
             "-t", f"{timing['total_sec']:.3f}",
             "-ar", "48000", "-c:a", "aac", "-b:a", "128k", mix])
        timing["mix"] = mix
        timing["mix_sec"] = duration(mix)
        print(f"믹싱 완료: {mix} ({timing['mix_sec']}s)")

    print(json.dumps({k: v for k, v in timing.items() if k != "segments"},
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
