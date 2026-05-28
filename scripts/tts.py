"""Pluggable text-to-speech: Kokoro (local, default) or ElevenLabs (API).

CLI:  python tts.py <input.txt> <output.mp3> [engine]
Lib:  from tts import synthesize; synthesize(text, "out.mp3")
"""
import os
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import config


def _chunks(text, max_chars=400):
    """Split text into sentence-aligned chunks under max_chars."""
    text = re.sub(r"\s+", " ", text).strip()
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks, cur = [], ""
    for s in sentences:
        if not s:
            continue
        if len(cur) + len(s) + 1 <= max_chars:
            cur = (cur + " " + s).strip()
        else:
            if cur:
                chunks.append(cur)
            if len(s) <= max_chars:
                cur = s
            else:
                for i in range(0, len(s), max_chars):
                    chunks.append(s[i : i + max_chars])
                cur = ""
    if cur:
        chunks.append(cur)
    return chunks


def _to_int16(samples):
    samples = np.asarray(samples, dtype=np.float32)
    samples = np.clip(samples, -1.0, 1.0)
    return (samples * 32767.0).astype(np.int16)


def _encode_mp3(pcm_int16, sample_rate, out_path):
    import lameenc

    enc = lameenc.Encoder()
    enc.set_bit_rate(config.MP3_BITRATE_KBPS)
    enc.set_in_sample_rate(int(sample_rate))
    enc.set_channels(1)
    enc.set_quality(2)
    data = enc.encode(pcm_int16.tobytes())
    data += enc.flush()
    Path(out_path).write_bytes(data)


_WORKER = {}


def _model_path():
    models = sorted(config.MODELS.glob("kokoro-*.onnx"))
    if not models:
        raise FileNotFoundError(
            f"No Kokoro model in {config.MODELS}. Run scripts/install_pkgs.sh first."
        )
    return str(models[0]), str(config.MODELS / "voices-v1.0.bin")


def _force_ort_threads(n):
    """Make kokoro-onnx's InferenceSession use exactly `n` intra-op threads."""
    import onnxruntime as ort

    if not getattr(ort, "_murph_patched", False):
        orig = ort.InferenceSession

        def patched(*args, **kwargs):
            if "sess_options" not in kwargs:
                so = ort.SessionOptions()
                so.intra_op_num_threads = ort._murph_threads
                so.inter_op_num_threads = 1
                kwargs["sess_options"] = so
            return orig(*args, **kwargs)

        ort.InferenceSession = patched
        ort._murph_patched = True
    ort._murph_threads = int(n)


def _init_worker(model_path, voices_path, threads):
    _force_ort_threads(threads)
    from kokoro_onnx import Kokoro

    _WORKER["k"] = Kokoro(model_path, voices_path)


def _synth_chunk(args):
    idx, text = args
    samples, sr = _WORKER["k"].create(
        text, voice=config.KOKORO_VOICE, speed=config.KOKORO_SPEED, lang="en-us"
    )
    return idx, np.asarray(samples, dtype=np.float32), int(sr)


def _kokoro(text, out_path, jobs=None):
    import multiprocessing as mp

    model_path, voices_path = _model_path()
    chunks = list(enumerate(_chunks(text)))
    cpu = os.cpu_count() or 1
    jobs = jobs or config.TTS_JOBS or cpu
    jobs = max(1, min(jobs, cpu, len(chunks)))

    if jobs == 1:
        _init_worker(model_path, voices_path, cpu)
        results = [_synth_chunk(c) for c in chunks]
    else:
        ctx = mp.get_context("spawn")
        with ctx.Pool(
            processes=jobs,
            initializer=_init_worker,
            initargs=(model_path, voices_path, 1),
        ) as pool:
            results = pool.map(_synth_chunk, chunks, chunksize=1)

    results.sort(key=lambda r: r[0])
    sr = results[0][2] if results else config.SAMPLE_RATE
    gap = np.zeros(int(sr * 0.18), dtype=np.float32)
    pieces = []
    for _, samples, _sr in results:
        pieces.append(samples)
        pieces.append(gap)
    audio = np.concatenate(pieces) if pieces else np.zeros(1, dtype=np.float32)
    _encode_mp3(_to_int16(audio), sr, out_path)
    return out_path


def _elevenlabs(text, out_path):
    import requests

    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        raise RuntimeError("ELEVENLABS_API_KEY is not set.")
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{config.ELEVENLABS_VOICE_ID}"
    headers = {"xi-api-key": key, "accept": "audio/mpeg", "content-type": "application/json"}
    out = b""
    for ch in _chunks(text, max_chars=2400):
        resp = requests.post(
            url,
            params={"output_format": "mp3_44100_64"},
            headers=headers,
            json={"text": ch, "model_id": config.ELEVENLABS_MODEL},
            timeout=180,
        )
        resp.raise_for_status()
        out += resp.content
    Path(out_path).write_bytes(out)
    return out_path


def synthesize(text, out_path, engine=None):
    """Render `text` to an MP3 at `out_path`. Returns the path."""
    engine = (engine or config.TTS_ENGINE).lower()
    text = (text or "").strip()
    if not text:
        raise ValueError("Empty text passed to synthesize().")
    out_path = str(out_path)
    if engine == "elevenlabs":
        return _elevenlabs(text, out_path)
    return _kokoro(text, out_path)


def main():
    if len(sys.argv) < 3:
        print("usage: python tts.py <input.txt> <output.mp3> [engine]", file=sys.stderr)
        sys.exit(2)
    in_path, out_path = sys.argv[1], sys.argv[2]
    engine = sys.argv[3] if len(sys.argv) > 3 else None
    text = Path(in_path).read_text(encoding="utf-8")
    synthesize(text, out_path, engine=engine)
    size = Path(out_path).stat().st_size
    print(f"wrote {out_path} ({size/1024:.0f} KB) via {engine or config.TTS_ENGINE}")


if __name__ == "__main__":
    main()
