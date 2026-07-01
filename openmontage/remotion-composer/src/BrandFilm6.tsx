import {
  AbsoluteFill, Img, OffthreadVideo, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring,
} from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily: BVP } = loadFont("normal", { weights: ["500", "600", "700", "800", "900"], subsets: ["latin", "vietnamese"] });

// BRAND FILM 6 — Serum Ốc Sên Nga Beauty Visage, theme honey/gold, mood phục hồi dịu nhẹ
const ORANGE = "#DCA033";
const ORANGE_DEEP = "#9A6418";
const CREAM = "#FFF8EE";
const PEACH = "#F2DCB4";
const DARK = "#3D2E15";
const AQUA = "#2FA8C4";
const LEAF = "#7CA84A";

const kb = (index: number, f: number, dur: number): React.CSSProperties => {
  const p = interpolate(f, [0, dur], [0, 1], { extrapolateRight: "clamp" });
  const zoomIn = index % 3 !== 0;
  const scale = zoomIn ? interpolate(p, [0, 1], [1.05, 1.2]) : interpolate(p, [0, 1], [1.2, 1.05]);
  const dir = index % 2 === 0 ? 1 : -1;
  const tx = dir * interpolate(p, [0, 1], [0, 38]);
  const ty = (index % 4 < 2 ? -1 : 1) * interpolate(p, [0, 1], [0, 26]);
  return { transform: `scale(${scale}) translate(${tx}px, ${ty}px)` };
};

const Sweep: React.FC<{ from?: number }> = ({ from = 12 }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [from, from + 38], [-170, 175], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 0, left: `${x}%`, width: "42%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.18), transparent)", transform: "skewX(-12deg)" }} />
    </AbsoluteFill>
  );
};

// hạt dưỡng chất bay lên
const Bubbles: React.FC<{ n?: number; tint?: string }> = ({ n = 22, tint = "rgba(230,190,110,0.55)" }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      {Array.from({ length: n }).map((_, i) => {
        const seed = (i * 137.5) % 100;
        const size = 7 + (i % 6) * 8;
        const speed = 0.18 + (i % 5) * 0.07;
        const y = 108 - (((f * speed) + seed * 1.3) % 122);
        const sway = Math.sin(f / 38 + i) * 3.2;
        return <div key={i} style={{ position: "absolute", left: `${seed + sway}%`, top: `${y}%`, width: size, height: size, borderRadius: "50%", background: tint, filter: "blur(1px)", opacity: 0.25 + (i % 3) * 0.18 }} />;
      })}
    </AbsoluteFill>
  );
};

const Bokeh: React.FC = () => {
  const f = useCurrentFrame();
  const dots = [[18, 24, 220], [82, 18, 160], [70, 78, 260], [24, 82, 180], [50, 40, 130]];
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      {dots.map((d, i) => (
        <div key={i} style={{ position: "absolute", left: `${d[0] + Math.sin(f / 60 + i) * 1.6}%`, top: `${d[1] + Math.cos(f / 70 + i) * 1.6}%`, width: d[2], height: d[2], borderRadius: "50%", background: `radial-gradient(circle, rgba(235,200,120,${0.18 - i * 0.02}), transparent 70%)`, transform: "translate(-50%,-50%)" }} />
      ))}
    </AbsoluteFill>
  );
};

const Rays: React.FC<{ op?: number }> = ({ op = 0.42 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden", mixBlendMode: "screen", opacity: op }}>
      <div style={{ position: "absolute", top: "-30%", left: "-30%", width: "160%", height: "160%", transform: `rotate(${f * 0.25}deg)`, background: "conic-gradient(from 0deg, transparent 0deg, rgba(245,215,140,0.16) 7deg, transparent 15deg, transparent 42deg, rgba(245,215,140,0.13) 49deg, transparent 57deg, transparent 92deg, rgba(245,215,140,0.11) 99deg, transparent 107deg, transparent 140deg, rgba(245,215,140,0.13) 147deg, transparent 155deg)" }} />
    </AbsoluteFill>
  );
};

