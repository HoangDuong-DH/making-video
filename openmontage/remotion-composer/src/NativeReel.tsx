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
import { loadFont as loadHeadlineFont } from "@remotion/google-fonts/BeVietnamPro";

const { fontFamily: MF } = loadFont("normal", { weights: ["600", "700", "800", "900"], subsets: ["latin", "vietnamese"] });
// headline font — Be Vietnam Pro has COMPLETE Vietnamese uppercase coverage (Montserrat drops Ẫ/Ề/Ằ in ALL-CAPS)
// weight 900 MUST be loaded explicitly: KCap styles fontWeight 900, and a missing weight makes the browser
// synthesize (faux-bold) — smearing stacked VN diacritics (Ấ→Ã-blob, Ô→Õ-blob). Root cause of "dropped marks".
const { fontFamily: HF } = loadHeadlineFont("normal", { weights: ["700", "800", "900"], subsets: ["latin", "vietnamese"] });

// text OUTLINE via 8-way text-shadow (NOT WebkitTextStroke) — a stroke fills the tight gap between stacked
// diacritics (Ẫ = circumflex+ngã) and swallows one mark; offset shadows sit BEHIND the fill so every VN mark survives.
// pure 8-direction ring only — extra long-diagonal offsets smeared stacked marks into a tilde-looking blob
// (Ấ read as Ã, Ô as Õ). Keep the ring tight and symmetric.
const outline = (c: string, w = 2): string =>
  [[-w, -w], [w, -w], [-w, w], [w, w], [-w, 0], [w, 0], [0, -w], [0, w]]
    .map(([x, y]) => `${x}px ${y}px 0 ${c}`).join(", ");

// CRAFT — per-beat color grade table (formulas copied from BrandFilm9 §GR). Each grade = a CSS `filter` on the
// footage + a `wash` gradient blended over it (`blend`) so the shot reads as one deliberate emotional world.
// cool/warm/hook/glow are BrandFilm9 verbatim; `cold`/`bright` are the new sad↔happy pair for LALA opposites:
// cold = drained blue-cyan (the "bad" half — KHÓC/INH ỎI/MÀN HÌNH), bright = lifted warm gold (the "good" half).
const GRADES: Record<string, { filt: string; wash: string; blend: any }> = {
  cool:   { filt: "brightness(0.8) saturate(0.85) contrast(1.05)", wash: "linear-gradient(180deg, rgba(60,30,100,0.3), rgba(30,12,66,0.4))", blend: "multiply" },
  warm:   { filt: "brightness(1.04) saturate(1.0) contrast(1.02)", wash: "linear-gradient(180deg, rgba(150,90,190,0.14), rgba(110,60,150,0.16))", blend: "soft-light" },
  hook:   { filt: "brightness(0.99) saturate(0.6) contrast(1.05)", wash: "linear-gradient(180deg, rgba(150,108,196,0.32), rgba(96,63,152,0.42))", blend: "multiply" },
  glow:   { filt: "brightness(1.02) saturate(0.9) contrast(1.03)", wash: "linear-gradient(180deg, rgba(150,108,192,0.16), rgba(112,72,160,0.2))", blend: "soft-light" },
  // cold — the desaturated blue "bad half": drop light + saturation, push a cyan-navy multiply so the frame feels drained.
  cold:   { filt: "brightness(0.82) saturate(0.68) contrast(1.06)", wash: "linear-gradient(180deg, rgba(40,80,140,0.34), rgba(18,40,90,0.46))", blend: "multiply" },
  // bright — the lifted warm "good half": open the shadows, warm gold soft-light, gentle saturation for a sunny, alive feel.
  bright: { filt: "brightness(1.08) saturate(1.08) contrast(1.02)", wash: "linear-gradient(180deg, rgba(255,214,150,0.16), rgba(255,180,120,0.2))", blend: "soft-light" },
};

// CRAFT — Ken Burns drift: a slow scale/translate applied over the WHOLE beat (interpolate on frame, eased) so no
// clip stands still. `in`/`out` = push in / pull out; `left`/`right` = lateral pan. Returns the extra transform
// string appended after the existing zoom scale — a beat WITHOUT `ken` gets "" (identity → legacy zoom unchanged).
const kenTransform = (ken: string | undefined, f: number, dur: number): string => {
  if (!ken) return "";
  const t = interpolate(f, [0, Math.max(1, dur)], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  switch (ken) {
    case "in":    return ` scale(${interpolate(t, [0, 1], [1.0, 1.12])})`;
    case "out":   return ` scale(${interpolate(t, [0, 1], [1.12, 1.0])})`;
    case "left":  return ` translateX(${interpolate(t, [0, 1], [3.5, -3.5])}%)`;
    case "right": return ` translateX(${interpolate(t, [0, 1], [-3.5, 3.5])}%)`;
    default:      return "";
  }
};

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
  captionClean?: boolean; // editorial thin-caption mode (optional — NOT the default for this shop)
  mist?: string;       // composite-mist clip (white-on-black smoke) blended at the hero/CTA bottle
  grain?: boolean;     // OPT-IN film grain + vignette overlay (GrainOverlay). Default off → existing videos unchanged.
};
type VO = { src: string; offset: number };
type Cap = { t: string; hot?: boolean };

export type TransitionType = "cut" | "dissolve" | "fade_black" | "wipe" | "slide" | "zoom" | "whip";
// CRAFT LAYER (ported from BrandFilm9, OPT-IN): a footage beat may declare a color `grade` (tone-map its clip
// into one emotional world) and/or a `ken` Burns drift (constant slow motion so no shot stands still). Both are
// OPTIONAL — a beat that omits them renders the exact legacy path. See GRADES table + Clip below.
export type GradeType = "cool" | "warm" | "hook" | "glow" | "cold" | "bright";
export type KenType = "in" | "out" | "left" | "right";
// fields every beat shares: entrance transition (adaptive-design P1) + optional VO lines + optional craft grade/ken
type BeatCommon = { transitionIn?: TransitionType; vos?: VO[]; grade?: GradeType; ken?: KenType };

