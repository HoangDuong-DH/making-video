/**
 * SerumReel v2 — Beauty Visage Retinol Serum. DEEP purple theme (product pops),
 * animated product beats (entrance + glow pulse + light sweep + sparkles), real
 * ingredient MACRO footage, clear/white serum texture, big high-contrast how-to,
 * merged TRUST+CTA. Voice = Trúc Ly cheerful (same as prior video).
 * Arc: HOOK(pain mirror) → FEAR-KILL → VALUE(1 lọ 5 dưỡng chất) → INGREDIENTS(macros)
 *      → TEXTURE → EYE → HOW-TO → PROOF(Shopee) → TRUST+CTA → COMBO.
 * Compliance: no trị/đặc trị/100%/vĩnh viễn/tái tạo; "Hàng Nga"=xuất xứ; no hard price.
 */
import {
  AbsoluteFill, OffthreadVideo, Img, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring, Easing,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily: MF } = loadFont("normal", { weights: ["600", "700", "800", "900"], subsets: ["latin", "vietnamese"] });

// ── theme (DEEP purple — light product pops) ───────────────────
const DEEP = "#2A1150";        // card text
const INK = "#170828";         // stroke
const PUR = "#9B6BE0";
const GOLDA = "#FBD96E", GOLDB = "#E3A938";
const GOLD = `linear-gradient(135deg,${GOLDA},${GOLDB})`;
const ORANGE = "#EE4D2D";
const ING = [
  { n: "RETINOL", c: "#A678E6" },
  { n: "HYALURONIC", c: "#5AA6E0" },
  { n: "VITAMIN B3", c: "#46C0A8" },
  { n: "VITAMIN E", c: "#E9A23B" },
  { n: "Q10", c: "#E97A6A" },
];
const DARK_BG = "radial-gradient(125% 100% at 50% 32%, #4A2A7E 0%, #2E1556 42%, #1A0A35 74%, #100620 100%)";

const Bg: React.FC<{ children?: React.ReactNode }> = ({ children }) => (
  <AbsoluteFill style={{ background: DARK_BG }}>{children}</AbsoluteFill>
);

