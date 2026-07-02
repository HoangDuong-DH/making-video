/**
 * CommercialFilm — GENERIC, Zod-parameterised Shopee VN commercial composition.
 *
 * Generalises the BrandFilm9 (Velvet) craft into a data-driven engine so Pixelle can
 * render ANY product from a ShotPlan JSON (theme + shots + audio + karaoke) via
 * `npx remotion render src/index.tsx CommercialFilm out.mp4 --props=plan.json`.
 *
 * BrandFilm8/9 stay UNTOUCHED as golden masters. defaultProps below = the exact Velvet
 * data so this comp renders the v9 video at parity (regression baseline).
 *
 * Timing contract: dur/td/at/karaoke s,e are ABSOLUTE integer frames @30fps, emitted by
 * the asset stage (gen_karaoke.py). The composition only RENDERS them, never re-derives.
 */
import {
  AbsoluteFill, Img, OffthreadVideo, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring, CalculateMetadataFunction,
} from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { wipe } from "@remotion/transitions/wipe";
import { loadFont } from "@remotion/google-fonts/Montserrat";
import { z } from "zod";

const { fontFamily: MF } = loadFont("normal", { weights: ["400", "500", "600", "700", "800", "900"], subsets: ["latin", "vietnamese"] });

// ───────────────────────────── SCHEMA ─────────────────────────────
const themeSchema = z.object({
  lav: z.string(), navy: z.string(), navyDeep: z.string(),
  magenta: z.string(), purple: z.string(), purpleLt: z.string(),
  purpleDk: z.string(), pinkLt: z.string(),
  silk: z.string(),          // radial-gradient CSS string
  product: z.string(),       // product cutout filename in public/
  logo: z.string(),          // brand logo filename in public/
  shopMall: z.boolean(),     // show "× Shopee Mall" lockup
});
const shotSchema = z.object({
  kind: z.enum(["footage", "product", "compare", "ingredients", "combo", "cta"]),
  src: z.string().optional(),
  cap: z.string().optional(),
  emph: z.array(z.string()).optional(),
  grade: z.enum(["cool", "warm", "hook", "glow"]).optional(),
  pills: z.array(z.string()).optional(),
  numbered: z.boolean().optional(),
  dur: z.number(),
  td: z.number().optional(),
  trans: z.string().optional(),
  content: z.any().optional(),   // bespoke-scene content; shape depends on kind (see defaults)
});
const sfxSchema = z.object({ file: z.string(), at: z.number(), dur: z.number(), vol: z.number() });
const audioSchema = z.object({
  narrationLines: z.array(z.object({ src: z.string(), at: z.number() })),
  bgm: z.string().optional(),
  bgmVol: z.number().optional(),
  cuts: z.array(z.number()).optional(),
  flashes: z.array(z.number()).optional(),
  sfx: z.array(sfxSchema).optional(),
  karaoke: z.array(z.object({ t: z.string(), s: z.number(), e: z.number() })).optional(),
  karaokeKeywords: z.string().optional(),   // regex source for highlighted words
});
export const commercialFilmSchema = z.object({
  theme: themeSchema,
  shots: z.array(shotSchema),
  audio: audioSchema,
  fps: z.number().optional(),
  size: z.tuple([z.number(), z.number()]).optional(),
});
export type CommercialFilmProps = z.infer<typeof commercialFilmSchema>;
type Theme = z.infer<typeof themeSchema>;

// ───────────────────────────── HELPERS ─────────────────────────────
// returns mixed presentation kinds — a union of TransitionPresentation<T> breaks the generic; any is correct here
const transFor = (name?: string): import("@remotion/transitions").TransitionPresentation<any> => {
  switch (name) {
    case "slideU": return slide({ direction: "from-bottom" });
    case "slideR": return slide({ direction: "from-right" });
    case "slideL": return slide({ direction: "from-left" });
    case "wipeR": return wipe({ direction: "from-left" });
    case "wipeL": return wipe({ direction: "from-right" });
    case "wipeU": return wipe({ direction: "from-bottom" });
    default: return fade();
  }
};

