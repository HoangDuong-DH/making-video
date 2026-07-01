import {
  AbsoluteFill, Img, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring,
} from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily: MF } = loadFont("normal", { weights: ["500", "600", "700", "800", "900"], subsets: ["latin", "vietnamese"] });

// BRAND FILM 7 — Serum Ốc Sên Nga. Hệ màu KEM + NAVY + GOLD khớp bộ ảnh Shopee. Chỉ Ốc Sên.
const CREAM = "#FBF6EC";
const NAVY = "#16315C";
const NAVY_DEEP = "#0E2347";
const GOLD = "#C49A3F";
const GOLD_LT = "#E6CB86";
const GOLD_DK = "#9C7626";
const INK = "#2E2B2A";
const SILK = `radial-gradient(122% 100% at 50% 26%, #FFFDF8 0%, #F7ECD6 52%, #ECDAB6 100%)`;

// ---------- accents ----------
const Sheen: React.FC = () => {
  const f = useCurrentFrame();
  const x = interpolate(f % 210, [0, 210], [-45, 145]);
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden", mixBlendMode: "soft-light" }}>
      <div style={{ position: "absolute", top: 0, left: `${x}%`, width: "62%", height: "100%", background: "linear-gradient(105deg, transparent, rgba(255,255,255,0.55), transparent)", transform: "skewX(-14deg)" }} />
    </AbsoluteFill>
  );
};

const Bokeh: React.FC = () => {
  const f = useCurrentFrame();
  const dots = [[16, 22, 230], [84, 16, 170], [72, 80, 250], [22, 84, 190], [52, 44, 140]];
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      {dots.map((d, i) => (
        <div key={i} style={{ position: "absolute", left: `${d[0] + Math.sin(f / 64 + i) * 1.4}%`, top: `${d[1] + Math.cos(f / 72 + i) * 1.4}%`, width: d[2], height: d[2], borderRadius: "50%", background: `radial-gradient(circle, rgba(228,200,130,${0.16 - i * 0.018}), transparent 70%)`, transform: "translate(-50%,-50%)" }} />
      ))}
    </AbsoluteFill>
  );
};

const Petals: React.FC<{ n?: number }> = ({ n = 11 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      {Array.from({ length: n }).map((_, i) => {
        const seed = (i * 97.3) % 100;
        const speed = 0.09 + (i % 4) * 0.05;
        const y = (((f * speed) + seed * 1.2) % 122) - 8;
        const x = seed + Math.sin(f / 52 + i) * 4;
        const rot = f * (0.4 + (i % 3) * 0.2) + i * 40;
        const s = 11 + (i % 4) * 7;
        return <div key={i} style={{ position: "absolute", left: `${x}%`, top: `${y}%`, width: s, height: s * 1.35, background: "radial-gradient(circle at 50% 28%, #fff, rgba(255,248,236,0.55) 66%, transparent)", borderRadius: "50% 50% 50% 50% / 62% 62% 38% 38%", transform: `rotate(${rot}deg)`, opacity: 0.45 + (i % 3) * 0.12, filter: "drop-shadow(0 2px 3px rgba(180,150,90,0.18))" }} />;
      })}
    </AbsoluteFill>
  );
};

const Drops: React.FC<{ n?: number }> = ({ n = 9 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: n }).map((_, i) => {
        const x = (i * 83.7) % 100, y = (i * 41.3) % 100;
        const tw = (Math.sin(f / 13 + i * 1.3) + 1) / 2;
        const s = 8 + (i % 3) * 6;
        return <div key={i} style={{ position: "absolute", left: `${x}%`, top: `${y}%`, width: s, height: s, borderRadius: "50%", background: "radial-gradient(circle at 38% 30%, #fff 0%, rgba(228,196,120,0.85) 42%, transparent 64%)", opacity: tw * 0.85 }} />;
      })}
    </AbsoluteFill>
  );
};

