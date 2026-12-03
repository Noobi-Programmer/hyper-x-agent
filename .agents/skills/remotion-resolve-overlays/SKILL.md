---
name: remotion-resolve-overlays
description: General-purpose Remotion motion-graphics skill that renders transparent-alpha (ProRes 4444 / WebM) overlays—lower thirds, kinetic captions, callouts, counters, and transitions—ready for DaVinci Resolve timelines.
---

# Remotion Overlays for DaVinci Resolve

## Overlay Categories
- **Lower Thirds & Speaker Badges:** Glassmorphic or high-contrast name/title bars on bottom-left/bottom-center safe zones.
- **Kinetic Captions & Callouts:** Word-by-word highlight captions, pop-in arrows, and UI tooltips.
- **Data & HUD Widgets:** Animated counters, progress bars, KPI cards, and chart reveals.
- **Stinger Transitions:** Full-frame wipe/glitch/shape transitions with transparent entry and exit frames.

## DaVinci Resolve Compatibility Rules
1. **True Alpha Background:** Root `<AbsoluteFill>` must use `backgroundColor: "transparent"` (never opaque `#000` or `#fff`) so the overlay composites cleanly on `V2+` in DaVinci Resolve.
2. **Alpha Render Codecs:** Read `references/resolve-alpha-recipes.md` and render with:
   - **ProRes 4444 (`.mov`, recommended for DaVinci Resolve):**
     `bunx remotion render src/index.ts <CompId> out/overlay.mov --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le`
   - **WebM VP9 Alpha (`.webm`, lightweight fallback):**
     `bunx remotion render src/index.ts <CompId> out/overlay.webm --codec=vp9 --pixel-format=yuva420p`
3. **Timeline Sync:** Match target Resolve timeline `fps` (`24 | 30 | 60`) and aspect (`1920x1080` or `1080x1920`).
4. **Asset Placement:** Save rendered `.mov` overlays to `02_Vids_GreenScreen_Lottie/` (or `04_VFX_Flashes_Electric/` for stingers) with `blendMode: "Normal"` in `TimelineManifest`.
