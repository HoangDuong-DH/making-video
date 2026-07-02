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
import { loadFont } from "@remotion/google-fonts/BeVietnamPro";

const { fontFamily: BVP } = loadFont();

// ---------------------------------------------------------------------------
// BRAND FILM 2 — Be Vietnam Pro · animation đa dạng · dẫn chứng cụ thể ·
// CTA mạnh · layout/typography pro · data-driven SHOTS
// ---------------------------------------------------------------------------

const GRADE = "brightness(1.06) saturate(1.12) contrast(1.02) sepia(0.10) hue-rotate(-6deg)";
const GREEN = "#456809";       // brand green (đậm, từ nhãn)
const SAGE = "#c3d7b5";
const VIOLET = "#6B4C8A";      // brand violet (dải nhãn + chữ CAM SẢ), đậm để tương phản trắng
const VIOLET_LT = "#9b86b3";   // violet sáng cho accent
const ORANGE = "#E8932E";      // cam citrus (Cam Sả) — pop cho CTA

const kbStyle = (index: number, f: number, dur: number): React.CSSProperties => {
  const p = interpolate(f, [0, dur], [0, 1], { extrapolateRight: "clamp" });
  const zoomIn = index % 3 !== 0;
  const scale = zoomIn ? interpolate(p, [0, 1], [1.05, 1.16]) : interpolate(p, [0, 1], [1.16, 1.05]);
  const dir = index % 2 === 0 ? 1 : -1;
  const tx = dir * interpolate(p, [0, 1], [0, 22]);
  const ty = (index % 4 < 2 ? -1 : 1) * interpolate(p, [0, 1], [0, 16]);
  return { transform: `scale(${scale}) translate(${tx}px, ${ty}px)` };
};

// thư viện animation chữ — đa dạng theo "name"
const animStyle = (name: string, f: number, fps: number, delay = 0): React.CSSProperties => {
  const s = spring({ frame: f - delay, fps, config: { damping: 200 } });
  if (name === "scalePop") {
    const p = spring({ frame: f - delay, fps, config: { damping: 12, stiffness: 140 } });
    return { opacity: Math.min(1, p * 1.4), transform: `scale(${interpolate(p, [0, 1], [0.66, 1])})` };
  }
  if (name === "blurIn") return { opacity: s, filter: `blur(${interpolate(s, [0, 1], [18, 0])}px)` };
  if (name === "maskUp") return { opacity: 1, clipPath: `inset(${interpolate(s, [0, 1], [105, 0])}% 0 0 0)` };
  if (name === "slideR") return { opacity: s, transform: `translateX(${interpolate(s, [0, 1], [-40, 0])}px)` };
  return { opacity: s, transform: `translateY(${interpolate(s, [0, 1], [36, 0])}px)` };
};

const Sweep: React.FC<{ from?: number }> = ({ from = 12 }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [from, from + 38], [-170, 175], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 0, left: `${x}%`, width: "42%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.16), transparent)", transform: "skewX(-12deg)" }} />
    </AbsoluteFill>
  );
};

const StarBadge: React.FC = () => (
  <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: VIOLET, color: "#fff", borderRadius: 999, padding: "9px 24px", fontFamily: BVP, fontWeight: 700, fontSize: 30, boxShadow: "0 6px 18px rgba(0,0,0,0.22)" }}>
    <span style={{ color: "#FFC83D", fontSize: 30 }}>★★★★★</span> 5.0
  </div>
);

const Check: React.FC = () => (
  <span style={{ display: "inline-flex", width: 32, height: 32, borderRadius: "50%", background: "#fff", color: GREEN, alignItems: "center", justifyContent: "center", fontWeight: 800, fontSize: 19, marginRight: 13, flex: "0 0 auto" }}>✓</span>
);

const Cap: React.FC<{ text: string; anim?: string }> = ({ text, anim = "slideUp" }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <>
      <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(20,35,12,0.62), transparent 30%)" }} />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 150 }}>
        <div style={{ ...animStyle(anim, f, fps, 4), color: "#fff", fontFamily: BVP, fontSize: 50, fontWeight: 700, textAlign: "center", textShadow: "0 2px 12px rgba(0,0,0,0.55)", padding: "0 60px" }}>{text}</div>
      </AbsoluteFill>
    </>
  );
};

