import {
  AbsoluteFill,
  OffthreadVideo,
  Audio,
  Sequence,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";

// ---------------------------------------------------------------------------
// STORYBOARD REF — Cam Sả · ~32s · tông ref premium
// 3 hero góc TVC + b-roll Pexels HQ + grade airy + giọng Bình An + watermark AI
// ---------------------------------------------------------------------------

const FONT = "Segoe UI, Inter, system-ui, sans-serif";
const GRADE_AIRY = "brightness(1.08) saturate(1.13) contrast(1.04)";
const GRADE_COOL = "brightness(0.84) saturate(0.82) contrast(1.06) hue-rotate(-10deg)";
const GREEN = "#639922";
const YELLOW = "#F2D750";

const Shot: React.FC<{ src: string; grade?: string; cool?: boolean }> = ({ src, grade = GRADE_AIRY, cool }) => (
  <AbsoluteFill style={{ backgroundColor: "#ffffff" }}>
    <AbsoluteFill style={{ filter: grade }}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
    {cool ? <AbsoluteFill style={{ backgroundColor: "rgba(40,70,110,0.20)" }} /> : null}
  </AbsoluteFill>
);

const Caption: React.FC<{ text: string; accent?: string }> = ({ text, accent = GREEN }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = spring({ frame: f - 4, fps, config: { damping: 200 } });
  const y = interpolate(o, [0, 1], [28, 0]);
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", padding: "0 40px 230px" }}>
      <div
        style={{
          opacity: o,
          transform: `translateY(${y}px)`,
          background: "rgba(255,255,255,0.93)",
          borderLeft: `10px solid ${accent}`,
          borderRadius: 16,
          padding: "16px 30px",
          boxShadow: "0 8px 28px rgba(0,0,0,0.16)",
        }}
      >
        <div style={{ fontSize: 42, fontWeight: 700, color: "#22311a", fontFamily: FONT, textAlign: "center" }}>{text}</div>
      </div>
    </AbsoluteFill>
  );
};

const CTA: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 6, fps, config: { damping: 12, stiffness: 120 } });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", padding: "0 0 210px" }}>
      <div
        style={{
          transform: `scale(${pop})`,
          background: GREEN,
          color: "#fff",
          borderRadius: 22,
          padding: "24px 42px",
          textAlign: "center",
          boxShadow: "0 14px 44px rgba(0,0,0,0.26)",
        }}
      >
        <div style={{ fontSize: 30, fontWeight: 700, fontFamily: FONT }}>Gốc thực vật · An toàn cho bé · 5.0★</div>
        <div style={{ fontSize: 62, fontWeight: 800, marginTop: 6, color: YELLOW, fontFamily: FONT }}>Chỉ từ 97.999đ</div>
        <div style={{ fontSize: 34, fontWeight: 700, marginTop: 8, fontFamily: FONT }}>Freeship · Thêm vào giỏ ✓</div>
      </div>
    </AbsoluteFill>
  );
};

const Disclosure: React.FC = () => (
  <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "flex-start", padding: "0 0 36px 28px" }}>
    <div
      style={{
        fontSize: 20,
        fontStyle: "italic",
        color: "rgba(255,255,255,0.88)",
        fontFamily: FONT,
        textShadow: "0 1px 5px rgba(0,0,0,0.5)",
      }}
    >
      Hình ảnh &amp; voice trong video do AI thực hiện
    </div>
  </AbsoluteFill>
);

// transitions are inlined below — wrapping them in a component breaks TransitionSeries

export const StoryboardRef: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#ffffff" }}>
      <Sequence from={50}>
        <Audio src={staticFile("vieneu_camsa.mp3")} />
      </Sequence>
      <Audio
        src={staticFile("bgm.mp3")}
        volume={(f) => interpolate(f, [0, 30, 930, 960], [0, 0.12, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
      />
      <TransitionSeries>
        {/* 1 HOOK */}
        <TransitionSeries.Sequence durationInFrames={88}>
          <Shot src="stock/08_lime_macro_hq.mp4" />
          <Caption text="Gián, kiến kéo về khe tủ?" accent="#9AA7AD" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
        {/* 2 AGITATE */}
        <TransitionSeries.Sequence durationInFrames={96}>
          <Shot src="stock/05_kitchen.mp4" grade={GRADE_COOL} cool />
          <Caption text="Ngại xịt hoá chất gần con" accent="#9AA7AD" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
        {/* 3 HERO reveal */}
        <TransitionSeries.Sequence durationInFrames={128}>
          <Shot src="hero_camsa_v2.mp4" />
          <Caption text="Xịt Tinh Dầu Cam Sả" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
        {/* 4 HERO low + khác biệt */}
        <TransitionSeries.Sequence durationInFrames={104}>
          <Shot src="hero_low.mp4" />
          <Caption text="Xua đuổi bằng hương — không phải thuốc diệt" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
        {/* 5 INGREDIENT */}
        <TransitionSeries.Sequence durationInFrames={112}>
          <Shot src="stock/07_oil_drop_hq.mp4" />
          <Caption text="Gốc thực vật, dịu nhẹ" accent="#3FA9A0" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
        {/* 6 KHỬ MÙI */}
        <TransitionSeries.Sequence durationInFrames={104}>
          <Shot src="stock/02_orange_macro_hq.mp4" />
          <Caption text="Khử mùi tanh · dầu mỡ" accent="#3FA9A0" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
        {/* 7 AN TOÀN */}
        <TransitionSeries.Sequence durationInFrames={104}>
          <Shot src="stock/06_spray_clean_hq.mp4" />
          <Caption text="An toàn cho bé · cả nhà" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
        {/* 8 RANGE + hero rack */}
        <TransitionSeries.Sequence durationInFrames={112}>
          <Shot src="hero_rack.mp4" />
          <Caption text="8 mùi · mỗi mùi một công dụng" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />
        {/* 9 CTA */}
        <TransitionSeries.Sequence durationInFrames={176}>
          <Shot src="hero_camsa_v2.mp4" />
          <CTA />
        </TransitionSeries.Sequence>
      </TransitionSeries>
      <Disclosure />
    </AbsoluteFill>
  );
};
