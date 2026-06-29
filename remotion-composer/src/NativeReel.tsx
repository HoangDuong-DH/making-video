/**
 * NativeReel — DATA-DRIVEN native-KOC ad generator. ONE composition, swap a data object → new product video.
 * Generalises the hand-built SerumReel/AloeReel into a themed, beat-list system so a new product = author data
 * (theme + beats + assets + VO + bgm), no new .tsx. Drives the Pixelle×OpenMontage pipeline (render via --props).
 *
 * Beat types: footageCaption | painList | productChips | valueCards | ingredientMacros | steps | trust | reviews | cta | comboBottles
 * Features baked in from the iteration lessons: crossfade between scenes (no jank), ALL-CAPS captions,
 * Sticker absolute-positioned, product prominent (not overlapped), tone-shift on trust, VO 48kHz, restrained SFX.
 * Compliance is enforced upstream (compliance.py) — this only renders.
 */
import {
  AbsoluteFill, OffthreadVideo, Img, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring, Easing, CalculateMetadataFunction,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily: MF } = loadFont("normal", { weights: ["600", "700", "800", "900"], subsets: ["latin", "vietnamese"] });

// ── types ─────────────────────────────────────────────────────
export type Theme = {
  bg: string;          // main scene background gradient
  goldBg: string;      // trust beat background (tone-shift)
  ink: string;         // text stroke
  cardInk: string;     // dark text on white cards
  accent: string;      // primary accent (green/purple)
  mint: string;        // secondary accent
  hot: string;         // KCap highlight color
  gold: string;        // gold sticker gradient (headline stickers)
  orange: string;      // CTA button
  fillBlend: string;   // Clip soft-light tint, e.g. "rgba(20,90,60,0.16)"
  baseColor: string;   // root bg solid
};
type VO = { src: string; offset: number };
type Cap = { t: string; hot?: boolean };

type Beat =
  | { type: "footageCaption"; dur: number; src: string; headline: Cap[]; pos?: number; size?: number; punch?: boolean; dark?: number; blur?: number; stickerTop?: number; stickerText?: string; bottle?: boolean; bottleH?: number; bottleYoff?: number; badges?: string[]; vos?: VO[] }
  | { type: "painList"; dur: number; src: string; headline: Cap[]; pains: string[]; vos?: VO[] }
  | { type: "productChips"; dur: number; stickerText: string; chips: string[]; subLine?: string; chipDelay?: number; subAt?: number; bottleH?: number; bottleYoff?: number; vos?: VO[] }
  | { type: "valueCards"; dur: number; headline: Cap[]; bigNumber?: string; cards: { n: string; s: string; c: string }[]; subSticker?: string; bottleH?: number; bottleYoff?: number; vos?: VO[] }
  | { type: "ingredientMacros"; dur: number; items: { src: string; name: string; sub: string; c: string }[]; vos?: VO[] }
  | { type: "steps"; dur: number; headline: Cap[]; steps: { n?: string; tag?: string; t: string; c: string }[]; footerSticker?: string; bottleH?: number; bottleYoff?: number; vos?: VO[] }
  | { type: "trust"; dur: number; stickerText: string; cardTitle: string; cardSub: string; bottleH?: number; bottleYoff?: number; vos?: VO[] }
  | { type: "reviews"; dur: number; src: string; header: string; reviews: { u: string; c: string; t: string; v: string }[]; vos?: VO[] }
  | { type: "cta"; dur: number; topSticker: string; urgency: string; button: string; pills: string[]; bgSrc?: string; bottleH?: number; bottleYoff?: number; vos?: VO[] }
  | { type: "comboBottles"; dur: number; headline: Cap[]; bottles: { src: string; n: string; r: string; c: string }[]; footerSticker?: string; vos?: VO[] };

export type NativeReelProps = {
  theme: Theme;
  bottle: string;   // product cutout asset
  bgm: string;
  beats: Beat[];
};

const OV = 12; // crossfade overlap

// ── shared bits (theme-driven) ────────────────────────────────
const Bg: React.FC<{ t: Theme; gold?: boolean; children?: React.ReactNode }> = ({ t, gold, children }) =>
  <AbsoluteFill style={{ background: gold ? t.goldBg : t.bg }}>{children}</AbsoluteFill>;