const SoftGlow: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
    <div style={{ position: "absolute", left: `${42 + Math.sin(f / 90) * 8}%`, top: `${30 + Math.cos(f / 110) * 6}%`, width: 760, height: 760, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,250,255,0.32), transparent 66%)", transform: "translate(-50%,-50%)" }} />
  </AbsoluteFill>;
};

const Logo: React.FC<{ T: Theme }> = ({ T }) => (
  <div style={{ position: "absolute", top: 32, left: 0, width: "100%", display: "flex", justifyContent: "center", pointerEvents: "none", zIndex: 20 }}>
    <div style={{ background: "rgba(255,253,255,0.9)", borderRadius: 999, padding: "9px 28px", boxShadow: "0 4px 14px rgba(70,40,110,0.18)", display: "flex", alignItems: "center", fontFamily: MF }}>
      <Img src={staticFile(T.logo)} style={{ height: 30, display: "block" }} />
      {T.shopMall ? <>
        <span style={{ fontSize: 17, color: T.purple, margin: "0 12px" }}>✕</span>
        <span style={{ fontWeight: 800, fontSize: 23, color: "#EE4D2D" }}>Shopee</span>
        <span style={{ fontWeight: 600, fontSize: 23, color: "#EE4D2D", marginLeft: 5 }}>Mall</span>
      </> : null}
    </div>
  </div>
);

const Eyebrow: React.FC<{ T: Theme; children: React.ReactNode; delay?: number; light?: boolean }> = ({ T, children, delay = 2, light }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = spring({ frame: f - delay, fps, config: { damping: 18, stiffness: 120 } });
  const col = light ? T.pinkLt : T.magenta;
  return <div style={{ display: "inline-flex", alignItems: "center", gap: 14, opacity: Math.min(1, p * 1.3), transform: `translateY(${interpolate(p, [0, 1], [-12, 0])}px)` }}>
    <span style={{ width: 30, height: 1.5, background: col }} />
    <span style={{ fontFamily: MF, fontWeight: 700, fontSize: 25, letterSpacing: 6, color: col }}>{children}</span>
    <span style={{ width: 30, height: 1.5, background: col }} />
  </div>;
};

