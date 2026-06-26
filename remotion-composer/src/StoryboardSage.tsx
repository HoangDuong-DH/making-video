import {
  AbsoluteFill,
  Img,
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
import { slide } from "@remotion/transitions/slide";
import { wipe } from "@remotion/transitions/wipe";
import { RefStyleShot } from "./RefStyleShot";

// ---------------------------------------------------------------------------
// STORYBOARD SAGE v2 — product-heavy, sage cohesive, hiệu ứng + transition đa dạng
// 2 stock context · 3 AI i2v (nhuộm sage) · 2 branded shot · end card · ~30s
// ---------------------------------------------------------------------------

const FONT = "Segoe UI, Inter, system-ui, sans-serif";
const GRADE = "brightness(1.06) saturate(1.1) contrast(1.02) sepia(0.10) hue-rotate(-6deg)";

const Cap: React.FC<{ text: string }> = ({ text }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  const y = interpolate(f, [0, 8], [22, 0], { extrapolateRight: "clamp" });
  return (
    <>
      <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(20,35,12,0.62), transparent 30%)" }} />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 150 }}>
        <div
          style={{
            opacity: o,
            transform: `translateY(${y}px)`,
            color: "#fff",
            fontFamily: FONT,
            fontSize: 48,
            fontWeight: 700,
            textAlign: "center",
            textShadow: "0 2px 12px rgba(0,0,0,0.55)",
            padding: "0 60px",
          }}
        >
          {text}
        </div>
      </AbsoluteFill>
    </>
  );
};

// stock footage graded toward warm-sage
const GradedClip: React.FC<{ src: string; caption?: string }> = ({ src, caption }) => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <AbsoluteFill style={{ filter: GRADE }}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ backgroundColor: "rgba(150,170,110,0.10)" }} />
    {caption ? <Cap text={caption} /> : null}
  </AbsoluteFill>
);

// AI i2v (white bg) nhuộm sage để đồng tông + vignette
const I2VSage: React.FC<{ src: string; caption?: string }> = ({ src, caption }) => (
  <AbsoluteFill style={{ backgroundColor: "#b8c9a8" }}>
    <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    <AbsoluteFill style={{ backgroundColor: "rgba(150,176,112,0.5)", mixBlendMode: "multiply" }} />
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, transparent 52%, rgba(40,60,25,0.28))" }} />
    {caption ? <Cap text={caption} /> : null}
  </AbsoluteFill>
);

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 4, fps, config: { damping: 14, stiffness: 110 } });
  const sc = interpolate(f, [0, 130], [1.05, 1.1]);
  const line = interpolate(f, [16, 38], [0, 260], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const sweep = interpolate(f, [20, 70], [-170, 175], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#c3d7b5" }}>
      <AbsoluteFill style={{ transform: `scale(${sc})` }}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(90,120,60,0.18)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ transform: `scale(${pop})`, textAlign: "center", color: "#fff", fontFamily: FONT, textShadow: "0 2px 14px rgba(0,0,0,0.32)" }}>
          <div style={{ fontSize: 124, fontWeight: 800, letterSpacing: 2, lineHeight: 1 }}>tdsc</div>
          <div style={{ fontSize: 34, letterSpacing: 8, fontWeight: 600, marginTop: 4 }}>TINH DẦU SẢ CHANH</div>
          <div style={{ width: line, height: 2, background: "rgba(255,255,255,0.7)", margin: "30px auto" }} />
          <div style={{ fontSize: 50, fontWeight: 800 }}>Chỉ từ 97.999đ · Freeship</div>
          <div style={{ fontSize: 32, fontWeight: 600, marginTop: 16, opacity: 0.95 }}>tinhdausachanh.com</div>
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
        <div style={{ position: "absolute", top: 0, left: `${sweep}%`, width: "45%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.18), transparent)", transform: "skewX(-12deg)" }} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Disclosure: React.FC = () => (
  <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "flex-start", padding: "0 0 34px 28px" }}>
    <div style={{ fontSize: 19, fontStyle: "italic", color: "rgba(255,255,255,0.85)", fontFamily: FONT, textShadow: "0 1px 5px rgba(0,0,0,0.5)" }}>
      Hình ảnh &amp; voice trong video do AI thực hiện
    </div>
  </AbsoluteFill>
);

export const StoryboardSage: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#c3d7b5" }}>
      <Sequence from={15}>
        <Audio src={staticFile("vieneu_camsa.mp3")} />
      </Sequence>
      <Audio
        src={staticFile("bgm.mp3")}
        volume={(f) => interpolate(f, [0, 30, 870, 900], [0, 0.12, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}
      />
      <TransitionSeries>
        {/* 1 PROBLEM (stock) */}
        <TransitionSeries.Sequence durationInFrames={100}>
          <GradedClip src="stock/05_kitchen.mp4" caption="Gián, kiến kéo về khe tủ?" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={wipe({ direction: "from-bottom" })} timing={linearTiming({ durationInFrames: 12 })} />

        {/* 2 REVEAL (AI i2v, bright) */}
        <TransitionSeries.Sequence durationInFrames={120}>
          <I2VSage src="hero_camsa_v2.mp4" caption="Đã có — Xịt Tinh Dầu Cam Sả" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />

        {/* 3 HERO branded */}
        <TransitionSeries.Sequence durationInFrames={150}>
          <RefStyleShot
            bg="bg/g_mint.jpg"
            cutout="cut_camsa.png"
            brandTop="XỊT TINH DẦU"
            brandBig="CAM SẢ"
            brandSub="ORANGE LEMONGRASS"
            bullets={["Hương xua đuổi gián, kiến", "Gốc thực vật, dịu nhẹ", "An toàn cho bé & cả nhà"]}
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={slide({ direction: "from-right" })} timing={linearTiming({ durationInFrames: 10 })} />

        {/* 4 AI motion */}
        <TransitionSeries.Sequence durationInFrames={110}>
          <I2VSage src="hero_34.mp4" caption="Xua đuổi bằng hương — không phải thuốc diệt" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />

        {/* 5 KHỬ MÙI (stock context) */}
        <TransitionSeries.Sequence durationInFrames={104}>
          <GradedClip src="stock/02_orange_macro_hq.mp4" caption="Khử mùi tanh · dầu mỡ" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={slide({ direction: "from-left" })} timing={linearTiming({ durationInFrames: 10 })} />

        {/* 6 AI motion */}
        <TransitionSeries.Sequence durationInFrames={110}>
          <I2VSage src="hero_low.mp4" caption="Gốc thực vật · an toàn cho bé" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 8 })} />

        {/* 7 8 MÙI branded */}
        <TransitionSeries.Sequence durationInFrames={126}>
          <RefStyleShot
            bg="bg/g_mint.jpg"
            cutout="cut_duo.png"
            brandTop="BỘ SƯU TẬP"
            brandBig="8 MÙI HƯƠNG"
            brandSub="MỖI MÙI MỘT CÔNG DỤNG"
            bullets={["Sả chanh · cam sả · quế · bạc hà…", "Gốc thực vật, dịu nhẹ", "An toàn cho bé & cả nhà"]}
            size={0.72}
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={wipe({ direction: "from-right" })} timing={linearTiming({ durationInFrames: 12 })} />

        {/* 8 END CARD */}
        <TransitionSeries.Sequence durationInFrames={168}>
          <EndCard />
        </TransitionSeries.Sequence>
      </TransitionSeries>
      <Disclosure />
    </AbsoluteFill>
  );
};
