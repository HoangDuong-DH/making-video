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
// BRAND FILM — data-driven (SHOTS config). Áp dụng kỹ thuật ref:
// mọi shot chuyển động (Ken Burns biến thiên/index) · text trên macro trôi ·
// reveal so le · nhịp nhanh · sage cohesion · i2v sản phẩm · end card.
// Đổi mùi khác = chỉ sửa SHOTS (không hard-code cứng từng cảnh).
// ---------------------------------------------------------------------------

const FONT = "Segoe UI, Inter, system-ui, sans-serif";
const GRADE = "brightness(1.06) saturate(1.12) contrast(1.02) sepia(0.10) hue-rotate(-6deg)";

// Ken Burns biến thiên theo index → không cảnh nào giống cảnh nào
const kbStyle = (index: number, f: number, dur: number): React.CSSProperties => {
  const p = interpolate(f, [0, dur], [0, 1], { extrapolateRight: "clamp" });
  const zoomIn = index % 3 !== 0;
  const scale = zoomIn ? interpolate(p, [0, 1], [1.05, 1.16]) : interpolate(p, [0, 1], [1.16, 1.05]);
  const dir = index % 2 === 0 ? 1 : -1;
  const tx = dir * interpolate(p, [0, 1], [0, 22]);
  const ty = (index % 4 < 2 ? -1 : 1) * interpolate(p, [0, 1], [0, 16]);
  return { transform: `scale(${scale}) translate(${tx}px, ${ty}px)` };
};

const Cap: React.FC<{ text: string }> = ({ text }) => {
  const f = useCurrentFrame();
  const o = interpolate(f, [0, 8], [0, 1], { extrapolateRight: "clamp" });
  const y = interpolate(f, [0, 8], [22, 0], { extrapolateRight: "clamp" });
  return (
    <>
      <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(20,35,12,0.62), transparent 30%)" }} />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 150 }}>
        <div style={{ opacity: o, transform: `translateY(${y}px)`, color: "#fff", fontFamily: FONT, fontSize: 48, fontWeight: 700, textAlign: "center", textShadow: "0 2px 12px rgba(0,0,0,0.55)", padding: "0 60px" }}>
          {text}
        </div>
      </AbsoluteFill>
    </>
  );
};

const Sweep: React.FC<{ from?: number }> = ({ from = 12 }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [from, from + 38], [-170, 175], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 0, left: `${x}%`, width: "45%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.16), transparent)", transform: "skewX(-12deg)" }} />
    </AbsoluteFill>
  );
};

const Check: React.FC = () => (
  <span style={{ display: "inline-flex", width: 30, height: 30, borderRadius: "50%", background: "#fff", color: "#5b8a2a", alignItems: "center", justifyContent: "center", fontWeight: 800, fontSize: 18, marginRight: 13, flex: "0 0 auto" }}>✓</span>
);

// SIGNATURE: chữ thành phần reveal so le TRÊN macro texture đang trôi (bí quyết ref)
const TextureText: React.FC<{ tex: string; big: string; sub: string; bullets: string[]; dur: number; index: number }> = ({ tex, big, sub, bullets, dur, index }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const big1 = tIn(4);
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ ...kbStyle(index, f, dur), filter: GRADE }}>
        <OffthreadVideo src={staticFile(tex)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ backgroundColor: "rgba(150,176,112,0.4)", mixBlendMode: "multiply" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(30,45,18,0.5), rgba(30,45,18,0.12) 45%, rgba(30,45,18,0.55))" }} />
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", padding: "0 60px" }}>
        <div style={{ opacity: big1, transform: `translateY(${interpolate(big1, [0, 1], [30, 0])}px)`, textAlign: "center", color: "#fff", fontFamily: FONT, textShadow: "0 2px 14px rgba(0,0,0,0.45)" }}>
          <div style={{ fontSize: 92, fontWeight: 800, lineHeight: 1.02 }}>{big}</div>
          <div style={{ fontSize: 28, letterSpacing: 6, fontWeight: 500, marginTop: 6, opacity: 0.95 }}>{sub}</div>
        </div>
        <div style={{ marginTop: 34 }}>
          {bullets.map((b, i) => {
            const bi = tIn(20 + i * 9);
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", marginBottom: 16, opacity: bi, transform: `translateX(${interpolate(bi, [0, 1], [-34, 0])}px)`, color: "#fff", fontFamily: FONT, fontSize: 36, fontWeight: 600, textShadow: "0 2px 8px rgba(0,0,0,0.4)" }}>
                <Check />{b}
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <Sweep from={10} />
    </AbsoluteFill>
  );
};

// AI i2v (nền trắng) nhuộm sage + Ken Burns + caption
const ProductI2V: React.FC<{ src: string; caption?: string; dur: number; index: number }> = ({ src, caption, dur, index }) => (
  <AbsoluteFill style={{ backgroundColor: "#b8c9a8" }}>
    <AbsoluteFill style={kbStyle(index, useCurrentFrame(), dur)}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ backgroundColor: "rgba(150,176,112,0.46)", mixBlendMode: "multiply" }} />
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, transparent 52%, rgba(40,60,25,0.3))" }} />
    {caption ? <Cap text={caption} /> : null}
  </AbsoluteFill>
);