const Sweep: React.FC<{ from?: number }> = ({ from = 8 }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [from, from + 42], [-170, 175], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 0, left: `${x}%`, width: "40%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.22), transparent)", transform: "skewX(-12deg)" }} />
    </AbsoluteFill>
  );
};

const Logo: React.FC = () => (
  <div style={{ position: "absolute", top: 30, left: 0, width: "100%", display: "flex", justifyContent: "center", pointerEvents: "none", zIndex: 20 }}>
    <div style={{ background: "rgba(255,255,255,0.86)", borderRadius: 999, padding: "9px 26px", boxShadow: "0 4px 14px rgba(120,90,30,0.16)", display: "flex", alignItems: "center" }}>
      <Img src={staticFile("cut_logo.png")} style={{ width: 300, display: "block" }} />
    </div>
  </div>
);

const Eyebrow: React.FC<{ children: React.ReactNode; delay?: number }> = ({ children, delay = 2 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - delay, fps, config: { damping: 18, stiffness: 120 } });
  return (
    <div style={{ display: "inline-flex", alignItems: "center", gap: 12, opacity: Math.min(1, p * 1.3), transform: `translateY(${interpolate(p, [0, 1], [-14, 0])}px)` }}>
      <span style={{ width: 34, height: 2, background: GOLD }} />
      <span style={{ fontFamily: MF, fontWeight: 700, fontSize: 28, letterSpacing: 5, color: GOLD_DK }}>{children}</span>
      <span style={{ width: 34, height: 2, background: GOLD }} />
    </div>
  );
};

// ---------- image scene (ảnh thật listing, full-bleed + ken burns) ----------
const ImageScene: React.FC<{ src: string; dur: number; index: number }> = ({ src, dur, index }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 1, fps, config: { damping: 200 } });
  const z = interpolate(f, [0, dur], [1.03, 1.1]);
  const pan = (index % 2 ? 1 : -1) * interpolate(f, [0, dur], [0, 16]);
  return (
    <AbsoluteFill style={{ background: SILK }}>
      <Sheen />
      <Bokeh />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ width: "100%", display: "flex", justifyContent: "center", transform: `scale(${z * interpolate(intro, [0, 1], [0.97, 1])}) translateX(${pan}px)`, opacity: intro, filter: "drop-shadow(0 18px 36px rgba(150,110,40,0.18))" }}>
          <Img src={staticFile(src)} style={{ width: "100%", display: "block" }} />
        </div>
      </AbsoluteFill>
      <Petals n={9} />
      <Sweep from={10} />
    </AbsoluteFill>
  );
};

// ---------- product scene (chai thật + bục vàng) ----------
const ProductScene: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 16, stiffness: 80 } });
  const float = Math.sin(f / 26) * 9;
  const sweepX = interpolate(f % 96, [0, 96], [-28, 130]);
  const glow = 0.45 + Math.sin(f / 18) * 0.16;
  return (
    <AbsoluteFill style={{ background: SILK }}>
      <Sheen />
      <Bokeh />
      <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center" }}>
        <Eyebrow delay={4}>NHẬP KHẨU NGA · CHÍNH HÃNG</Eyebrow>
        <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 84, color: NAVY, lineHeight: 1.04, marginTop: 14 }}>SERUM ỐC SÊN</div>
        <div style={{ fontFamily: MF, fontWeight: 600, fontSize: 36, color: GOLD_DK, marginTop: 4 }}>Tinh chất ốc sên cô đặc</div>
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 110 }}>
        <div style={{ position: "absolute", width: 660, height: 660, borderRadius: "50%", background: `radial-gradient(circle, rgba(255,255,255,${glow}), rgba(230,203,134,0.4) 52%, transparent 70%)`, transform: `scale(${0.9 + intro * 0.1})` }} />
        <div style={{ position: "absolute", bottom: 318, width: 470, height: 96, borderRadius: "50%", background: "radial-gradient(ellipse at 50% 38%, rgba(228,200,130,0.85), rgba(196,154,63,0.32) 58%, transparent 74%)", filter: "blur(3px)" }} />
        <div style={{ position: "relative", height: "52%", transform: `translateY(${-30 + float}px) scale(${0.74 + intro * 0.3})`, filter: "drop-shadow(0 30px 38px rgba(150,110,30,0.34))" }}>
          <Img src={staticFile("cut_snail.png")} style={{ height: "100%" }} />
          <div style={{ position: "absolute", top: 0, left: `${sweepX}%`, width: "26%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.6), transparent)", transform: "skewX(-14deg)", mixBlendMode: "screen" }} />
          <Img src={staticFile("cut_snail.png")} style={{ position: "absolute", left: 0, top: "101%", height: "44%", width: "100%", objectFit: "cover", objectPosition: "top", transform: "scaleY(-1)", opacity: 0.2, WebkitMaskImage: "linear-gradient(to bottom, rgba(0,0,0,0.6), transparent 70%)", maskImage: "linear-gradient(to bottom, rgba(0,0,0,0.6), transparent 70%)" }} />
        </div>
      </AbsoluteFill>
      <Petals n={10} />
      <Drops n={8} />
    </AbsoluteFill>
  );
};