const Dew: React.FC<{ n?: number }> = ({ n = 12 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {Array.from({ length: n }).map((_, i) => {
        const x = (i * 91.7) % 100, y = (i * 53.3) % 100;
        const tw = (Math.sin(f / 11 + i * 1.4) + 1) / 2;
        const s = 9 + (i % 3) * 7;
        return <div key={i} style={{ position: "absolute", left: `${x}%`, top: `${y}%`, width: s, height: s, borderRadius: "50%", background: "radial-gradient(circle, #fff 0%, rgba(245,220,160,0.7) 32%, transparent 62%)", opacity: tw * 0.9 }} />;
      })}
    </AbsoluteFill>
  );
};

const Ring: React.FC<{ size: number; dir?: number; color?: string }> = ({ size, dir = 1, color = "rgba(220,160,51,0.38)" }) => {
  const f = useCurrentFrame();
  return <div style={{ position: "absolute", width: size, height: size, borderRadius: "50%", border: `3px dashed ${color}`, transform: `rotate(${f * dir * 0.5}deg)` }} />;
};

const HERO_BG = `radial-gradient(125% 105% at 50% 26%, #F6E3BE 0%, #E6BC7C 52%, #D2974A 100%)`;

const KCap: React.FC<{ text: string; emph?: string[]; bottom?: number }> = ({ text, emph = [], bottom = 160 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.split(" ").map((w) => w.replace(/_/g, String.fromCharCode(160)));
  const clean = (w: string) => w.toUpperCase().replace(/[?!,.·—]/g, "");
  return (
    <>
      <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(40,26,8,0.72), transparent 32%)" }} />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: bottom }}>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "baseline", gap: "30px 16px", maxWidth: 940, padding: "0 50px", fontFamily: BVP, textShadow: "0 2px 14px rgba(0,0,0,0.65)" }}>
          {words.map((w, i) => {
            const s = spring({ frame: f - 4 - i * 3, fps, config: { damping: 18, stiffness: 140 } });
            const em = emph.some((e) => clean(w).includes(e.toUpperCase()));
            return (
              <span key={i} style={{ display: "inline-block", opacity: Math.min(1, s * 1.4), transform: `translateY(${interpolate(s, [0, 1], [28, 0])}px) scale(${interpolate(s, [0, 1], [0.55, 1])})`, color: em ? "#FFDE9A" : "#fff", fontWeight: em ? 800 : 700, fontSize: em ? 72 : 58 }}>
                {w}
              </span>
            );
          })}
        </div>
      </AbsoluteFill>
    </>
  );
};

const HumanShot: React.FC<{ src: string; cap: string; emph?: string[]; tone: string; dur: number; index: number }> = ({ src, cap, emph, tone, dur, index }) => {
  const filt = tone === "dark" ? "brightness(0.72) saturate(0.9) contrast(1.06)" : tone === "warm" ? "brightness(1.1) saturate(1.12) contrast(1.0)" : "brightness(1.0) saturate(0.96) contrast(1.04)";
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ ...kb(index, useCurrentFrame(), dur), filter: filt }}>
        <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      {tone === "dark" ? <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(40,26,6,0.42), rgba(40,26,6,0.16) 45%, rgba(40,26,6,0.5))" }} /> : null}
      {tone === "warm" ? <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 40%, rgba(235,190,100,0.18), transparent 55%)" }} /> : null}
      <KCap text={cap} emph={emph} />
    </AbsoluteFill>
  );
};

// HERO — chai ốc sên honey + burst + ring + hạt + light sweep
const ProductHero: React.FC<{ cap?: string; emph?: string[]; dur: number }> = ({ cap, emph }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 16, stiffness: 90 } });
  const glow = 0.55 + Math.sin(f / 16) * 0.2;
  const sweepX = interpolate(f % 90, [0, 90], [-30, 130]);
  return (
    <AbsoluteFill style={{ background: HERO_BG }}>
      <Rays />
      <Bokeh />
      <Bubbles n={20} />
      <div style={{ position: "absolute", top: 148, left: 0, width: "100%", textAlign: "center", fontFamily: BVP }}>
        <div style={{ fontSize: 52, fontWeight: 800, color: DARK }}>Beauty <span style={{ fontStyle: "italic", fontWeight: 600 }}>Visage</span></div>
        <div style={{ fontSize: 28, fontWeight: 700, letterSpacing: 6, color: ORANGE_DEEP, marginTop: 4 }}>MUCIN ỐC SÊN · NHẬP KHẨU NGA</div>
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ position: "absolute", width: 780, height: 780, borderRadius: "50%", background: `radial-gradient(circle, rgba(255,255,255,${glow}), rgba(245,215,130,0.5) 50%, transparent 70%)`, transform: `scale(${0.9 + intro * 0.1})` }} />
        <Ring size={620} dir={1} />
        <Ring size={520} dir={-1} color="rgba(255,255,255,0.45)" />
        <div style={{ position: "relative", height: "62%", transform: `translateY(${-26 + Math.sin(f / 26) * 9}px) rotate(${Math.sin(f / 50) * 1.4}deg) scale(${0.7 + intro * 0.32})`, filter: "drop-shadow(0 34px 46px rgba(150,100,20,0.42))" }}>
          <Img src={staticFile("cut_snail.png")} style={{ height: "100%" }} />
          <div style={{ position: "absolute", top: 0, left: `${sweepX}%`, width: "26%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.5), transparent)", transform: "skewX(-14deg)", mixBlendMode: "screen" }} />
        </div>
      </AbsoluteFill>
      <Dew n={12} />
      {cap ? <KCap text={cap} emph={emph} /> : null}
    </AbsoluteFill>
  );
};