// 1) PAIN — copy cụ thể, treatment tối/căng
const Pain: React.FC<{ src: string; big: string; dur: number; index: number }> = ({ src, big, dur, index }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ ...kbStyle(index, f, dur), filter: "brightness(0.62) saturate(0.8) contrast(1.08) hue-rotate(-8deg)" }}>
        <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,20,8,0.5), rgba(10,20,8,0.25) 50%, rgba(10,20,8,0.6))" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", padding: "0 70px" }}>
        <div style={{ ...animStyle("blurIn", f, fps, 4), color: "#fff", fontFamily: BVP, fontSize: 72, fontWeight: 800, textAlign: "center", lineHeight: 1.1, textShadow: "0 3px 16px rgba(0,0,0,0.6)", whiteSpace: "pre-line" }}>{big}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// 2) CONTRAST — dẫn chứng nỗi đau cụ thể: thuốc diệt ✗ vs hương sả ✓
const Contrast: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const left = animStyle("slideR", f, fps, 4);
  const right = animStyle("slideUp", f, fps, 16);
  const row: React.CSSProperties = { display: "flex", alignItems: "flex-start", gap: 16, marginBottom: 20 };
  return (
    <AbsoluteFill style={{ backgroundColor: "#1c2a14" }}>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, rgba(70,100,45,0.4), rgba(15,25,10,0.95))" }} />
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", padding: "0 80px" }}>
        <div style={{ ...left, marginBottom: 40 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 16, color: "#ff8a7a", fontFamily: BVP, fontWeight: 800, fontSize: 52 }}>
            <span style={{ width: 56, height: 56, borderRadius: "50%", background: "#c0392b", color: "#fff", display: "inline-flex", alignItems: "center", justifyContent: "center", fontSize: 38 }}>✕</span>
            Thuốc xịt côn trùng
          </div>
          <div style={{ color: "#f3d9d4", fontFamily: BVP, fontSize: 38, fontWeight: 500, marginTop: 10, marginLeft: 72 }}>mùi hắc, ngại dùng trong bếp</div>
        </div>
        <div style={right}>
          <div style={{ display: "flex", alignItems: "center", gap: 16, color: "#d6f0a8", fontFamily: BVP, fontWeight: 800, fontSize: 56 }}>
            <span style={{ width: 60, height: 60, borderRadius: "50%", background: GREEN, color: "#fff", display: "inline-flex", alignItems: "center", justifyContent: "center", fontSize: 38 }}>✓</span>
            <span style={{ color: "#d6f0a8" }}>Tinh dầu sả tự nhiên</span>
          </div>
          <div style={{ color: "#eaf6d8", fontFamily: BVP, fontSize: 40, fontWeight: 500, marginTop: 10, marginLeft: 76 }}>thơm dịu, an tâm cả nhà</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// product i2v nhuộm sage
const ProductI2V: React.FC<{ src: string; caption?: string; anim?: string; dur: number; index: number }> = ({ src, caption, anim, dur, index }) => (
  <AbsoluteFill style={{ backgroundColor: "#b8c9a8" }}>
    <AbsoluteFill style={kbStyle(index, useCurrentFrame(), dur)}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ backgroundColor: "rgba(150,176,112,0.46)", mixBlendMode: "multiply" }} />
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, transparent 52%, rgba(40,60,25,0.3))" }} />
    {caption ? <Cap text={caption} anim={anim} /> : null}
  </AbsoluteFill>
);

