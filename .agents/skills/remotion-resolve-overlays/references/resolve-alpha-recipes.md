# Remotion Alpha Overlay Recipes for DaVinci Resolve

## 1. Transparent Composition Pattern
```tsx
import { AbsoluteFill, spring, useCurrentFrame, useVideoConfig } from "remotion";

export const LowerThirdOverlay: React.FC<{ title: string; subtitle: string }> = ({
  title,
  subtitle,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const enter = spring({ frame, fps, config: { damping: 14, stiffness: 140 } });

  return (
    <AbsoluteFill style={{ backgroundColor: "transparent", justifyContent: "flex-end", padding: 64 }}>
      <div style={{ opacity: enter, transform: `translateY(${(1 - enter) * 28}px)` }}>
        <div className="inline-block rounded-xl bg-slate-900/90 px-6 py-4 text-white">
          <p className="text-3xl font-bold">{title}</p>
          <p className="text-xl text-teal-300">{subtitle}</p>
        </div>
      </div>
    </AbsoluteFill>
  );
};
```

## 2. Safe Margins by Aspect Ratio
- **16:9 (`1920x1080`):** Keep lower thirds and callouts `>= 64px` from edges.
- **9:16 Shorts/Reels (`1080x1920`):** Keep overlays between `y: 220px` and `y: 1480px` to clear platform UI chrome.

## 3. CLI Render Commands
- **ProRes 4444 Alpha (`.mov`, best for DaVinci Resolve):**
  `bunx remotion render src/index.ts LowerThird out/lower_third.mov --codec=prores --prores-profile=4444 --pixel-format=yuva444p10le --image-format=png`
- **PNG Image Sequence (frame-exact fallback):**
  `bunx remotion render src/index.ts LowerThird out/frames --sequence --image-format=png`
