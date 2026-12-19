#!/usr/bin/env python3
"""
3-Stage Visual Scout Pipeline (Windows + RTX 5060 8GB VRAM):
  1. Scrape: gallery-dl (Pinterest /originals/) or icrawler (Bing size=large)
  2. Quality Gate: perceptual dedup (optional imagehash), min-res >= 720px,
     OpenCV Laplacian blur check, SigLIP2 watermark detection
  3. Cutout: preserve native PNG alpha or run BiRefNet FP16 -> RGBA PNG
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import urllib.parse
from pathlib import Path
from typing import Any


class VisualScoutPipeline:
    def __init__(self, min_res: int = 720, blur_thresh: float = 90.0, use_gpu_models: bool = True) -> None:
        self.min_res = min_res
        self.blur_thresh = blur_thresh
        self.use_gpu_models = use_gpu_models
        self._seen_hashes: set[str] = set()
        self._models_loaded = False
        self.device = "cpu"
        self.dtype: Any = None
        self.wm_proc: Any = None
        self.wm_model: Any = None
        self.seg_model: Any = None
        self.seg_tf: Any = None

    def _load_models(self, need_cutout: bool) -> None:
        if self._models_loaded or not self.use_gpu_models:
            return
        import torch
        from torchvision import transforms
        from transformers import (
            AutoImageProcessor,
            AutoModelForImageClassification,
            AutoModelForImageSegmentation,
        )

        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        self.dtype = torch.float16 if self.device == "cuda" else torch.float32

        wm_id = "prithivMLmods/Watermark-Detection-SigLIP2"
        self.wm_proc = AutoImageProcessor.from_pretrained(wm_id)
        self.wm_model = AutoModelForImageClassification.from_pretrained(wm_id, torch_dtype=self.dtype).to(self.device).eval()

        if need_cutout:
            self.seg_model = (
                AutoModelForImageSegmentation.from_pretrained("ZhengPeng7/BiRefNet", trust_remote_code=True)
                .to(self.device, dtype=self.dtype)
                .eval()
            )
            self.seg_tf = transforms.Compose(
                [
                    transforms.Resize((1024, 1024)),
                    transforms.ToTensor(),
                    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225]),
                ]
            )
        self._models_loaded = True

    def scrape_pinterest(self, query_or_url: str, raw_dir: Path, limit: int = 20, browser: str = "chrome") -> None:
        if not shutil.which("gallery-dl"):
            raise SystemExit("gallery-dl not installed. Run: pip install gallery-dl")
        raw_dir.mkdir(parents=True, exist_ok=True)
        url = (
            query_or_url
            if query_or_url.startswith("http")
            else f"https://www.pinterest.com/search/pins/?q={urllib.parse.quote(query_or_url)}"
        )
        subprocess.run(
            ["gallery-dl", "--cookies-from-browser", browser, "--range", f"1-{limit}", "-D", str(raw_dir), url],
            check=False,
        )

    def scrape_web_fallback(self, query: str, raw_dir: Path, limit: int = 20) -> None:
        try:
            from icrawler.builtin import BingImageCrawler
        except ImportError as exc:
            raise SystemExit("icrawler not installed. Run: pip install icrawler") from exc
        raw_dir.mkdir(parents=True, exist_ok=True)
        crawler = BingImageCrawler(downloader_threads=4, storage={"root_dir": str(raw_dir)})
        crawler.crawl(keyword=query, filters={"size": "large"}, max_num=limit)

    def _is_duplicate(self, pil_img: Any) -> bool:
        try:
            import imagehash
        except ImportError:
            return False
        ph = str(imagehash.phash(pil_img))
        if ph in self._seen_hashes:
            return True
        self._seen_hashes.add(ph)
        return False

    def passes_quality_gate(self, img_path: Path, check_watermark: bool = True) -> tuple[bool, str]:
        import cv2
        import numpy as np
        from PIL import Image

        try:
            pil_img = Image.open(img_path).convert("RGB")
        except Exception:
            return False, "corrupt_file"

        w, h = pil_img.size
        if min(w, h) < self.min_res:
            return False, f"low_res_{w}x{h}"

        if self._is_duplicate(pil_img):
            return False, "perceptual_duplicate"

        gray = cv2.cvtColor(np.array(pil_img), cv2.COLOR_RGB2GRAY)
        sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())
        if sharpness < self.blur_thresh:
            return False, f"blurry_{sharpness:.1f}"

        if check_watermark and self.wm_model is not None and self.wm_proc is not None:
            import torch

            inputs = self.wm_proc(images=pil_img, return_tensors="pt").to(self.device, dtype=self.dtype)
            with torch.no_grad():
                logits = self.wm_model(**inputs).logits
                probs = torch.softmax(logits, dim=-1)[0]
            if float(probs[1].item()) > 0.65:
                return False, f"watermarked_{probs[1].item():.2f}"

        return True, "ok"

    def export_rgba_png(self, img_path: Path, out_path: Path) -> None:
        from PIL import Image

        orig = Image.open(img_path).convert("RGBA")
        if orig.getchannel("A").getextrema()[0] < 250:
            orig.save(out_path, "PNG")
            return

        if self.seg_model is None or self.seg_tf is None:
            orig.save(out_path, "PNG")
            return

        import torch
        from torchvision import transforms

        rgb = orig.convert("RGB")
        inp = self.seg_tf(rgb).unsqueeze(0).to(self.device, dtype=self.dtype)
        with torch.no_grad():
            pred = self.seg_model(inp)[-1].sigmoid().cpu()
        mask = transforms.ToPILImage()(pred[0].squeeze()).resize(rgb.size, Image.BILINEAR)
        rgb.putalpha(mask)
        rgb.save(out_path, "PNG")

    def run(
        self,
        query: str,
        work_dir: Path,
        source: str = "web",
        limit: int = 15,
        cutout: bool = True,
        check_watermark: bool = True,
        browser: str = "chrome",
    ) -> int:
        raw_dir = work_dir / "raw"
        clean_dir = work_dir / "production_ready"
        clean_dir.mkdir(parents=True, exist_ok=True)

        if source == "pinterest":
            self.scrape_pinterest(query, raw_dir, limit=limit, browser=browser)
        else:
            self.scrape_web_fallback(query, raw_dir, limit=limit)

        self._load_models(need_cutout=cutout)
        accepted = 0
        for fpath in sorted(p for p in raw_dir.iterdir() if p.is_file()):
            if fpath.suffix.lower() in (".mp4", ".gif"):
                shutil.copy2(fpath, clean_dir / fpath.name)
                accepted += 1
                continue
            passed, reason = self.passes_quality_gate(fpath, check_watermark=check_watermark)
            if not passed:
                print(f"[REJECT] {fpath.name} -> {reason}")
                continue
            out_path = clean_dir / f"{fpath.stem}.png"
            if cutout:
                self.export_rgba_png(fpath, out_path)
            else:
                from PIL import Image
                Image.open(fpath).convert("RGBA").save(out_path, "PNG")
            accepted += 1
            print(f"[PASS] {out_path.name}")

        print(f"[DONE] {accepted} production-ready assets saved to {clean_dir}")
        return accepted


def main() -> None:
    parser = argparse.ArgumentParser(description="High-res visual scout with quality gating & BiRefNet cutouts.")
    parser.add_argument("--query", required=True, help="Search query or Pinterest board URL.")
    parser.add_argument("--source", choices=["pinterest", "web"], default="web")
    parser.add_argument("--work-dir", default="./assets_visual_scout")
    parser.add_argument("--limit", type=int, default=15)
    parser.add_argument("--min-res", type=int, default=720)
    parser.add_argument("--blur-thresh", type=float, default=90.0)
    parser.add_argument("--cutout", action="store_true", help="Run BiRefNet FP16 alpha cutout.")
    parser.add_argument("--no-watermark-check", action="store_true", help="Skip SigLIP2 watermark check.")
    parser.add_argument("--browser", default="chrome", help="Browser for gallery-dl cookies.")
    args = parser.parse_args()

    scout = VisualScoutPipeline(
        min_res=args.min_res,
        blur_thresh=args.blur_thresh,
        use_gpu_models=args.cutout or not args.no_watermark_check,
    )
    scout.run(
        query=args.query,
        work_dir=Path(args.work_dir),
        source=args.source,
        limit=args.limit,
        cutout=args.cutout,
        check_watermark=not args.no_watermark_check,
        browser=args.browser,
    )


if __name__ == "__main__":
    main()
