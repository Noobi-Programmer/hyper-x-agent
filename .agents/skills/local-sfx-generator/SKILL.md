---
name: local-sfx-generator
description: Generates custom DaVinci-ready 48kHz 24-bit stereo WAV sound effects locally on 8GB VRAM GPUs using TangoFlux (text-to-SFX) or MMAudio (video-to-foley) with FFmpeg normalization.
---

# Local SFX Generator (`TangoFlux` + `MMAudio`)

## When to Invoke
1. Check `./media/sfx/`, `C:\Users\abini\Assets\hyperx-vault\sfx\`, and `media-asset-harvester` first.
2. Invoke this skill whenever a custom transition whoosh, CRT glitch, 8-bit arcade UI sound, sub-bass hit, riser, or video-synced foley clip is needed.

## Prompt Engineering Rule
Always expand short labels into concrete acoustic prompts specifying texture, transient, tail, and studio dryness:
- **Bad:** `"whoosh"`
- **Good:** `"fast crisp air whoosh transition with subtle sub-bass thump, dry studio foley, no music"`

## Execution & 8GB VRAM Safety
- **Text-to-SFX (`TangoFlux`, default):**
  ```bash
  python .agents/skills/local-sfx-generator/scripts/generate_sfx.py \
    --prompt "retro 8-bit arcade coin insert chime, crisp synth, dry" \
    --duration 2.0 --steps 35
  ```
  - Runs `declare-lab/TangoFlux` in `fp16` with `batch_size=1`, CPU offloading, `duration` clamped to `1.0–5.0s`, and `torch.cuda.empty_cache()` after generation so peak VRAM stays under **7.5 GB**.
  - *(License note: TangoFlux weights are non-commercial research; swap to Stable Audio Open 1.0 for commercial workloads.)*
- **Video-to-SFX Foley (`--video <path>`):** Routes to `MMAudio` (~6 GB VRAM) for frame-synced foley on muted B-roll.
- **DaVinci-Ready Post-Processing:** FFmpeg trims leading/trailing silence, applies 15ms fade-in/out, peak-normalizes to `-3 dB`, and writes **48 kHz 24-bit stereo `.wav`** to `./media/sfx_generated/<slug>.wav`.

## CC0 Vault Fetching & `-14 LUFS` Mix Rules
- See `references/sfx-vault-and-mix-rules.md` for CC0 sources, 3-layer hit recipe, and peak dB targets relative to `-14 LUFS` voiceover.
- Use `scripts/sfx_scout.py` (`--mode freesound|youtube|index`) to fetch CC0 SFX, normalize to `48 kHz 24-bit` (`-1.0 dBFS`), and index duration + brightness (`Hz`) in `sfx_vault.json`.