// branded — bottle + headline + 5★ badge + bullets (typography pro)
const Branded: React.FC<{ cutout: string; top: string; big: string; sub: string; bullets: string[]; star?: boolean; anim?: string; size?: number }> = ({ cutout, top, big, sub, bullets, star, anim = "maskUp", size = 0.52 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = spring({ frame: f - 2, fps, config: { damping: 200 } });
  const botY = Math.sin(f / 24) * 5;
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  return (
    <AbsoluteFill style={{ backgroundColor: SAGE }}>
      <AbsoluteFill style={{ transform: `scale(${interpolate(f, [0, 150], [1.05, 1.12])})` }}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(55,85,35,0.3), rgba(55,85,35,0.03) 38%, rgba(55,85,35,0.14))" }} />
      <AbsoluteFill style={{ flexDirection: "column" }}>
        <div style={{ flex: "0 0 44%", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", paddingTop: 26 }}>
          <div style={{ ...animStyle(anim, f, fps, 3), textAlign: "center", color: "#fff", fontFamily: BVP, textShadow: "0 2px 12px rgba(0,0,0,0.28)" }}>
            <div style={{ fontSize: 30, letterSpacing: 5, fontWeight: 500 }}>{top}</div>
            <div style={{ fontSize: 104, fontWeight: 800, lineHeight: 1, margin: "2px 0" }}>{big}</div>
            <div style={{ fontSize: 26, letterSpacing: 7, fontWeight: 500, opacity: 0.95 }}>{sub}</div>
            <div style={{ width: 130, height: 6, background: VIOLET_LT, borderRadius: 3, margin: "16px auto 0" }} />
          </div>
          {star ? <div style={{ marginTop: 18, opacity: tIn(10) }}><StarBadge /></div> : null}
          <div style={{ marginTop: 22 }}>
            {bullets.map((b, i) => {
              const bi = tIn(16 + i * 7);
              return (
                <div key={i} style={{ display: "flex", alignItems: "center", marginBottom: 14, opacity: bi, transform: `translateX(${interpolate(bi, [0, 1], [-32, 0])}px)`, color: "#fff", fontFamily: BVP, fontSize: 36, fontWeight: 600, textShadow: "0 2px 8px rgba(0,0,0,0.32)" }}>
                  <Check />{b}
                </div>
              );
            })}
          </div>
        </div>
        <div style={{ flex: 1, display: "flex", justifyContent: "center", alignItems: "flex-end", paddingBottom: 66 }}>
          <Img src={staticFile(cutout)} style={{ width: `${size * 100}%`, transform: `translateY(${botY}px)`, filter: "drop-shadow(0 30px 26px rgba(20,40,10,0.42))", opacity: o }} />
        </div>
      </AbsoluteFill>
      <Sweep from={14} />
    </AbsoluteFill>
  );
};

// texture-text — chữ trên macro trôi
const TextureText: React.FC<{ tex: string; big: string; sub: string; bullets: string[]; anim?: string; dur: number; index: number }> = ({ tex, big, sub, bullets, anim = "slideUp", dur, index }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ ...kbStyle(index, f, dur), filter: GRADE }}>
        <OffthreadVideo src={staticFile(tex)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ backgroundColor: "rgba(150,176,112,0.38)", mixBlendMode: "multiply" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(28,42,16,0.5), rgba(28,42,16,0.1) 45%, rgba(28,42,16,0.55))" }} />
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", padding: "0 60px" }}>
        <div style={{ ...animStyle(anim, f, fps, 3), textAlign: "center", color: "#fff", fontFamily: BVP, textShadow: "0 2px 14px rgba(0,0,0,0.45)" }}>
          <div style={{ fontSize: 88, fontWeight: 800, lineHeight: 1.04, whiteSpace: "pre-line" }}>{big}</div>
          <div style={{ fontSize: 28, letterSpacing: 6, fontWeight: 500, marginTop: 8, opacity: 0.95 }}>{sub}</div>
        </div>
        <div style={{ marginTop: 32 }}>
          {bullets.map((b, i) => {
            const bi = tIn(20 + i * 9);
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", marginBottom: 15, opacity: bi, transform: `translateX(${interpolate(bi, [0, 1], [-34, 0])}px)`, color: "#fff", fontFamily: BVP, fontSize: 36, fontWeight: 600, textShadow: "0 2px 8px rgba(0,0,0,0.4)" }}>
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

// 8 mùi — chips dẫn chứng cụ thể
const Chips: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scents = ["Sả chanh", "Cam sả", "Quế", "Bạc hà", "Oải hương", "Sả java", "Hương nhu", "Tràm"];
  const head = animStyle("slideUp", f, fps, 3);
  return (
    <AbsoluteFill style={{ backgroundColor: SAGE }}>
      <AbsoluteFill style={{ transform: `scale(${interpolate(f, [0, 130], [1.05, 1.12])})` }}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(70,100,45,0.2)" }} />
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", padding: "0 60px" }}>
        <div style={{ ...head, textAlign: "center", color: "#fff", fontFamily: BVP, textShadow: "0 2px 12px rgba(0,0,0,0.3)" }}>
          <div style={{ fontSize: 104, fontWeight: 800, lineHeight: 1 }}>8 MÙI HƯƠNG</div>
          <div style={{ fontSize: 32, fontWeight: 500, letterSpacing: 3, marginTop: 6 }}>mỗi mùi một công dụng riêng</div>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 16, marginTop: 40, maxWidth: 900 }}>
          {scents.map((s, i) => {
            const c = spring({ frame: f - (18 + i * 5), fps, config: { damping: 14, stiffness: 130 } });
            return (
              <div key={i} style={{ transform: `scale(${c})`, background: "#fff", color: VIOLET, fontFamily: BVP, fontWeight: 700, fontSize: 38, padding: "12px 30px", borderRadius: 999, boxShadow: "0 6px 16px rgba(0,0,0,0.18)", border: `2px solid ${VIOLET_LT}` }}>{s}</div>
            );
          })}
        </div>
      </AbsoluteFill>
      <Sweep from={16} />
    </AbsoluteFill>
  );
};

// CTA — kêu gọi mạnh
const CTA: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 4, fps, config: { damping: 14, stiffness: 110 } });
  const pulse = 1 + Math.sin(f / 8) * 0.03;
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  return (
    <AbsoluteFill style={{ backgroundColor: SAGE }}>
      <AbsoluteFill style={{ transform: `scale(${interpolate(f, [0, 200], [1.05, 1.14])})` }}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(70,100,45,0.22)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ transform: `scale(${pop})`, textAlign: "center", color: "#fff", fontFamily: BVP, textShadow: "0 2px 14px rgba(0,0,0,0.32)" }}>
          <div style={{ opacity: tIn(8) }}><StarBadge /></div>
          <div style={{ fontSize: 78, fontWeight: 800, lineHeight: 1.05, marginTop: 18 }}>ĐẶT NGAY<br />HÔM NAY</div>
          <div style={{ transform: `scale(${pulse})`, background: ORANGE, color: "#3a2208", fontFamily: BVP, fontWeight: 800, fontSize: 46, padding: "20px 46px", borderRadius: 999, marginTop: 26, display: "inline-block", boxShadow: "0 12px 32px rgba(120,70,10,0.4)" }}>
            Thêm vào giỏ — chỉ từ 97.999đ →
          </div>
          <div style={{ fontSize: 34, fontWeight: 600, marginTop: 26, opacity: tIn(24) }}>Freeship toàn quốc · Hoàn tiền trong 7 ngày</div>
          <div style={{ fontSize: 30, fontWeight: 700, letterSpacing: 4, marginTop: 26, opacity: tIn(30) }}>tdsc · tinhdausachanh.com</div>
        </div>
      </AbsoluteFill>
      <Sweep from={20} />
    </AbsoluteFill>
  );
};