// ---------- ingredients (custom in-style) ----------
const IngRow: React.FC<{ tag: string; name: string; benefit: string; delay: number; color: string }> = ({ tag, name, benefit, delay, color }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - delay, fps, config: { damping: 14, stiffness: 120 } });
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 26, width: 840, background: "rgba(255,255,255,0.9)", borderRadius: 26, padding: "20px 36px", boxShadow: "0 14px 30px rgba(150,110,40,0.12)", border: `2px solid ${GOLD_LT}`, opacity: Math.min(1, p * 1.3), transform: `translateX(${interpolate(p, [0, 1], [-50, 0])}px)` }}>
      <div style={{ flex: "0 0 auto", width: 118, height: 118, borderRadius: "50%", background: `radial-gradient(circle at 38% 32%, #fff, ${color})`, boxShadow: `0 10px 22px ${color}66, inset 0 -6px 14px rgba(0,0,0,0.14)`, display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: MF, fontWeight: 900, fontSize: 38, border: "4px solid #fff" }}>{tag}</div>
      <div style={{ textAlign: "left", fontFamily: MF }}>
        <div style={{ fontSize: 44, fontWeight: 800, color: NAVY, lineHeight: 1.08 }}>{name}</div>
        <div style={{ fontSize: 32, fontWeight: 600, color: GOLD_DK, marginTop: 2 }}>{benefit}</div>
      </div>
    </div>
  );
};

const IngredientScene: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const head = spring({ frame: f - 2, fps, config: { damping: 16 } });
  const badge = (d: number) => spring({ frame: f - d, fps, config: { damping: 13, stiffness: 130 } });
  const items = [["0% CỒN"], ["0% PARABEN"], ["0% SILICON"]];
  return (
    <AbsoluteFill style={{ background: SILK }}>
      <Sheen />
      <Bokeh />
      <div style={{ position: "absolute", top: 162, width: "100%", textAlign: "center", opacity: Math.min(1, head * 1.3), transform: `translateY(${interpolate(head, [0, 1], [-16, 0])}px)` }}>
        <Eyebrow delay={3}>CÔNG THỨC PHỤC HỒI</Eyebrow>
        <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 80, color: NAVY, lineHeight: 1.04, marginTop: 12 }}>THÀNH PHẦN VÀNG</div>
      </div>
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 22, paddingTop: 150 }}>
        <IngRow tag="OS" name="Tinh chất Ốc Sên" benefit="Phục hồi · làm dịu da" delay={14} color={GOLD} />
        <IngRow tag="PEP" name="Peptides" benefit="Nuôi dưỡng · săn chắc" delay={30} color="#C9A24B" />
        <IngRow tag="B5" name="Bưởi · Dầu hoa cam" benefit="Cấp ẩm · dưỡng sáng" delay={46} color="#9FB060" />
      </AbsoluteFill>
      <div style={{ position: "absolute", bottom: 150, width: "100%", display: "flex", justifyContent: "center", gap: 20 }}>
        {items.map((b, i) => (
          <div key={i} style={{ fontFamily: MF, fontWeight: 800, fontSize: 32, color: "#fff", background: `linear-gradient(135deg, ${NAVY}, ${NAVY_DEEP})`, borderRadius: 999, padding: "12px 30px", boxShadow: "0 8px 18px rgba(20,40,80,0.28)", opacity: Math.min(1, badge(56 + i * 8) * 1.3), transform: `scale(${interpolate(badge(56 + i * 8), [0, 1], [0.6, 1])})` }}>{b}</div>
        ))}
      </div>
      <Petals n={9} />
    </AbsoluteFill>
  );
};