const IngRow: React.FC<{ color: string; code: string; name: string; benefit: string; delay: number }> = ({ color, code, name, benefit, delay }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - delay, fps, config: { damping: 14, stiffness: 120 } });
  return (
    <div style={{ display: "flex", alignItems: "center", gap: 28, width: 858, background: "rgba(255,255,255,0.76)", borderRadius: 30, padding: "22px 38px", boxShadow: "0 14px 30px rgba(150,100,20,0.14)", border: `2px solid ${PEACH}`, opacity: Math.min(1, p * 1.3), transform: `translateX(${interpolate(p, [0, 1], [-54, 0])}px)` }}>
      <div style={{ flex: "0 0 auto", width: 132, height: 132, borderRadius: "50%", background: `radial-gradient(circle at 38% 32%, #ffffffcc, ${color})`, boxShadow: `0 12px 26px ${color}77, inset 0 -8px 18px rgba(0,0,0,0.16)`, display: "flex", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: BVP, fontWeight: 900, fontSize: 42, border: "4px solid #fff" }}>{code}</div>
      <div style={{ textAlign: "left", fontFamily: BVP }}>
        <div style={{ fontSize: 46, fontWeight: 800, color: DARK, lineHeight: 1.1 }}>{name}</div>
        <div style={{ fontSize: 34, fontWeight: 600, color: ORANGE_DEEP, lineHeight: 1.2, marginTop: 2 }}>{benefit}</div>
      </div>
    </div>
  );
};

const IngredientOrbs: React.FC<{ tex?: string; dur: number; index: number }> = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 3, fps, config: { damping: 13, stiffness: 130 } });
  return (
    <AbsoluteFill style={{ background: "radial-gradient(125% 105% at 50% 24%, #F4E0BA 0%, #E7BA76 52%, #D2944A 100%)" }}>
      <Rays op={0.26} />
      <Bokeh />
      <Bubbles n={18} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 92% 82% at 50% 46%, transparent 36%, rgba(90,50,10,0.3))", pointerEvents: "none" }} />
      <div style={{ position: "absolute", top: 176, width: "100%", textAlign: "center", fontFamily: BVP, color: DARK, opacity: Math.min(1, pop * 1.3), transform: `scale(${interpolate(pop, [0, 1], [0.72, 1])})` }}>
        <div style={{ fontSize: 30, fontWeight: 700, letterSpacing: 5, color: ORANGE_DEEP }}>CÔNG THỨC PHỤC HỒI</div>
        <div style={{ fontSize: 88, fontWeight: 800, lineHeight: 1.06, marginTop: 4 }}>DƯỠNG CHẤT VÀNG</div>
      </div>
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 26, paddingTop: 150 }}>
        <IngRow color={ORANGE} code="OS" name="Tinh chất Ốc Sên" benefit="Phục hồi, làm dịu" delay={16} />
        <IngRow color={AQUA} code="PEP" name="Peptides" benefit="Săn chắc, mịn da" delay={34} />
        <IngRow color={LEAF} code="TN" name="Dưỡng chất thiên nhiên" benefit="Bưởi · Hoa cam · Macadamia" delay={52} />
      </AbsoluteFill>
      <Dew n={10} />
    </AbsoluteFill>
  );
};

