#!/usr/bin/env python3
"""
Query Poly Haven and ambientCG public CC0 JSON APIs to download .glb models,
.hdr HDRIs, and PBR texture .zip packs straight into a local Blender asset folder.
"""

from __future__ import annotations

import argparse
import json
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_OUT = Path(r"C:\Users\abini\Assets\hyperx-vault\3d-assets")
USER_AGENT = "hyperxagent-3d-fetcher/1.0"


def _get_json(url: str, timeout: int = 15) -> Any:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def _download_file(url: str, dest: Path, timeout: int = 60) -> Path:
    dest.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        dest.write_bytes(resp.read())
    return dest


def fetch_polyhaven(query: str, asset_type: str, resolution: str, limit: int, out_dir: Path, dry_run: bool) -> list[Path]:
    url = f"https://api.polyhaven.com/assets?t={urllib.parse.quote(asset_type)}"
    catalog = _get_json(url)
    terms = [t for t in query.lower().split() if t]
    matches: list[tuple[str, dict[str, Any]]] = []
    for asset_id, meta in catalog.items():
        haystack = f"{asset_id} {meta.get('name', '')} {' '.join(meta.get('tags', []))}".lower()
        if not terms or all(t in haystack for t in terms):
            matches.append((asset_id, meta))
        if len(matches) >= limit:
            break

    saved: list[Path] = []
    for asset_id, _meta in matches:
        files = _get_json(f"https://api.polyhaven.com/files/{urllib.parse.quote(asset_id)}")
        dl_url: str | None = None
        ext = ".bin"
        if asset_type == "hdris":
            dl_url = files.get("hdri", {}).get(resolution, {}).get("hdr", {}).get("url")
            ext = ".hdr"
        elif asset_type == "models":
            node = files.get("gltf", {}).get(resolution, {}) or files.get("gltf", {}).get("1k", {})
            dl_url = node.get("gltf", {}).get("url") or node.get("glb", {}).get("url")
            ext = ".glb" if (dl_url or "").endswith(".glb") else ".gltf"
        else:
            node = files.get("Diffuse", {}).get(resolution, {}) or files.get("Diffuse", {}).get("1k", {})
            dl_url = node.get("png", {}).get("url") or node.get("jpg", {}).get("url")
            ext = ".png" if (dl_url or "").endswith(".png") else ".jpg"

        if not dl_url:
            print(f"[SKIP] No {resolution} file for polyhaven:{asset_id}")
            continue
        dest = out_dir / "polyhaven" / asset_type / f"{asset_id}_{resolution}{ext}"
        if dry_run:
            print(f"[DRY-RUN] {asset_id} -> {dl_url}")
            continue
        _download_file(dl_url, dest)
        saved.append(dest)
        print(f"[OK] Poly Haven -> {dest}")
    return saved


def fetch_ambientcg(query: str, resolution: str, limit: int, out_dir: Path, dry_run: bool) -> list[Path]:
    q = urllib.parse.quote(query)
    url = f"https://ambientcg.com/api/v2/full_json?q={q}&type=Material&include=downloadData&limit={limit}"
    data = _get_json(url)
    saved: list[Path] = []
    for asset in data.get("foundAssets", [])[:limit]:
        asset_id = str(asset.get("assetId", "material"))
        folders = asset.get("downloadFolders", {}).get("default", {}).get("downloadFiletypeCategories", {})
        zips = folders.get("zip", {}).get("downloads", [])
        chosen = next((z for z in zips if resolution.upper() in str(z.get("attribute", "")).upper()), zips[0] if zips else None)
        if not chosen or not chosen.get("downloadLink"):
            print(f"[SKIP] No zip for ambientcg:{asset_id}")
            continue
        dl_url = str(chosen["downloadLink"])
        dest = out_dir / "ambientcg" / f"{asset_id}_{resolution}.zip"
        if dry_run:
            print(f"[DRY-RUN] {asset_id} -> {dl_url}")
            continue
        _download_file(dl_url, dest)
        saved.append(dest)
        print(f"[OK] ambientCG -> {dest}")
    return saved


def main() -> None:
    parser = argparse.ArgumentParser(description="Download CC0 3D models, HDRIs, and PBR textures.")
    parser.add_argument("--source", choices=["polyhaven", "ambientcg"], default="polyhaven")
    parser.add_argument("--type", dest="asset_type", choices=["models", "hdris", "textures"], default="hdris")
    parser.add_argument("--query", default="studio", help="Search keywords.")
    parser.add_argument("--resolution", choices=["1k", "2k", "4k"], default="1k")
    parser.add_argument("--limit", type=int, default=2)
    parser.add_argument("--out-dir", default=str(DEFAULT_OUT))
    parser.add_argument("--dry-run", action="store_true", help="Print resolved download URLs without downloading.")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    if args.source == "polyhaven":
        fetch_polyhaven(args.query, args.asset_type, args.resolution, args.limit, out_dir, args.dry_run)
    else:
        fetch_ambientcg(args.query, args.resolution, args.limit, out_dir, args.dry_run)


if __name__ == "__main__":
    main()