const SceneFade: React.FC<{ inFrames: number; children: React.ReactNode }> = ({ inFrames, children }) => {
  const f = useCurrentFrame();
  const op = inFrames > 0 ? interpolate(f, [0, inFrames], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  return <AbsoluteFill style={{ opacity: op }}>{children}</AbsoluteFill>;
};

const Clip: React.FC<{ t: Theme; src: string; dur: number; zoomFrom?: number; zoomTo?: number; blur?: number; dark?: number; punch?: boolean }> =
  ({ t, src, dur, zoomFrom = 1.06, zoomTo = 1.14, blur = 0, dark = 0, punch }) => {
    const f = useCurrentFrame();
    const base = interpolate(f, [0, dur], [zoomFrom, zoomTo]);
    const pk = punch ? interpolate(f, [0, 11], [1.14, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) : 1;
    return <AbsoluteFill style={{ backgroundColor: t.baseColor }}>
      <AbsoluteFill style={{ transform: `scale(${base * pk})`, filter: blur ? `blur(${blur}px)` : undefined }}>
        <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 84% 72% at 50% 44%, transparent 42%, rgba(6,20,14,0.4))" }} />
      <AbsoluteFill style={{ background: `linear-gradient(180deg, ${t.fillBlend}, rgba(10,30,22,0.16)), rgba(6,20,14,${dark})`, mixBlendMode: dark ? "normal" : "soft-light" }} />
    </AbsoluteFill>;
  };

const KCap: React.FC<{ t: Theme; lines: Cap[]; pos: number; size?: number }> = ({ t, lines, pos, size = 84 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = spring({ frame: f, fps, config: { damping: 15, stiffness: 150, mass: 0.7 } });
  const s = interpolate(p, [0, 1], [0.76, 1]);
  return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: pos, pointerEvents: "none" }}>
    <div style={{ transform: `scale(${s}) translateY(${interpolate(p, [0, 1], [12, 0])}px)`, textAlign: "center", fontFamily: MF, fontWeight: 900, fontSize: size, lineHeight: 1.04, letterSpacing: 0.4, padding: "0 44px" }}>
      {lines.map((ln, i) => <div key={i} style={{ color: ln.hot ? t.hot : "#fff", WebkitTextStroke: `3px ${t.ink}`, textShadow: `0 4px 0 ${t.ink}, 0 9px 22px rgba(6,20,14,0.5)`, paintOrder: "stroke fill" } as any}>{ln.t}</div>)}
    </div>
  </AbsoluteFill>;
};

const Sticker: React.FC<{ t: Theme; children: React.ReactNode; top: number; rot?: number; bg?: string; col?: string; delay?: number; size?: number }> =
  ({ t, children, top, rot = -3, bg = "#fff", col, delay = 0, size = 50 }) => {
    const f = useCurrentFrame(); const { fps } = useVideoConfig();
    const p = spring({ frame: f - delay, fps, config: { damping: 14, stiffness: 170, mass: 0.7 } });
    return <div style={{ position: "absolute", top, left: "50%", transform: `translateX(-50%) rotate(${rot}deg) scale(${interpolate(p, [0, 1], [0.5, 1])})`, opacity: Math.min(1, p * 1.4), background: bg, color: col ?? t.cardInk, fontFamily: MF, fontWeight: 900, fontSize: size, padding: "13px 28px", borderRadius: 15, boxShadow: "0 10px 24px rgba(0,0,0,0.34)", whiteSpace: "nowrap" }}>{children}</div>;
  };

const SPARK = [[0.24, 0.22], [0.76, 0.28], [0.18, 0.56], [0.82, 0.58], [0.5, 0.13], [0.64, 0.76], [0.34, 0.8]];
const Sparkles: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ pointerEvents: "none" }}>
    {SPARK.map(([x, y], i) => {
      const tw = 0.2 + 0.65 * Math.abs(Math.sin((f + i * 19) / 17));
      const sz = 6 + (i % 3) * 3;
      return <div key={i} style={{ position: "absolute", left: `${x * 100}%`, top: `${y * 100}%`, width: sz, height: sz, borderRadius: "50%", background: "#fff", opacity: tw, boxShadow: "0 0 10px rgba(220,240,230,0.85)" }} />;
    })}
  </AbsoluteFill>;
};