const Check: React.FC = () => (
  <span style={{ display: "inline-flex", width: 38, height: 38, borderRadius: "50%", background: ORANGE, color: "#fff", alignItems: "center", justifyContent: "center", fontWeight: 800, fontSize: 22, marginRight: 14, flex: "0 0 auto", boxShadow: "0 4px 10px rgba(150,100,20,0.35)" }}>✓</span>
);

const Seal: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - 16, fps, config: { damping: 9, stiffness: 120 } });
  return (
    <div style={{ position: "absolute", top: 470, right: 30, width: 232, height: 232, transform: `rotate(${-10 + Math.sin(f / 22) * 4}deg) scale(${Math.max(0, p)})`, zIndex: 6 }}>
      <div style={{ position: "absolute", inset: 0, borderRadius: "50%", border: `5px dashed ${ORANGE_DEEP}`, transform: `rotate(${f * 0.6}deg)` }} />
      <div style={{ position: "absolute", inset: 14, borderRadius: "50%", background: `linear-gradient(140deg, ${ORANGE}, ${ORANGE_DEEP})`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: BVP, boxShadow: "0 14px 30px rgba(150,100,20,0.55)", border: "4px solid #fff" }}>
        <div style={{ fontSize: 23, fontWeight: 700, letterSpacing: 1 }}>CHÍNH HÃNG</div>
        <div style={{ fontSize: 60, fontWeight: 900, lineHeight: 0.9 }}>100%</div>
        <div style={{ fontSize: 35, fontWeight: 800, letterSpacing: 3 }}>NGA</div>
      </div>
    </div>
  );
};

const Trust: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = spring({ frame: f - 2, fps, config: { damping: 200 } });
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const sweepX = interpolate(f % 100, [0, 100], [-30, 130]);
  const items = ["Nhập khẩu Nga — Fito Cosmetic", "Chính hãng · tem phụ tiếng Việt", "Đổi trả 15 ngày · Freeship"];
  return (
    <AbsoluteFill style={{ background: HERO_BG }}>
      <Rays />
      <Bokeh />
      <Bubbles n={16} />
      <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center", fontFamily: BVP, color: DARK }}>
        <div style={{ fontSize: 34, fontWeight: 700, letterSpacing: 5, color: ORANGE_DEEP }}>AN TÂM MUA SẮM</div>
        <div style={{ fontSize: 86, fontWeight: 900, marginTop: 6 }}>CHÍNH HÃNG NGA</div>
      </div>
      <div style={{ position: "absolute", top: 300, width: "100%", display: "flex", justifyContent: "center", zIndex: 5, opacity: spring({ frame: f - 10, fps, config: { damping: 200 } }) }}>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 8, background: "#fff", borderRadius: 30, padding: "16px 40px", boxShadow: "0 12px 26px rgba(150,100,20,0.18)", border: `2px solid ${PEACH}`, fontFamily: BVP }}>
          <div style={{ color: DARK, fontWeight: 800, fontSize: 36 }}>Shop <span style={{ color: ORANGE_DEEP }}>Ceres Việt Nam</span></div>
          <div style={{ display: "inline-flex", gap: 22 }}>
            <span style={{ color: DARK, fontWeight: 700, fontSize: 28 }}><b style={{ color: ORANGE_DEEP }}>5 năm</b> uy tín</span>
            <span style={{ color: DARK, fontWeight: 700, fontSize: 28 }}><b style={{ color: ORANGE_DEEP }}>77.8k</b> đánh giá</span>
            <span style={{ color: DARK, fontWeight: 700, fontSize: 28 }}><b style={{ color: ORANGE_DEEP }}>133.5k</b> theo dõi</span>
          </div>
        </div>
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 80 }}>
        <div style={{ position: "absolute", width: 660, height: 660, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,255,255,0.85), transparent 70%)" }} />
        <Ring size={600} dir={-1} color="rgba(220,160,51,0.3)" />
        <div style={{ position: "relative", width: "56%", transform: `translateY(${Math.sin(f / 30) * 7}px) scale(${interpolate(o, [0, 1], [0.9, 1])})`, opacity: o, filter: "drop-shadow(0 30px 42px rgba(150,100,20,0.34))" }}>
          <Img src={staticFile("cut_snail_full.png")} style={{ width: "100%" }} />
          <div style={{ position: "absolute", top: 0, left: `${sweepX}%`, width: "24%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.45), transparent)", transform: "skewX(-14deg)", mixBlendMode: "screen" }} />
        </div>
      </AbsoluteFill>
      <Seal />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 152 }}>
        <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 14 }}>
          {items.map((b, i) => (
            <div key={i} style={{ display: "inline-flex", alignItems: "center", opacity: tIn(14 + i * 8), transform: `translateX(${interpolate(tIn(14 + i * 8), [0, 1], [-30, 0])}px)`, color: DARK, fontFamily: BVP, fontSize: 38, fontWeight: 700, background: "rgba(255,255,255,0.95)", borderRadius: 999, padding: "12px 30px 12px 14px", boxShadow: "0 6px 16px rgba(150,100,20,0.15)" }}>
              <Check />{b}
            </div>
          ))}
        </div>
      </AbsoluteFill>
      <Dew n={12} />
    </AbsoluteFill>
  );
};