const Clip: React.FC<{ src: string; dur: number; zoomFrom?: number; zoomTo?: number; rate?: number; blur?: number; dark?: number; punch?: boolean }> =
  ({ src, dur, zoomFrom = 1.05, zoomTo = 1.12, rate = 1, blur = 0, dark = 0, punch }) => {
    const f = useCurrentFrame();
    const base = interpolate(f, [0, dur], [zoomFrom, zoomTo]);
    const pk = punch ? interpolate(f, [0, 11], [1.18, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) : 1;
    const intro = interpolate(f, [0, 8], [0, 1], { extrapolateRight: "clamp" });
    return <AbsoluteFill style={{ backgroundColor: "#100620", opacity: intro }}>
      <AbsoluteFill style={{ transform: `scale(${base * pk})`, filter: blur ? `blur(${blur}px)` : undefined }}>
        <OffthreadVideo src={staticFile(src)} playbackRate={rate} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 82% 70% at 50% 44%, transparent 40%, rgba(16,6,32,0.5))" }} />
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(120,70,180,0.12), rgba(70,35,130,0.16)), rgba(16,6,32,${dark})`, mixBlendMode: dark ? "normal" : "soft-light" }} />
    </AbsoluteFill>;
  };

const KCap: React.FC<{ lines: { t: string; hot?: boolean }[]; pos: number; size?: number }> =
  ({ lines, pos, size = 88 }) => {
    const f = useCurrentFrame(); const { fps } = useVideoConfig();
    const p = spring({ frame: f, fps, config: { damping: 15, stiffness: 150, mass: 0.7 } });
    const s = interpolate(p, [0, 1], [0.74, 1]);
    return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: pos, pointerEvents: "none" }}>
      <div style={{ transform: `scale(${s}) translateY(${interpolate(p, [0, 1], [14, 0])}px)`, textAlign: "center", fontFamily: MF, fontWeight: 900, fontSize: size, lineHeight: 1.04, letterSpacing: 0.4, padding: "0 44px" }}>
        {lines.map((ln, i) => (
          <div key={i} style={{ color: ln.hot ? GOLDA : "#fff", WebkitTextStroke: `3px ${INK}`, textShadow: `0 4px 0 ${INK}, 0 10px 26px rgba(255,255,255,0.18)`, paintOrder: "stroke fill" } as any}>{ln.t}</div>
        ))}
      </div>
    </AbsoluteFill>;
  };

const Sticker: React.FC<{ children: React.ReactNode; top: number; rot?: number; bg?: string; col?: string; delay?: number; size?: number }> =
  ({ children, top, rot = -3, bg = "#fff", col = DEEP, delay = 0, size = 52 }) => {
    const f = useCurrentFrame(); const { fps } = useVideoConfig();
    const p = spring({ frame: f - delay, fps, config: { damping: 14, stiffness: 170, mass: 0.7 } });
    return <div style={{ position: "absolute", top, left: "50%", transform: `translateX(-50%) rotate(${rot}deg) scale(${interpolate(p, [0, 1], [0.5, 1])})`, opacity: Math.min(1, p * 1.4), background: bg, color: col, fontFamily: MF, fontWeight: 900, fontSize: size, padding: "14px 30px", borderRadius: 16, boxShadow: "0 10px 26px rgba(0,0,0,0.4)", whiteSpace: "nowrap" }}>{children}</div>;
  };

const SPARK = [[0.26, 0.24], [0.74, 0.3], [0.2, 0.58], [0.8, 0.6], [0.5, 0.14], [0.66, 0.78], [0.34, 0.82]];
const Sparkles: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ pointerEvents: "none" }}>
    {SPARK.map(([x, y], i) => {
      const tw = 0.25 + 0.75 * Math.abs(Math.sin((f + i * 19) / 16));
      const sz = 6 + (i % 3) * 3;
      return <div key={i} style={{ position: "absolute", left: `${x * 100}%`, top: `${y * 100}%`, width: sz, height: sz, borderRadius: "50%", background: "#fff", opacity: tw, boxShadow: "0 0 10px rgba(220,200,255,0.9)" }} />;
    })}
  </AbsoluteFill>;
};

const AnimatedBottle: React.FC<{ h?: number; delay?: number; yoff?: number; spark?: boolean }> = ({ h = 1060, delay = 2, yoff = 0, spark = true }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - delay, fps, config: { damping: 12, stiffness: 95, mass: 0.9 } });
  const rot = interpolate(intro, [0, 1], [-10, -3]);
  const sc = interpolate(intro, [0, 1], [0.5, 1]);
  const float = Math.sin(f / 26) * 8;
  const pulse = 1 + Math.sin(f / 22) * 0.06;
  return <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
    <div style={{ position: "absolute", width: 660, height: 660, borderRadius: "50%", transform: `translateY(${yoff}px) scale(${pulse})`, background: "radial-gradient(circle, rgba(170,140,225,0.30), rgba(130,90,200,0.10) 46%, transparent 66%)", filter: "blur(10px)" }} />
    {spark && <Sparkles />}
    <div style={{ position: "relative", height: h, transform: `translateY(${float + yoff}px) rotate(${rot}deg) scale(${sc})`, opacity: intro }}>
      <Img src={staticFile("serum_bottle.png")} style={{ height: "100%", filter: "drop-shadow(0 26px 48px rgba(8,3,24,0.72)) brightness(0.96) saturate(1.05)" }} />
    </div>
  </AbsoluteFill>;
};

// ── scenes ────────────────────────────────────────────────────
const HOOK: React.FC = () => (
  <AbsoluteFill>
    <Clip src="sr_hook2.mp4" dur={236} punch zoomFrom={1.14} zoomTo={1.22} />
    <KCap pos={196} size={94} lines={[{ t: "DA KHÔNG CÒN" }, { t: "NHƯ HỒI 20?", hot: true }]} />
    <Sticker top={1486} rot={-2} bg="#fff" col={DEEP} delay={32} size={46}>XỈN MÀU · KHÔ · NHĂN LI TI</Sticker>
  </AbsoluteFill>
);

const FearKill: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const chips = ["KHÔNG KHÔ", "KHÔNG BONG", "KHÔNG RÁT"];
  return <Bg>
    <AnimatedBottle h={920} delay={2} yoff={30} />
    <Sticker top={170} rot={-3} bg={GOLD} col={DEEP} delay={4} size={60}>RETINOL DỊU NHẸ</Sticker>
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 232 }}>
      <div style={{ display: "flex", gap: 14 }}>
        {chips.map((c, i) => {
          const p = spring({ frame: f - (210 + i * 12), fps, config: { damping: 14, stiffness: 170 } });
          return <div key={i} style={{ opacity: Math.min(1, p * 1.4), transform: `scale(${interpolate(p, [0, 1], [0.5, 1])})`, background: "#fff", color: DEEP, fontFamily: MF, fontWeight: 900, fontSize: 38, padding: "14px 24px", borderRadius: 999, boxShadow: "0 8px 22px rgba(0,0,0,0.4)" }}>
            <span style={{ color: "#39B97F" }}>✓ </span>{c}
          </div>;
        })}
      </div>
      <div style={{ marginTop: 20, fontFamily: MF, fontWeight: 900, fontSize: 36, color: "#fff", background: "rgba(120,80,180,0.5)", border: "2px solid rgba(255,255,255,0.4)", padding: "10px 26px", borderRadius: 999, opacity: interpolate(f, [300, 322], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>
        HA · B3 · VITAMIN E NÂNG ĐỠ
      </div>
    </AbsoluteFill>
  </Bg>;
};

const ValueBeat: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const big = spring({ frame: f - 2, fps, config: { damping: 12, stiffness: 110 } });
  return <Bg>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 880, lineHeight: 1, color: "transparent", WebkitTextStroke: "6px rgba(180,140,240,0.30)", transform: `scale(${interpolate(big, [0, 1], [0.7, 1])})`, marginTop: -30 } as any}>5</div>
    </AbsoluteFill>
    <AnimatedBottle h={780} delay={4} yoff={-6} />
    <KCap pos={120} size={86} lines={[{ t: "1 LỌ ·", hot: true }, { t: "5 DƯỠNG CHẤT" }]} />
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 220 }}>
      <div style={{ marginTop: 16, fontFamily: MF, fontWeight: 800, fontSize: 36, color: "#fff", background: "rgba(120,80,180,0.5)", border: "2px solid rgba(255,255,255,0.35)", padding: "10px 28px", borderRadius: 999, opacity: interpolate(f, [70, 90], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>THAY VÌ NHIỀU SERUM ĐƠN LẺ</div>
    </AbsoluteFill>
  </Bg>;
};

// INGREDIENTS — real macro footage with big labels
const MacroSub: React.FC<{ src: string; name: string; sub: string; dur: number; c: string }> = ({ src, name, sub, dur, c }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const z = interpolate(f, [0, dur], [1.08, 1.18]);
  const o = interpolate(f, [0, 8, dur - 9, dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lab = spring({ frame: f - 4, fps, config: { damping: 14, stiffness: 160 } });
  return <AbsoluteFill style={{ opacity: o }}>
    <AbsoluteFill style={{ transform: `scale(${z})` }}>
      <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(16,6,32,0.62), transparent 40%, rgba(16,6,32,0.4))" }} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column" }}>
      <div style={{ width: 22, height: 22, borderRadius: "50%", background: c, marginBottom: 18, boxShadow: `0 0 22px ${c}`, transform: `scale(${lab})` }} />
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 96, color: "#fff", WebkitTextStroke: `3px ${INK}`, paintOrder: "stroke fill", transform: `scale(${interpolate(lab, [0, 1], [0.7, 1])}) rotate(-2deg)` } as any}>{name}</div>
      <div style={{ fontFamily: MF, fontWeight: 800, fontSize: 42, color: GOLDA, marginTop: 8, opacity: lab }}>{sub}</div>
    </AbsoluteFill>
  </AbsoluteFill>;
};
const IngredientsBeat: React.FC = () => {
  const items = [
    { src: "sr_ing_water.mp4", name: "HYALURONIC", sub: "CẤP ẨM · CĂNG MỌNG", c: "#5AA6E0" },
    { src: "sr_ing_oil.mp4", name: "VITAMIN E", sub: "CHỐNG OXY HOÁ", c: "#E9A23B" },
    { src: "sr_ing_gel.mp4", name: "RETINOL", sub: "DỊU NHẸ · CHĂM DA", c: "#A678E6" },
  ];
  return <AbsoluteFill style={{ backgroundColor: "#100620" }}>
    {items.map((it, i) => <Sequence key={i} from={i * 46} durationInFrames={52}><MacroSub {...it} dur={52} /></Sequence>)}
  </AbsoluteFill>;
};

const TextureBeat: React.FC = () => (
  <AbsoluteFill>
    <Clip src="sr_texclear.mp4" dur={126} zoomFrom={1.06} zoomTo={1.16} />
    <KCap pos={1100} size={84} lines={[{ t: "LỎNG NHẸ ·", hot: true }, { t: "THẤM NHANH" }]} />
    <Sticker top={250} rot={-2} bg="#fff" col={DEEP} delay={14} size={42}>KHÔNG NHỜN RÍT</Sticker>
  </AbsoluteFill>
);

const EyeBeat: React.FC = () => (
  <AbsoluteFill>
    <Clip src="sr_woman.mp4" dur={130} zoomFrom={1.08} zoomTo={1.04} />
    <Sticker top={196} rot={-3} bg={GOLD} col={DEEP} delay={4} size={58}>DỊU CẢ VÙNG MẮT</Sticker>
    <Sticker top={1520} rot={2} bg="#fff" col={DEEP} delay={22} size={40}>NGƯỜI MỚI DÙNG RETINOL CŨNG HỢP</Sticker>
  </AbsoluteFill>
);

const HowTo: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const steps = [
    { tag: "TỐI", c: "#7A52C8", t: "LÀM SẠCH DA + TONER" },
    { tag: "TỐI", c: "#9B6BE0", t: "NHỎ 3–5 GIỌT, VỖ NHẸ" },
    { tag: "SÁNG", c: GOLDB, t: "KEM CHỐNG NẮNG" },
  ];
  return <Bg>
    <Sparkles />
    <AnimatedBottle h={420} delay={2} yoff={-560} spark={false} />
    <KCap pos={118} size={80} lines={[{ t: "DÙNG RẤT DỄ" }]} />
    <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "stretch", gap: 22, padding: "0 70px", marginTop: 280 }}>
      {steps.map((s, i) => {
        const p = spring({ frame: f - (18 + i * 18), fps, config: { damping: 15, stiffness: 150 } });
        return <div key={i} style={{ display: "flex", alignItems: "center", gap: 20, background: "#fff", borderRadius: 22, padding: "22px 26px", boxShadow: "0 12px 28px rgba(0,0,0,0.4)", opacity: Math.min(1, p * 1.4), transform: `translateX(${interpolate(p, [0, 1], [-36, 0])}px)` }}>
          <div style={{ flex: "0 0 auto", width: 68, height: 68, borderRadius: "50%", background: s.c, color: "#fff", fontFamily: MF, fontWeight: 900, fontSize: 36, display: "flex", alignItems: "center", justifyContent: "center" }}>{i + 1}</div>
          <div style={{ flex: "0 0 auto", fontFamily: MF, fontWeight: 900, fontSize: 30, color: "#fff", background: s.c, borderRadius: 10, padding: "7px 16px" }}>{s.tag}</div>
          <div style={{ flex: 1, fontFamily: MF, fontWeight: 800, fontSize: 40, color: "#1C0E36" }}>{s.t}</div>
        </div>;
      })}
    </AbsoluteFill>
  </Bg>;
};

const SStars: React.FC = () => <span style={{ color: "#FFA322", fontSize: 24, letterSpacing: 1 }}>★★★★★</span>;
const ShopeeReview: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const card = (d: number) => spring({ frame: f - d, fps, config: { damping: 16, stiffness: 150 } });
  const revs = [
    { u: "h***a", c: PUR, t: "Da mềm ẩm hơn, không khô căng như mình lo. Đóng gói kỹ.", v: "Phân loại: 30ml" },
    { u: "n***y", c: "#5AA6E0", t: "Lỏng nhẹ thấm nhanh, sáng da đỡ xỉn. Sẽ mua lại.", v: "Phân loại: Combo 2" },
    { u: "t***m", c: GOLDB, t: "Mới tập dùng retinol mà ổn áp, không châm chích. Giao nhanh.", v: "Phân loại: 30ml" },
  ];
  return <AbsoluteFill>
    <Clip src="sr_fresh.mp4" dur={100} blur={18} dark={0.58} zoomFrom={1.08} zoomTo={1.16} />
    <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center", opacity: Math.min(1, card(0) * 1.3) }}>
      <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: "#fff", borderRadius: 12, padding: "10px 26px", fontFamily: MF, boxShadow: "0 8px 20px rgba(0,0,0,0.35)" }}>
        <span style={{ fontWeight: 900, fontSize: 36, color: ORANGE }}>★ Đánh giá</span>
        <span style={{ fontWeight: 700, fontSize: 30, color: DEEP }}>từ khách đã mua</span>
      </div>
    </div>
    <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "stretch", gap: 18, padding: "0 56px", marginTop: 70 }}>
      {revs.map((r, i) => {
        const p = card(8 + i * 12);
        return <div key={i} style={{ background: "#fff", borderRadius: 18, padding: "20px 26px", boxShadow: "0 10px 26px rgba(0,0,0,0.35)", opacity: Math.min(1, p * 1.3), transform: `translateY(${interpolate(p, [0, 1], [26, 0])}px)` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
            <div style={{ flex: "0 0 auto", width: 58, height: 58, borderRadius: "50%", background: r.c, color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: MF, fontWeight: 900, fontSize: 26 }}>{r.u[0].toUpperCase()}</div>
            <div style={{ flex: 1, fontFamily: MF }}>
              <div style={{ fontSize: 26, fontWeight: 700, color: DEEP }}>{r.u}</div>
              <SStars />
            </div>
            <span style={{ fontSize: 20, fontWeight: 700, color: "#26AA99", background: "rgba(38,170,153,0.12)", borderRadius: 8, padding: "5px 12px" }}>Đã mua hàng</span>
          </div>
          <div style={{ fontSize: 21, color: "#9a8fb0", fontFamily: MF, marginTop: 8 }}>{r.v}</div>
          <div style={{ fontSize: 29, color: "#333", fontFamily: MF, fontWeight: 600, marginTop: 5 }}>{r.t}</div>
        </div>;
      })}
    </AbsoluteFill>
  </AbsoluteFill>;
};

// QR motif (decorative, trust signal only)
const QRP = ["1111111", "1000001", "1011101", "1010101", "1011101", "1000001", "1111111"].map(r => r.split("").map(c => c === "1"));
const TrustCTA: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const qr = spring({ frame: f - 40, fps, config: { damping: 15, stiffness: 130 } });
  const btn = 1 + Math.sin(f / 9) * 0.03;
  const intro = spring({ frame: f - 2, fps, config: { damping: 15 } });
  return <Bg>
    <Sparkles />
    <AnimatedBottle h={620} delay={2} yoff={-380} spark={false} />
    <Sticker top={150} rot={-3} bg={GOLD} col={DEEP} delay={2} size={52}>CHÍNH HÃNG NGA</Sticker>
    {/* trust strip (no QR) */}
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 150 }}>
      <div style={{ background: "rgba(255,255,255,0.96)", borderRadius: 20, padding: "20px 34px", fontFamily: MF, textAlign: "center", boxShadow: "0 12px 28px rgba(0,0,0,0.4)", transform: `scale(${interpolate(qr, [0, 1], [0.85, 1])})`, opacity: qr }}>
        <div style={{ fontWeight: 900, fontSize: 34, color: DEEP }}><span style={{ color: "#39B97F" }}>✓</span> HÀNG NHẬP KHẨU CHÍNH NGẠCH</div>
        <div style={{ fontWeight: 700, fontSize: 26, color: "#7a6aa0", marginTop: 5 }}>TEM PHỤ TIẾNG VIỆT · ĐỦ BẢNG THÀNH PHẦN</div>
      </div>
    </AbsoluteFill>
    {/* CTA */}
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 224 }}>
      <div style={{ marginBottom: 14, fontFamily: MF, fontWeight: 900, fontSize: 34, color: "#fff", background: ORANGE, padding: "8px 24px", borderRadius: 999, transform: "rotate(-2deg)", opacity: Math.min(1, spring({ frame: f - 64, fps, config: { damping: 14 } }) * 1.3) }}>ƯU ĐÃI CÓ HẠN</div>
      <div style={{ transform: `scale(${btn}) rotate(-2deg)`, position: "relative", overflow: "hidden", background: `linear-gradient(135deg,${ORANGE},#C13A1E)`, color: "#fff", fontFamily: MF, fontWeight: 900, fontSize: 56, padding: "22px 56px", borderRadius: 18, boxShadow: "0 18px 40px rgba(180,50,20,0.6)", border: "3px solid #fff", opacity: Math.min(1, spring({ frame: f - 78, fps, config: { damping: 15 } }) * 1.3) }}>
        BẤM GIỎ HÀNG <span style={{ display: "inline-block", transform: `translateY(${Math.sin(f / 7) * 6}px)` }}>↓</span>
        <div style={{ position: "absolute", top: 0, left: `${interpolate(f % 72, [0, 72], [-45, 135])}%`, width: "34%", height: "100%", background: "linear-gradient(100deg,transparent,rgba(255,255,255,0.5),transparent)", transform: "skewX(-16deg)" }} />
      </div>
      <div style={{ marginTop: 18, display: "flex", gap: 11, fontFamily: MF, fontWeight: 800, fontSize: 27 }}>
        {["CHÍNH HÃNG NGA", "FREESHIP", "ĐỔI TRẢ 15 NGÀY"].map((t, i) => {
          const p = spring({ frame: f - (96 + i * 7), fps, config: { damping: 14, stiffness: 150 } });
          return <span key={i} style={{ background: GOLD, color: DEEP, borderRadius: 999, padding: "9px 22px", border: "2px solid #fff", opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.6, 1])})` }}>{t}</span>;
        })}
      </div>
    </AbsoluteFill>
  </Bg>;
};

const ComboCard: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const bottles = [
    { src: "serum_bottle.png", n: "RETINOL+", r: "chăm da chuyên sâu", c: PUR, rot: -4 },
    { src: "serum_ocsen.png", n: "ỐC SÊN", r: "đỡ · cấp ẩm", c: "#46C0A8", rot: 4 },
  ];
  const plus = spring({ frame: f - 18, fps, config: { damping: 13, stiffness: 140 } });
  return <Bg>
    <Sparkles />
    <KCap pos={130} size={62} lines={[{ t: "COMBO ĐÔI BẠN" }, { t: "DỊU LÀNH", hot: true }]} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 60 }}>
      <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: 4 }}>
        {bottles.map((b, i) => {
          const p = spring({ frame: f - (6 + i * 14), fps, config: { damping: 15, stiffness: 130 } });
          const float = Math.sin((f + i * 18) / 26) * 7;
          return <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", opacity: Math.min(1, p * 1.3), transform: `translateY(${float}px) translateX(${interpolate(p, [0, 1], [i === 0 ? -40 : 40, 0])}px)` }}>
            <Img src={staticFile(b.src)} style={{ height: 590, transform: `rotate(${b.rot}deg)`, filter: "drop-shadow(0 22px 38px rgba(8,3,24,0.6))" }} />
            <div style={{ marginTop: -4, fontFamily: MF, fontWeight: 900, fontSize: 34, color: "#fff", background: b.c, borderRadius: 999, padding: "7px 20px" }}>{b.n}</div>
            <div style={{ marginTop: 7, fontFamily: MF, fontWeight: 800, fontSize: 24, color: "#fff" }}>{b.r}</div>
          </div>;
        })}
      </div>
    </AbsoluteFill>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", pointerEvents: "none", marginTop: 4 }}>
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 76, color: GOLDA, WebkitTextStroke: `3px ${INK}`, paintOrder: "stroke fill", transform: `scale(${interpolate(plus, [0, 1], [0, 1])}) rotate(-6deg)` } as any}>×</div>
    </AbsoluteFill>
    <Sticker top={1620} rot={-2} bg={GOLD} col={DEEP} delay={50} size={44}>MUA COMBO · TIẾT KIỆM HƠN</Sticker>
  </Bg>;
};

const Flash: React.FC<{ peak?: number }> = ({ peak = 0.18 }) => {
  const f = useCurrentFrame();
  const op = interpolate(f, [0, 2, 8], [0, peak, 0], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ background: "#fff", opacity: op, mixBlendMode: "screen", pointerEvents: "none" }} />;
};

const LogoBar: React.FC = () => (
  <div style={{ position: "absolute", top: 30, left: 0, width: "100%", display: "flex", justifyContent: "center", zIndex: 30 }}>
    <div style={{ background: "rgba(255,253,255,0.92)", borderRadius: 999, padding: "7px 22px", display: "flex", alignItems: "center", fontFamily: MF }}>
      <span style={{ fontFamily: "Georgia, serif", fontWeight: 700, fontStyle: "italic", fontSize: 20, color: DEEP }}>Beauty Visage</span>
      <span style={{ fontSize: 14, color: PUR, margin: "0 9px" }}>✕</span>
      <span style={{ fontWeight: 800, fontSize: 19, color: ORANGE }}>Shopee</span>
      <span style={{ fontWeight: 600, fontSize: 19, color: ORANGE, marginLeft: 4 }}>Mall</span>
    </div>
  </div>
);

// ── timeline ──────────────────────────────────────────────────
const ORDER = ["hook", "fear", "value", "ingr", "texture", "eye", "proof", "trustcta"] as const;
type K = typeof ORDER[number];
const DUR: Record<K, number> = { hook: 226, fear: 410, value: 162, ingr: 138, texture: 200, eye: 172, proof: 96, trustcta: 256 };
const FROM = {} as Record<K, number>;
let _acc = 0;
for (const k of ORDER) { FROM[k] = _acc; _acc += DUR[k]; }
export const SERUM_TOTAL = _acc;

const NARR = [
  { src: "svo1_hook_p.mp3", at: FROM.hook + 8 },
  { src: "svo2a_fear_p.mp3", at: FROM.fear + 6 },
  { src: "svo2b_fear_p.mp3", at: FROM.fear + 182 },
  { src: "svo3_value_p.mp3", at: FROM.value + 6 },
  { src: "svo4_texture_p.mp3", at: FROM.texture + 6 },
  { src: "svo5_eye_p.mp3", at: FROM.eye + 6 },
  { src: "svo7_trust_p.mp3", at: FROM.trustcta + 10 },
];

export const SerumReel: React.FC = () => {
  const trans = [FROM.fear, FROM.value, FROM.ingr, FROM.texture, FROM.eye, FROM.proof, FROM.trustcta];
  return (
    <AbsoluteFill style={{ backgroundColor: "#100620" }}>
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 30, SERUM_TOTAL - 180, SERUM_TOTAL - 30, SERUM_TOTAL], [0, 0.08, 0.08, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {NARR.map((n, i) => <Sequence key={`v${i}`} from={n.at}><Audio src={staticFile(n.src)} /></Sequence>)}

      <Sequence from={0} durationInFrames={18}><Audio src={staticFile("sfx/impact.wav")} volume={0.14} /></Sequence>
      {trans.map((c, i) => <Sequence key={`wh${i}`} from={c - 4} durationInFrames={20}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.12} /></Sequence>)}
      {[FROM.ingr + 2, FROM.proof + 2].map((c, i) => <Sequence key={`sp${i}`} from={c} durationInFrames={34}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.16} /></Sequence>)}
      {[FROM.fear + 4, FROM.value + 2, FROM.trustcta + 2].map((p, i) => <Sequence key={`pop${i}`} from={p} durationInFrames={12}><Audio src={staticFile("sfx/pop.wav")} volume={0.12} /></Sequence>)}
      <Sequence from={FROM.trustcta - 28} durationInFrames={40}><Audio src={staticFile("sfx/riser.wav")} volume={0.17} /></Sequence>

      <Sequence from={FROM.hook} durationInFrames={DUR.hook}><HOOK /></Sequence>
      <Sequence from={FROM.fear} durationInFrames={DUR.fear}><FearKill /></Sequence>
      <Sequence from={FROM.value} durationInFrames={DUR.value}><ValueBeat /></Sequence>
      <Sequence from={FROM.ingr} durationInFrames={DUR.ingr}><IngredientsBeat /></Sequence>
      <Sequence from={FROM.texture} durationInFrames={DUR.texture}><TextureBeat /></Sequence>
      <Sequence from={FROM.eye} durationInFrames={DUR.eye}><EyeBeat /></Sequence>
      <Sequence from={FROM.proof} durationInFrames={DUR.proof}><ShopeeReview /></Sequence>
      <Sequence from={FROM.trustcta} durationInFrames={DUR.trustcta}><TrustCTA /></Sequence>

      {[FROM.fear, FROM.value, FROM.trustcta].map((c, i) => <Sequence key={`fl${i}`} from={c} durationInFrames={9}><Flash peak={0.16} /></Sequence>)}

      <LogoBar />
    </AbsoluteFill>
  );
};
