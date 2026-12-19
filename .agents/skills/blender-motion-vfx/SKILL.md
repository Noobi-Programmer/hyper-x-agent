---
name: blender-motion-vfx
description: Automates Blender 5.2+ motion graphics, voxel islands, cloud-parting reveals, and transparent RGBA overlays for DaVinci Resolve on 8GB RTX 5060 via blender-mcp or headless blender -b.
---

# Blender 5.2+ Motion Graphics & VFX Pipeline

## 1. MCP Setup (Windows Smart App Control Safe)
```powershell
py -m pip install mcp-for-blender
py -m blender_mcp install-addon
```
In Blender: press `N` -> `BlenderMCP` tab -> `Connect / Start MCP Server`.
Agent MCP config:
```json
{ "mcpServers": { "blender": { "command": "py", "args": ["-m", "blender_mcp"] } } }
```
*(Alternative typed/headless servers: `carlosh7/blender-mcp`, `shefq/blendrelay-mcp`, `HoldMyBeer-gg/blenderwright`.)*

## 2. RTX 5060 (8GB VRAM) Render Rules
- **EEVEE (default for motion graphics):** ~0.1–0.4s/frame at 1080p60 (`< 2 GB` VRAM). Enable raytracing with screen-space trace resolution `0.5`.
- **Cycles OptiX (volumetrics/glass):** `OPTIX` GPU-only, OptiX Denoiser ON, `64–128` max samples, noise threshold `0.02`, `scene.cycles.texture_limit = '2048'`.

## 3. Transparent Alpha & Compositor VFX
- Set `scene.render.film_transparent = True` and `scene.render.image_settings.color_mode = 'RGBA'`.
- Prefer **RGBA PNG image sequences** for crash-proof DaVinci Resolve imports (or QT RLE / VP9 WebM alpha).
- Enable `scene.render.use_motion_blur = True` and add a Compositor `Glare` node (`FOG_GLOW` / `BLOOM`).

## 4. Standalone Voxel-Island + Cloud-Parting Intro
Run headless via `scripts/voxel_cloud_intro.py`:
```powershell
"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe" -b --python .agents/skills/blender-motion-vfx/scripts/voxel_cloud_intro.py
```

## 5. Free CC0 3D Assets (Poly Haven, ambientCG & `asset-gate`)
- See `references/free-3d-assets.md` for `codepawl/asset-gate` MCP config, CC0 sources, and style tags.
- Fetch HDRIs/models/textures directly with zero scraping:
  ```powershell
  python .agents/skills/blender-motion-vfx/scripts/fetch_3d_assets.py --source polyhaven --type hdris --query studio --resolution 1k --limit 1
  ```