const CTA: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 4, fps, config: { damping: 14, stiffness: 110 } });
  const pulse = 1 + Math.sin(f / 8) * 0.035;
  const btnGlow = 0.4 + Math.sin(f / 9) * 0.25;
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  return (
    <AbsoluteFill style={{ background: HERO_BG }}>
      <Rays />
      <Bokeh />
      <Bubbles n={22} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <Ring size={420} dir={1} />
        <Img src={staticFile("cut_snail.png")} style={{ position: "absolute", top: 132, height: "34%", opacity: tIn(6), transform: `translateY(${Math.sin(f / 26) * 7}px)`, filter: "drop-shadow(0 22px 30px rgba(150,100,20,0.34))" }} />
        <div style={{ transform: `scale(${pop})`, textAlign: "center", color: DARK, fontFamily: BVP, marginTop: 250 }}>
          <div style={{ fontSize: 40, fontWeight: 700, color: DARK, opacity: tIn(2), marginBottom: 10 }}>Da khô, yếu, sau mụn?</div>
          <div style={{ fontSize: 76, fontWeight: 800, lineHeight: 1.32, color: ORANGE_DEEP }}>PHỤC HỒI DỊU NHẸ<br />DA KHOẺ ĐẸP MỖI NGÀY</div>
          <div style={{ position: "relative", display: "inline-block", marginTop: 30 }}>
            <div style={{ position: "absolute", inset: -10, borderRadius: 999, background: ORANGE, filter: `blur(22px)`, opacity: btnGlow }} />
            <div style={{ position: "relative", transform: `scale(${pulse})`, background: ORANGE, color: "#fff", fontFamily: BVP, fontWeight: 800, fontSize: 54, padding: "22px 56px", borderRadius: 999, display: "inline-block", boxShadow: "0 14px 34px rgba(150,100,20,0.45)" }}>
              Đặt mua ngay →
            </div>
          </div>
          <div style={{ fontSize: 38, fontWeight: 600, marginTop: 30, color: DARK, opacity: tIn(24) }}>
            <span style={{ whiteSpace: "nowrap" }}>Chính hãng Nga</span> · <span style={{ whiteSpace: "nowrap" }}>Freeship</span> · <span style={{ whiteSpace: "nowrap" }}>Đổi trả 15 ngày</span>
          </div>
          <div style={{ fontSize: 34, fontWeight: 700, letterSpacing: 3, marginTop: 16, color: ORANGE_DEEP, opacity: tIn(30) }}>Beauty Visage · 30ml</div>
        </div>
      </AbsoluteFill>
      <Dew n={14} />
    </AbsoluteFill>
  );
};

// COMBO — bản ảnh (snail_cb2 + cb3) + lí do mua
const ComboCard: React.FC<{ src: string; reason: string; delay: number }> = ({ src, reason, delay }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - delay, fps, config: { damping: 13, stiffness: 120 } });
  return (
    <div style={{ flex: 1, display: "flex", flexDirection: "column", alignItems: "center", opacity: Math.min(1, p * 1.3), transform: `translateY(${interpolate(p, [0, 1], [46, 0])}px) scale(${interpolate(p, [0, 1], [0.62, 1])})` }}>
      <div style={{ background: "#fff", borderRadius: 28, padding: 10, boxShadow: "0 22px 44px rgba(130,85,15,0.34)", border: "3px solid #fff" }}>
        <Img src={staticFile(src)} style={{ width: 446, borderRadius: 20, display: "block" }} />
      </div>
      <div style={{ marginTop: 24, width: 446, textAlign: "center", fontFamily: BVP, fontWeight: 700, fontSize: 33, color: "#4A341A", lineHeight: 1.3 }}>{reason}</div>
    </div>
  );
};