type Beat = BeatCommon & (
  | { type: "footageCaption"; dur: number; src: string; headline: Cap[]; pos?: number; size?: number; punch?: boolean; dark?: number; blur?: number; stickerTop?: number; stickerText?: string; bottle?: boolean; bottleH?: number; bottleYoff?: number; badges?: string[] }
  | { type: "painList"; dur: number; src: string; headline: Cap[]; pains: string[] }
  | { type: "productChips"; dur: number; stickerText: string; chips: string[]; subLine?: string; chipDelay?: number; subAt?: number; bottleH?: number; bottleYoff?: number }
  | { type: "valueCards"; dur: number; headline: Cap[]; bigNumber?: string; cards: { n: string; s: string; c: string }[]; subSticker?: string; bottleH?: number; bottleYoff?: number }
  | { type: "ingredientMacros"; dur: number; items: { src: string; name: string; sub: string; c: string }[] }
  | { type: "steps"; dur: number; headline: Cap[]; steps: { n?: string; tag?: string; t: string; c: string }[]; footerSticker?: string; bottleH?: number; bottleYoff?: number }
  | { type: "trust"; dur: number; stickerText: string; cardTitle: string; cardSub: string; bottleH?: number; bottleYoff?: number; origin?: "eu" | "ru" | "none"; originText?: string }
  | { type: "reviews"; dur: number; src: string; header: string; reviews: { u: string; c: string; t: string; v: string }[] }
  | { type: "cta"; dur: number; topSticker: string; urgency: string; button: string; pills: string[]; bgSrc?: string; bottleH?: number; bottleYoff?: number }
  | { type: "comboBottles"; dur: number; headline: Cap[]; bottles: { src: string; n: string; r: string; c: string }[]; footerSticker?: string }
);

export type NativeReelProps = {
  theme: Theme;
  bottle: string;   // product cutout asset
  logo?: string;    // co-brand strip logo (defaults to eveline_logo.png for back-compat)
  bgm: string;
  beats: Beat[];
};

const OV = 12; // crossfade overlap

// ── shared bits (theme-driven) ────────────────────────────────
const Bg: React.FC<{ t: Theme; gold?: boolean; children?: React.ReactNode }> = ({ t, gold, children }) =>
  <AbsoluteFill style={{ background: gold ? t.goldBg : t.bg }}>
    {/* vignette — gives the flat single-hue wall real depth (darker edges, lit center) */}
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 78% 62% at 50% 40%, transparent 38%, rgba(0,0,0,0.36))", pointerEvents: "none" }} />
    {children}
  </AbsoluteFill>;