const Pills: React.FC<{ T: Theme; items: string[]; numbered?: boolean }> = ({ T, items, numbered }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 378 }}>
    <div style={{ display: "flex", justifyContent: "center", gap: 12, flexWrap: "wrap", maxWidth: 980 }}>
      {items.map((b, i) => {
        const p = spring({ frame: f - (12 + i * 8), fps, config: { damping: 13, stiffness: 150 } });
        return <div key={i} style={{ display: "inline-flex", alignItems: "center", gap: 9, fontFamily: MF, fontWeight: 700, fontSize: 30, color: "#fff", background: "rgba(42,27,92,0.82)", borderRadius: 999, padding: "10px 24px", border: `1.5px solid ${T.pinkLt}`, boxShadow: "0 6px 16px rgba(20,8,40,0.34)", opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.4, 1])})` }}>
          {numbered ? <span style={{ display: "inline-flex", width: 30, height: 30, borderRadius: "50%", background: T.magenta, alignItems: "center", justifyContent: "center", fontSize: 18, fontWeight: 800 }}>{i + 1}</span> : null}{b}
        </div>;
      })}
    </div>
  </AbsoluteFill>;
};

const FootageScene: React.FC<{ T: Theme; src: string; grade?: string; dur: number; pills?: string[]; numbered?: boolean }> = ({ T, src, grade, dur, pills, numbered }) => {
  const f = useCurrentFrame();
  const z2 = interpolate(f, [0, dur], [1.05, 1.13]);
  const GR: Record<string, { filt: string; wash: string; blend: any }> = {
    cool: { filt: "brightness(0.8) saturate(0.85) contrast(1.05)", wash: "linear-gradient(180deg, rgba(60,30,100,0.3), rgba(30,12,66,0.4))", blend: "multiply" },
    warm: { filt: "brightness(1.04) saturate(1.0) contrast(1.02)", wash: "linear-gradient(180deg, rgba(150,90,190,0.14), rgba(110,60,150,0.16))", blend: "soft-light" },
    hook: { filt: "brightness(0.99) saturate(0.6) contrast(1.05)", wash: "linear-gradient(180deg, rgba(150,108,196,0.32), rgba(96,63,152,0.42))", blend: "multiply" },
    glow: { filt: "brightness(1.02) saturate(0.9) contrast(1.03)", wash: "linear-gradient(180deg, rgba(150,108,192,0.16), rgba(112,72,160,0.2))", blend: "soft-light" },
  };
  const g = GR[grade ?? "warm"] || GR.warm;
  return <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <AbsoluteFill style={{ transform: `scale(${z2})`, filter: g.filt }}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} muted />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: g.wash, mixBlendMode: g.blend }} />
    {pills ? <Pills T={T} items={pills} numbered={numbered} /> : null}
  </AbsoluteFill>;
};

const ProductScene: React.FC<{ T: Theme; c: any }> = ({ T, c }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 16, stiffness: 80 } });
  const float = Math.sin(f / 27) * 9, sweepX = interpolate(f % 96, [0, 96], [-28, 130]);
  const glow = 0.4 + Math.sin(f / 18) * 0.15;
  const burst = interpolate(f, [0, 9, 30], [0, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ background: T.silk }}>
    <SoftGlow />
    <div style={{ position: "absolute", top: 152, width: "100%", textAlign: "center" }}>
      <Eyebrow T={T} delay={4}>{c.eyebrow}</Eyebrow>
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 76, color: T.navy, lineHeight: 1.04, marginTop: 14 }}>{c.line1}<br /><span style={{ color: T.magenta }}>{c.accentWord}</span>{c.postWord}</div>
      <div style={{ fontFamily: MF, fontWeight: 500, fontSize: 34, color: T.purpleDk, marginTop: 8 }}>{c.sub}</div>
    </div>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 150 }}>
      <div style={{ position: "absolute", width: 600, height: 600, borderRadius: "50%", background: `radial-gradient(circle, rgba(255,250,255,${glow}), rgba(205,179,230,0.4) 52%, transparent 70%)`, transform: `scale(${0.9 + intro * 0.1})` }} />
      <div style={{ position: "absolute", width: 760, height: 760, borderRadius: "50%", opacity: burst * 0.9, mixBlendMode: "screen", filter: "blur(2px)", transform: `scale(${0.55 + burst * 0.75}) rotate(${f * 1.6}deg)`, background: "conic-gradient(from 0deg, transparent 0deg, rgba(255,255,255,0.55) 4deg, transparent 14deg, transparent 56deg, rgba(255,221,244,0.5) 60deg, transparent 70deg, transparent 112deg, rgba(255,255,255,0.55) 116deg, transparent 126deg, transparent 168deg, rgba(255,221,244,0.5) 172deg, transparent 182deg, transparent 236deg, rgba(255,255,255,0.5) 240deg, transparent 250deg, transparent 300deg, rgba(255,221,244,0.5) 304deg, transparent 314deg)" }} />
      <div style={{ position: "absolute", bottom: 300, width: 360, height: 70, borderRadius: "50%", background: "radial-gradient(ellipse at 50% 40%, rgba(94,61,150,0.34), transparent 72%)", filter: "blur(6px)" }} />
      <div style={{ position: "relative", height: "50%", transform: `translateY(${-14 + float}px) rotate(-4deg) scale(${0.8 + intro * 0.2})`, filter: "drop-shadow(0 26px 38px rgba(70,40,110,0.42))" }}>
        <Img src={staticFile(T.product)} style={{ height: "100%" }} />
        <div style={{ position: "absolute", top: 0, left: `${sweepX}%`, width: "28%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.55), transparent)", transform: "skewX(-14deg)", mixBlendMode: "screen" }} />
      </div>
      {[[-205, -150, 0], [195, -70, 8], [-160, 175, 16], [180, 150, 5], [0, -250, 12]].map(([x, y, d], i) => {
        const tw = Math.max(0, Math.sin((f - (d as number)) / 8));
        return <div key={i} style={{ position: "absolute", left: `calc(50% + ${x}px)`, top: `calc(50% + ${y}px)`, width: 11, height: 11, borderRadius: "50%", background: "#fff", opacity: tw * 0.9, boxShadow: "0 0 14px 4px rgba(255,245,255,0.85)", transform: `scale(${0.4 + tw})` }} />;
      })}
    </AbsoluteFill>
  </AbsoluteFill>;
};

const ComparisonScene: React.FC<{ T: Theme; c: any }> = ({ T, c }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const head = spring({ frame: f - 2, fps, config: { damping: 16 } });
  const row = (d: number) => spring({ frame: f - d, fps, config: { damping: 15, stiffness: 110 } });
  return <AbsoluteFill style={{ background: T.silk }}>
    <SoftGlow />
    <div style={{ position: "absolute", top: 158, width: "100%", textAlign: "center", opacity: Math.min(1, head * 1.3), transform: `translateY(${interpolate(head, [0, 1], [-16, 0])}px)` }}>
      <Eyebrow T={T} delay={3}>{c.eyebrow}</Eyebrow>
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 72, color: T.navy, lineHeight: 1.05, marginTop: 12 }}>{c.heading[0]}<br />{c.heading[1]}</div>
    </div>
    <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 18, paddingTop: 130 }}>
      {c.bads.map((b: string[], i: number) => (
        <div key={i} style={{ display: "flex", alignItems: "center", gap: 18, width: 800, background: "rgba(255,253,255,0.8)", borderRadius: 22, padding: "16px 30px", border: "2px solid rgba(214,56,140,0.3)", opacity: Math.min(1, row(12 + i * 8) * 1.3), transform: `translateX(${interpolate(row(12 + i * 8), [0, 1], [-44, 0])}px)` }}>
          <span style={{ flex: "0 0 auto", width: 52, height: 52, borderRadius: "50%", background: "#E8628F", color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 30, fontWeight: 800 }}>✕</span>
          <div style={{ fontFamily: MF, textAlign: "left" }}>
            <span style={{ fontSize: 38, fontWeight: 800, color: T.navy }}>{b[0]}: </span>
            <span style={{ fontSize: 32, fontWeight: 500, color: T.purpleDk }}>{b[1]}</span>
          </div>
        </div>
      ))}
      <div style={{ display: "flex", alignItems: "center", gap: 18, width: 800, background: `linear-gradient(135deg, ${T.purple}, ${T.purpleDk})`, borderRadius: 22, padding: "18px 30px", boxShadow: "0 14px 30px rgba(94,61,150,0.4)", opacity: Math.min(1, row(40) * 1.3), transform: `scale(${interpolate(row(40), [0, 1], [0.84, 1])})` }}>
        <span style={{ flex: "0 0 auto", width: 56, height: 56, borderRadius: "50%", background: "#fff", color: T.purpleDk, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 32, fontWeight: 900 }}>✓</span>
        <div style={{ fontFamily: MF, textAlign: "left", color: "#fff" }}>
          <span style={{ fontSize: 40, fontWeight: 900 }}>{c.goodName}: </span>
          <span style={{ fontSize: 33, fontWeight: 600 }}>{c.goodDesc}</span>
        </div>
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const MacroSub: React.FC<{ T: Theme; src: string; name: string; benefit: string; dur: number }> = ({ T, src, name, benefit, dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const z2 = interpolate(f, [0, dur], [1.06, 1.14]);
  const o = interpolate(f, [0, 8, dur - 10, dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lab = spring({ frame: f - 6, fps, config: { damping: 16, stiffness: 110 } });
  return <AbsoluteFill style={{ opacity: o }}>
    <AbsoluteFill style={{ transform: `scale(${z2})`, filter: "saturate(1.0) contrast(1.04) brightness(0.96)" }}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} muted />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(20,8,40,0.74), transparent 40%)" }} />
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 188 }}>
      <div style={{ textAlign: "center", fontFamily: MF, opacity: Math.min(1, lab * 1.3), transform: `translateY(${interpolate(lab, [0, 1], [18, 0])}px)` }}>
        <div style={{ fontSize: 24, fontWeight: 600, letterSpacing: 6, color: T.pinkLt }}>THÀNH PHẦN</div>
        <div style={{ fontSize: 60, fontWeight: 800, color: "#fff", marginTop: 6, textShadow: "0 3px 16px rgba(0,0,0,0.6)" }}>{name}</div>
        <div style={{ fontSize: 32, fontWeight: 500, color: "rgba(255,255,255,0.92)", marginTop: 4 }}>{benefit}</div>
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};
const IngredientMontage: React.FC<{ T: Theme; c: any }> = ({ T, c }) => {
  const f = useCurrentFrame();
  const items = c.items as { src: string; name: string; benefit: string }[];
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      {items.map((it, i) => (
        <Sequence key={i} from={i * 66} durationInFrames={74}><MacroSub T={T} src={it.src} name={it.name} benefit={it.benefit} dur={74} /></Sequence>
      ))}
      <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center" }}>
        <div style={{ fontFamily: MF, fontWeight: 800, fontSize: 40, color: "#fff", letterSpacing: 1, textShadow: "0 3px 14px rgba(0,0,0,0.7)", opacity: interpolate(f, [4, 18], [0, 1], { extrapolateRight: "clamp" }) }}>{c.header}</div>
      </div>
    </AbsoluteFill>
  );
};

const ComboScene: React.FC<{ T: Theme; c: any; dur: number }> = ({ T, c, dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const head = spring({ frame: f - 2, fps, config: { damping: 16 } });
  const heroIn = spring({ frame: f - 6, fps, config: { damping: 16, stiffness: 120 } });
  const arrowIn = spring({ frame: f - 26, fps, config: { damping: 13, stiffness: 140 } });
  const card2In = spring({ frame: f - 32, fps, config: { damping: 15, stiffness: 110 } });
  const pillIn = spring({ frame: f - 46, fps, config: { damping: 13, stiffness: 140 } });
  const kb = interpolate(f, [0, dur], [1.0, 1.03]);
  const tubes = (n: number, h: number) => Array.from({ length: n }).map((_, i) => (
    <Img key={i} src={staticFile(T.product)} style={{ height: h, marginLeft: i ? -h * 0.14 : 0, filter: "drop-shadow(0 10px 18px rgba(70,40,110,0.3))", zIndex: n - i }} />
  ));
  return <AbsoluteFill style={{ background: T.silk }}>
    <SoftGlow />
    <AbsoluteFill style={{ transform: `scale(${kb})` }}>
      <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center", opacity: Math.min(1, head * 1.3), transform: `translateY(${interpolate(head, [0, 1], [-14, 0])}px)` }}>
        <Eyebrow T={T} delay={3}>{c.eyebrow}</Eyebrow>
        <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 60, color: T.navy, lineHeight: 1.12, marginTop: 12 }}>{c.head1}<br /><span style={{ color: T.magenta }}>{c.head2}</span></div>
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 92 }}>
        <div style={{ display: "flex", alignItems: "flex-end", gap: 4 }}>
          <div style={{ position: "relative", display: "flex", flexDirection: "column", alignItems: "center", opacity: Math.min(1, heroIn * 1.3), transform: `translateY(${interpolate(heroIn, [0, 1], [28, 0])}px) scale(${interpolate(heroIn, [0, 1], [0.85, 1])})` }}>
            <div style={{ position: "absolute", top: 30, width: 470, height: 470, borderRadius: "50%", background: `radial-gradient(circle, ${T.pinkLt}, transparent 66%)`, filter: "blur(34px)", opacity: 0.5 }} />
            <div style={{ position: "relative" }}>
              <div style={{ position: "absolute", top: -18, left: "50%", transform: "translateX(-50%)", zIndex: 6, background: T.magenta, color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 22, borderRadius: 999, padding: "8px 26px", whiteSpace: "nowrap", boxShadow: "0 8px 18px rgba(150,30,90,0.42)" }}>{c.hero.badge}</div>
              <div style={{ background: "rgba(255,253,255,0.95)", borderRadius: 26, padding: "46px 34px 24px", border: `3px solid ${T.magenta}`, boxShadow: "0 18px 42px rgba(70,40,110,0.3)", display: "flex", justifyContent: "center", alignItems: "flex-end" }}>{tubes(c.hero.count, c.hero.h)}</div>
            </div>
            <div style={{ marginTop: 16, fontFamily: MF, fontWeight: 700, fontSize: 27, color: T.purpleDk }}>{c.hero.caption}</div>
          </div>
          <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 54, color: T.magenta, margin: "0 2px 130px", opacity: Math.min(1, arrowIn * 1.3), transform: `translateX(${Math.sin(f / 7) * 6}px) scale(${Math.max(0, arrowIn)})` }}>→</div>
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", marginBottom: 40, opacity: Math.min(1, card2In * 1.3), transform: `translateY(${interpolate(card2In, [0, 1], [28, 0])}px) scale(${interpolate(card2In, [0, 1], [0.85, 1])})` }}>
            <div style={{ position: "relative" }}>
              <div style={{ position: "absolute", top: -16, left: "50%", transform: "translateX(-50%)", zIndex: 6, background: `linear-gradient(135deg, ${T.purple}, ${T.purpleDk})`, color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 19, borderRadius: 999, padding: "7px 20px", whiteSpace: "nowrap" }}>{c.second.badge}</div>
              <div style={{ background: "rgba(255,253,255,0.95)", borderRadius: 22, padding: "36px 24px 18px", border: `2px solid ${T.purpleDk}`, boxShadow: "0 10px 24px rgba(70,40,110,0.22)", display: "flex", justifyContent: "center", alignItems: "flex-end" }}>{tubes(c.second.count, c.second.h)}</div>
            </div>
            <div style={{ marginTop: 16, fontFamily: MF, fontWeight: 800, fontSize: 23, color: "#fff", background: T.magenta, borderRadius: 999, padding: "7px 22px", boxShadow: "0 8px 18px rgba(150,30,90,0.4)" }}>{c.second.caption}</div>
          </div>
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", bottom: 158, width: "100%", display: "flex", justifyContent: "center", opacity: Math.min(1, pillIn * 1.3), transform: `scale(${interpolate(pillIn, [0, 1], [0.6, 1])})` }}>
        <div style={{ fontFamily: MF, fontWeight: 700, fontSize: 28, color: T.navy, background: "rgba(255,253,255,0.95)", borderRadius: 999, padding: "11px 30px", border: `1.5px solid ${T.purpleLt}`, boxShadow: "0 6px 16px rgba(70,40,110,0.16)" }}>{c.footer}</div>
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const CTAScene: React.FC<{ T: Theme; c: any }> = ({ T, c }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 16, stiffness: 80 } });
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const pulse = 1 + Math.sin(f / 9) * 0.032, btnGlow = 0.4 + Math.sin(f / 10) * 0.2, float = Math.sin(f / 27) * 8;
  return <AbsoluteFill style={{ background: T.silk }}>
    <SoftGlow />
    <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center" }}>
      <Eyebrow T={T} delay={2}>{c.eyebrow}</Eyebrow>
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 66, color: T.navy, lineHeight: 1.16, marginTop: 12 }}>{c.line1}<br /><span style={{ color: T.magenta }}>{c.line2}</span></div>
    </div>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 92 }}>
      <div style={{ position: "absolute", bottom: 254, width: 320, height: 60, borderRadius: "50%", background: "radial-gradient(ellipse at 50% 40%, rgba(94,61,150,0.32), transparent 72%)", filter: "blur(5px)" }} />
      <Img src={staticFile(T.product)} style={{ height: "42%", transform: `translateY(${float}px) rotate(-4deg) scale(${0.82 + intro * 0.18})`, opacity: intro, filter: "drop-shadow(0 22px 32px rgba(70,40,110,0.4))" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 216 }}>
      <div style={{ marginBottom: 16, display: "inline-flex", alignItems: "center", gap: 10, fontFamily: MF, fontWeight: 800, fontSize: 27, color: "#fff", background: "linear-gradient(135deg, #E0479B, #B12A72)", borderRadius: 999, padding: "8px 24px", boxShadow: "0 8px 18px rgba(180,40,110,0.4)", transform: `scale(${1 + Math.sin(f / 7) * 0.04})`, opacity: tIn(5) }}>{c.urgency}</div>
      <div style={{ position: "relative", transform: `scale(${pulse})`, opacity: tIn(10) }}>
        <div style={{ position: "absolute", inset: -14, borderRadius: 999, background: `radial-gradient(circle, ${T.pinkLt}, transparent 70%)`, filter: "blur(24px)", opacity: 0.5 + btnGlow }} />
        <div style={{ position: "relative", overflow: "hidden", background: `linear-gradient(135deg, ${T.magenta}, #B12A72)`, color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 52, padding: "23px 64px", borderRadius: 999, boxShadow: "0 18px 38px rgba(150,30,90,0.5)", border: "2.5px solid #fff" }}>
          <span style={{ position: "relative", zIndex: 2 }}>{c.button} <span style={{ display: "inline-block", transform: `translateX(${Math.sin(f / 7) * 7}px)` }}>→</span></span>
          <div style={{ position: "absolute", top: 0, left: `${interpolate(f % 78, [0, 78], [-45, 135])}%`, width: "34%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.5), transparent)", transform: "skewX(-16deg)" }} />
        </div>
      </div>
      <div style={{ marginTop: 24, display: "flex", gap: 11 }}>
        {c.pills.map((t: string, i: number) => {
          const p = spring({ frame: f - (22 + i * 7), fps, config: { damping: 13, stiffness: 140 } });
          return <div key={i} style={{ fontFamily: MF, fontWeight: 700, fontSize: 28, color: T.navy, background: "rgba(255,253,255,0.95)", borderRadius: 999, padding: "9px 24px", border: `1.5px solid ${T.purpleLt}`, boxShadow: "0 5px 12px rgba(70,40,110,0.15)", opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.5, 1])})` }}>{t}</div>;
        })}
      </div>
      <div style={{ marginTop: 14, fontFamily: MF, fontWeight: 700, fontSize: 25, color: T.navy, opacity: tIn(36) }}>Shop <span style={{ color: T.magenta }}>{c.shop}</span> · {c.stats}</div>
      <div style={{ marginTop: 7, fontFamily: MF, fontWeight: 700, fontSize: 24, color: T.navy, opacity: tIn(42) }}>{c.follow}</div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const Flash: React.FC<{ peak?: number }> = ({ peak = 0.34 }) => {
  const f = useCurrentFrame();
  const op = interpolate(f, [0, 2, 8], [0, peak, 0], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ background: "#fff", opacity: op, pointerEvents: "none", mixBlendMode: "screen" }} />;
};

const KaraokeOverlay: React.FC<{ chunks: { t: string; s: number; e: number }[]; kw: RegExp; T: Theme }> = ({ chunks, kw, T }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const a = chunks.find((c) => f >= c.s && f < c.e);
  if (!a) return null;
  const p = spring({ frame: f - a.s, fps, config: { damping: 12, stiffness: 220, mass: 0.5 } });
  const scale = interpolate(p, [0, 1], [0.66, 1]);
  const rise = interpolate(p, [0, 1], [16, 0]);
  const hot = kw.test(a.t);
  return <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 232, pointerEvents: "none" }}>
    <div style={{ transform: `translateY(${rise}px) scale(${scale})`, fontFamily: MF, fontWeight: 900, fontSize: 80, letterSpacing: 1, textAlign: "center", lineHeight: 1.02, color: hot ? "#FF2E92" : "#fff", WebkitTextStroke: "1.5px rgba(24,10,44,0.9)", textShadow: "0 4px 16px rgba(12,4,30,0.9), 0 2px 4px rgba(12,4,30,0.95)", maxWidth: 940, padding: "0 40px" }}>{a.t}</div>
  </AbsoluteFill>;
};

const GradeOverlay: React.FC = () => {
  const f = useCurrentFrame();
  const gx = (f * 7) % 160, gy = (f * 13) % 160;
  return <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 68% at 50% 42%, transparent 46%, rgba(28,12,46,0.4))" }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(40,20,70,0.05), rgba(20,8,40,0.13))", mixBlendMode: "multiply" }} />
    <AbsoluteFill style={{ opacity: 0.05, mixBlendMode: "overlay", backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")`, backgroundPosition: `${gx}px ${gy}px` }} />
  </AbsoluteFill>;
};