const ComboShot: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 3, fps, config: { damping: 13, stiffness: 130 } });
  return (
    <AbsoluteFill style={{ background: HERO_BG }}>
      <Rays />
      <Bokeh />
      <Bubbles n={16} />
      <div style={{ position: "absolute", top: 152, width: "100%", textAlign: "center", fontFamily: BVP, color: DARK, opacity: Math.min(1, pop * 1.3), transform: `scale(${interpolate(pop, [0, 1], [0.74, 1])})` }}>
        <div style={{ fontSize: 30, fontWeight: 700, letterSpacing: 5, color: ORANGE_DEEP }}>ƯU ĐÃI COMBO</div>
        <div style={{ fontSize: 82, fontWeight: 800, marginTop: 2 }}>ĐẸP DA — TIẾT KIỆM</div>
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 120 }}>
        <div style={{ display: "flex", width: 1000, gap: 40, justifyContent: "center", alignItems: "flex-start" }}>
          <ComboCard src="snail_cb2.png" reason="Phục hồi liền mạch — đủ liệu trình 2–3 tháng" delay={16} />
          <ComboCard src="snail_cb3.png" reason="Trọn bộ: Sáng · Tối · Phục hồi da" delay={40} />
        </div>
      </AbsoluteFill>
      <Dew n={10} />
    </AbsoluteFill>
  );
};

const LogoBug: React.FC = () => (
  <div style={{ position: "absolute", top: 30, left: 0, width: "100%", display: "flex", justifyContent: "center", pointerEvents: "none" }}>
    <div style={{ background: "rgba(255,255,255,0.82)", borderRadius: 999, padding: "9px 26px", boxShadow: "0 4px 14px rgba(0,0,0,0.14)", display: "flex", alignItems: "center" }}>
      <Img src={staticFile("cut_logo.png")} style={{ width: 300, display: "block" }} />
    </div>
  </div>
);

// 3 PHIÊN BẢN — ảnh "3 lựa chọn" của listing (Retinol làm mịn · Vit C dưỡng sáng · Snail Ốc Sên phục hồi)
const Versions: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = spring({ frame: f - 2, fps, config: { damping: 200 } });
  const kbs = interpolate(f, [0, 180], [1.0, 1.06], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: HERO_BG }}>
      <Rays />
      <Bokeh />
      <Bubbles n={16} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ width: "82%", borderRadius: 30, overflow: "hidden", boxShadow: "0 26px 52px rgba(130,85,15,0.42)", border: "5px solid #fff", transform: `scale(${interpolate(o, [0, 1], [0.9, 1]) * kbs})`, opacity: o }}>
          <Img src={staticFile("ver_3.png")} style={{ width: "100%", display: "block" }} />
        </div>
      </AbsoluteFill>
      <Dew n={10} />
    </AbsoluteFill>
  );
};

const SHOTS: any[] = [
  { kind: "human", src: "stock/sn_dry.mp4", cap: "Da khô ráp, bong tróc, mệt_mỏi?", emph: ["KHÔ", "BONG", "TRÓC"], tone: "dark", dur: 112, trans: "slideR", td: 10 },
  { kind: "human", src: "stock/sn_sens.mp4", cap: "Da yếu, nhạy_cảm, sợ serum quá gắt?", emph: ["NHẠY", "CẢM"], tone: "dark", dur: 126, trans: "fade", td: 10 },
  { kind: "hero", cap: "Serum Ốc Sên — dịu nhẹ, phục hồi cả da nhạy_cảm", emph: ["DỊU", "NHẸ", "PHỤC", "HỒI"], dur: 162, trans: "slideL", td: 10 },
  { kind: "human", src: "stock/sn_calm.mp4", cap: "Làm dịu, nuôi dưỡng — trả lại da căng_bóng", emph: ["CĂNG", "BÓNG"], tone: "warm", dur: 150, trans: "fade", td: 10 },
  { kind: "ingredients", dur: 100, trans: "fade", td: 10 },
  { kind: "human", src: "stock/sn_honey.mp4", cap: "Giọt vàng mỏng nhẹ, thấm_nhanh — không paraben", emph: ["THẤM", "NHANH"], tone: "warm", dur: 142, trans: "slideL", td: 10 },
  { kind: "trust", dur: 86, trans: "fade", td: 10 },
  { kind: "versions", dur: 180, trans: "slideL", td: 10 },
  { kind: "combo", dur: 174, trans: "slideL", td: 10 },
  { kind: "cta", dur: 178 },
];