const Bottle: React.FC<{ src: string; h?: number; delay?: number; yoff?: number; spark?: boolean }> = ({ src, h = 1000, delay = 2, yoff = 0, spark = false }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - delay, fps, config: { damping: 12, stiffness: 95, mass: 0.9 } });
  const rot = interpolate(intro, [0, 1], [-9, -3]);
  const sc = interpolate(intro, [0, 1], [0.55, 1]);
  const float = Math.sin(f / 26) * 8;
  const pulse = 1 + Math.sin(f / 22) * 0.05;
  return <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
    <div style={{ position: "absolute", width: 640, height: 640, borderRadius: "50%", transform: `translateY(${yoff}px) scale(${pulse})`, background: "radial-gradient(circle, rgba(255,255,255,0.42), rgba(220,220,220,0.14) 46%, transparent 66%)", filter: "blur(10px)" }} />
    {spark && <Sparkles />}
    <div style={{ position: "relative", height: h, transform: `translateY(${float + yoff}px) rotate(${rot}deg) scale(${sc})`, opacity: intro }}>
      <Img src={staticFile(src)} style={{ height: "100%", filter: "drop-shadow(0 24px 44px rgba(6,20,14,0.5)) saturate(1.05) contrast(1.03)" }} />
    </div>
  </AbsoluteFill>;
};

