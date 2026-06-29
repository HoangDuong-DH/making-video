/**
 * AloeReel v2 — Eveline Organic Aloe + Collagen Micellar Water 500ml.
 * Fixes: deeper emerald theme (no glare), CROSSFADE between scenes (no jank),
 * ASIAN-woman footage, tightened to ~44s (6 beats), cleaner bottle cutout.
 * Arc: HERO → PAIN(tẩy trang xong vẫn) → DEMO(swatch) → 3 TÁC ĐỘNG(+96% thiên nhiên)
 *   → TRUST(gold/EU tone-shift) → CTA(+combo). VO 48kHz flowing. Compliance locked.
 */
import {
  AbsoluteFill, OffthreadVideo, Img, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring, Easing,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily: MF } = loadFont("normal", { weights: ["600", "700", "800", "900"], subsets: ["latin", "vietnamese"] });

// ── theme (deep emerald — not glaring) ─────────────────────────
const GDEEP = "#0C4A31";
const GINK = "#06281A";
const GREEN = "#34B377";
const MINT = "#7ED7A5";
const GOLDA = "#F0D58A", GOLDB = "#C99A38";
const GOLD = `linear-gradient(135deg,${GOLDA},${GOLDB})`;
const ORANGE = "#F2683C";
const MINT_BG = "radial-gradient(125% 100% at 50% 30%, #2E8A5E 0%, #1A6A47 40%, #0E4A32 74%, #083322 100%)";
const GOLD_BG = "radial-gradient(125% 100% at 50% 30%, #E7C778 0%, #C99C40 42%, #997322 76%, #6A4F18 100%)";

const Bg: React.FC<{ children?: React.ReactNode; gold?: boolean }> = ({ children, gold }) => (
  <AbsoluteFill style={{ background: gold ? GOLD_BG : MINT_BG }}>{children}</AbsoluteFill>
);