// ---- SHOT LIST ----
const SHOTS: any[] = [
  { kind: "pain", src: "stock/05_kitchen.mp4", big: "Tối đến, gián kiến\nlại kéo về khe tủ bếp", dur: 112, trans: "fade", td: 8 },
  { kind: "contrast", dur: 124, trans: "wipeB", td: 12 },
  { kind: "i2v", src: "hero_camsa_v2.mp4", cap: "Đã có — Xịt Tinh Dầu Cam Sả", anim: "scalePop", dur: 108, trans: "fade", td: 8 },
  { kind: "branded", cutout: "cut_camsa.png", top: "XỊT TINH DẦU", big: "CAM SẢ", sub: "ORANGE LEMONGRASS", star: true, bullets: ["Hương xua đuổi gián, kiến", "Gốc thực vật, dịu nhẹ", "An toàn cho bé & cả nhà"], anim: "maskUp", dur: 164, trans: "slideR", td: 10 },
  { kind: "texture", tex: "stock/14_mist_spray.mp4", big: "XUA ĐUỔI\nBẰNG HƯƠNG", sub: "KHÔNG PHẢI THUỐC DIỆT", bullets: ["Chỉ cần xịt nhẹ quanh bếp", "Hương thơm lan toả"], anim: "blurIn", dur: 140, trans: "fade", td: 8 },
  { kind: "texture", tex: "stock/02_orange_macro_hq.mp4", big: "KHỬ MÙI", sub: "TANH CÁ · DẦU MỠ", bullets: ["Cho bếp luôn thơm mát"], anim: "slideUp", dur: 132, trans: "slideL", td: 10 },
  { kind: "i2v", src: "hero_34.mp4", cap: "Thành phần thực vật · an toàn cho bé", anim: "slideUp", dur: 112, trans: "fade", td: 8 },
  { kind: "chips", dur: 144, trans: "wipeR", td: 12 },
  { kind: "cta", dur: 188 },
];