const SceneFade: React.FC<{ inFrames: number; outFrames?: number; dur?: number; children: React.ReactNode }> = ({ inFrames, outFrames = 0, dur = 0, children }) => {
  const f = useCurrentFrame();
  const opIn = inFrames > 0 ? interpolate(f, [0, inFrames], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  // fade the OUTGOING scene OUT over its tail overlap → real cross-dissolve (was: outgoing stayed opaque = hard-cut judder)
  const opOut = (outFrames > 0 && dur > 0) ? interpolate(f, [dur, dur + outFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
  return <AbsoluteFill style={{ opacity: opIn * opOut }}>{children}</AbsoluteFill>;
};

// per-junction transition (adaptive-design P1b): the INCOMING beat's `transitionIn` drives its entrance; keeps the
// same OV-overlap + audio timing as SceneFade, so beats WITHOUT transitionIn behave exactly like the old crossfade.
const SceneTransition: React.FC<{ type: string; inFrames: number; outFrames?: number; dur?: number; children: React.ReactNode }> =
  ({ type, inFrames, outFrames = 0, dur = 0, children }) => {
    const f = useCurrentFrame();
    const pIn = inFrames > 0 ? interpolate(f, [0, inFrames], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) : 1;
    const pOut = (outFrames > 0 && dur > 0) ? interpolate(f, [dur, dur + outFrames], [1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) : 1;
    let opacity = pOut; let transform: string | undefined; let clipPath: string | undefined; let filter: string | undefined; let black = 0;
    switch (type) {
      case "cut": break;                                                              // instant appear (covers prev)
      case "slide": transform = `translateX(${(1 - pIn) * 100}%)`; break;
      case "whip": transform = `translateX(${(1 - pIn) * 120}%)`; filter = pIn < 1 ? `blur(${(1 - pIn) * 7}px)` : undefined; break;
      case "wipe": clipPath = `inset(0 0 0 ${(1 - pIn) * 100}%)`; break;
      case "zoom": transform = `scale(${interpolate(pIn, [0, 1], [1.18, 1])})`; opacity = pIn * pOut; break;
      case "fade_black": opacity = pIn * pOut; black = 1 - pIn; break;                // emerge from black (settle)
      default: opacity = pIn * pOut; break;                                           // dissolve (crossfade)
    }
    return <AbsoluteFill style={{ opacity, transform, clipPath, filter } as any}>
      {children}
      {black > 0 && <AbsoluteFill style={{ background: "#000", opacity: black, pointerEvents: "none" }} />}
    </AbsoluteFill>;
  };

const Clip: React.FC<{ t: Theme; src: string; dur: number; zoomFrom?: number; zoomTo?: number; blur?: number; dark?: number; punch?: boolean; grade?: GradeType; ken?: KenType }> =
  ({ t, src, dur, zoomFrom = 1.06, zoomTo = 1.14, blur = 0, dark = 0, punch, grade, ken }) => {
    const f = useCurrentFrame();
    const base = interpolate(f, [0, dur], [zoomFrom, zoomTo]);
    const pk = punch ? interpolate(f, [0, 11], [1.14, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) : 1;
    // CRAFT (opt-in): grade → tint the footage into an emotional world; ken → append a slow Burns drift.
    // Both default to no-op — `g` is undefined and `kb` is "" when the beat omits them, so the transform/filter
    // strings are byte-identical to the legacy path and existing videos (aloe/velvet) render unchanged.
    const g = grade ? GRADES[grade] : undefined;
    const kb = kenTransform(ken, f, dur);
    const gradeFilt = g ? ` ${g.filt}` : "";
    return <AbsoluteFill style={{ backgroundColor: t.baseColor }}>
      <AbsoluteFill style={{ transform: `scale(${base * pk})${kb}`, filter: (blur ? `blur(${blur}px)` : "") + gradeFilt || undefined }}>
        <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      {/* grade wash — a blended color layer over the footage (below the vignette/scrim so captions stay legible) */}
      {g && <AbsoluteFill style={{ background: g.wash, mixBlendMode: g.blend }} />}
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 84% 72% at 50% 44%, transparent 42%, rgba(6,20,14,0.4))" }} />
      <AbsoluteFill style={{ background: `linear-gradient(180deg, ${t.fillBlend}, rgba(10,30,22,0.16)), rgba(6,20,14,${dark})`, mixBlendMode: dark ? "normal" : "soft-light" }} />
    </AbsoluteFill>;
  };

const KCap: React.FC<{ t: Theme; lines: Cap[]; pos: number; size?: number }> = ({ t, lines, pos, size = 84 }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  // `theme.captionClean` → editorial/ref7 style: white, thin, soft shadow, NO stroke/gold-slab/underline
  // (opposite of the AI-slop template). Default (unset) keeps the legacy heavy hierarchy for existing videos.
  const clean = !!t.captionClean;
  return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: pos, pointerEvents: "none" }}>
    <div style={{ textAlign: "center", fontFamily: MF, lineHeight: clean ? 1.16 : 1.04, padding: "0 44px" }}>
      {lines.map((ln, i) => {
        const p = spring({ frame: f - i * 5, fps, config: { damping: 17, stiffness: 210, mass: 0.7 } });
        const u = spring({ frame: f - (i * 5 + 9), fps, config: { damping: 18, stiffness: 180 } });
        const big = !!ln.hot;
        const fs = Math.round(size * (big ? (clean ? 1.02 : 1.16) : (clean ? 0.82 : 0.9)));
        // paddingTop = headroom so ALL-CAPS Vietnamese stacked diacritics (sắc/ngã on Â/Ê/Ô, higher than caps)
        // are NOT clipped by this line's overflow:hidden (the reveal mask). Root fix — the marks were never a
        // font gap, the clip box was just too short for the type size (thanks to user's diagnosis 2026-07-02).
        return <div key={i} style={{ overflow: "hidden", paddingTop: Math.round(fs * 0.3), paddingBottom: clean ? 2 : 5 }}>
          <div style={{ display: "inline-block", position: "relative", transform: `translateY(${interpolate(p, [0, 1], [fs * 0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })}px)`, opacity: Math.min(1, p * 1.6) }}>
            <div style={clean
              ? { color: "#fff", fontFamily: HF, fontWeight: big ? 800 : 600, fontSize: fs, letterSpacing: -0.3, textShadow: "0 2px 16px rgba(0,0,0,0.5), 0 1px 4px rgba(0,0,0,0.62)" } as any
              : { color: big ? t.hot : "#fff", fontFamily: MF, fontWeight: 900, fontSize: fs, letterSpacing: big ? 0.4 : 1.8, textShadow: `${outline(t.ink, 2)}, 0 3px 9px ${t.ink}${big ? `, 0 10px 26px rgba(6,20,14,0.55), 0 0 34px ${t.hot}66` : `, 0 9px 20px rgba(6,20,14,0.5)`}` } as any}>{ln.t}</div>
            {!clean && big && <div style={{ height: 7, marginTop: 8, borderRadius: 5, background: `linear-gradient(90deg, ${t.accent}, ${t.mint})`, boxShadow: `0 0 16px ${t.accent}`, transform: `scaleX(${Math.max(0, u)})`, transformOrigin: "center" }} />}
          </div>
        </div>;
      })}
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

// role icons for value cards — a DISTINCT shape per benefit (sạch / cấp ẩm / dịu nhẹ) kills "pill-soup"
const VICONS = [
  "M12 2 L14.2 9.8 L22 12 L14.2 14.2 L12 22 L9.8 14.2 L2 12 L9.8 9.8 Z",           // sparkle = sạch
  "M12 2.5 C12 2.5 19 10 19 14 A7 7 0 0 1 5 14 C5 10 12 2.5 12 2.5 Z",             // droplet = cấp ẩm
  "M4.5 19.5 C4.5 11 11 4.5 19.5 4.5 C19.5 13 13 19.5 4.5 19.5 Z",                 // leaf = dịu nhẹ
];

// composite-mist (commercial-video §9.4): a REAL white-on-black smoke clip blended `screen` (black→transparent),
// radial-masked to a soft localized puff, low opacity ramp, light grade. Two offset+flipped layers = organic motion.
const Mist: React.FC<{ src: string; h: number; delay?: number; startFrom?: number; flip?: boolean; yoff?: number; peak?: number }> =
  ({ src, h, delay = 0, startFrom = 0, flip = false, yoff = 0, peak = 0.4 }) => {
    const f = useCurrentFrame();
    const op = interpolate(f, [delay, delay + 24], [0, peak], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
    return <div style={{ position: "absolute", left: "50%", top: "50%", width: h * 1.15, height: h * 1.4,
      transform: `translate(-50%,-50%) translateY(${yoff}px)${flip ? " scaleX(-1)" : ""}`, opacity: op,
      mixBlendMode: "screen", filter: "contrast(1.22) brightness(0.97)", pointerEvents: "none",
      WebkitMaskImage: "radial-gradient(ellipse 56% 52% at 50% 48%, #000 20%, transparent 74%)",
      maskImage: "radial-gradient(ellipse 56% 52% at 50% 48%, #000 20%, transparent 74%)" } as any}>
      <OffthreadVideo src={staticFile(src)} muted startFrom={startFrom} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </div>;
  };

const Bottle: React.FC<{ src: string; h?: number; delay?: number; yoff?: number; xoff?: number; spark?: boolean; reflect?: boolean; mist?: string }> = ({ src, h = 1000, delay = 2, yoff = 0, xoff = 0, spark = false, reflect = true, mist }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - delay, fps, config: { damping: 13, stiffness: 140, mass: 0.7 } });
  const rot = interpolate(intro, [0, 1], [-9, -3]);
  const sc = interpolate(intro, [0, 1], [0.55, 1]);
  const float = Math.sin(f / 26) * 8;
  const pulse = 1 + Math.sin(f / 22) * 0.05;
  // contact shadow REACTS to hover height → reads as a real surface (bottle up ⇒ shadow smaller + softer)
  const gs = interpolate(float, [-8, 8], [0.82, 1.12]);
  const gOp = interpolate(float, [-8, 8], [0.34, 0.6]);
  const baseY = yoff + h * 0.47;
  return <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", transform: xoff ? `translateX(${xoff}px)` : undefined }}>
    {/* accent spotlight — fills the void with light so the bottle isn't lost on a flat dark wall */}
    <div style={{ position: "absolute", width: 1040, height: 1040, borderRadius: "50%", transform: `translateY(${yoff - 40}px) scale(${pulse})`, background: "radial-gradient(circle, rgba(170,248,214,0.20), rgba(120,220,180,0.10) 40%, transparent 66%)", filter: "blur(24px)", opacity: intro }} />
    {spark && <Sparkles />}
    {/* lit floor band — a wide soft pool of SURFACE light the bottle stands in (a real podium, not a halo) */}
    <div style={{ position: "absolute", width: h * 0.94, height: h * 0.1, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(180,250,220,0.24), rgba(140,230,195,0.09) 55%, transparent 78%)", filter: "blur(32px)", transform: `translateY(${baseY + 14}px) scaleX(${gs})`, opacity: 0.85 * intro }} />
    {/* cast contact shadow — dark core + soft falloff RIGHT at the base seam; anchors the bottle to the floor */}
    <div style={{ position: "absolute", width: h * 0.5 * gs, height: h * 0.06, borderRadius: "50%", background: "radial-gradient(ellipse, rgba(0,0,0,0.66) 28%, rgba(0,0,0,0.3) 58%, transparent 80%)", filter: "blur(13px)", transform: `translateY(${baseY}px)`, opacity: gOp * intro }} />
    {mist && <><Mist src={mist} h={h} delay={delay + 6} startFrom={0} yoff={yoff - h * 0.12} peak={0.42} />
              <Mist src={mist} h={h} delay={delay + 12} startFrom={70} flip yoff={yoff + h * 0.02} peak={0.3} /></>}
    <div style={{ position: "relative", height: h, transform: `translateY(${float + yoff}px) rotate(${rot}deg) scale(${sc})`, opacity: intro }}>
      <Img src={staticFile(src)} style={{ height: "100%", filter: "drop-shadow(0 24px 38px rgba(6,20,14,0.6)) saturate(1.07) contrast(1.05)" }} />
      {/* short surface reflection — fades fast just under the base; the strongest "sitting on glossy surface" cue */}
      {reflect && <div style={{ position: "absolute", top: "100%", left: 0, width: "100%", height: h * 0.16, overflow: "hidden", opacity: 0.16, filter: "blur(3px)", pointerEvents: "none", WebkitMaskImage: "linear-gradient(to bottom, rgba(0,0,0,0.7), transparent 92%)", maskImage: "linear-gradient(to bottom, rgba(0,0,0,0.7), transparent 92%)" } as any}>
        <Img src={staticFile(src)} style={{ position: "absolute", top: 0, left: 0, width: "100%", height: h, transform: "scaleY(-1)", transformOrigin: "center" }} />
      </div>}
    </div>
  </AbsoluteFill>;
};

// ── beat renderers ────────────────────────────────────────────
const BeatView: React.FC<{ t: Theme; bottle: string; beat: Beat }> = ({ t, bottle, beat }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  switch (beat.type) {
    case "footageCaption":
      return <AbsoluteFill>
        <Clip t={t} src={beat.src} dur={beat.dur} punch={beat.punch} dark={beat.dark} blur={beat.blur} grade={beat.grade} ken={beat.ken} zoomFrom={beat.punch ? 1.12 : 1.08} zoomTo={beat.punch ? 1.2 : 1.16} />
        {beat.bottle && <Bottle src={bottle} h={beat.bottleH ?? 1000} delay={4} yoff={beat.bottleYoff ?? 20} mist={t.mist} />}
        <KCap t={t} pos={beat.pos ?? 150} size={beat.size ?? 80} lines={beat.headline} />
        {beat.stickerText && <Sticker t={t} top={beat.stickerTop ?? 1480} rot={-2} delay={18} size={40}>{beat.stickerText}</Sticker>}
        {beat.badges && <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 250 }}>
          <div style={{ display: "flex", gap: 12 }}>{beat.badges.map((b, i) => {
            const p = spring({ frame: f - (40 + i * 10), fps, config: { damping: 14, stiffness: 160 } });
            return <span key={i} style={{ display: "inline-flex", alignItems: "center", gap: 8, opacity: Math.min(1, p * 1.4), transform: `translateY(${interpolate(p, [0, 1], [16, 0])}px)`, background: "rgba(255,255,255,0.12)", border: "1.5px solid rgba(255,255,255,0.45)", backdropFilter: "blur(8px)", WebkitBackdropFilter: "blur(8px)", color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 28, padding: "10px 18px", borderRadius: 14, boxShadow: "0 6px 16px rgba(0,0,0,0.3)" } as any}><span style={{ width: 9, height: 9, borderRadius: "50%", background: t.mint, boxShadow: `0 0 8px ${t.mint}` }} />{b}</span>;
          })}</div>
        </AbsoluteFill>}
      </AbsoluteFill>;

    case "painList":
      return <AbsoluteFill>
        <Clip t={t} src={beat.src} dur={beat.dur} dark={0.32} grade={beat.grade} ken={beat.ken} zoomFrom={1.12} zoomTo={1.04} />
        <KCap t={t} pos={160} size={74} lines={beat.headline} />
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 240, gap: 14 }}>
          {beat.pains.map((tx, i) => {
            const p = spring({ frame: f - (54 + i * 16), fps, config: { damping: 15, stiffness: 160 } });
            return <div key={i} style={{ display: "inline-flex", alignItems: "center", gap: 10, opacity: Math.min(1, p * 1.4), transform: `translateX(${interpolate(p, [0, 1], [-30, 0])}px)`, background: "rgba(50,12,12,0.42)", border: "1.5px solid rgba(231,76,60,0.55)", backdropFilter: "blur(8px)", WebkitBackdropFilter: "blur(8px)", color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 34, padding: "12px 24px", borderRadius: 16, boxShadow: "0 8px 20px rgba(0,0,0,0.3)" } as any}><span style={{ color: "#FF6B5A", fontWeight: 900 }}>✕</span>{tx}</div>;
          })}
        </AbsoluteFill>
      </AbsoluteFill>;

    case "productChips": {
      const subAt = beat.subAt ?? 90;    // default was 200 → chips/subline never appeared on beats shorter than that
      return <Bg t={t}>
        <Bottle src={bottle} h={beat.bottleH ?? 920} delay={2} yoff={beat.bottleYoff ?? 30} spark />
        <Sticker t={t} top={170} rot={-3} bg={t.gold} col={t.cardInk} delay={4} size={58}>{beat.stickerText}</Sticker>
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 232 }}>
          <div style={{ display: "flex", gap: 14 }}>{beat.chips.map((c, i) => {
            const p = spring({ frame: f - ((beat.chipDelay ?? 22) + i * 12), fps, config: { damping: 16, stiffness: 150 } });
            return <div key={i} style={{ opacity: Math.min(1, p * 1.4), transform: `translateY(${interpolate(p, [0, 1], [22, 0])}px) scale(${interpolate(p, [0, 1], [0.86, 1])})`, background: "rgba(255,255,255,0.10)", border: "1.5px solid rgba(255,255,255,0.30)", backdropFilter: "blur(10px)", WebkitBackdropFilter: "blur(10px)", color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 34, padding: "13px 22px", borderRadius: 18, boxShadow: "0 10px 26px rgba(0,0,0,0.30)" } as any}><span style={{ color: t.mint }}>✓ </span>{c}</div>;
          })}</div>
          {beat.subLine && <div style={{ marginTop: 20, fontFamily: MF, fontWeight: 900, fontSize: 34, color: "#fff", background: "rgba(255,255,255,0.18)", border: "2px solid rgba(255,255,255,0.4)", padding: "10px 26px", borderRadius: 999, opacity: interpolate(f, [subAt, subAt + 20], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) }}>{beat.subLine}</div>}
        </AbsoluteFill>
      </Bg>;
    }

    case "valueCards":
      return <Bg t={t}>
        <Sparkles />
        <KCap t={t} pos={110} size={56} lines={beat.headline} />
        {/* TWO heroes side-by-side so they NEVER overlap: glowing "3" (left) + product (right); cards below */}
        {beat.bigNumber && (() => {
          const pulse = 1 + Math.sin(f / 20) * 0.035;
          const rise = interpolate(f, [0, 26], [0.8, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
          const base: any = { position: "absolute", fontFamily: MF, fontWeight: 900, fontSize: 470, lineHeight: 1 };
          return <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", transform: `translate(-238px, -248px) scale(${pulse * rise})` }}>
            {/* clean glowing number — bloom + glow behind, ONE glossy gradient fill (no stroke layer → no ugly inner outline) */}
            <div style={{ ...base, color: t.accent, filter: "blur(58px)", opacity: 0.85 }}>{beat.bigNumber}</div>
            <div style={{ ...base, color: t.mint, filter: "blur(20px)", opacity: 0.55 }}>{beat.bigNumber}</div>
            <div style={{ ...base, background: `linear-gradient(165deg, #ffffff 0%, ${t.mint} 42%, ${t.accent} 100%)`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", filter: `drop-shadow(0 0 30px ${t.accent}) drop-shadow(0 8px 12px rgba(0,0,0,0.42))` }}>{beat.bigNumber}</div>
          </AbsoluteFill>;
        })()}
        <Bottle src={bottle} h={520} delay={2} yoff={-330} xoff={232} reflect={false} />
        <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "stretch", gap: 18, padding: "0 58px", marginTop: 348 }}>
          {beat.cards.map((it, i) => {
            const p = spring({ frame: f - (24 + i * 16), fps, config: { damping: 15, stiffness: 150 } });
            return <div key={i} style={{ display: "flex", alignItems: "center", gap: 20, background: "linear-gradient(135deg, #ffffff 0%, #e9f4ed 100%)", borderRadius: 22, borderLeft: `7px solid ${it.c}`, padding: "18px 26px", boxShadow: `0 14px 30px rgba(0,0,0,0.30), inset 0 1px 0 rgba(255,255,255,0.7)`, opacity: Math.min(1, p * 1.4), transform: `translateX(${interpolate(p, [0, 1], [-34, 0])}px)` }}>
              <div style={{ flex: "0 0 auto", width: 68, height: 68, borderRadius: 19, background: `linear-gradient(150deg, ${it.c}, ${it.c}cc)`, boxShadow: `0 8px 20px ${it.c}66, inset 0 1px 0 rgba(255,255,255,0.5)`, display: "flex", alignItems: "center", justifyContent: "center", transform: `scale(${interpolate(p, [0, 1], [0.6, 1])})` }}>
                <svg viewBox="0 0 24 24" width="36" height="36" fill="#fff"><path d={VICONS[i % VICONS.length]} /></svg>
              </div>
              <div style={{ flex: 1 }}>
                <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 37, color: t.cardInk, letterSpacing: 0.3 }}>{it.n}</div>
                <div style={{ fontFamily: MF, fontWeight: 700, fontSize: 21, color: "#5C7A6B", marginTop: 2 }}>{it.s}</div>
              </div>
              <div style={{ flex: "0 0 auto", color: it.c, fontFamily: MF, fontWeight: 900, fontSize: 30 }}>✓</div>
            </div>;
          })}
        </AbsoluteFill>
        {beat.subSticker && <Sticker t={t} top={1582} rot={-2} bg={`linear-gradient(135deg,${t.mint},${t.accent})`} col="#fff" delay={70} size={36}>{beat.subSticker}</Sticker>}
      </Bg>;

    case "ingredientMacros": {
      const N = Math.max(1, beat.items.length);
      const itemDur = Math.round(beat.dur / (N * 0.72));          // overlapping → crossfade between macros
      const step = N > 1 ? Math.round((beat.dur - itemDur) / (N - 1)) : 0;
      return <AbsoluteFill style={{ backgroundColor: t.baseColor }}>
        {beat.items.map((it, i) => <Sequence key={i} from={i * step} durationInFrames={itemDur}><MacroSub t={t} {...it} dur={itemDur} /></Sequence>)}
      </AbsoluteFill>;
    }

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
      const card = spring({ frame: f - 30, fps, config: { damping: 15, stiffness: 130 } });
      const seals = (beat.cardSub || "").split("·").map((s) => s.trim()).filter(Boolean);
      const NAVY = "radial-gradient(125% 100% at 50% 28%, #1E4078 0%, #142C54 42%, #0A1A34 78%, #050E1F 100%)";
      const flagP = spring({ frame: f - 16, fps, config: { damping: 13, stiffness: 150 } });
      const wave = Math.sin(f / 14) * 3;
      const emblem = spring({ frame: f - 22, fps, config: { damping: 14, stiffness: 150 } });
      const origin = beat.origin ?? "eu";          // "eu" (EU+Poland) | "ru" (Russia) | "none" — data-driven, not hardcoded
      const euStars = Array.from({ length: 12 }, (_, k) => { const ang = (k / 12) * 2 * Math.PI - Math.PI / 2; return [50 + 33 * Math.cos(ang), 50 + 33 * Math.sin(ang)]; });
      const Flag: React.FC<{ rot: number; children: React.ReactNode }> = ({ rot, children }) =>
        <div style={{ width: 132, height: 88, borderRadius: 9, overflow: "hidden", boxShadow: "0 10px 24px rgba(0,0,0,0.45)", border: "2px solid rgba(255,255,255,0.5)", transform: `rotate(${rot}deg)` }}>{children}</div>;
      return <AbsoluteFill style={{ background: NAVY }}>
        <AbsoluteFill style={{ background: "radial-gradient(ellipse 78% 60% at 50% 38%, transparent 38%, rgba(0,0,0,0.42))", pointerEvents: "none" }} />
        <Sparkles />
        {/* spotlight + concentric rings — lift the emblem off the flat navy & FILL the negative space (no dead air) */}
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", pointerEvents: "none" }}>
          <div style={{ position: "absolute", width: 1000, height: 1000, borderRadius: "50%", background: "radial-gradient(circle, rgba(74,150,235,0.34), rgba(40,90,170,0.12) 45%, transparent 70%)", filter: "blur(18px)", opacity: emblem }} />
          {[0, 1, 2].map((k) => <div key={k} style={{ position: "absolute", width: 460 + k * 210, height: 460 + k * 210, borderRadius: "50%", border: "2px solid rgba(125,190,255,0.16)", opacity: emblem * (1 - k * 0.26) }} />)}
        </AbsoluteFill>
        {/* central authenticity emblem — replaces the product shot with a trust BADGE (fewer bottle repeats) */}
        <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
          <div style={{ position: "relative", transform: `scale(${interpolate(emblem, [0, 1], [0.7, 1])})`, opacity: emblem }}>
            <div style={{ position: "absolute", inset: -22, borderRadius: "50%", border: "2px dashed rgba(130,195,255,0.45)", transform: `rotate(${f * 0.5}deg)` }} />
            <div style={{ width: 408, height: 408, borderRadius: "50%", background: "radial-gradient(circle at 50% 30%, #3169ba, #0e2750)", border: "7px solid #fff", boxShadow: "0 0 90px rgba(70,165,235,0.6), 0 28px 70px rgba(0,0,0,0.5)", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", gap: 10 }}>
              <span style={{ fontSize: 134, color: "#FFD617", textShadow: "0 0 30px rgba(255,214,23,0.65)", lineHeight: 1 }}>✓</span>
              <span style={{ fontFamily: MF, fontWeight: 900, fontSize: 50, color: "#fff", letterSpacing: 1, whiteSpace: "nowrap" }}>CHÍNH HÃNG</span>
            </div>
            {/* origin pill hangs BELOW the circle (absolute) so the circle stays dead-center in the frame */}
            <div style={{ position: "absolute", top: "100%", left: "50%", transform: "translateX(-50%)", marginTop: 26, whiteSpace: "nowrap", fontFamily: MF, fontWeight: 800, fontSize: 32, color: "#0e2750", background: "linear-gradient(135deg,#fff,#cfe2ff)", padding: "11px 36px", borderRadius: 999, boxShadow: "0 10px 26px rgba(0,0,0,0.42)" }}>{beat.originText ?? "NHẬP KHẨU CHÂU ÂU"}</div>
          </div>
        </AbsoluteFill>
        <Sticker t={t} top={120} rot={-3} bg="#fff" col="#16386E" delay={2} size={42}>{beat.stickerText}</Sticker>
        {/* origin flags (waving) — data-driven: EU+Poland | Russia | none (no hardcoded origin) */}
        {origin !== "none" && <div style={{ position: "absolute", top: 232, left: 0, width: "100%", display: "flex", justifyContent: "center", gap: 28, opacity: Math.min(1, flagP * 1.4), transform: `translateY(${interpolate(flagP, [0, 1], [22, 0])}px)` }}>
          {origin === "ru"
            ? <Flag rot={wave}><div style={{ display: "flex", flexDirection: "column", width: "100%", height: "100%" }}><div style={{ flex: 1, background: "#fff" }} /><div style={{ flex: 1, background: "#0039A6" }} /><div style={{ flex: 1, background: "#D52B1E" }} /></div></Flag>
            : <>
              <Flag rot={wave}><div style={{ position: "relative", width: "100%", height: "100%", background: "#0A3DA8" }}>
                {euStars.map(([x, y], k) => <span key={k} style={{ position: "absolute", left: `${x}%`, top: `${y}%`, transform: "translate(-50%,-50%)", color: "#FFD617", fontSize: 13, lineHeight: 1 }}>★</span>)}
              </div></Flag>
              <Flag rot={-wave}><div style={{ width: "100%", height: "100%" }}><div style={{ height: "50%", background: "#fff" }} /><div style={{ height: "50%", background: "#DC143C" }} /></div></Flag>
            </>}
        </div>}
        <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 210 }}>
          {/* trust seals — circular certification badges, blue/white on navy (verified look) */}
          <div style={{ display: "flex", gap: 22, marginBottom: 24 }}>{seals.map((s, i) => {
            const p = spring({ frame: f - (28 + i * 8), fps, config: { damping: 14, stiffness: 160 } });
            return <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 9, opacity: Math.min(1, p * 1.4), transform: `translateY(${interpolate(p, [0, 1], [20, 0])}px) scale(${interpolate(p, [0, 1], [0.6, 1])})` }}>
              <div style={{ width: 104, height: 104, borderRadius: "50%", background: "radial-gradient(circle at 50% 35%, #fff, #EAF1FF)", border: "3px solid #3DA0E8", display: "flex", alignItems: "center", justifyContent: "center", boxShadow: "0 8px 22px rgba(0,0,0,0.4), inset 0 0 0 6px rgba(255,255,255,0.6)" }}>
                <span style={{ fontFamily: MF, fontWeight: 900, fontSize: 44, color: "#1E78C8" }}>✓</span>
              </div>
              <span style={{ fontFamily: MF, fontWeight: 800, fontSize: 23, color: "#DCE8FF", maxWidth: 168, textAlign: "center", lineHeight: 1.12 }}>{s}</span>
            </div>;
          })}</div>
          {/* brand certificate strip with shine sweep */}
          <div style={{ position: "relative", overflow: "hidden", display: "flex", alignItems: "center", gap: 12, background: "#fff", borderRadius: 16, padding: "16px 36px", fontFamily: MF, boxShadow: "0 14px 30px rgba(0,0,0,0.4)", transform: `scale(${interpolate(card, [0, 1], [0.9, 1])})`, opacity: card }}>
            <span style={{ width: 40, height: 40, borderRadius: "50%", background: "#1E78C8", color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontWeight: 900, fontSize: 26 }}>✓</span>
            <span style={{ fontWeight: 900, fontSize: 34, color: "#16386E", letterSpacing: 1 }}>{beat.cardTitle}</span>
            <div style={{ position: "absolute", top: 0, left: `${interpolate(f % 84, [0, 84], [-40, 140])}%`, width: "30%", height: "100%", background: "linear-gradient(100deg,transparent,rgba(255,255,255,0.6),transparent)", transform: "skewX(-16deg)" }} />
          </div>
        </AbsoluteFill>
      </AbsoluteFill>;
    }

    case "reviews": {
      const card = (d: number) => spring({ frame: f - d, fps, config: { damping: 16, stiffness: 150 } });
      return <AbsoluteFill>
        <Clip t={t} src={beat.src} dur={beat.dur} blur={17} dark={0.56} grade={beat.grade} ken={beat.ken} zoomFrom={1.08} zoomTo={1.16} />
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
        <Bottle src={bottle} h={beat.bottleH ?? 600} delay={2} yoff={beat.bottleYoff ?? -300} mist={t.mist} />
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
              return <span key={i} style={{ display: "inline-flex", alignItems: "center", gap: 7, background: `linear-gradient(135deg,${t.mint},${t.accent})`, color: "#fff", borderRadius: 999, padding: "9px 20px", border: "2px solid rgba(255,255,255,0.85)", boxShadow: `0 8px 18px ${t.accent}55, inset 0 1px 0 rgba(255,255,255,0.55)`, opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.6, 1])})` }}><span style={{ opacity: 0.9 }}>✓</span>{p2}</span>;
            })}
          </div>
        </AbsoluteFill>
      </>;
      return beat.bgSrc
        ? <AbsoluteFill><Clip t={t} src={beat.bgSrc} dur={beat.dur} blur={16} dark={0.5} grade={beat.grade} ken={beat.ken} zoomFrom={1.08} zoomTo={1.16} />{inner}</AbsoluteFill>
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
  const lab = spring({ frame: f - 4, fps, config: { damping: 15, stiffness: 160 } });
  return <AbsoluteFill style={{ opacity: o }}>
    <AbsoluteFill style={{ transform: `scale(${z})` }}><OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} /></AbsoluteFill>
    {/* legibility scrim — darken top/bottom + a soft pool behind the label so text never drowns in busy footage */}
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(4,14,10,0.5), transparent 26%, transparent 58%, rgba(4,14,10,0.6))" }} />
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 64% 30% at 50% 54%, rgba(4,14,10,0.55), transparent 72%)" }} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      {/* frosted label plate — a DESIGNED label (not floating stroked text); colored top accent + glow per ingredient */}
      <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 10, background: "rgba(8,22,16,0.42)", backdropFilter: "blur(12px)", WebkitBackdropFilter: "blur(12px)", border: "1.5px solid rgba(255,255,255,0.18)", borderTop: `4px solid ${c}`, borderRadius: 28, padding: "28px 54px", boxShadow: `0 20px 50px rgba(0,0,0,0.5), 0 0 40px ${c}33`, transform: `translateY(${interpolate(lab, [0, 1], [26, 0])}px) scale(${interpolate(lab, [0, 1], [0.86, 1])})`, opacity: lab } as any}>
        <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: `${c}22`, border: `1.5px solid ${c}`, borderRadius: 999, padding: "5px 16px" }}>
          <span style={{ width: 13, height: 13, borderRadius: "50%", background: c, boxShadow: `0 0 16px ${c}` }} />
          <span style={{ fontFamily: MF, fontWeight: 800, fontSize: 24, color: "#dffaee", letterSpacing: 2 }}>THÀNH PHẦN</span>
        </div>
        <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 88, color: "#fff", letterSpacing: 0.5, textShadow: `0 2px 10px rgba(0,0,0,0.6), 0 0 30px ${c}aa` }}>{name}</div>
        <div style={{ fontFamily: MF, fontWeight: 800, fontSize: 38, color: c, letterSpacing: 1, textShadow: "0 2px 8px rgba(0,0,0,0.5)" }}>{sub}</div>
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const LogoBar: React.FC<{ t: Theme; logo?: string }> = ({ t, logo = "eveline_logo.png" }) => (
  <div style={{ position: "absolute", top: 30, left: 0, width: "100%", display: "flex", justifyContent: "center", zIndex: 30 }}>
    <div style={{ background: "rgba(255,255,255,0.94)", borderRadius: 999, padding: "8px 24px", display: "flex", alignItems: "center", gap: 11, fontFamily: MF }}>
      <Img src={staticFile(logo)} style={{ height: 24, objectFit: "contain" }} />
      <span style={{ fontSize: 14, color: t.mint }}>✕</span>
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

// per-junction SFX (audit "output crude" #2: ONE whoosh at every cut = flat machine sound; BrandFilm9 varies
// sound by what happens on screen). Keyed by the INCOMING beat's transition type. dissolve = silent (soft).
const JUNCTION_SFX: Record<string, { file: string; vol: number; dur: number } | null> = {
  cut: { file: "sfx/pop.wav", vol: 0.12, dur: 14 },
  slide: { file: "sfx/whoosh.wav", vol: 0.12, dur: 22 },
  wipe: { file: "sfx/whoosh.wav", vol: 0.12, dur: 22 },
  whip: { file: "sfx/whoosh.wav", vol: 0.16, dur: 22 },
  zoom: { file: "sfx/sparkle.wav", vol: 0.18, dur: 30 },
  fade_black: { file: "sfx/impact.wav", vol: 0.14, dur: 20 },
  dissolve: null,
};

// CRAFT — film-grain + vignette finish (ported from BrandFilm9 §GradeOverlay). A top-level overlay: soft edge
// vignette + a faint multiply darken + an animated fractalNoise grain (opacity 0.05, overlay). Gives the flat
// digital render a "shot on a camera / graded in a suite" texture. OPT-IN via theme.grain — rendered ONCE over
// the whole film, at the very end (above content, below LogoBar) only when enabled.
const GrainOverlay: React.FC = () => {
  const f = useCurrentFrame();
  const gx = (f * 7) % 160, gy = (f * 13) % 160;   // drift the noise tile so grain shimmers instead of freezing
  return <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 68% at 50% 42%, transparent 46%, rgba(14,6,24,0.4))" }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(30,14,44,0.05), rgba(14,6,24,0.13))", mixBlendMode: "multiply" }} />
    <AbsoluteFill style={{ opacity: 0.05, mixBlendMode: "overlay", backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")`, backgroundPosition: `${gx}px ${gy}px` }} />
  </AbsoluteFill>;
};