// ---------- CTA (chai thật + navy/gold + combo 2 snail-only) ----------
const CTAScene: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 16, stiffness: 80 } });
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const pulse = 1 + Math.sin(f / 8) * 0.035;
  const btnGlow = 0.4 + Math.sin(f / 9) * 0.22;
  const float = Math.sin(f / 26) * 8;
  return (
    <AbsoluteFill style={{ background: SILK }}>
      <Sheen />
      <Bokeh />
      <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center" }}>
        <Eyebrow delay={2}>BEAUTY VISAGE · 30ML</Eyebrow>
        <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 72, color: NAVY, lineHeight: 1.16, marginTop: 12 }}>PHỤC HỒI DỊU LÀNH<br />CHO DA KHỎE ĐẸP</div>
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 96 }}>
        <div style={{ position: "absolute", bottom: 250, width: 420, height: 84, borderRadius: "50%", background: "radial-gradient(ellipse at 50% 40%, rgba(228,200,130,0.8), transparent 70%)", filter: "blur(3px)" }} />
        <Img src={staticFile("cut_snail.png")} style={{ height: "44%", transform: `translateY(${float}px) scale(${0.8 + intro * 0.2})`, opacity: intro, filter: "drop-shadow(0 24px 32px rgba(150,110,30,0.32))" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 250 }}>
        <div style={{ position: "relative", transform: `scale(${pulse})`, opacity: tIn(10) }}>
          <div style={{ position: "absolute", inset: -10, borderRadius: 999, background: GOLD, filter: "blur(22px)", opacity: btnGlow }} />
          <div style={{ position: "relative", background: `linear-gradient(135deg, ${GOLD_LT}, ${GOLD})`, color: NAVY_DEEP, fontFamily: MF, fontWeight: 900, fontSize: 52, padding: "22px 60px", borderRadius: 999, boxShadow: "0 14px 30px rgba(150,110,30,0.4)", border: "2px solid #fff" }}>Đặt mua ngay →</div>
        </div>
        <div style={{ marginTop: 26, display: "flex", gap: 12, opacity: tIn(20) }}>
          {["Chính hãng Nga", "Freeship", "Đổi trả 15 ngày"].map((t, i) => (
            <div key={i} style={{ fontFamily: MF, fontWeight: 700, fontSize: 30, color: "#fff", background: `linear-gradient(135deg, ${NAVY}, ${NAVY_DEEP})`, borderRadius: 999, padding: "10px 26px", boxShadow: "0 6px 14px rgba(20,40,80,0.24)" }}>{t}</div>
          ))}
        </div>
      </AbsoluteFill>
      <Petals n={12} />
      <Drops n={8} />
    </AbsoluteFill>
  );
};

const GradeOverlay: React.FC = () => {
  const f = useCurrentFrame();
  const gx = (f * 7) % 160, gy = (f * 13) % 160;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 88% 78% at 50% 44%, transparent 60%, rgba(120,90,40,0.16))" }} />
      <AbsoluteFill style={{ opacity: 0.04, mixBlendMode: "overlay", backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")`, backgroundPosition: `${gx}px ${gy}px` }} />
    </AbsoluteFill>
  );
};

