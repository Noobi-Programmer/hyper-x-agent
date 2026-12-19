#!/usr/bin/env python3
"""
Game Audio SFX Vault & Normalizer (DaVinci Resolve 48kHz 24-bit stereo WAV):
  - Fetches CC0 sounds via Freesound API v2 (FREESOUND_API_KEY env var)
  - Slices short reference bursts via yt-dlp + FFmpeg
  - Trims silence (-45 dB), peak-normalizes to -1.0 dBFS, indexes spectral centroid
    and duration into sfx_vault.json
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_VAULT = Path(r"C:\Users\abini\Assets\hyperx-vault\sfx")


class GameAudioAgentVault:
    def __init__(self, vault_dir: Path = DEFAULT_VAULT, freesound_api_key: str | None = None) -> None:
        self.vault_dir = vault_dir
        self.api_key = freesound_api_key or os.getenv("FREESOUND_API_KEY", "")
        self.index_path = vault_dir / "sfx_vault.json"
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.catalog = self._load_catalog()

    def _load_catalog(self) -> list[dict[str, Any]]:
        if self.index_path.exists():
            try:
                loaded = json.loads(self.index_path.read_text(encoding="utf-8"))
                return loaded if isinstance(loaded, list) else []
            except json.JSONDecodeError:
                return []
        return []

    def _save_catalog(self) -> None:
        self.index_path.write_text(json.dumps(self.catalog, indent=2), encoding="utf-8")

    def process_and_index(self, src_path: Path, dst_path: Path, category: str, title: str, tags: list[str]) -> None:
        import librosa
        import numpy as np
        import soundfile as sf

        y, _sr = librosa.load(str(src_path), sr=48000, mono=False)
        if y.ndim == 1:
            y = np.vstack([y, y])
        _, idx = librosa.effects.trim(y[0], top_db=45)
        y_trimmed = y[:, idx[0] : idx[1]] if idx[1] > idx[0] else y
        peak = float(np.max(np.abs(y_trimmed)))
        if peak > 0:
            y_trimmed = y_trimmed * (0.89125 / peak)  # -1.0 dBFS

        dst_path.parent.mkdir(parents=True, exist_ok=True)
        sf.write(str(dst_path), y_trimmed.T, 48000, subtype="PCM_24")
        duration = round(y_trimmed.shape[1] / 48000.0, 3)
        centroid = round(float(np.mean(librosa.feature.spectral_centroid(y=y_trimmed[0], sr=48000))), 1)
        self.catalog.append(
            {
                "file": str(dst_path.resolve()),
                "category": category,
                "title": title,
                "duration_sec": duration,
                "brightness_hz": centroid,
                "tags": tags[:10],
            }
        )
        self._save_catalog()
        print(f"[INDEXED] {dst_path.name} ({duration}s | {centroid} Hz)")

    def fetch_freesound_cc0(self, query: str, category: str, limit: int = 5) -> None:
        if not self.api_key:
            raise SystemExit("Set FREESOUND_API_KEY environment variable to search Freesound API v2.")
        params = urllib.parse.urlencode(
            {
                "query": query,
                "filter": 'license:"Creative Commons 0" duration:[0.05 TO 12.0]',
                "fields": "id,name,previews,duration,tags",
                "page_size": limit,
                "token": self.api_key,
            }
        )
        url = f"https://freesound.org/apiv2/search/text/?{params}"
        with urllib.request.urlopen(url, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))

        cat_dir = self.vault_dir / category
        cat_dir.mkdir(parents=True, exist_ok=True)
        for item in data.get("results", []):
            previews = item.get("previews", {})
            hq_url = previews.get("preview-hq-ogg") or previews.get("preview-hq-mp3")
            if not hq_url:
                continue
            raw_path = cat_dir / f"fs_{item['id']}_raw.ogg"
            clean_path = cat_dir / f"fs_{item['id']}.wav"
            with urllib.request.urlopen(hq_url, timeout=15) as audio_resp:
                raw_path.write_bytes(audio_resp.read())
            self.process_and_index(raw_path, clean_path, category, str(item["name"]), list(item.get("tags", [])))
            raw_path.unlink(missing_ok=True)

    def extract_youtube_sfx_burst(self, yt_url: str, start_sec: float, duration_sec: float, name: str, category: str) -> None:
        cat_dir = self.vault_dir / category
        cat_dir.mkdir(parents=True, exist_ok=True)
        temp_wav = cat_dir / f"{name}_temp.wav"
        clean_wav = cat_dir / f"{name}.wav"
        stream_url = subprocess.check_output(["yt-dlp", "-f", "bestaudio", "-g", yt_url], text=True).strip().splitlines()[0]
        subprocess.run(
            ["ffmpeg", "-y", "-ss", str(start_sec), "-t", str(duration_sec), "-i", stream_url, "-ar", "48000", "-ac", "2", str(temp_wav)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        self.process_and_index(temp_wav, clean_wav, category, name, ["yt_ref", category])
        temp_wav.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch, normalize (48kHz 24-bit WAV), and index CC0 SFX.")
    parser.add_argument("--mode", choices=["freesound", "youtube", "index"], required=True)
    parser.add_argument("--vault-dir", default=str(DEFAULT_VAULT))
    parser.add_argument("--category", default="ui_blips")
    parser.add_argument("--query", default="retro menu blip")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--yt-url", default="")
    parser.add_argument("--start", type=float, default=0.0)
    parser.add_argument("--duration", type=float, default=2.0)
    parser.add_argument("--name", default="sfx_burst")
    parser.add_argument("--file", default="", help="Local audio file for --mode index.")
    args = parser.parse_args()

    vault = GameAudioAgentVault(vault_dir=Path(args.vault_dir))
    if args.mode == "freesound":
        vault.fetch_freesound_cc0(args.query, args.category, args.limit)
    elif args.mode == "youtube":
        if not args.yt_url:
            raise SystemExit("--yt-url is required for --mode youtube")
        vault.extract_youtube_sfx_burst(args.yt_url, args.start, args.duration, args.name, args.category)
    else:
        if not args.file:
            raise SystemExit("--file is required for --mode index")
        src = Path(args.file)
        dst = Path(args.vault_dir) / args.category / f"{src.stem}_nle.wav"
        vault.process_and_index(src, dst, args.category, args.name or src.stem, [args.category])


if __name__ == "__main__":
    main()