const NARR = [
  { src: "vo_sn1_p.mp3", at: 8 }, { src: "vo_sn2_p.mp3", at: 110 }, { src: "vo_sn3_p.mp3", at: 226 },
  { src: "vo_sn4_p.mp3", at: 378 }, { src: "vo_sn5_p.mp3", at: 518 }, { src: "vo_sn6_p.mp3", at: 608 },
  { src: "vo_sn7_p.mp3", at: 740 }, { src: "vo_snver_p.mp3", at: 816 }, { src: "vo_sncb_p.mp3", at: 986 }, { src: "vo_sn8_p.mp3", at: 1150 },
];
const CUTS = [102, 218, 370, 510, 600, 732, 808, 978, 1142];

const transFor = (name: string) => {
  if (name === "fade") return fade();
  if (name === "slideR") return slide({ direction: "from-right" });
  if (name === "slideL") return slide({ direction: "from-left" });
  return slide({ direction: "from-right" });
};

const GradeOverlay: React.FC = () => {
  const f = useCurrentFrame();
  const gx = (f * 7) % 160, gy = (f * 13) % 160;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 82% 72% at 50% 44%, transparent 54%, rgba(50,30,8,0.4))" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(235,190,100,0.07), rgba(150,100,20,0.06))", mixBlendMode: "soft-light" }} />
      <AbsoluteFill style={{ opacity: 0.06, mixBlendMode: "overlay", backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")`, backgroundPosition: `${gx}px ${gy}px` }} />
    </AbsoluteFill>
  );
};

const ShotView: React.FC<{ shot: any; index: number }> = ({ shot, index }) => {
  const f = useCurrentFrame();
  const punch = interpolate(f, [0, 9], [1.075, 1], { extrapolateRight: "clamp" });
  let inner: React.ReactNode;
  switch (shot.kind) {
    case "human": inner = <HumanShot src={shot.src} cap={shot.cap} emph={shot.emph} tone={shot.tone} dur={shot.dur} index={index} />; break;
    case "hero": inner = <ProductHero cap={shot.cap} emph={shot.emph} dur={shot.dur} />; break;
    case "ingredients": inner = <IngredientOrbs dur={shot.dur} index={index} />; break;
    case "trust": inner = <Trust />; break;
    case "versions": inner = <Versions />; break;
    case "combo": inner = <ComboShot />; break;
    default: inner = <CTA />;
  }
  return <AbsoluteFill style={{ transform: `scale(${punch})` }}>{inner}</AbsoluteFill>;
};

export const BrandFilm6: React.FC = () => {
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
    <AbsoluteFill style={{ backgroundColor: CREAM }}>
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 40, 1276, 1320], [0, 0.12, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {NARR.map((n, i) => (
        <Sequence key={`v${i}`} from={n.at}>
          <Audio src={staticFile(n.src)} />
        </Sequence>
      ))}
      {CUTS.map((c, i) => (
        <Sequence key={`w${i}`} from={c - 4} durationInFrames={26}>
          <Audio src={staticFile("sfx/whoosh.wav")} volume={0.2} />
          <Audio src={staticFile("sfx/impact.wav")} volume={0.3} />
        </Sequence>
      ))}
      <Sequence from={222} durationInFrames={45}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.4} /></Sequence>
      {[526, 544, 562].map((p, i) => (
        <Sequence key={`pop${i}`} from={p} durationInFrames={18}><Audio src={staticFile("sfx/pop.wav")} volume={0.42} /></Sequence>
      ))}
      <Sequence from={812} durationInFrames={40}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.34} /></Sequence>
      <Sequence from={982} durationInFrames={40}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.36} /></Sequence>
      <Sequence from={1110} durationInFrames={44}><Audio src={staticFile("sfx/riser.wav")} volume={0.32} /></Sequence>
      <Sequence from={1146} durationInFrames={45}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.4} /></Sequence>
      <TransitionSeries>{children}</TransitionSeries>
      <GradeOverlay />
      <LogoBug />
    </AbsoluteFill>
  );
};
