import {
  AbsoluteFill,
  OffthreadVideo,
  Audio,
  staticFile,
  useCurrentFrame,
  interpolate,
} from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";

// ---------------------------------------------------------------------------
// REF TEST — chứng minh tông "premium AI commercial" theo bộ ref của user
// Hero (i2v sản phẩm) + b-roll Pexels + grade airy + caption + disclosure AI
// ---------------------------------------------------------------------------

const GRADE = "brightness(1.07) saturate(1.12) contrast(1.03)";
const FONT = "Segoe UI, Inter, system-ui, sans-serif";

const Shot: React.FC<{ src: string }> = ({ src }) => (
  <AbsoluteFill style={{ backgroundColor: "#ffffff" }}>
    <AbsoluteFill style={{ filter: GRADE }}>
      <OffthreadVideo
        src={staticFile(src)}
        style={{ width: "100%", height: "100%", objectFit: "cover" }}
      />
    </AbsoluteFill>
  </AbsoluteFill>
);

const Caption: React.FC<{ text: string }> = ({ text }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  const y = interpolate(f, [0, 8], [24, 0], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", padding: "0 0 160px" }}>
      <div
        style={{
          opacity: o,
          transform: `translateY(${y}px)`,
          background: "rgba(255,255,255,0.92)",
          borderRadius: 18,
          padding: "18px 32px",
          boxShadow: "0 8px 30px rgba(0,0,0,0.14)",
        }}
      >
        <div style={{ fontSize: 44, fontWeight: 700, color: "#3b6d11", fontFamily: FONT }}>{text}</div>
      </div>
    </AbsoluteFill>
  );
};

const Disclosure: React.FC = () => (
  <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "flex-start", padding: "0 0 40px 30px" }}>
    <div
      style={{
        fontSize: 22,
        fontStyle: "italic",
        color: "rgba(255,255,255,0.9)",
        fontFamily: FONT,
        textShadow: "0 1px 5px rgba(0,0,0,0.45)",
      }}
    >
      Hình ảnh &amp; voice trong video do AI thực hiện
    </div>
  </AbsoluteFill>
);

const T = () => <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />;

export const RefTest: React.FC = () => (
  <AbsoluteFill style={{ backgroundColor: "#ffffff" }}>
    <Audio src={staticFile("bgm.mp3")} volume={0.18} />
    <TransitionSeries>
      <TransitionSeries.Sequence durationInFrames={48}>
        <Shot src="stock/08_lime_macro.mp4" />
        <Caption text="Tươi mát từ thiên nhiên" />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
      <TransitionSeries.Sequence durationInFrames={48}>
        <Shot src="stock/02_orange_macro.mp4" />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
      <TransitionSeries.Sequence durationInFrames={66}>
        <Shot src="hero_camsa_v2.mp4" />
        <Caption text="Xịt tinh dầu Cam Sả" />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
      <TransitionSeries.Sequence durationInFrames={48}>
        <Shot src="stock/07_oil_drop.mp4" />
      </TransitionSeries.Sequence>
      <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
      <TransitionSeries.Sequence durationInFrames={54}>
        <Shot src="stock/06_spray_clean.mp4" />
        <Caption text="Thành phần tự nhiên · an toàn" />
      </TransitionSeries.Sequence>
    </TransitionSeries>
    <Disclosure />
  </AbsoluteFill>
);