const ShotView: React.FC<{ T: Theme; shot: any }> = ({ T, shot }) => {
  switch (shot.kind) {
    case "footage": return <FootageScene T={T} src={shot.src} grade={shot.grade} dur={shot.dur} pills={shot.pills} numbered={shot.numbered} />;
    case "product": return <ProductScene T={T} c={shot.content} />;
    case "compare": return <ComparisonScene T={T} c={shot.content} />;
    case "ingredients": return <IngredientMontage T={T} c={shot.content} />;
    case "combo": return <ComboScene T={T} c={shot.content} dur={shot.dur} />;
    default: return <CTAScene T={T} c={shot.content} />;
  }
};

// ───────────────────────────── COMPOSITION ─────────────────────────────
export const calculateCommercialMetadata: CalculateMetadataFunction<CommercialFilmProps> = async ({ props }) => {
  const shots = props.shots ?? [];
  const fps = props.fps ?? 30;
  const [w, h] = props.size ?? [1080, 1920];
  if (!shots.length) return { durationInFrames: 30 * fps, fps, width: w, height: h };
  const sumDur = shots.reduce((a, s) => a + s.dur, 0);
  const sumTd = shots.slice(0, -1).reduce((a, s) => a + (s.td ?? 12), 0);  // TransitionSeries overlaps td frames per transition
  return { durationInFrames: sumDur - sumTd, fps, width: w, height: h };
};

