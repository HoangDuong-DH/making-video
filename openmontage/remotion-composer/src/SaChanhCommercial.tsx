import {
  AbsoluteFill,
  Img,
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
import { ParticleOverlay } from "./components/ParticleOverlay";
import type { ParticleType } from "./components/ParticleOverlay";

// ---------------------------------------------------------------------------
// "BÀN ĂN AN LÀNH — Sả Chanh" — 30s 1:1 commercial.
// Free-tier upgrade: Piper voiceover + particle FX + crossfade transitions.
// Captions removed (narration carries the story; product images carry text).
// ---------------------------------------------------------------------------

export const saChanhSchema = z.object({
  imgFamilyTable: z.string(),
  imgChemical: z.string(),
  imgProduct: z.string(),
  imgProductFresh: z.string(),
  price: z.string(),
  narration: z.string(), // audio file in public/ (empty = silent)
});
export type SaChanhProps = z.infer<typeof saChanhSchema>;

const CREAM = "#FAF6EE";
const GREEN = "#8FC04C";
const YELLOW = "#F2D750";
const FONT = "Segoe UI, Inter, system-ui, sans-serif";

type Motion = "in" | "out" | "kenburns";
type FX = { type: ParticleType; color?: string; intensity?: number; count?: number };

const Shot: React.FC<{
  image: string;
  motion: Motion;
  durationInFrames: number;
  cool?: boolean;
  fx?: FX[];
}> = ({ image, motion, durationInFrames, cool, fx = [] }) => {
  const frame = useCurrentFrame();

  const p = interpolate(frame, [0, durationInFrames], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
  });

  let scale = 1;
  let ty = 0;
  if (motion === "in") scale = interpolate(p, [0, 1], [1.0, 1.08]);
  if (motion === "out") scale = interpolate(p, [0, 1], [1.1, 1.0]);
  if (motion === "kenburns") {
    scale = interpolate(p, [0, 1], [1.0, 1.07]);
    ty = interpolate(p, [0, 1], [0, -26]);
  }

  return (
    <AbsoluteFill style={{ backgroundColor: CREAM, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${scale}) translateY(${ty}px)` }}>
        {image ? (
          <Img src={staticFile(image)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        ) : (
          <AbsoluteFill style={{ background: `linear-gradient(135deg, ${CREAM}, #EADFC4)` }} />
        )}
      </AbsoluteFill>

      {cool ? <AbsoluteFill style={{ backgroundColor: "rgba(88, 116, 140, 0.30)" }} /> : null}

      {fx.map((f, i) => (
        <ParticleOverlay
          key={i}
          type={f.type}
          color={f.color}
          intensity={f.intensity ?? 0.5}
          count={f.count ?? 18}
        />
      ))}
    </AbsoluteFill>
  );
};

const ProductCTAShot: React.FC<{ image: string; price: string; durationInFrames: number }> = ({
  image,
  price,
  durationInFrames,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scale = interpolate(frame, [0, durationInFrames], [1.0, 1.04], { extrapolateRight: "clamp" });
  const pop = spring({ frame: frame - 8, fps, config: { damping: 13, stiffness: 130 } });

  return (
    <AbsoluteFill style={{ backgroundColor: CREAM, overflow: "hidden" }}>
      <AbsoluteFill style={{ transform: `scale(${scale})` }}>
        {image ? (
          <Img src={staticFile(image)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
        ) : (
          <AbsoluteFill style={{ background: `linear-gradient(135deg, ${CREAM}, #EADFC4)` }} />
        )}
      </AbsoluteFill>

      <ParticleOverlay type="sparkles" color={YELLOW} intensity={0.5} count={14} />

      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", padding: 44 }}>
        <div
          style={{
            transform: `scale(${pop})`,
            background: GREEN,
            color: "#ffffff",
            borderRadius: 22,
            padding: "22px 40px",
            textAlign: "center",
            boxShadow: "0 12px 44px rgba(0,0,0,0.22)",
          }}
        >
          <div style={{ fontSize: 27, fontWeight: 700, fontFamily: FONT }}>
            Lành tính · gốc thực vật · 5.0★ · Freeship
          </div>
          <div style={{ fontSize: 46, fontWeight: 800, marginTop: 6, color: YELLOW, fontFamily: FONT }}>
            chỉ từ {price}
          </div>
          <div style={{ fontSize: 33, fontWeight: 700, marginTop: 8, fontFamily: FONT }}>
            Thêm vào giỏ ✓
          </div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const SaChanhCommercial: React.FC<SaChanhProps> = (props) => {
  return (
    <AbsoluteFill style={{ backgroundColor: CREAM }}>
      {props.narration ? <Audio src={staticFile(props.narration)} /> : null}
      <Audio
        src={staticFile("bgm.mp3")}
        volume={(f) =>
          interpolate(f, [0, 20, 800, 830], [0, 0.13, 0.13, 0], {
            extrapolateLeft: "clamp",
            extrapolateRight: "clamp",
          })
        }
      />

      <TransitionSeries>
        {/* Shot 1 · family table — warm morning */}
        <TransitionSeries.Sequence durationInFrames={120}>
          <Shot
            image={props.imgFamilyTable}
            motion="in"
            durationInFrames={120}
            fx={[{ type: "light-rays", color: "#FFE9A8", intensity: 0.7 }]}
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 14 })} />

        {/* Shot 2 · chemical hesitation — cool */}
        <TransitionSeries.Sequence durationInFrames={120}>
          <Shot
            image={props.imgChemical}
            motion="out"
            durationInFrames={120}
            cool
            fx={[{ type: "mist", intensity: 0.5 }]}
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 14 })} />

        {/* Shot 3 · Sả Chanh solution — fresh glow */}
        <TransitionSeries.Sequence durationInFrames={210}>
          <Shot
            image={props.imgProduct}
            motion="in"
            durationInFrames={210}
            fx={[
              { type: "light-rays", color: "#EAFBC8", intensity: 0.6 },
              { type: "sparkles", color: "#C7F08A", intensity: 0.4, count: 12 },
            ]}
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 14 })} />

        {/* Shot 4 · natural lemongrass — green aroma */}
        <TransitionSeries.Sequence durationInFrames={180}>
          <Shot
            image={props.imgProductFresh}
            motion="in"
            durationInFrames={180}
            fx={[{ type: "fireflies", color: "#A8E06B", intensity: 0.6, count: 16 }]}
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 14 })} />

        {/* Shot 5 · reassurance — warm glow */}
        <TransitionSeries.Sequence durationInFrames={150}>
          <Shot
            image={props.imgFamilyTable}
            motion="kenburns"
            durationInFrames={150}
            fx={[{ type: "fireflies", color: "#FFE9A8", intensity: 0.55, count: 14 }]}
          />
        </TransitionSeries.Sequence>
        <TransitionSeries.Transition presentation={fade()} timing={linearTiming({ durationInFrames: 14 })} />

        {/* Shot 6 · CTA */}
        <TransitionSeries.Sequence durationInFrames={120}>
          <ProductCTAShot image={props.imgProduct} price={props.price} durationInFrames={120} />
        </TransitionSeries.Sequence>
      </TransitionSeries>
    </AbsoluteFill>
  );
};