// white FLASH accent on the punchiest junctions (zoom/whip) — the "flash-cut" a human editor drops on big reveals
const Flash: React.FC = () => {
  const f = useCurrentFrame();
  const op = interpolate(f, [0, 9], [0.32, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ background: "#fff", opacity: op, mixBlendMode: "screen", pointerEvents: "none" }} />;
};

export const NativeReel: React.FC<NativeReelProps & { brand?: string }> = ({ theme, bottle, bgm, beats, logo = "eveline_logo.png" }) => {
  const from: number[] = []; let acc = 0;
  for (const b of beats) { from.push(acc); acc += b.dur; }
  const total = acc;
  const ctaStart = from.length ? from[from.length - 1] : 0;
  // BGM breathes (audit "crude" #3): steady bed → DUCK just before the CTA → swell on it → out. The
  // duck-then-drop is what makes the CTA "hit" (BrandFilm9 envelope). Falls back to flat for short reels.
  const bgmPoints = ctaStart > 96
    ? { at: [0, 30, ctaStart - 36, ctaStart - 8, ctaStart + 18, total - 30, total], v: [0, 0.08, 0.08, 0.035, 0.13, 0.12, 0] }
    : { at: [0, 30, Math.max(31, total - 30), total], v: [0, 0.08, 0.1, 0] };
  return (
    <AbsoluteFill style={{ backgroundColor: theme.baseColor }}>
      <Audio src={staticFile(bgm)} volume={(f) => interpolate(f, bgmPoints.at, bgmPoints.v, { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {beats.flatMap((b, i) => (b.vos ?? []).map((vo, j) => <Sequence key={`vo${i}_${j}`} from={from[i] + vo.offset}><Audio src={staticFile(vo.src)} /></Sequence>))}

      <Sequence from={0} durationInFrames={18}><Audio src={staticFile("sfx/impact.wav")} volume={0.12} /></Sequence>
      {beats.map((b, i) => {
        if (i === 0) return null;
        const sfx = JUNCTION_SFX[b.transitionIn ?? "dissolve"];
        return sfx ? <Sequence key={`js${i}`} from={Math.max(0, from[i] - 6)} durationInFrames={sfx.dur}>
          <Audio src={staticFile(sfx.file)} volume={sfx.vol} />
        </Sequence> : null;
      })}
      <Sequence from={total - 26} durationInFrames={38}><Audio src={staticFile("sfx/riser.wav")} volume={0.15} /></Sequence>

      {beats.map((b, i) => {
        const isLast = i === beats.length - 1;
        // transitionIn drives this beat's ENTRANCE; the outgoing beat only fades out when the NEXT entrance is a
        // crossfade/settle (dissolve/fade_black) — for cut/slide/wipe/zoom the incoming covers it (no double-fade).
        const myTrans: TransitionType = i === 0 ? "cut" : (b.transitionIn ?? "dissolve");
        const nextTrans = isLast ? "" : (beats[i + 1].transitionIn ?? "dissolve");
        const fadeOutForNext = nextTrans === "dissolve" || nextTrans === "fade_black";
        return <Sequence key={i} from={from[i]} durationInFrames={b.dur + (isLast ? 0 : OV)}>
          <SceneTransition type={myTrans} inFrames={i === 0 ? 0 : OV} outFrames={(isLast || !fadeOutForNext) ? 0 : OV} dur={b.dur}>
            <BeatView t={theme} bottle={bottle} beat={b} />
          </SceneTransition>
        </Sequence>;
      })}
      {beats.map((b, i) => (i > 0 && (b.transitionIn === "zoom" || b.transitionIn === "whip"))
        ? <Sequence key={`fl${i}`} from={from[i]} durationInFrames={10}><Flash /></Sequence> : null)}

      {/* CRAFT (opt-in): film grain + vignette finish over the whole film — only when theme.grain === true */}
      {theme.grain && <GrainOverlay />}
      <LogoBar t={theme} logo={logo} />
    </AbsoluteFill>
  );
};