// stock context graded
const GradedCtx: React.FC<{ src: string; caption?: string; dur: number; index: number }> = ({ src, caption, dur, index }) => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <AbsoluteFill style={{ ...kbStyle(index, useCurrentFrame(), dur), filter: GRADE }}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ backgroundColor: "rgba(150,170,110,0.1)" }} />
    {caption ? <Cap text={caption} /> : null}
  </AbsoluteFill>
);

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 4, fps, config: { damping: 14, stiffness: 110 } });
  const line = interpolate(f, [16, 40], [0, 260], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#c3d7b5" }}>
      <AbsoluteFill style={{ transform: `scale(${interpolate(f, [0, 160], [1.05, 1.12])})` }}>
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
      <Sweep from={20} />
    </AbsoluteFill>
  );
};

// ---- SHOT LIST (đổi mùi = sửa ở đây, không động vào code render) ----
type Shot = any;
const SHOTS: Shot[] = [
  { kind: "stock", src: "stock/05_kitchen.mp4", cap: "Gián, kiến kéo về khe tủ?", dur: 88, trans: "wipeB", td: 12 },
  { kind: "i2v", src: "hero_camsa_v2.mp4", cap: "Đã có — Xịt Tinh Dầu Cam Sả", dur: 100, trans: "fade", td: 8 },
  { kind: "branded", cutout: "cut_camsa.png", top: "XỊT TINH DẦU", big: "CAM SẢ", sub: "ORANGE LEMONGRASS", bullets: ["Hương xua đuổi gián, kiến", "Gốc thực vật, dịu nhẹ", "An toàn cho bé & cả nhà"], dur: 144, trans: "slideR", td: 10 },
  { kind: "texture", tex: "stock/08_lime_macro_hq.mp4", big: "HƯƠNG SẢ", sub: "XUA ĐUỔI CÔN TRÙNG", bullets: ["Không phải thuốc diệt", "Dịu nhẹ, an toàn"], dur: 92, trans: "fade", td: 8 },
  { kind: "i2v", src: "hero_34.mp4", cap: "Hương cam sả tươi mát", dur: 92, trans: "slideL", td: 10 },
  { kind: "texture", tex: "stock/02_orange_macro_hq.mp4", big: "KHỬ MÙI", sub: "TANH CÁ · DẦU MỠ", bullets: ["Cho bếp luôn thơm mát", "An toàn cho bé & cả nhà"], dur: 124, trans: "fade", td: 8 },
  { kind: "branded", cutout: "cut_duo.png", top: "BỘ SƯU TẬP", big: "8 MÙI HƯƠNG", sub: "MỖI MÙI MỘT CÔNG DỤNG", bullets: ["Sả chanh · cam sả · quế · bạc hà…", "Gốc thực vật, dịu nhẹ", "An toàn cho bé & cả nhà"], size: 0.72, dur: 132, trans: "wipeR", td: 12 },
  { kind: "endcard", dur: 212 },
];

// returns mixed presentation kinds — a union of TransitionPresentation<T> breaks the generic; any is correct here
const transFor = (name: string): import("@remotion/transitions").TransitionPresentation<any> => {
  if (name === "slideR") return slide({ direction: "from-right" });
  if (name === "slideL") return slide({ direction: "from-left" });
  if (name === "wipeB") return wipe({ direction: "from-bottom" });
  if (name === "wipeR") return wipe({ direction: "from-right" });
  return fade();
};

const ShotView: React.FC<{ shot: Shot; index: number }> = ({ shot, index }) => {
  if (shot.kind === "stock") return <GradedCtx src={shot.src} caption={shot.cap} dur={shot.dur} index={index} />;
  if (shot.kind === "i2v") return <ProductI2V src={shot.src} caption={shot.cap} dur={shot.dur} index={index} />;
  if (shot.kind === "texture") return <TextureText tex={shot.tex} big={shot.big} sub={shot.sub} bullets={shot.bullets} dur={shot.dur} index={index} />;
  if (shot.kind === "branded")
    return <RefStyleShot bg="bg/g_mint.jpg" cutout={shot.cutout} brandTop={shot.top} brandBig={shot.big} brandSub={shot.sub} bullets={shot.bullets} size={shot.size ?? 0.54} />;
  return <EndCard />;
};

export const BrandFilm: React.FC = () => {
  const children: React.ReactNode[] = [];
  SHOTS.forEach((s, i) => {
    children.push(
      <TransitionSeries.Sequence key={`s${i}`} durationInFrames={s.dur}>
        <ShotView shot={s} index={i} />
      </TransitionSeries.Sequence>
    );
    if (i < SHOTS.length - 1) {
      children.push(
        <TransitionSeries.Transition key={`t${i}`} presentation={transFor(s.trans)} timing={linearTiming({ durationInFrames: s.td ?? 8 })} />
      );
    }
  });
  return (
    <AbsoluteFill style={{ backgroundColor: "#c3d7b5" }}>
      <Sequence from={16}>
        <Audio src={staticFile("vieneu_camsa.mp3")} />
      </Sequence>
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 30, 880, 916], [0, 0.12, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <TransitionSeries>{children}</TransitionSeries>
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "flex-start", padding: "0 0 34px 28px" }}>
        <div style={{ fontSize: 19, fontStyle: "italic", color: "rgba(255,255,255,0.85)", fontFamily: FONT, textShadow: "0 1px 5px rgba(0,0,0,0.5)" }}>
          Hình ảnh &amp; voice trong video do AI thực hiện
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
