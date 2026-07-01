import {
  AbsoluteFill,
  Img,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";

// ---------------------------------------------------------------------------
// PRODUCT SCENE — chai cutout ghép vào bối cảnh giàu (free composite)
// nền parallax + blur DOF · chai push-in + đổ bóng · grade airy
// ---------------------------------------------------------------------------

const FONT = "Segoe UI, Inter, system-ui, sans-serif";

export const ProductScene: React.FC<{
  bg: string;
  cutout: string;
  caption?: string;
  size?: number;
}> = ({ bg, cutout, caption, size = 0.62 }) => {
  const f = useCurrentFrame();
  const { durationInFrames, fps } = useVideoConfig();
  const p = interpolate(f, [0, durationInFrames], [0, 1], { extrapolateRight: "clamp" });
  const bgScale = interpolate(p, [0, 1], [1.06, 1.15]);
  const botScale = interpolate(p, [0, 1], [0.93, 1.0]);
  const botY = 46 + Math.sin(f / 22) * 6;
  const o = spring({ frame: f - 2, fps, config: { damping: 200 } });
  return (
    <AbsoluteFill style={{ backgroundColor: "#efe9e0", overflow: "hidden" }}>
      {/* background with parallax + shallow-DOF blur */}
      <AbsoluteFill style={{ transform: `scale(${bgScale})`, filter: "brightness(1.05) saturate(1.08) blur(3px)" }}>
        <Img src={staticFile(bg)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      {/* bottle with grounding shadow + push-in + float */}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: o }}>
        <Img
          src={staticFile(cutout)}
          style={{
            width: `${size * 100}%`,
            transform: `translateY(${botY}px) scale(${botScale})`,
            filter: "drop-shadow(0 36px 26px rgba(0,0,0,0.34))",
          }}
        />
      </AbsoluteFill>
      {caption ? (
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", padding: "0 40px 200px" }}>
          <div
            style={{
              opacity: o,
              background: "rgba(255,255,255,0.93)",
              borderLeft: "10px solid #639922",
              borderRadius: 16,
              padding: "16px 30px",
              boxShadow: "0 8px 28px rgba(0,0,0,0.18)",
            }}
          >
            <div style={{ fontSize: 42, fontWeight: 700, color: "#22311a", fontFamily: FONT }}>{caption}</div>
          </div>
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

export const SceneTest: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#fff" }}>
    <TransitionSeries>
      <TransitionSeries.Sequence durationInFrames={88}>
        <ProductScene bg="bg/bg_marble.jpg" cutout="cut_camsa.png" caption="Xịt Tinh Dầu Cam Sả" />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
      <TransitionSeries.Sequence durationInFrames={88}>
        <ProductScene bg="bg/bg_studio.jpg" cutout="cut_camsa.png" caption="Gốc thực vật · dịu nhẹ" />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
      <TransitionSeries.Sequence durationInFrames={88}>
        <ProductScene bg="bg/bg_wood.jpg" cutout="cut_duo.png" caption="8 mùi · mỗi mùi một công dụng" size={0.74} />
      </TransitionSeries.Sequence>
    </TransitionSeries>
  </AbsoluteFill>
);
