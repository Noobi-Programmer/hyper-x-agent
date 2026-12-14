#!/usr/bin/env python3
"""
Local 8GB-VRAM SFX generator using TangoFlux (text-to-SFX) or MMAudio (--video).
Post-processes audio with FFmpeg into 48kHz 24-bit stereo WAVs for DaVinci Resolve.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
from pathlib import Path


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "_", text.lower()).strip("_")
    return (slug[:48] or "sfx_clip").strip("_")


def postprocess_for_davinci(raw_wav: Path, final_wav: Path) -> None:
    if not shutil.which("ffmpeg"):
        raise SystemExit("ffmpeg not found on PATH. Install FFmpeg to normalize SFX to 48kHz 24-bit WAV.")

    # Trim leading/trailing silence, add 15ms fade-in/out, peak-normalize to -3dB
    filter_chain = (
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-50dB,"
        "areverse,"
        "silenceremove=start_periods=1:start_silence=0.05:start_threshold=-50dB,"
        "areverse,"
        "afade=t=in:st=0:d=0.015,"
        "areverse,afade=t=in:st=0:d=0.015,areverse,"
        "loudnorm=I=-14:TP=-3.0:LRA=11"
    )
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(raw_wav),
            "-af",
            filter_chain,
            "-ar",
            "48000",
            "-ac",
            "2",
            "-c:a",
            "pcm_s24le",
            str(final_wav),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )


def generate_with_tangoflux(prompt: str, duration: float, steps: int, raw_wav: Path) -> None:
    try:
        import soundfile as sf
        import torch
        from tangoflux import TangoFluxInference
    except ImportError as exc:
        raise SystemExit(
            "Missing TangoFlux/PyTorch dependencies. Install via:\n"
            "  pip install -r .agents/skills/local-sfx-generator/requirements.txt"
        ) from exc

    clamped_duration = max(1.0, min(5.0, duration))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = TangoFluxInference(name="declare-lab/TangoFlux", device=device)

    try:
        if hasattr(model, "offload_model_to_cpu"):
            model.offload_model_to_cpu()

        with torch.inference_mode():
            if device == "cuda":
                with torch.amp.autocast("cuda", dtype=torch.float16):
                    audio = model.generate(prompt, steps=steps, duration=clamped_duration)
            else:
                audio = model.generate(prompt, steps=steps, duration=clamped_duration)

        if audio.dim() == 1:
            audio = audio.unsqueeze(0)
        sf.write(str(raw_wav), audio.detach().cpu().float().numpy().T, 44100)
        if device == "cuda":
            peak_gb = torch.cuda.max_memory_allocated() / (1024**3)
            print(f"[INFO] Peak CUDA VRAM allocated: {peak_gb:.2f} GB")
    finally:
        if torch.cuda.is_available():
            torch.cuda.empty_cache()


def generate_with_mmaudio(video_path: Path, prompt: str, duration: float, steps: int, raw_wav: Path) -> None:
    if not video_path.exists():
        raise SystemExit(f"Video file not found: {video_path}")
    try:
        import mmaudio  # noqa: F401
    except ImportError as exc:
        raise SystemExit(
            "MMAudio is not installed for --video foley mode. Install MMAudio or omit --video to use TangoFlux."
        ) from exc
    raise SystemExit(
        "MMAudio CLI integration requires local model weights; run MMAudio inference on "
        f"{video_path} with prompt '{prompt}' ({duration}s, {steps} steps) and pipe output to {raw_wav}."
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate 48kHz 24-bit DaVinci-ready SFX locally.")
    parser.add_argument("--prompt", required=True, help="Detailed acoustic SFX prompt (dry studio foley).")
    parser.add_argument("--duration", type=float, default=2.0, help="Duration in seconds (clamped 1.0-5.0).")
    parser.add_argument("--steps", type=int, default=35, help="Inference steps (25-50 recommended).")
    parser.add_argument("--video", default="", help="Optional muted B-roll video path to route to MMAudio.")
    parser.add_argument("--out-dir", default="./media/sfx_generated", help="Output directory for final WAVs.")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    slug = slugify(args.prompt)
    raw_wav = out_dir / f"{slug}_raw.wav"
    final_wav = out_dir / f"{slug}.wav"

    if args.video:
        generate_with_mmaudio(Path(args.video), args.prompt, args.duration, args.steps, raw_wav)
    else:
        generate_with_tangoflux(args.prompt, args.duration, args.steps, raw_wav)

    postprocess_for_davinci(raw_wav, final_wav)
    if raw_wav.exists():
        raw_wav.unlink()
    print(f"[OK] DaVinci-ready SFX saved: {final_wav}")


if __name__ == "__main__":
    main()
