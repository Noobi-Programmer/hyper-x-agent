#!/usr/bin/env python3
"""
GameVfxAgentVault (vfx_scout.py)
Catalogs VFX overlays/.drfx presets, generates procedural FFmpeg CRT/RGB-split
overlays (zero flat PIL boxes), keys black-screen loops to ProRes 4444 alpha,
and emits ready-to-run FFmpeg composite commands for 1080p timelines.
"""

from __future__ import annotations

import argparse
import json
import subprocess
from pathlib import Path
from typing import Any

DEFAULT_VAULT = Path(r"C:\Users\abini\Assets\hyperx-vault\vfx_vault")


class GameVfxAgentVault:
    def __init__(self, vault_dir: Path = DEFAULT_VAULT) -> None:
        self.vault_dir = vault_dir
        self.index_path = vault_dir / "vfx_vault.json"
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.catalog: list[dict[str, Any]] = self._load_catalog()

    def _load_catalog(self) -> list[dict[str, Any]]:
        if self.index_path.exists():
            try:
                data = json.loads(self.index_path.read_text(encoding="utf-8"))
                return data if isinstance(data, list) else []
            except json.JSONDecodeError:
                return []
        return []

    def _save_catalog(self) -> None:
        self.index_path.write_text(json.dumps(self.catalog, indent=2), encoding="utf-8")

    def probe_media(self, path: Path) -> dict[str, Any]:
        cmd = [
            "ffprobe", "-v", "error", "-select_streams", "v:0",
            "-show_entries", "stream=width,height,r_frame_rate,pix_fmt,duration,codec_name",
            "-of", "json", str(path),
        ]
        out = subprocess.check_output(cmd, text=True)
        stream = (json.loads(out).get("streams") or [{}])[0]
        pix_fmt = str(stream.get("pix_fmt", ""))
        return {
            "width": int(stream.get("width") or 0),
            "height": int(stream.get("height") or 0),
            "fps": str(stream.get("r_frame_rate", "30/1")),
            "codec": str(stream.get("codec_name", "")),
            "pix_fmt": pix_fmt,
            "has_alpha": "a" in pix_fmt and pix_fmt not in ("gray", "yuv420p"),
            "duration_sec": round(float(stream.get("duration") or 0.0), 3),
        }

    def index_asset(self, file_path: Path, blend_mode: str, tags: list[str]) -> dict[str, Any]:
        info = self.probe_media(file_path) if file_path.suffix.lower() in (".mp4", ".mov", ".webm", ".mkv") else {}
        entry = {
            "file": str(file_path.resolve()),
            "ext": file_path.suffix.lower(),
            "blend_mode": "Normal" if info.get("has_alpha") else blend_mode,
            "tags": tags,
            **info,
        }
        self.catalog = [e for e in self.catalog if e.get("file") != entry["file"]]
        self.catalog.append(entry)
        self._save_catalog()
        return entry

    def black_to_prores_alpha(self, src: Path, dst: Path, similarity: float = 0.12, blend: float = 0.20) -> Path:
        """Convert black-background VFX loop to DaVinci-ready ProRes 4444 alpha .mov."""
        dst.parent.mkdir(parents=True, exist_ok=True)
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(src),
                "-vf", f"colorkey=0x000000:{similarity}:{blend},format=yuva444p10le",
                "-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le",
                str(dst),
            ],
            check=True,
        )
        self.index_asset(dst, "Normal", ["alpha", "prores4444", src.stem])
        return dst

    def generate_crt_scanline_overlay(self, out_mp4: Path, duration: float = 5.0, fps: int = 30) -> Path:
        """Generate procedural 1080p CRT scanlines + vignette + subtle rolling bar via FFmpeg."""
        out_mp4.parent.mkdir(parents=True, exist_ok=True)
        vf = (
            "format=yuv420p,"
            "geq=lum='128 + 38*sin(Y*PI/1.5) + 18*sin((Y/1080-T*0.35)*2*PI)':cb=128:cr=128,"
            "vignette=PI/4.5"
        )
        subprocess.run(
            [
                "ffmpeg", "-y", "-f", "lavfi",
                "-i", f"color=c=#808080:s=1920x1080:r={fps}:d={duration}",
                "-vf", vf, "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p",
                str(out_mp4),
            ],
            check=True,
        )
        self.index_asset(out_mp4, "Overlay", ["crt", "scanlines", "procedural", "rolling_bar"])
        return out_mp4

    def build_composite_cmd(
        self, base_clip: Path, overlay: Path, output: Path, mode: str = "screen", opacity: float = 0.5, rgb_shift: int = 0
    ) -> str:
        """Emit an exact 1080p FFmpeg composite command (Screen/Add/Overlay + optional RGB split)."""
        base_fx = f"rgbashift=rh=-{rgb_shift}:bh={rgb_shift}," if rgb_shift > 0 else ""
        filter_complex = (
            f"[0:v]{base_fx}scale=1920:1080,format=gbrp[base];"
            f"[1:v]scale=1920:1080,format=gbrp[ov];"
            f"[base][ov]blend=all_mode={mode}:all_opacity={opacity},format=yuv420p[v]"
        )
        return (
            f'ffmpeg -y -i "{base_clip}" -stream_loop -1 -i "{overlay}" '
            f'-filter_complex "{filter_complex}" -map "[v]" -map 0:a? '
            f'-shortest -c:v libx264 -crf 18 -c:a copy "{output}"'
        )


def main() -> None:
    parser = argparse.ArgumentParser(description="GameVfxAgentVault CLI")
    parser.add_argument("--gen-crt", action="store_true", help="Generate procedural 1080p CRT scanlines.")
    parser.add_argument("--key-alpha", nargs=2, metavar=("SRC", "DST"), help="Black-screen MP4 -> ProRes 4444 alpha.")
    parser.add_argument("--vault-dir", default=str(DEFAULT_VAULT))
    args = parser.parse_args()

    vault = GameVfxAgentVault(vault_dir=Path(args.vault_dir))
    if args.gen_crt:
        print(vault.generate_crt_scanline_overlay(vault.vault_dir / "crt_scanlines_1080p.mp4"))
    if args.key_alpha:
        print(vault.black_to_prores_alpha(Path(args.key_alpha[0]), Path(args.key_alpha[1])))


if __name__ == "__main__":
    main()