// returns mixed presentation kinds — a union of TransitionPresentation<T> breaks the generic; any is correct here
const transFor = (name: string): import("@remotion/transitions").TransitionPresentation<any> => {
  if (name === "slideR") return slide({ direction: "from-right" });
  if (name === "slideL") return slide({ direction: "from-left" });
  if (name === "wipeB") return wipe({ direction: "from-bottom" });
  if (name === "wipeR") return wipe({ direction: "from-right" });
  return fade();
};

const ShotView: React.FC<{ shot: any; index: number }> = ({ shot, index }) => {
  switch (shot.kind) {
    case "pain": return <Pain src={shot.src} big={shot.big} dur={shot.dur} index={index} />;
    case "contrast": return <Contrast />;
    case "i2v": return <ProductI2V src={shot.src} caption={shot.cap} anim={shot.anim} dur={shot.dur} index={index} />;
    case "branded": return <Branded cutout={shot.cutout} top={shot.top} big={shot.big} sub={shot.sub} bullets={shot.bullets} star={shot.star} anim={shot.anim} size={shot.size} />;
    case "texture": return <TextureText tex={shot.tex} big={shot.big} sub={shot.sub} bullets={shot.bullets} anim={shot.anim} dur={shot.dur} index={index} />;
    case "chips": return <Chips />;
    default: return <CTA />;
  }
};

export const BrandFilm2: React.FC = () => {
  const children: React.ReactNode[] = [];
  SHOTS.forEach((s, i) => {
    children.push(
      <TransitionSeries.Sequence key={`s${i}`} durationInFrames={s.dur}>
        <ShotView shot={s} index={i} />
      </TransitionSeries.Sequence>
    );
    if (i < SHOTS.length - 1) {
      children.push(<TransitionSeries.Transition key={`t${i}`} presentation={transFor(s.trans)} timing={linearTiming({ durationInFrames: s.td ?? 8 })} />);
    }
  });
  return (
    <AbsoluteFill style={{ backgroundColor: SAGE }}>
      <Sequence from={70}>
        <Audio src={staticFile("vieneu_camsa2.mp3")} />
      </Sequence>
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 40, 1120, 1158], [0, 0.12, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <TransitionSeries>{children}</TransitionSeries>
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "flex-start", padding: "0 0 34px 28px", pointerEvents: "none" }}>
        <div style={{ fontSize: 19, fontStyle: "italic", color: "rgba(255,255,255,0.85)", fontFamily: BVP, textShadow: "0 1px 5px rgba(0,0,0,0.5)" }}>Hình ảnh &amp; voice trong video do AI thực hiện</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