export const CommercialFilm: React.FC<CommercialFilmProps> = (props) => {
  const { durationInFrames: D } = useVideoConfig();
  const T = props.theme;
  const a = props.audio;
  const kw = new RegExp(a.karaokeKeywords ?? "LÔNG|SẠCH|BƯỚC|MỊN|MÀNG|TỎA|SÁNG|ĐAU|RÁT", "");
  // bgm envelope tự co theo độ dài + cú "drop" tại CTA (cut cuối) — generic cho mọi ShotPlan
  const _cuts = a.cuts ?? [];
  const drop = _cuts.length ? _cuts[_cuts.length - 1] : Math.max(60, D - 60);
  const bgmKeys = [0, 40, Math.max(41, drop - 30), Math.max(42, drop - 4), drop + 12, Math.max(drop + 13, D - 44), D - 1];
  const bgmVals = [0, 0.1, 0.12, 0.045, 0.15, 0.13, 0];
  const children: React.ReactNode[] = [];
  props.shots.forEach((s, i) => {
    children.push(<TransitionSeries.Sequence key={`s${i}`} durationInFrames={s.dur}><ShotView T={T} shot={s} /></TransitionSeries.Sequence>);
    if (i < props.shots.length - 1) children.push(<TransitionSeries.Transition key={`t${i}`} presentation={transFor(s.trans)} timing={linearTiming({ durationInFrames: s.td ?? 12 })} />);
  });
  return (
    <AbsoluteFill style={{ backgroundColor: T.lav }}>
      {a.bgm ? <Audio src={staticFile(a.bgm)} volume={(f) => interpolate(f, bgmKeys, bgmVals, { extrapolateLeft: "clamp", extrapolateRight: "clamp" }) * (a.bgmVol ?? 1)} /> : null}
      {a.narrationLines.map((n, i) => <Sequence key={`v${i}`} from={n.at}><Audio src={staticFile(n.src)} /></Sequence>)}
      {(a.cuts ?? []).map((c, i) => <Sequence key={`w${i}`} from={c - 4} durationInFrames={24}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.13} /><Audio src={staticFile("sfx/impact.wav")} volume={0.18} /></Sequence>)}
      {(a.sfx ?? []).map((x, i) => <Sequence key={`x${i}`} from={x.at} durationInFrames={x.dur}><Audio src={staticFile(x.file)} volume={x.vol} /></Sequence>)}
      <TransitionSeries>{children}</TransitionSeries>
      <GradeOverlay />
      {(a.flashes ?? []).map((c, i) => <Sequence key={`fl${i}`} from={c} durationInFrames={9}><Flash peak={0.32} /></Sequence>)}
      {a.karaoke ? <KaraokeOverlay chunks={a.karaoke} kw={kw} T={T} /> : null}
      <Logo T={T} />
    </AbsoluteFill>
  );
};