// ── beat renderers ────────────────────────────────────────────
const BeatView: React.FC<{ t: Theme; bottle: string; beat: Beat }> = ({ t, bottle, beat }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  switch (beat.type) {
    case "footageCaption":
      return <AbsoluteFill>
        <Clip t={t} src={beat.src} dur={beat.dur} punch={beat.punch} dark={beat.dark} blur={beat.blur} zoomFrom={beat.punch ? 1.12 : 1.08} zoomTo={beat.punch ? 1.2 : 1.16} />
        {beat.bottle && <Bottle src={bottle} h={beat.bottleH ?? 1000} delay={4} yoff={beat.bottleYoff ?? 20} />}
        <KCap t={t} pos={beat.pos ?? 150} size={beat.size ?? 80} lines={beat.headline} />
        {beat.stickerText && <Sticker t={t} top={beat.stickerTop ?? 1480} rot={-2} delay={18} size={40}>{beat.stickerText}</Sticker>}
        {beat.badges && <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 250 }}>
          <div style={{ display: "flex", gap: 12 }}>{beat.badges.map((b, i) => {
            const p = spring({ frame: f - (40 + i * 10), fps, config: { damping: 14, stiffness: 160 } });
            return <span key={i} style={{ opacity: Math.min(1, p * 1.4), transform: `scale(${interpolate(p, [0, 1], [0.6, 1])})`, background: "rgba(255,255,255,0.95)", color: t.cardInk, fontFamily: MF, fontWeight: 900, fontSize: 28, padding: "10px 18px", borderRadius: 999, boxShadow: "0 6px 16px rgba(0,0,0,0.3)" }}>{b}</span>;
          })}</div>
        </AbsoluteFill>}
      </AbsoluteFill>;

    case "painList":
      return <AbsoluteFill>
        <Clip t={t} src={beat.src} dur={beat.dur} dark={0.32} zoomFrom={1.12} zoomTo={1.04} />
        <KCap t={t} pos={160} size={74} lines={beat.headline} />
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 240, gap: 14 }}>
          {beat.pains.map((tx, i) => {
            const p = spring({ frame: f - (54 + i * 16), fps, config: { damping: 15, stiffness: 160 } });
            return <div key={i} style={{ opacity: Math.min(1, p * 1.4), transform: `translateX(${interpolate(p, [0, 1], [-30, 0])}px)`, background: "rgba(255,255,255,0.95)", color: "#C0392B", fontFamily: MF, fontWeight: 900, fontSize: 34, padding: "12px 24px", borderRadius: 999, boxShadow: "0 8px 20px rgba(0,0,0,0.25)" }}><span style={{ color: "#E74C3C" }}>✕ </span>{tx}</div>;
          })}
        </AbsoluteFill>
      </AbsoluteFill>;

    case "productChips": {
      const subAt = beat.subAt ?? 200;
      return <Bg t={t}>
        <Bottle src={bottle} h={beat.bottleH ?? 920} delay={2} yoff={beat.bottleYoff ?? 30} spark />
        <Sticker t={t} top={170} rot={-3} bg={t.gold} col={t.cardInk} delay={4} size={58}>{beat.stickerText}</Sticker>
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 232 }}>
          <div style={{ display: "flex", gap: 14 }}>{beat.chips.map((c, i) => {
            const p = spring({ frame: f - ((beat.chipDelay ?? 200) + i * 12), fps, config: { damping: 14, stiffness: 170 } });
            return <div key={i} style={{ opacity: Math.min(1, p * 1.4), transform: `scale(${interpolate(p, [0, 1], [0.5, 1])})`, background: "#fff", color: t.cardInk, fontFamily: MF, fontWeight: 900, fontSize: 38, padding: "14px 24px", borderRadius: 999, boxShadow: "0 8px 22px rgba(0,0,0,0.34)" }}><span style={{ color: "#39B97F" }}>✓ </span>{c}</div>;
          })}</div>
          {beat.subLine && <div style={{ marginTop: 20, fontFamily: MF, fontWeight: 900, fontSize: 34, color: "#fff", background: "rgba(255,255,255,0.18)", border: "2px solid rgba(255,255,255,0.4)", padding: "10px 26px", borderRadius: 999, opacity: interpolate(f, [subAt, subAt + 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>{beat.subLine}</div>}
        </AbsoluteFill>
      </Bg>;
    }

    case "valueCards":
      return <Bg t={t}>
        <Sparkles />
        {beat.bigNumber && <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
          <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 820, lineHeight: 1, color: "transparent", WebkitTextStroke: `6px ${t.accent}55`, marginTop: -30 } as any}>{beat.bigNumber}</div>
        </AbsoluteFill>}
        <Bottle src={bottle} h={beat.bottleH ?? 500} delay={2} yoff={beat.bottleYoff ?? -470} />
        <KCap t={t} pos={96} size={62} lines={beat.headline} />
        <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "stretch", gap: 18, padding: "0 64px", marginTop: 380 }}>
          {beat.cards.map((it, i) => {
            const p = spring({ frame: f - (24 + i * 16), fps, config: { damping: 15, stiffness: 150 } });
            return <div key={i} style={{ display: "flex", alignItems: "center", gap: 18, background: "#fff", borderRadius: 22, padding: "18px 24px", boxShadow: "0 12px 26px rgba(0,0,0,0.3)", opacity: Math.min(1, p * 1.4), transform: `translateX(${interpolate(p, [0, 1], [-34, 0])}px)` }}>
              <div style={{ flex: "0 0 auto", width: 62, height: 62, borderRadius: 16, background: it.c, color: "#fff", fontFamily: MF, fontWeight: 900, fontSize: 32, display: "flex", alignItems: "center", justifyContent: "center" }}>{i + 1}</div>
              <div style={{ flex: 1 }}>
                <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 36, color: t.cardInk }}>{it.n}</div>
                <div style={{ fontFamily: MF, fontWeight: 700, fontSize: 21, color: "#5C7A6B" }}>{it.s}</div>
              </div>
            </div>;
          })}
        </AbsoluteFill>
        {beat.subSticker && <Sticker t={t} top={1630} rot={-2} bg={`linear-gradient(135deg,${t.mint},${t.accent})`} col="#fff" delay={70} size={38}>{beat.subSticker}</Sticker>}
      </Bg>;

    case "ingredientMacros":
      return <AbsoluteFill style={{ backgroundColor: t.baseColor }}>
        {beat.items.map((it, i) => <Sequence key={i} from={i * 86} durationInFrames={92}><MacroSub t={t} {...it} dur={92} /></Sequence>)}
      </AbsoluteFill>;

    case "steps":
      return <Bg t={t}>
        <Sparkles />
        {beat.bottleH && <Bottle src={bottle} h={beat.bottleH} delay={2} yoff={beat.bottleYoff ?? -560} />}
        <KCap t={t} pos={110} size={70} lines={beat.headline} />
        <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "stretch", gap: 18, padding: "0 56px", marginTop: 120 }}>
          {beat.steps.map((s, i) => {
            const p = spring({ frame: f - (24 + i * 16), fps, config: { damping: 15, stiffness: 150 } });
            return <div key={i} style={{ display: "flex", alignItems: "center", gap: 18, background: "#fff", borderRadius: 20, padding: "18px 24px", boxShadow: "0 12px 26px rgba(0,0,0,0.3)", opacity: Math.min(1, p * 1.4), transform: `translateX(${interpolate(p, [0, 1], [-34, 0])}px)` }}>
              <div style={{ flex: "0 0 auto", width: 60, height: 60, borderRadius: "50%", background: s.c, color: "#fff", fontFamily: MF, fontWeight: 900, fontSize: 32, display: "flex", alignItems: "center", justifyContent: "center" }}>{s.n ?? i + 1}</div>
              {s.tag && <div style={{ flex: "0 0 auto", fontFamily: MF, fontWeight: 900, fontSize: 28, color: "#fff", background: s.c, borderRadius: 10, padding: "6px 14px" }}>{s.tag}</div>}
              <div style={{ flex: 1, fontFamily: MF, fontWeight: 800, fontSize: 31, color: t.cardInk }}>{s.t}</div>
            </div>;
          })}
        </AbsoluteFill>
        {beat.footerSticker && <Sticker t={t} top={1620} rot={-2} bg={`linear-gradient(135deg,${t.mint},${t.accent})`} col="#fff" delay={90} size={36}>{beat.footerSticker}</Sticker>}
      </Bg>;

    case "trust": {
      const card = spring({ frame: f - 38, fps, config: { damping: 15, stiffness: 130 } });
      return <Bg t={t} gold>
        <Sparkles />
        <Bottle src={bottle} h={beat.bottleH ?? 650} delay={2} yoff={beat.bottleYoff ?? -280} />
        <Sticker t={t} top={128} rot={-3} bg="#fff" col="#7A5A10" delay={2} size={44}>{beat.stickerText}</Sticker>
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 250 }}>
          <div style={{ background: "rgba(255,255,255,0.97)", borderRadius: 20, padding: "22px 36px", fontFamily: MF, textAlign: "center", boxShadow: "0 14px 30px rgba(90,60,10,0.3)", transform: `scale(${interpolate(card, [0, 1], [0.85, 1])})`, opacity: card }}>
            <div style={{ fontWeight: 900, fontSize: 34, color: "#6E5210" }}><span style={{ color: t.accent }}>✓</span> {beat.cardTitle}</div>
            <div style={{ fontWeight: 700, fontSize: 25, color: "#9a7c30", marginTop: 6 }}>{beat.cardSub}</div>
          </div>
        </AbsoluteFill>
      </Bg>;
    }

    case "reviews": {
      const card = (d: number) => spring({ frame: f - d, fps, config: { damping: 16, stiffness: 150 } });
      return <AbsoluteFill>
        <Clip t={t} src={beat.src} dur={beat.dur} blur={17} dark={0.56} zoomFrom={1.08} zoomTo={1.16} />
        <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center", opacity: Math.min(1, card(0) * 1.3) }}>
          <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: "#fff", borderRadius: 12, padding: "10px 26px", fontFamily: MF, boxShadow: "0 8px 20px rgba(0,0,0,0.35)" }}>
            <span style={{ fontWeight: 900, fontSize: 36, color: t.orange }}>★ {beat.header}</span>
          </div>
        </div>
        <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "stretch", gap: 18, padding: "0 56px", marginTop: 70 }}>
          {beat.reviews.map((r, i) => {
            const p = card(8 + i * 12);
            return <div key={i} style={{ background: "#fff", borderRadius: 18, padding: "20px 26px", boxShadow: "0 10px 26px rgba(0,0,0,0.35)", opacity: Math.min(1, p * 1.3), transform: `translateY(${interpolate(p, [0, 1], [26, 0])}px)` }}>
              <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
                <div style={{ flex: "0 0 auto", width: 58, height: 58, borderRadius: "50%", background: r.c, color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: MF, fontWeight: 900, fontSize: 26 }}>{r.u[0].toUpperCase()}</div>
                <div style={{ flex: 1, fontFamily: MF }}>
                  <div style={{ fontSize: 26, fontWeight: 700, color: t.cardInk }}>{r.u}</div>
                  <span style={{ color: "#FFA322", fontSize: 24, letterSpacing: 1 }}>★★★★★</span>
                </div>
                <span style={{ fontSize: 20, fontWeight: 700, color: "#26AA99", background: "rgba(38,170,153,0.12)", borderRadius: 8, padding: "5px 12px" }}>Đã mua hàng</span>
              </div>
              <div style={{ fontSize: 21, color: "#9a8fb0", fontFamily: MF, marginTop: 8 }}>{r.v}</div>
              <div style={{ fontSize: 29, color: "#333", fontFamily: MF, fontWeight: 600, marginTop: 5 }}>{r.t}</div>
            </div>;
          })}
        </AbsoluteFill>
      </AbsoluteFill>;
    }

    case "cta": {
      const btn = 1 + Math.sin(f / 9) * 0.03;
      const inner = <>
        <Bottle src={bottle} h={beat.bottleH ?? 600} delay={2} yoff={beat.bottleYoff ?? -300} />
        <Sticker t={t} top={128} rot={-3} bg={`linear-gradient(135deg,${t.mint},${t.accent})`} col="#fff" delay={2} size={44}>{beat.topSticker}</Sticker>
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 210 }}>
          <div style={{ marginBottom: 14, fontFamily: MF, fontWeight: 900, fontSize: 32, color: "#fff", background: t.orange, padding: "8px 24px", borderRadius: 999, transform: "rotate(-2deg)", opacity: Math.min(1, spring({ frame: f - 44, fps, config: { damping: 14 } }) * 1.3) }}>{beat.urgency}</div>
          <div style={{ transform: `scale(${btn}) rotate(-2deg)`, position: "relative", overflow: "hidden", background: `linear-gradient(135deg,${t.orange},#C13A1E)`, color: "#fff", fontFamily: MF, fontWeight: 900, fontSize: 56, padding: "22px 56px", borderRadius: 18, boxShadow: "0 18px 40px rgba(200,70,30,0.5)", border: "3px solid #fff", opacity: Math.min(1, spring({ frame: f - 58, fps, config: { damping: 15 } }) * 1.3) }}>
            {beat.button} <span style={{ display: "inline-block", transform: `translateY(${Math.sin(f / 7) * 6}px)` }}>↓</span>
            <div style={{ position: "absolute", top: 0, left: `${interpolate(f % 72, [0, 72], [-45, 135])}%`, width: "34%", height: "100%", background: "linear-gradient(100deg,transparent,rgba(255,255,255,0.5),transparent)", transform: "skewX(-16deg)" }} />
          </div>
          <div style={{ marginTop: 18, display: "flex", gap: 11, fontFamily: MF, fontWeight: 800, fontSize: 25 }}>
            {beat.pills.map((p2, i) => {
              const p = spring({ frame: f - (72 + i * 7), fps, config: { damping: 14, stiffness: 150 } });
              return <span key={i} style={{ background: `linear-gradient(135deg,${t.mint},${t.accent})`, color: "#fff", borderRadius: 999, padding: "9px 20px", border: "2px solid #fff", opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.6, 1])})` }}>{p2}</span>;
            })}
          </div>
        </AbsoluteFill>
      </>;
      return beat.bgSrc
        ? <AbsoluteFill><Clip t={t} src={beat.bgSrc} dur={beat.dur} blur={16} dark={0.5} zoomFrom={1.08} zoomTo={1.16} />{inner}</AbsoluteFill>
        : <Bg t={t}><Sparkles />{inner}</Bg>;
    }

    case "comboBottles": {
      const plus = spring({ frame: f - 18, fps, config: { damping: 13, stiffness: 140 } });
      return <Bg t={t}>
        <Sparkles />
        <KCap t={t} pos={130} size={60} lines={beat.headline} />
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 60 }}>
          <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
            {beat.bottles.map((b, i) => {
              const p = spring({ frame: f - (6 + i * 14), fps, config: { damping: 15, stiffness: 130 } });
              const float = Math.sin((f + i * 18) / 26) * 7;
              return <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", opacity: Math.min(1, p * 1.3), transform: `translateY(${float}px) translateX(${interpolate(p, [0, 1], [i === 0 ? -40 : 40, 0])}px)` }}>
                <Img src={staticFile(b.src)} style={{ height: 590, transform: `rotate(${i === 0 ? -4 : 4}deg)`, filter: "drop-shadow(0 22px 38px rgba(6,20,14,0.5))" }} />
                <div style={{ marginTop: -4, fontFamily: MF, fontWeight: 900, fontSize: 34, color: "#fff", background: b.c, borderRadius: 999, padding: "7px 20px" }}>{b.n}</div>
                <div style={{ marginTop: 7, fontFamily: MF, fontWeight: 800, fontSize: 24, color: "#fff" }}>{b.r}</div>
              </div>;
            })}
          </div>
        </AbsoluteFill>
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", pointerEvents: "none", marginTop: 4 }}>
          <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 76, color: t.hot, WebkitTextStroke: `3px ${t.ink}`, paintOrder: "stroke fill", transform: `scale(${interpolate(plus, [0, 1], [0, 1])}) rotate(-6deg)` } as any}>×</div>
        </AbsoluteFill>
        {beat.footerSticker && <Sticker t={t} top={1620} rot={-2} bg={`linear-gradient(135deg,${t.mint},${t.accent})`} col="#fff" delay={50} size={40}>{beat.footerSticker}</Sticker>}
      </Bg>;
    }
  }
};

const MacroSub: React.FC<{ t: Theme; src: string; name: string; sub: string; dur: number; c: string }> = ({ t, src, name, sub, dur, c }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const z = interpolate(f, [0, dur], [1.08, 1.18]);
  const o = interpolate(f, [0, 8, dur - 9, dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lab = spring({ frame: f - 4, fps, config: { damping: 14, stiffness: 160 } });
  return <AbsoluteFill style={{ opacity: o }}>
    <AbsoluteFill style={{ transform: `scale(${z})` }}><OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} /></AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(6,20,14,0.55), transparent 42%, rgba(6,20,14,0.34))" }} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", flexDirection: "column" }}>
      <div style={{ width: 22, height: 22, borderRadius: "50%", background: c, marginBottom: 16, boxShadow: `0 0 22px ${c}`, transform: `scale(${lab})` }} />
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 92, color: "#fff", WebkitTextStroke: `3px ${t.ink}`, paintOrder: "stroke fill", transform: `scale(${interpolate(lab, [0, 1], [0.7, 1])}) rotate(-2deg)` } as any}>{name}</div>
      <div style={{ fontFamily: MF, fontWeight: 800, fontSize: 40, color: t.hot, marginTop: 8, opacity: lab }}>{sub}</div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const LogoBar: React.FC<{ t: Theme; brand: string }> = ({ t, brand }) => (
  <div style={{ position: "absolute", top: 30, left: 0, width: "100%", display: "flex", justifyContent: "center", zIndex: 30 }}>
    <div style={{ background: "rgba(255,255,255,0.92)", borderRadius: 999, padding: "7px 22px", display: "flex", alignItems: "center", fontFamily: MF }}>
      <span style={{ fontWeight: 900, fontSize: 20, color: t.cardInk, letterSpacing: 1 }}>{brand}</span>
      <span style={{ fontSize: 14, color: t.mint, margin: "0 9px" }}>✕</span>
      <span style={{ fontWeight: 800, fontSize: 19, color: t.orange }}>Shopee</span>
      <span style={{ fontWeight: 600, fontSize: 19, color: t.orange, marginLeft: 4 }}>Mall</span>
    </div>
  </div>
);

// ── duration + main ───────────────────────────────────────────
export const calculateNativeMetadata: CalculateMetadataFunction<NativeReelProps & { brand?: string }> = ({ props }) => {
  const total = (props.beats ?? []).reduce((a, b) => a + b.dur, 0);
  return { durationInFrames: Math.max(60, total) };
};

export const NativeReel: React.FC<NativeReelProps & { brand?: string }> = ({ theme, bottle, bgm, beats, brand = "BRAND" }) => {
  const from: number[] = []; let acc = 0;
  for (const b of beats) { from.push(acc); acc += b.dur; }
  const total = acc;
  const trans = from.slice(1);
  return (
    <AbsoluteFill style={{ backgroundColor: theme.baseColor }}>
      <Audio src={staticFile(bgm)} volume={(f) => interpolate(f, [0, 30, total - 150, total - 30, total], [0, 0.08, 0.08, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {beats.flatMap((b, i) => (b.vos ?? []).map((vo, j) => <Sequence key={`vo${i}_${j}`} from={from[i] + vo.offset}><Audio src={staticFile(vo.src)} /></Sequence>))}

      <Sequence from={0} durationInFrames={18}><Audio src={staticFile("sfx/impact.wav")} volume={0.12} /></Sequence>
      {trans.map((c, i) => <Sequence key={`wh${i}`} from={c - 6} durationInFrames={22}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.1} /></Sequence>)}
      <Sequence from={total - 26} durationInFrames={38}><Audio src={staticFile("sfx/riser.wav")} volume={0.15} /></Sequence>

      {beats.map((b, i) => {
        const isLast = i === beats.length - 1;
        return <Sequence key={i} from={from[i]} durationInFrames={b.dur + (isLast ? 0 : OV)}>
          <SceneFade inFrames={i === 0 ? 0 : OV}><BeatView t={theme} bottle={bottle} beat={b} /></SceneFade>
        </Sequence>;
      })}

      <LogoBar t={theme} brand={brand} />
    </AbsoluteFill>
  );
};