const SHOTS: any[] = [
  { kind: "image", src: "sn_pain.png", dur: 206, trans: "slideL", td: 12 },
  { kind: "product", dur: 234, trans: "fade", td: 12 },
  { kind: "ingredients", dur: 200, trans: "fade", td: 12 },
  { kind: "image", src: "sn_usage.png", dur: 202, trans: "fade", td: 12 },
  { kind: "image", src: "sn_quality.png", dur: 182, trans: "fade", td: 12 },
  { kind: "image", src: "sn_review.png", dur: 176, trans: "fade", td: 12 },
  { kind: "cta", dur: 208 },
];
const NARR = [
  { src: "vo_sa1_p.mp3", at: 8 }, { src: "vo_sa2_p.mp3", at: 202 }, { src: "vo_sa3_p.mp3", at: 424 },
  { src: "vo_sa4_p.mp3", at: 612 }, { src: "vo_sa5_p.mp3", at: 802 }, { src: "vo_sa6_p.mp3", at: 972 }, { src: "vo_sa7_p.mp3", at: 1136 },
];
const CUTS = [194, 416, 604, 794, 964, 1128];

const transFor = (name: string) => {
  if (name === "slideL") return slide({ direction: "from-left" });
  if (name === "slideR") return slide({ direction: "from-right" });
  return fade();
};

const ShotView: React.FC<{ shot: any; index: number }> = ({ shot, index }) => {
  switch (shot.kind) {
    case "image": return <ImageScene src={shot.src} dur={shot.dur} index={index} />;
    case "product": return <ProductScene dur={shot.dur} />;
    case "ingredients": return <IngredientScene />;
    default: return <CTAScene />;
  }
};

export const BrandFilm7: React.FC = () => {
  const children: React.ReactNode[] = [];
  SHOTS.forEach((s, i) => {
    children.push(
      <TransitionSeries.Sequence key={`s${i}`} durationInFrames={s.dur}>
        <ShotView shot={s} index={i} />
      </TransitionSeries.Sequence>
    );
    if (i < SHOTS.length - 1) {
      children.push(<TransitionSeries.Transition key={`t${i}`} presentation={transFor(s.trans)} timing={linearTiming({ durationInFrames: s.td ?? 10 })} />);
    }
  });
  return (
    <AbsoluteFill style={{ backgroundColor: CREAM }}>
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 40, 1292, 1336], [0, 0.11, 0.11, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {NARR.map((n, i) => (
        <Sequence key={`v${i}`} from={n.at}><Audio src={staticFile(n.src)} /></Sequence>
      ))}
      {CUTS.map((c, i) => (
        <Sequence key={`w${i}`} from={c - 4} durationInFrames={26}>
          <Audio src={staticFile("sfx/whoosh.wav")} volume={0.16} />
          <Audio src={staticFile("sfx/impact.wav")} volume={0.24} />
        </Sequence>
      ))}
      <Sequence from={198} durationInFrames={45}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.36} /></Sequence>
      {[432, 452, 472].map((p, i) => (
        <Sequence key={`pop${i}`} from={p} durationInFrames={18}><Audio src={staticFile("sfx/pop.wav")} volume={0.36} /></Sequence>
      ))}
      {[972, 992, 1012].map((p, i) => (
        <Sequence key={`rev${i}`} from={p} durationInFrames={18}><Audio src={staticFile("sfx/pop.wav")} volume={0.3} /></Sequence>
      ))}
      <Sequence from={1096} durationInFrames={44}><Audio src={staticFile("sfx/riser.wav")} volume={0.3} /></Sequence>
      <Sequence from={1132} durationInFrames={45}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.4} /></Sequence>
      <TransitionSeries>{children}</TransitionSeries>
      <GradeOverlay />
      <Logo />
    </AbsoluteFill>
  );
};