// crossfade wrapper: fade in over first `inFrames` (previous scene shows underneath)
const SceneFade: React.FC<{ children: React.ReactNode; inFrames: number }> = ({ children, inFrames }) => {
  const f = useCurrentFrame();
  const op = inFrames > 0 ? interpolate(f, [0, inFrames], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  return <AbsoluteFill style={{ opacity: op }}>{children}</AbsoluteFill>;
};

const Clip: React.FC<{ src: string; dur: number; zoomFrom?: number; zoomTo?: number; blur?: number; dark?: number; punch?: boolean }> =
  ({ src, dur, zoomFrom = 1.05, zoomTo = 1.12, blur = 0, dark = 0, punch }) => {
    const f = useCurrentFrame();
    const base = interpolate(f, [0, dur], [zoomFrom, zoomTo]);
    const pk = punch ? interpolate(f, [0, 11], [1.14, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) : 1;
    return <AbsoluteFill style={{ backgroundColor: "#0c3a26" }}>
      <AbsoluteFill style={{ transform: `scale(${base * pk})`, filter: blur ? `blur(${blur}px)` : undefined }}>
        <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 84% 72% at 50% 44%, transparent 42%, rgba(6,40,26,0.4))" }} />
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(20,90,60,0.16), rgba(10,60,40,0.18)), rgba(6,40,26,${dark})`, mixBlendMode: dark ? "normal" : "soft-light" }} />
    </AbsoluteFill>;
  };

const KCap: React.FC<{ lines: { t: string; hot?: boolean }[]; pos: number; size?: number }> =
  ({ lines, pos, size = 86 }) => {
    const f = useCurrentFrame(); const { fps } = useVideoConfig();
    const p = spring({ frame: f, fps, config: { damping: 15, stiffness: 150, mass: 0.7 } });
    const s = interpolate(p, [0, 1], [0.76, 1]);
    return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: pos, pointerEvents: "none" }}>
      <div style={{ transform: `scale(${s}) translateY(${interpolate(p, [0, 1], [12, 0])}px)`, textAlign: "center", fontFamily: MF, fontWeight: 900, fontSize: size, lineHeight: 1.04, letterSpacing: 0.4, padding: "0 44px" }}>
        {lines.map((ln, i) => (
          <div key={i} style={{ color: ln.hot ? "#FFE39A" : "#fff", WebkitTextStroke: `3px ${GINK}`, textShadow: `0 4px 0 ${GINK}, 0 9px 22px rgba(6,40,26,0.5)`, paintOrder: "stroke fill" } as any}>{ln.t}</div>
        ))}
      </div>
    </AbsoluteFill>;
  };

const Sticker: React.FC<{ children: React.ReactNode; top: number; rot?: number; bg?: string; col?: string; delay?: number; size?: number }> =
  ({ children, top, rot = -3, bg = "#fff", col = GDEEP, delay = 0, size = 50 }) => {
    const f = useCurrentFrame(); const { fps } = useVideoConfig();
    const p = spring({ frame: f - delay, fps, config: { damping: 14, stiffness: 170, mass: 0.7 } });
    return <div style={{ position: "absolute", top, left: "50%", transform: `translateX(-50%) rotate(${rot}deg) scale(${interpolate(p, [0, 1], [0.5, 1])})`, opacity: Math.min(1, p * 1.4), background: bg, color: col, fontFamily: MF, fontWeight: 900, fontSize: size, padding: "13px 28px", borderRadius: 15, boxShadow: "0 10px 24px rgba(4,30,20,0.4)", whiteSpace: "nowrap" }}>{children}</div>;
  };

const SPARK = [[0.24, 0.22], [0.76, 0.28], [0.18, 0.56], [0.82, 0.58], [0.5, 0.13], [0.64, 0.76], [0.34, 0.8]];
const Sparkles: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ pointerEvents: "none" }}>
    {SPARK.map(([x, y], i) => {
      const tw = 0.2 + 0.65 * Math.abs(Math.sin((f + i * 19) / 17));
      const sz = 6 + (i % 3) * 3;
      return <div key={i} style={{ position: "absolute", left: `${x * 100}%`, top: `${y * 100}%`, width: sz, height: sz, borderRadius: "50%", background: "#fff", opacity: tw, boxShadow: "0 0 10px rgba(180,240,210,0.85)" }} />;
    })}
  </AbsoluteFill>;
};

const AnimatedBottle: React.FC<{ h?: number; delay?: number; yoff?: number; spark?: boolean }> = ({ h = 1020, delay = 2, yoff = 0, spark = true }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - delay, fps, config: { damping: 12, stiffness: 95, mass: 0.9 } });
  const rot = interpolate(intro, [0, 1], [-9, -3]);
  const sc = interpolate(intro, [0, 1], [0.55, 1]);
  const float = Math.sin(f / 26) * 8;
  const pulse = 1 + Math.sin(f / 22) * 0.05;
  return <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
    <div style={{ position: "absolute", width: 640, height: 640, borderRadius: "50%", transform: `translateY(${yoff}px) scale(${pulse})`, background: "radial-gradient(circle, rgba(190,245,215,0.4), rgba(120,215,165,0.16) 46%, transparent 66%)", filter: "blur(10px)" }} />
    {spark && <Sparkles />}
    <div style={{ position: "relative", height: h, transform: `translateY(${float + yoff}px) rotate(${rot}deg) scale(${sc})`, opacity: intro }}>
      <Img src={staticFile("aloe_bottle.png")} style={{ height: "100%", filter: "drop-shadow(0 24px 44px rgba(4,30,20,0.5)) saturate(1.06) contrast(1.03)" }} />
    </div>
  </AbsoluteFill>;
};

// ── scenes ────────────────────────────────────────────────────
const HERO: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return <AbsoluteFill>
    <Clip src="alo_leaf.mp4" dur={264} blur={10} dark={0.22} zoomFrom={1.1} zoomTo={1.2} />
    <AnimatedBottle h={1000} delay={4} yoff={20} spark={false} />
    <KCap pos={150} size={80} lines={[{ t: "TẨY TRANG LÔ HỘI" }, { t: "+ COLLAGEN", hot: true }]} />
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 250 }}>
      <div style={{ display: "flex", gap: 12 }}>
        {["96% THIÊN NHIÊN", "VEGAN", "KHÔNG CỒN"].map((t, i) => {
          const p = spring({ frame: f - (40 + i * 10), fps, config: { damping: 14, stiffness: 160 } });
          return <span key={i} style={{ opacity: Math.min(1, p * 1.4), transform: `scale(${interpolate(p, [0, 1], [0.6, 1])})`, background: "rgba(255,255,255,0.95)", color: GDEEP, fontFamily: MF, fontWeight: 900, fontSize: 28, padding: "10px 18px", borderRadius: 999, boxShadow: "0 6px 16px rgba(4,30,20,0.3)" }}>{t}</span>;
        })}
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const PAIN: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const pains = ["KHÔ CĂNG · CHÂM CHÍCH", "CAY XÈ MẮT", "LAU MÃI KHÔNG SẠCH"];
  return <AbsoluteFill>
    <Clip src="aloe_pain.mp4" dur={220} dark={0.32} zoomFrom={1.12} zoomTo={1.04} />
    <KCap pos={160} size={74} lines={[{ t: "TẨY TRANG XONG" }, { t: "VẪN…", hot: true }]} />
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 240, gap: 14 }}>
      {pains.map((t, i) => {
        const p = spring({ frame: f - (54 + i * 16), fps, config: { damping: 15, stiffness: 160 } });
        return <div key={i} style={{ opacity: Math.min(1, p * 1.4), transform: `translateX(${interpolate(p, [0, 1], [-30, 0])}px)`, background: "rgba(255,255,255,0.95)", color: "#C0392B", fontFamily: MF, fontWeight: 900, fontSize: 34, padding: "12px 24px", borderRadius: 999, boxShadow: "0 8px 20px rgba(0,0,0,0.25)" }}><span style={{ color: "#E74C3C" }}>✕ </span>{t}</div>;
      })}
    </AbsoluteFill>
  </AbsoluteFill>;
};

const DEMO: React.FC = () => (
  <AbsoluteFill>
    <Clip src="aloe_demo.mp4" dur={200} zoomFrom={1.08} zoomTo={1.16} />
    <KCap pos={150} size={70} lines={[{ t: "SẠCH MAKEUP LÌ" }, { t: "CHỈ 1 LẦN LAU", hot: true }]} />
    <Sticker top={1480} rot={-2} bg="#fff" col={GDEEP} delay={20} size={40}>KHÔNG CHÀ XÁT MẠNH</Sticker>
  </AbsoluteFill>
);

const ThreeBeat: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const items = [
    { n: "LÀM SẠCH SÂU", s: "MAKEUP LÌ · CHỐNG NƯỚC · BỤI · DẦU", c: GREEN },
    { n: "CẤP ẨM DƯỠNG", s: "LÔ HỘI + COLLAGEN, DA KHÔNG KHÔ CĂNG", c: "#3FB8A0" },
    { n: "DỊU NHẸ", s: "KHÔNG CỒN · pH CÂN BẰNG", c: "#67B23E" },
  ];
  return <Bg>
    <Sparkles />
    <AnimatedBottle h={500} delay={2} yoff={-470} spark={false} />
    <KCap pos={96} size={62} lines={[{ t: "3 TÁC ĐỘNG ·", hot: true }, { t: "1 BƯỚC" }]} />
    <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "stretch", gap: 18, padding: "0 64px", marginTop: 380 }}>
      {items.map((it, i) => {
        const p = spring({ frame: f - (24 + i * 16), fps, config: { damping: 15, stiffness: 150 } });
        return <div key={i} style={{ display: "flex", alignItems: "center", gap: 18, background: "#fff", borderRadius: 22, padding: "18px 24px", boxShadow: "0 12px 26px rgba(4,30,20,0.3)", opacity: Math.min(1, p * 1.4), transform: `translateX(${interpolate(p, [0, 1], [-34, 0])}px)` }}>
          <div style={{ flex: "0 0 auto", width: 62, height: 62, borderRadius: 16, background: it.c, color: "#fff", fontFamily: MF, fontWeight: 900, fontSize: 32, display: "flex", alignItems: "center", justifyContent: "center" }}>{i + 1}</div>
          <div style={{ flex: 1 }}>
            <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 36, color: "#123D2B" }}>{it.n}</div>
            <div style={{ fontFamily: MF, fontWeight: 700, fontSize: 21, color: "#5C7A6B" }}>{it.s}</div>
          </div>
        </div>;
      })}
    </AbsoluteFill>
    <Sticker top={1630} rot={-2} bg={`linear-gradient(135deg,${MINT},${GREEN})`} col="#fff" delay={70} size={38}>96% THÀNH PHẦN THIÊN NHIÊN · VEGAN</Sticker>
  </Bg>;
};

const TrustBeat: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const card = spring({ frame: f - 38, fps, config: { damping: 15, stiffness: 130 } });
  return <Bg gold>
    <Sparkles />
    <AnimatedBottle h={650} delay={2} yoff={-280} spark={false} />
    <Sticker top={128} rot={-3} bg="#fff" col="#7A5A10" delay={2} size={44}>CHÍNH HÃNG NHẬP KHẨU CHÂU ÂU</Sticker>
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 250 }}>
      <div style={{ background: "rgba(255,255,255,0.97)", borderRadius: 20, padding: "22px 36px", fontFamily: MF, textAlign: "center", boxShadow: "0 14px 30px rgba(90,60,10,0.3)", transform: `scale(${interpolate(card, [0, 1], [0.85, 1])})`, opacity: card }}>
        <div style={{ fontWeight: 900, fontSize: 34, color: "#6E5210" }}><span style={{ color: GREEN }}>✓</span> SẢN XUẤT TẠI EU · BA LAN</div>
        <div style={{ fontWeight: 700, fontSize: 25, color: "#9a7c30", marginTop: 6 }}>KIỂM NGHIỆM DA LIỄU · TEM CHỐNG GIẢ · CBMP</div>
      </div>
    </AbsoluteFill>
  </Bg>;
};

const CTA: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const btn = 1 + Math.sin(f / 9) * 0.03;
  return <AbsoluteFill>
    <Clip src="aloe_skin.mp4" dur={188} blur={16} dark={0.5} zoomFrom={1.08} zoomTo={1.16} />
    <AnimatedBottle h={600} delay={2} yoff={-300} spark={false} />
    <Sticker top={128} rot={-3} bg={`linear-gradient(135deg,${MINT},${GREEN})`} col="#fff" delay={2} size={44}>500ML · DÙNG BỀN 2-3 THÁNG</Sticker>
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 210 }}>
      <div style={{ marginBottom: 14, fontFamily: MF, fontWeight: 900, fontSize: 32, color: "#fff", background: ORANGE, padding: "8px 24px", borderRadius: 999, transform: "rotate(-2deg)", opacity: Math.min(1, spring({ frame: f - 44, fps, config: { damping: 14 } }) * 1.3) }}>ƯU ĐÃI COMBO CÓ HẠN</div>
      <div style={{ transform: `scale(${btn}) rotate(-2deg)`, position: "relative", overflow: "hidden", background: `linear-gradient(135deg,${ORANGE},#D24E22)`, color: "#fff", fontFamily: MF, fontWeight: 900, fontSize: 56, padding: "22px 56px", borderRadius: 18, boxShadow: "0 18px 40px rgba(200,70,30,0.5)", border: "3px solid #fff", opacity: Math.min(1, spring({ frame: f - 58, fps, config: { damping: 15 } }) * 1.3) }}>
        BẤM GIỎ HÀNG <span style={{ display: "inline-block", transform: `translateY(${Math.sin(f / 7) * 6}px)` }}>↓</span>
        <div style={{ position: "absolute", top: 0, left: `${interpolate(f % 72, [0, 72], [-45, 135])}%`, width: "34%", height: "100%", background: "linear-gradient(100deg,transparent,rgba(255,255,255,0.5),transparent)", transform: "skewX(-16deg)" }} />
      </div>
      <div style={{ marginTop: 18, display: "flex", gap: 11, fontFamily: MF, fontWeight: 800, fontSize: 25 }}>
        {["CHÍNH HÃNG EU", "FREESHIP", "COMBO TIẾT KIỆM"].map((t, i) => {
          const p = spring({ frame: f - (72 + i * 7), fps, config: { damping: 14, stiffness: 150 } });
          return <span key={i} style={{ background: GOLD, color: "#5A4410", borderRadius: 999, padding: "9px 20px", border: "2px solid #fff", opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.6, 1])})` }}>{t}</span>;
        })}
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const LogoBar: React.FC = () => (
  <div style={{ position: "absolute", top: 30, left: 0, width: "100%", display: "flex", justifyContent: "center", zIndex: 30 }}>
    <div style={{ background: "rgba(255,255,255,0.92)", borderRadius: 999, padding: "7px 22px", display: "flex", alignItems: "center", fontFamily: MF }}>
      <span style={{ fontWeight: 900, fontSize: 20, color: GDEEP, letterSpacing: 1 }}>EVELINE</span>
      <span style={{ fontWeight: 600, fontSize: 15, color: GREEN, marginLeft: 5 }}>Cosmetics</span>
      <span style={{ fontSize: 14, color: MINT, margin: "0 9px" }}>✕</span>
      <span style={{ fontWeight: 800, fontSize: 19, color: ORANGE }}>Shopee</span>
      <span style={{ fontWeight: 600, fontSize: 19, color: ORANGE, marginLeft: 4 }}>Mall</span>
    </div>
  </div>
);

// ── timeline ──────────────────────────────────────────────────
const ORDER = ["hero", "pain", "demo", "three", "trust", "cta"] as const;
type K = typeof ORDER[number];
const DUR: Record<K, number> = { hero: 264, pain: 220, demo: 200, three: 258, trust: 192, cta: 188 };
const FROM = {} as Record<K, number>;
let _acc = 0;
for (const k of ORDER) { FROM[k] = _acc; _acc += DUR[k]; }
export const ALOE_TOTAL = _acc;
const OV = 12; // crossfade overlap

const SCENES: { key: K; el: React.ReactNode }[] = [
  { key: "hero", el: <HERO /> },
  { key: "pain", el: <PAIN /> },
  { key: "demo", el: <DEMO /> },
  { key: "three", el: <ThreeBeat /> },
  { key: "trust", el: <TrustBeat /> },
  { key: "cta", el: <CTA /> },
];

const NARR = [
  { src: "avo1_hero_p.mp3", at: FROM.hero + 8 },
  { src: "avo2_pain_p.mp3", at: FROM.pain + 6 },
  { src: "avo3_demo_p.mp3", at: FROM.demo + 6 },
  { src: "avo4_three_p.mp3", at: FROM.three + 6 },
  { src: "avo5_trust_p.mp3", at: FROM.trust + 6 },
  { src: "avo6_cta_p.mp3", at: FROM.cta + 8 },
];

export const AloeReel: React.FC = () => {
  const trans = [FROM.pain, FROM.demo, FROM.three, FROM.trust, FROM.cta];
  return (
    <AbsoluteFill style={{ backgroundColor: "#083322" }}>
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 30, ALOE_TOTAL - 150, ALOE_TOTAL - 30, ALOE_TOTAL], [0, 0.08, 0.08, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {NARR.map((n, i) => <Sequence key={`v${i}`} from={n.at}><Audio src={staticFile(n.src)} /></Sequence>)}

      <Sequence from={0} durationInFrames={18}><Audio src={staticFile("sfx/impact.wav")} volume={0.12} /></Sequence>
      {trans.map((c, i) => <Sequence key={`wh${i}`} from={c - 6} durationInFrames={22}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.1} /></Sequence>)}
      <Sequence from={FROM.three + 2} durationInFrames={34}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.14} /></Sequence>
      <Sequence from={FROM.cta - 26} durationInFrames={38}><Audio src={staticFile("sfx/riser.wav")} volume={0.15} /></Sequence>
      <Sequence from={FROM.cta + 2} durationInFrames={12}><Audio src={staticFile("sfx/pop.wav")} volume={0.11} /></Sequence>

      {/* scenes with crossfade */}
      {SCENES.map((s, i) => {
        const isLast = i === SCENES.length - 1;
        return <Sequence key={s.key} from={FROM[s.key]} durationInFrames={DUR[s.key] + (isLast ? 0 : OV)}>
          <SceneFade inFrames={i === 0 ? 0 : OV}>{s.el}</SceneFade>
        </Sequence>;
      })}

      <LogoBar />
    </AbsoluteFill>
  );
};
