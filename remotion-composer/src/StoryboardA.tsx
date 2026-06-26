import {
  AbsoluteFill,
  Img,
  OffthreadVideo,
  Audio,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { z } from "zod";
import { ParticleOverlay, ParticleType } from "./components/ParticleOverlay";

// ---------------------------------------------------------------------------
// STORYBOARD A — "Hàng rào hương" · Hero: đuổi gián kiến bằng hương
// 9:16 · hero shot = AI i2v aroma video (label preserved) · giọng VieNeu Bình An
// ---------------------------------------------------------------------------

export const storyboardASchema = z.object({
  imgHook: z.string(),
  imgAgitate: z.string(),
  vidHero: z.string(),
  imgDeodorize: z.string(),
  imgSafety: z.string(),
  imgCTA: z.string(),
  narration: z.string(),
  price: z.string(),
});
export type StoryboardAProps = z.infer<typeof storyboardASchema>;

const CREAM = "#FAF6EE";
const GREEN = "#7FA84E";
const YELLOW = "#F2D750";
const FONT = "Segoe UI, Inter, system-ui, sans-serif";

const Caption: React.FC<{ text: string; accent?: string }> = ({ text, accent = GREEN }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = spring({ frame: f - 6, fps, config: { damping: 200 } });
  const y = interpolate(o, [0, 1], [40, 0]);
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", padding: "0 40px 160px" }}>
      <div
        style={{
          opacity: o,
          transform: `translateY(${y}px)`,
          background: "rgba(255,255,255,0.9)",
          borderLeft: `12px solid ${accent}`,
          borderRadius: 22,
          padding: "26px 36px",
          boxShadow: "0 10px 36px rgba(0,0,0,0.16)",
        }}
      >
        <div style={{ fontSize: 48, fontWeight: 700, color: "#2f3d24", fontFamily: FONT, lineHeight: 1.3, textAlign: "center" }}>
          {text}
        </div>
      </div>
    </AbsoluteFill>
  );
};

type FX = { type: ParticleType; color?: string; intensity?: number; count?: number };

const ImgShot: React.FC<{ src: string; dur: number; motion?: "in" | "out" | "kb"; cool?: boolean; fx?: FX }> = ({
  src,
  dur,
  motion = "in",
  cool,
  fx,
}) => {
  const f = useCurrentFrame();
  const p = interpolate(f, [0, dur], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  let s = 1;
  let ty = 0;
  if (motion === "in") s = interpolate(p, [0, 1], [1.0, 1.08]);
  if (motion === "out") s = interpolate(p, [0, 1], [1.1, 1.0]);
  if (motion === "kb") {
    s = interpolate(p, [0, 1], [1.0, 1.07]);
    ty = interpolate(p, [0, 1], [0, -30]);
  }
  return (
    <AbsoluteFill style={{ backgroundColor: CREAM, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${s}) translateY(${ty}px)` }}>
        <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      {cool ? <AbsoluteFill style={{ backgroundColor: "rgba(80,110,140,0.32)" }} /> : null}
      {fx ? <ParticleOverlay type={fx.type} color={fx.color} intensity={fx.intensity ?? 0.5} count={fx.count ?? 16} /> : null}
    </AbsoluteFill>
  );
};

const CTAOverlay: React.FC<{ price: string }> = ({ price }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 8, fps, config: { damping: 13, stiffness: 130 } });
  return (
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", padding: "0 0 130px" }}>
      <div
        style={{
          transform: `scale(${pop})`,
          background: GREEN,
          color: "#fff",
          borderRadius: 24,
          padding: "26px 44px",
          textAlign: "center",
          boxShadow: "0 14px 48px rgba(0,0,0,0.24)",
        }}
      >
        <div style={{ fontSize: 34, fontWeight: 700, fontFamily: FONT }}>Gốc thực vật · An toàn cho bé · 5.0★</div>
        <div style={{ fontSize: 54, fontWeight: 800, marginTop: 8, color: YELLOW, fontFamily: FONT }}>Từ {price}</div>
        <div style={{ fontSize: 40, fontWeight: 700, marginTop: 10, fontFamily: FONT }}>Freeship · Thêm vào giỏ ✓</div>
      </div>
    </AbsoluteFill>
  );
};

export const StoryboardA: React.FC<StoryboardAProps> = (props) => {
  return (
    <AbsoluteFill style={{ backgroundColor: CREAM }}>
      {props.narration ? <Audio src={staticFile(props.narration)} /> : null}
      <Audio
        src={staticFile("bgm.mp3")}
        volume={(f) =>
          interpolate(f, [0, 20, 745, 770], [0, 0.12, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })
        }
      />
      <TransitionSeries>
        {/* 1 HOOK · gián khe tủ */}
        <TransitionSeries.Sequence durationInFrames={120}>
          <ImgShot src={props.imgHook} dur={120} motion="in" cool fx={{ type: "mist", intensity: 0.4 }} />
          <Caption text="Gián, kiến kéo tới khe tủ?" accent="#9AA7AD" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 12 })} />

        {/* 2 AGITATE · ngại hóa chất */}
        <TransitionSeries.Sequence durationInFrames={138}>
          <ImgShot src={props.imgAgitate} dur={138} motion="out" cool />
          <Caption text="Xịt thuốc độc chỗ con chơi?" accent="#9AA7AD" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 12 })} />

        {/* 3 HERO · hương xua gián (AI i2v video) */}
        <TransitionSeries.Sequence durationInFrames={150}>
          <AbsoluteFill style={{ backgroundColor: "#000" }}>
            <OffthreadVideo src={staticFile(props.vidHero)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
          </AbsoluteFill>
          <ParticleOverlay type="sparkles" color="#C7F08A" intensity={0.35} count={10} />
          <Caption text="Hương sả → gián tránh xa" accent={GREEN} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 12 })} />

        {/* 4 KHỬ MÙI */}
        <TransitionSeries.Sequence durationInFrames={135}>
          <ImgShot src={props.imgDeodorize} dur={135} motion="in" fx={{ type: "fireflies", color: "#A8E06B", intensity: 0.5 }} />
          <Caption text="Khử tanh cá · dầu mỡ" accent="#3FA9A0" />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 12 })} />

        {/* 5 AN TOÀN */}
        <TransitionSeries.Sequence durationInFrames={143}>
          <ImgShot src={props.imgSafety} dur={143} motion="kb" fx={{ type: "fireflies", color: "#FFE9A8", intensity: 0.5 }} />
          <Caption text="An toàn cho bé · 8 mùi" accent={GREEN} />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 12 })} />

        {/* 6 CTA */}
        <TransitionSeries.Sequence durationInFrames={144}>
          <ImgShot src={props.imgCTA} dur={144} motion="in" />
          <ParticleOverlay type="sparkles" color={YELLOW} intensity={0.5} count={12} />
          <CTAOverlay price={props.price} />
        </TransitionSeries.Sequence>
      </TransitionSeries>
    </AbsoluteFill>
  );
};
