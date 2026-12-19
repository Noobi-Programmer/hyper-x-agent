---
name: visual-scout
description: High-resolution visual sourcing and CUDA quality-gating pipeline (gallery-dl Pinterest /originals/, icrawler Bing, OpenCV blur gate, SigLIP2 watermark check, BiRefNet FP16 RGBA cutouts).
---

# Visual Scout (`gallery-dl` + `icrawler` + SigLIP2 + BiRefNet)

## 1. Install (Reuse RTX 5060 CUDA venv)
```powershell
pip install gallery-dl icrawler ddgs opencv-python-headless pillow numpy requests imagehash
# torch/transformers/accelerate already live in C:\Users\abini\Assets\hyperx-vault\.sfx-venv
pip install timm kornia
```
Optional MCP (`@sunkimkk/pinterest-mcp`):
```json
{ "mcpServers": { "pinterest": { "command": "npx", "args": ["-y", "@sunkimkk/pinterest-mcp"], "env": { "MCP_PINTEREST_DOWNLOAD_DIR": "D:\\Assets\\Raw_Pins" } } } }
```

## 2. 3-Stage Pipeline (`scripts/visual_scout.py`)
1. **Scrape:** Pinterest `/originals/` via `gallery-dl --cookies-from-browser chrome` (`--source pinterest`) or high-res Bing Images (`size="large"`) via `icrawler` (`--source web`).
2. **Quality Gate:** Perceptual dedup (`imagehash` when installed), `min(w, h) >= 720`, OpenCV Laplacian sharpness (`>= 90.0`), and `prithivMLmods/Watermark-Detection-SigLIP2` (~350 MB VRAM, reject if `prob > 0.65`).
3. **Cutout:** Preserves native PNG alpha or runs `ZhengPeng7/BiRefNet` FP16 (~1.5 GB VRAM) to export clean RGBA `.png` overlays for Remotion, Blender, or DaVinci Resolve.

## 3. CLI Usage
```powershell
python .agents/skills/visual-scout/scripts/visual_scout.py --query "GTA San Andreas HUD icons transparent png" --source web --limit 15 --cutout
```
