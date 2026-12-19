# Free CC0 SFX Vaults, Layering & `-14 LUFS` Mix Rules

## 1. Free CC0 Sources
- **Freesound.org (API v2, `FREESOUND_API_KEY`):** Filter `license:"Creative Commons 0" duration:[0.05 TO 12.0]`.
  - CRT/PS2 Boot: `"CRT tv turn on"`, `"degauss"`, `"static hum"`, `"analog synth swell"`, `"disc drive spin"`
  - GTA/Menu/Save: `"retro menu blip"`, `"cassette button click"`, `"floppy disk read"`, `"arcade confirm"`, `"sub bass drop"`
  - Transitions/Comedy: `"bamboo whoosh"`, `"whip pan"`, `"retro coin"`, `"power up 8bit"`, `"arcade punch"`
- **Direct CC0 Packs:** `Kenney.nl` (UI clicks/coins `.zip`), `itch.io` (arcade/PS1-PS2 packs), `OpenGameArt.org`, `Mixkit` / `Pixabay Audio`.

## 2. Local AI SFX Generators (RTX 5060 8 GB)
- **`declare-lab/TangoFlux`** (~3.5–6.5 GB, 44.1 kHz stereo) — Primary custom SFX (whooshes, warps, UI hits).
- **`stabilityai/stable-audio-open-1.0`** (~4.5 GB, up to 47s) — Ambient drones, PS2 boot hum, long risers.
- **`facebook/audiogen-medium`** (~3.0 GB, 16 kHz mono) — Lo-fi PS1/GBA console foley.

## 3. 3-Layer Hit Recipe & Mix Targets (`-14 LUFS` VO Master)
1. **Transient Click (`2–8 kHz`, 15–40 ms):** Mechanical switch / floppy latch / 8-bit blip.
2. **Mid Body (`250 Hz–1.5 kHz`, 150–400 ms):** Pitch-enveloped whoosh or arcade chime.
3. **Sub Thump (`45–110 Hz`, 80–200 ms, HPF 35 Hz):** Clean sine drop for weight.

| Stem | Target Level | Rule |
| :--- | :--- | :--- |
| **Voiceover (Master)** | `-14 LUFS` (peaks `-3 to -6 dB`) | HPF `80 Hz`; anchors mix |
| **BGM / Synth Bed** | `-26 to -30 dBFS` under VO | Sidechain duck `-4 to -6 dB` during speech |
| **UI Blips / Menu Cursors** | `-14 to -16 dBFS` peak | Cut `200–500 Hz` by `-3 dB` |
| **Whip-Pans / Whooshes** | `-10 to -12 dBFS` peak | Align transient peak to cut frame (`±0`) |
| **Boss / Mission Impacts** | `-8 to -10 dBFS` peak | Trigger during VO pauses only |
