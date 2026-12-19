---
name: vfx-scout
description: Local VFX overlay vault, procedural FFmpeg CRT/RGB-split generator, black-screen to ProRes 4444 alpha converter, and multi-layer GameVerse compositing stacks for DaVinci Resolve and Remotion.
---

# VFX Scout & Compositing Stacks (`GameVfxAgentVault`)

## 1. Format Priority Rule
- **Alpha Overlays (UI, sparks, sprites):** `ProRes 4444 .mov` (`Alpha Mode: Premultiplied`) or `VP9 .webm` (`yuva420p`) -> `Normal`.
- **Additive Light / Energy / Burns:** Black-background `.mp4` -> `Screen` (soft) or `Add` (punchy flashes/arcs).
- **Grain / Paper / Dust:** Mid-grey (`#808080`) or white-background loops -> `Overlay` (16mm grain) or `Multiply` (paper/vignette).

## 2. Multi-Layer Stacking Quick Reference
- **CRT Portal Boot (`00:00–00:16`):** Base (`Normal`) -> Blender portal RGBA (`Normal`) -> VHS glitch (`Screen` 45%) -> CRT scanlines (`Overlay` 28%) -> `FOG_GLOW` (`Add` 35%).
- **Whip-Pan / RGB Split (`±4f` around cut):** Directional blur ramp -> `rgbashift=rh=-10:bh=10` (`Screen` 65%) -> flash burst peaking at cut frame `±0` (`Add` 50%).
- **GTA Mission Passed:** Desaturated freeze-frame (`-35%`) -> vignette (`Multiply` 45%) -> Remotion alpha title (`Normal`) -> warm glow (`Add` 30%).
- **Golden Brown Outro (skin-safe):** Slow-mo `50%` -> highlight-only red-amber halation (`Screen` 22%) -> warm leak (`Screen` 18–28%) -> 16mm grain (`Overlay` 14–18%).

## 3. CLI Usage (`scripts/vfx_scout.py`)
```powershell
python .agents/skills/vfx-scout/scripts/vfx_scout.py --gen-crt
python .agents/skills/vfx-scout/scripts/vfx_scout.py --key-alpha input.mp4 out_alpha.mov
```
