import {
  AbsoluteFill, Img, OffthreadVideo, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring,
} from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily: MF } = loadFont("normal", { weights: ["400", "500", "600", "700", "800", "900"], subsets: ["latin", "vietnamese"] });

// BRAND FILM 8 — Serum Ốc Sên. Footage CHÂU Á + macro thành phần. Tông kem trầm / navy / champagne. Editorial, tiết chế.
const CREAM = "#ECE5D5";
const NAVY = "#13294C";
const NAVY_DEEP = "#0C1D3A";
const GOLD = "#B5945E";
const GOLD_LT = "#D6BE8C";
const GOLD_DK = "#876A3A";
const SILK = `radial-gradient(125% 112% at 50% 22%, #F6EFE1 0%, #E9DCBF 48%, #D4BE92 100%)`;

// 1 vầng sáng ấm rất nhẹ, trôi chậm — thay cho bokeh/petal lòe loẹt
const SoftGlow: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
    <div style={{ position: "absolute", left: `${40 + Math.sin(f / 90) * 8}%`, top: `${30 + Math.cos(f / 110) * 6}%`, width: 760, height: 760, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,250,238,0.28), transparent 66%)", transform: "translate(-50%,-50%)" }} />
  </AbsoluteFill>;
};

const Logo: React.FC = () => (
  <div style={{ position: "absolute", top: 32, left: 0, width: "100%", display: "flex", justifyContent: "center", pointerEvents: "none", zIndex: 20 }}>
    <div style={{ background: "rgba(255,253,248,0.82)", borderRadius: 999, padding: "8px 24px", boxShadow: "0 4px 14px rgba(60,40,16,0.18)", display: "flex" }}>
      <Img src={staticFile("cut_logo.png")} style={{ width: 286, display: "block" }} />
    </div>
  </div>
);

const Eyebrow: React.FC<{ children: React.ReactNode; delay?: number; light?: boolean }> = ({ children, delay = 2, light }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = spring({ frame: f - delay, fps, config: { damping: 18, stiffness: 120 } });
  return <div style={{ display: "inline-flex", alignItems: "center", gap: 14, opacity: Math.min(1, p * 1.3), transform: `translateY(${interpolate(p, [0, 1], [-12, 0])}px)` }}>
    <span style={{ width: 30, height: 1.5, background: light ? GOLD_LT : GOLD }} />
    <span style={{ fontFamily: MF, fontWeight: 600, fontSize: 25, letterSpacing: 7, color: light ? GOLD_LT : GOLD_DK }}>{children}</span>
    <span style={{ width: 30, height: 1.5, background: light ? GOLD_LT : GOLD }} />
  </div>;
};

const KCap: React.FC<{ text: string; emph?: string[] }> = ({ text, emph = [] }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const words = text.split(" ").map((w) => w.replace(/_/g, String.fromCharCode(160)));
  const clean = (w: string) => w.toUpperCase().replace(/[?!,.·—]/g, "");
  return <>
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(8,16,32,0.8), transparent 36%)" }} />
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 172 }}>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "baseline", gap: "22px 14px", maxWidth: 950, padding: "0 56px", fontFamily: MF, textShadow: "0 3px 18px rgba(0,0,0,0.66)" }}>
        {words.map((w, i) => {
          const s = spring({ frame: f - 4 - i * 3, fps, config: { damping: 18, stiffness: 140 } });
          const em = emph.some((e) => clean(w).includes(e.toUpperCase()));
          return <span key={i} style={{ display: "inline-block", opacity: Math.min(1, s * 1.4), transform: `translateY(${interpolate(s, [0, 1], [22, 0])}px)`, color: em ? GOLD_LT : "#fff", fontWeight: em ? 800 : 600, fontSize: em ? 64 : 52 }}>{w}</span>;
        })}
      </div>
    </AbsoluteFill>
  </>;
};

const FootageScene: React.FC<{ src: string; cap: string; emph?: string[]; grade: string; dur: number }> = ({ src, cap, emph, grade, dur }) => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, dur], [1.05, 1.13]);
  const filt = grade === "cool" ? "brightness(0.78) saturate(0.8) contrast(1.05)" : grade === "warm" ? "brightness(0.98) saturate(0.98) contrast(1.04)" : "brightness(1.12) saturate(1.03) contrast(1.0)";
  return <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <AbsoluteFill style={{ transform: `scale(${z})`, filter: filt }}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} muted />
    </AbsoluteFill>
    {grade === "cool"
      ? <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(19,41,76,0.3), rgba(12,29,58,0.4))", mixBlendMode: "multiply" }} />
      : <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(150,110,50,0.1), rgba(120,80,30,0.14))", mixBlendMode: "soft-light" }} />}
    <KCap text={cap} emph={emph} />
  </AbsoluteFill>;
};

// PRODUCT — hộp+chai thật + tia sáng xoay + vòng + sparkle + quét sáng (sống động, không trơ)
const ProductScene: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 17, stiffness: 80 } });
  const float = Math.sin(f / 28) * 8;
  const glow = 0.42 + Math.sin(f / 16) * 0.16;
  const sweepX = interpolate(f % 102, [0, 102], [-32, 132]);
  return <AbsoluteFill style={{ background: SILK }}>
    <AbsoluteFill style={{ opacity: 0.24, filter: "blur(11px) saturate(1.0) brightness(1.02)", transform: `scale(${interpolate(f, [0, dur], [1.12, 1.2])})` }}>
      <OffthreadVideo src={staticFile("fx_ing1.mp4")} style={{ width: "100%", height: "100%", objectFit: "cover" }} muted />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 48%, rgba(247,240,225,0.74), rgba(226,212,182,0.55))" }} />
    <AbsoluteFill style={{ mixBlendMode: "soft-light", opacity: 0.55, overflow: "hidden", pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: "-32%", left: "-32%", width: "164%", height: "164%", transform: `rotate(${f * 0.16}deg)`, background: "conic-gradient(from 0deg, transparent 0deg, rgba(232,205,135,0.55) 7deg, transparent 16deg, transparent 52deg, rgba(232,205,135,0.45) 59deg, transparent 68deg, transparent 104deg, rgba(232,205,135,0.5) 111deg, transparent 120deg, transparent 156deg, rgba(232,205,135,0.45) 163deg, transparent 172deg, transparent 208deg, rgba(232,205,135,0.45) 215deg, transparent 224deg, transparent 260deg, rgba(232,205,135,0.45) 267deg, transparent 276deg, transparent 312deg, rgba(232,205,135,0.45) 319deg, transparent 328deg)" }} />
    </AbsoluteFill>
    <SoftGlow />
    <div style={{ position: "absolute", top: 158, width: "100%", textAlign: "center" }}>
      <Eyebrow delay={4}>NHẬP KHẨU NGA · CHÍNH HÃNG</Eyebrow>
      <div style={{ fontFamily: MF, fontWeight: 800, fontSize: 80, color: NAVY, lineHeight: 1.04, marginTop: 16, letterSpacing: 1 }}>SERUM ỐC SÊN</div>
      <div style={{ fontFamily: MF, fontWeight: 500, fontSize: 34, color: GOLD_DK, marginTop: 6, letterSpacing: 1 }}>Tinh chất ốc sên cô đặc</div>
    </div>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 140 }}>
      <div style={{ position: "absolute", width: 640, height: 640, borderRadius: "50%", background: `radial-gradient(circle, rgba(255,251,240,${glow}), rgba(230,203,134,0.42) 50%, transparent 70%)`, transform: `scale(${0.9 + intro * 0.1})` }} />
      <div style={{ position: "absolute", width: 560, height: 560, borderRadius: "50%", border: "2px dashed rgba(181,148,94,0.38)", transform: `rotate(${f * 0.4}deg)` }} />
      <div style={{ position: "absolute", width: 476, height: 476, borderRadius: "50%", border: "1.5px dashed rgba(255,255,255,0.42)", transform: `rotate(${-f * 0.3}deg)` }} />
      <div style={{ position: "absolute", bottom: 286, width: 440, height: 70, borderRadius: "50%", background: "radial-gradient(ellipse at 50% 40%, rgba(120,90,40,0.32), transparent 72%)", filter: "blur(6px)" }} />
      <div style={{ position: "relative", height: "47%", transform: `translateY(${-14 + float}px) scale(${0.82 + intro * 0.18})`, opacity: intro, filter: "drop-shadow(0 26px 36px rgba(80,55,18,0.4))" }}>
        <Img src={staticFile("cut_snail_full.png")} style={{ height: "100%" }} />
        <div style={{ position: "absolute", top: 0, left: `${sweepX}%`, width: "26%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.55), transparent)", transform: "skewX(-14deg)", mixBlendMode: "screen" }} />
      </div>
    </AbsoluteFill>
    <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
      {Array.from({ length: 14 }).map((_, i) => {
        const seed = (i * 97.3) % 100, sp = 0.12 + (i % 4) * 0.05;
        const y = (((f * sp) + seed * 1.3) % 122) - 10, x = seed + Math.sin(f / 40 + i) * 3;
        const tw = (Math.sin(f / 9 + i * 1.5) + 1) / 2, s = 5 + (i % 3) * 4;
        return <div key={i} style={{ position: "absolute", left: `${x}%`, top: `${y}%`, width: s, height: s, borderRadius: "50%", background: "radial-gradient(circle, #fff, rgba(230,203,134,0.6) 50%, transparent)", opacity: tw * 0.8 }} />;
      })}
    </AbsoluteFill>
  </AbsoluteFill>;
};

// INGREDIENTS — montage macro thật (kết cấu · bưởi · hoa cam)
const MacroSub: React.FC<{ src: string; name: string; benefit: string; dur: number }> = ({ src, name, benefit, dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const z = interpolate(f, [0, dur], [1.06, 1.14]);
  const o = interpolate(f, [0, 8, dur - 10, dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lab = spring({ frame: f - 6, fps, config: { damping: 16, stiffness: 110 } });
  return <AbsoluteFill style={{ opacity: o }}>
    <AbsoluteFill style={{ transform: `scale(${z})`, filter: "saturate(0.96) contrast(1.05) brightness(0.94)" }}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} muted />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(8,16,32,0.74), transparent 40%)" }} />
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 188 }}>
      <div style={{ textAlign: "center", fontFamily: MF, opacity: Math.min(1, lab * 1.3), transform: `translateY(${interpolate(lab, [0, 1], [18, 0])}px)` }}>
        <div style={{ fontSize: 24, fontWeight: 600, letterSpacing: 6, color: GOLD_LT }}>THÀNH PHẦN</div>
        <div style={{ fontSize: 60, fontWeight: 800, color: "#fff", marginTop: 6, textShadow: "0 3px 16px rgba(0,0,0,0.6)" }}>{name}</div>
        <div style={{ fontSize: 32, fontWeight: 500, color: "rgba(255,255,255,0.92)", marginTop: 4 }}>{benefit}</div>
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};
const IngredientMontage: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Sequence durationInFrames={74}><MacroSub src="fx_ing1.mp4" name="Tinh chất Ốc Sên + Peptides" benefit="Phục hồi · làm dịu · săn chắc" dur={74} /></Sequence>
      <Sequence from={66} durationInFrames={74}><MacroSub src="fx_ing2.mp4" name="Chiết xuất Bưởi" benefit="Dưỡng sáng · cấp ẩm" dur={74} /></Sequence>
      <Sequence from={132} durationInFrames={74}><MacroSub src="fx_ing3.mp4" name="Tinh dầu dưỡng" benefit="Bưởi · hoa cam · cấp ẩm" dur={74} /></Sequence>
      <div style={{ position: "absolute", bottom: 92, width: "100%", display: "flex", justifyContent: "center", gap: 16 }}>
        {["Không cồn", "Không paraben", "Không silicon"].map((b, i) => {
          const p = spring({ frame: f - (10 + i * 7), fps, config: { damping: 12, stiffness: 150 } });
          const pl = 1 + Math.max(0, Math.sin((f - 30 - i * 12) / 16)) * 0.05;
          return <div key={i} style={{ fontFamily: MF, fontWeight: 700, fontSize: 27, color: "#fff", background: "rgba(19,41,76,0.84)", borderRadius: 999, padding: "9px 24px", border: `1.5px solid ${GOLD_LT}`, boxShadow: "0 6px 14px rgba(12,20,40,0.32)", opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.4, 1]) * pl})` }}>{b}</div>;
        })}
      </div>
    </AbsoluteFill>
  );
};

// TRUST — hộp+chai + con dấu 100% NGA + social proof + nền texture động
const TrustScene: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 17, stiffness: 80 } });
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const pop = (d: number) => spring({ frame: f - d, fps, config: { damping: 13, stiffness: 140 } });
  const float = Math.sin(f / 30) * 6;
  const seal = spring({ frame: f - 14, fps, config: { damping: 9, stiffness: 110 } });
  const items = ["Nhập khẩu chính ngạch", "Tem phụ tiếng Việt", "0% paraben · silicon"];
  const stats = [["5 năm", "uy tín"], ["77.8k", "đánh giá"], ["133.5k", "theo dõi"]];
  return <AbsoluteFill style={{ background: SILK }}>
    <AbsoluteFill style={{ opacity: 0.16, filter: "blur(13px) saturate(0.9) brightness(0.92)", transform: `scale(${interpolate(f, [0, dur], [1.1, 1.18])})` }}>
      <OffthreadVideo src={staticFile("fx_ing1.mp4")} style={{ width: "100%", height: "100%", objectFit: "cover" }} muted />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 42%, rgba(236,229,213,0.78), rgba(215,198,164,0.6))" }} />
    <SoftGlow />
    <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center" }}>
      <Eyebrow delay={3}>ĐƯỢC SẢN XUẤT TẠI</Eyebrow>
      <div style={{ fontFamily: MF, fontWeight: 800, fontSize: 80, color: NAVY, lineHeight: 1.02, marginTop: 10, letterSpacing: 1 }}>CHẤT LƯỢNG NGA</div>
    </div>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 50 }}>
      <Img src={staticFile("cut_snail_full.png")} style={{ height: "37%", transform: `translateY(${float}px) scale(${0.84 + intro * 0.16})`, opacity: intro, filter: "drop-shadow(0 24px 34px rgba(80,55,18,0.4))" }} />
      <div style={{ position: "absolute", right: 132, top: 232, width: 122, height: 82, borderRadius: 9, overflow: "hidden", boxShadow: "0 10px 20px rgba(0,0,0,0.26)", border: "3px solid #fff", transform: `rotate(7deg) scale(${tIn(12)})` }}>
        <div style={{ height: "33.34%", background: "#FFFFFF" }} /><div style={{ height: "33.33%", background: "#1C3578" }} /><div style={{ height: "33.33%", background: "#D52B1E" }} />
      </div>
      <div style={{ position: "absolute", left: 96, top: 250, width: 180, height: 180, transform: `rotate(${-10 + Math.sin(f / 24) * 4}deg) scale(${Math.max(0, seal)})`, zIndex: 6 }}>
        <div style={{ position: "absolute", inset: 0, borderRadius: "50%", border: `4px dashed ${GOLD_DK}`, transform: `rotate(${f * 0.5}deg)` }} />
        <div style={{ position: "absolute", inset: 13, borderRadius: "50%", background: `linear-gradient(140deg, ${GOLD}, ${GOLD_DK})`, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", fontFamily: MF, boxShadow: "0 12px 26px rgba(80,55,18,0.5)", border: "4px solid #fff" }}>
          <div style={{ fontSize: 18, fontWeight: 700 }}>XUẤT XỨ</div>
          <div style={{ fontSize: 48, fontWeight: 900, lineHeight: 0.9 }}>100%</div>
          <div style={{ fontSize: 26, fontWeight: 800, letterSpacing: 2 }}>NGA</div>
        </div>
      </div>
    </AbsoluteFill>
    <div style={{ position: "absolute", bottom: 268, width: "100%", display: "flex", flexDirection: "column", alignItems: "center", gap: 12 }}>
      <div style={{ fontFamily: MF, fontWeight: 800, fontSize: 34, color: NAVY, opacity: Math.min(1, pop(12) * 1.3), transform: `translateY(${interpolate(pop(12), [0, 1], [10, 0])}px)` }}>Shop <span style={{ color: GOLD_DK }}>Ceres Việt Nam</span></div>
      <div style={{ display: "flex", justifyContent: "center", gap: 14 }}>
        {stats.map((s, i) => (
        <div key={i} style={{ display: "flex", flexDirection: "column", alignItems: "center", background: "rgba(255,253,248,0.95)", borderRadius: 18, padding: "10px 26px", boxShadow: "0 6px 14px rgba(80,55,18,0.14)", border: `1px solid ${GOLD_LT}`, opacity: Math.min(1, pop(20 + i * 7) * 1.3), transform: `scale(${interpolate(pop(20 + i * 7), [0, 1], [0.5, 1])})` }}>
          <span style={{ fontFamily: MF, fontWeight: 900, fontSize: 40, color: GOLD_DK, lineHeight: 1 }}>{s[0]}</span>
          <span style={{ fontFamily: MF, fontWeight: 600, fontSize: 23, color: NAVY }}>{s[1]}</span>
        </div>
        ))}
      </div>
    </div>
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 150 }}>
      <div style={{ display: "flex", gap: 12 }}>
        {items.map((b, i) => (
          <div key={i} style={{ display: "inline-flex", alignItems: "center", gap: 10, opacity: Math.min(1, pop(40 + i * 7) * 1.3), transform: `scale(${interpolate(pop(40 + i * 7), [0, 1], [0.5, 1])})`, fontFamily: MF, fontSize: 27, fontWeight: 700, color: NAVY, background: "rgba(255,253,248,0.96)", borderRadius: 999, padding: "10px 22px", boxShadow: "0 6px 16px rgba(80,55,18,0.16)", border: `1.5px solid ${GOLD_LT}` }}>
            <span style={{ display: "inline-flex", width: 28, height: 28, borderRadius: "50%", background: GOLD, color: "#fff", alignItems: "center", justifyContent: "center", fontWeight: 800, fontSize: 16 }}>✓</span>{b}
          </div>
        ))}
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const CTAScene: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 17, stiffness: 80 } });
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const pulse = 1 + Math.sin(f / 9) * 0.03, btnGlow = 0.34 + Math.sin(f / 10) * 0.18, float = Math.sin(f / 28) * 7;
  return <AbsoluteFill style={{ background: SILK }}>
    <SoftGlow />
    <div style={{ position: "absolute", top: 156, width: "100%", textAlign: "center" }}>
      <Eyebrow delay={2}>BEAUTY VISAGE · 30ML</Eyebrow>
      <div style={{ fontFamily: MF, fontWeight: 800, fontSize: 68, color: NAVY, lineHeight: 1.18, marginTop: 14, letterSpacing: 0.5 }}>PHỤC HỒI DỊU LÀNH<br />CHO DA KHỎE ĐẸP</div>
    </div>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 86 }}>
      <div style={{ position: "absolute", bottom: 256, width: 360, height: 64, borderRadius: "50%", background: "radial-gradient(ellipse at 50% 40%, rgba(120,90,40,0.3), transparent 72%)", filter: "blur(5px)" }} />
      <Img src={staticFile("cut_snail_full.png")} style={{ height: "42%", transform: `translateY(${float}px) scale(${0.82 + intro * 0.18})`, opacity: intro, filter: "drop-shadow(0 22px 32px rgba(80,55,18,0.36))" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 238 }}>
      <div style={{ marginBottom: 18, display: "inline-flex", alignItems: "center", gap: 10, fontFamily: MF, fontWeight: 800, fontSize: 27, color: "#fff", background: "linear-gradient(135deg, #E0793A, #C9551F)", borderRadius: 999, padding: "8px 24px", boxShadow: "0 8px 18px rgba(150,70,20,0.38)", transform: `scale(${1 + Math.sin(f / 7) * 0.04})`, opacity: tIn(5) }}>ĐÃ BÁN 500+ · ƯU ĐÃI CÓ HẠN</div>
      <div style={{ position: "relative", transform: `scale(${pulse})`, opacity: tIn(10) }}>
        <div style={{ position: "absolute", inset: -14, borderRadius: 999, background: `radial-gradient(circle, ${GOLD_LT}, transparent 70%)`, filter: "blur(24px)", opacity: 0.5 + btnGlow }} />
        <div style={{ position: "relative", overflow: "hidden", background: `linear-gradient(135deg, ${NAVY}, ${NAVY_DEEP})`, color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 52, padding: "23px 64px", borderRadius: 999, boxShadow: "0 18px 38px rgba(10,18,38,0.55)", border: `2.5px solid ${GOLD_LT}` }}>
          <span style={{ position: "relative", zIndex: 2 }}>Đặt mua ngay <span style={{ display: "inline-block", color: GOLD_LT, transform: `translateX(${Math.sin(f / 7) * 7}px)` }}>→</span></span>
          <div style={{ position: "absolute", top: 0, left: `${interpolate(f % 78, [0, 78], [-45, 135])}%`, width: "34%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.45), transparent)", transform: "skewX(-16deg)" }} />
        </div>
      </div>
      <div style={{ marginTop: 24, display: "flex", gap: 11 }}>
        {["Chính hãng Nga", "Freeship", "Đổi trả 15 ngày"].map((t, i) => {
          const p = spring({ frame: f - (22 + i * 7), fps, config: { damping: 13, stiffness: 140 } });
          return <div key={i} style={{ fontFamily: MF, fontWeight: 700, fontSize: 28, color: NAVY, background: "rgba(255,253,248,0.95)", borderRadius: 999, padding: "9px 24px", border: `1.5px solid ${GOLD_LT}`, boxShadow: "0 5px 12px rgba(80,55,18,0.15)", opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.5, 1])})` }}>{t}</div>;
        })}
      </div>
      <div style={{ marginTop: 15, fontFamily: MF, fontWeight: 600, fontSize: 26, color: GOLD_DK, opacity: tIn(34) }}>Theo dõi Shop để nhận thêm ưu đãi</div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

// COMBO — bậc thang giá trị: Combo 2 Ốc Sên (nền tảng, lớn+glow) → Trọn Bộ (nhỏ hơn). Giữ Ốc Sên trọng tâm.
const ComboScene: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const head = spring({ frame: f - 2, fps, config: { damping: 16 } });
  const heroIn = spring({ frame: f - 6, fps, config: { damping: 16, stiffness: 120 } });
  const arrowIn = spring({ frame: f - 26, fps, config: { damping: 13, stiffness: 140 } });
  const card2In = spring({ frame: f - 32, fps, config: { damping: 15, stiffness: 110 } });
  const pillIn = spring({ frame: f - 46, fps, config: { damping: 13, stiffness: 140 } });
  const kb = interpolate(f, [0, dur], [1.0, 1.03]);
  return <AbsoluteFill style={{ background: SILK }}>
    <SoftGlow />
    <AbsoluteFill style={{ transform: `scale(${kb})` }}>
      <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center", opacity: Math.min(1, head * 1.3), transform: `translateY(${interpolate(head, [0, 1], [-14, 0])}px)` }}>
        <Eyebrow delay={3}>— BỘ ĐÔI ƯU ĐÃI —</Eyebrow>
        <div style={{ fontFamily: MF, fontWeight: 800, fontSize: 60, color: NAVY, lineHeight: 1.18, marginTop: 14 }}>CHỌN ĐÚNG LIỆU TRÌNH<br />ỐC SÊN PHỤC HỒI</div>
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 130 }}>
        <div style={{ display: "flex", alignItems: "center", gap: 4 }}>
          <div style={{ position: "relative", display: "flex", flexDirection: "column", alignItems: "center", opacity: Math.min(1, heroIn * 1.3), transform: `translateY(${interpolate(heroIn, [0, 1], [28, 0])}px) scale(${interpolate(heroIn, [0, 1], [0.85, 1])})` }}>
            <div style={{ position: "absolute", top: 40, width: 540, height: 540, borderRadius: "50%", background: `radial-gradient(circle, ${GOLD_LT}, transparent 66%)`, filter: "blur(34px)", opacity: 0.55 }} />
            <div style={{ position: "relative" }}>
              <div style={{ position: "absolute", top: -20, left: "50%", transform: "translateX(-50%)", zIndex: 3, background: NAVY, color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 22, borderRadius: 999, padding: "8px 22px", border: `1.5px solid ${GOLD_LT}`, whiteSpace: "nowrap" }}>BƯỚC 1 · NỀN TẢNG</div>
              <div style={{ background: "#FFFDF8", borderRadius: 22, padding: 12, border: `3px solid ${GOLD}`, boxShadow: "0 18px 40px rgba(80,55,18,0.34)" }}>
                <Img src={staticFile("co5.png")} style={{ width: 540, borderRadius: 14, display: "block" }} />
              </div>
            </div>
            <div style={{ marginTop: 16, fontFamily: MF, fontWeight: 700, fontSize: 27, color: GOLD_DK }}>Đủ liệu trình · 30ml x2</div>
          </div>
          <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 58, color: GOLD, margin: "0 2px", opacity: Math.min(1, arrowIn * 1.3), transform: `translateX(${Math.sin(f / 7) * 6}px) scale(${Math.max(0, arrowIn)})` }}>→</div>
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", alignSelf: "flex-end", marginBottom: 66, opacity: Math.min(1, card2In * 1.3), transform: `translateY(${interpolate(card2In, [0, 1], [28, 0])}px) scale(${interpolate(card2In, [0, 1], [0.85, 1])})` }}>
            <div style={{ position: "relative" }}>
              <div style={{ position: "absolute", top: -18, left: "50%", transform: "translateX(-50%)", zIndex: 3, background: `linear-gradient(135deg, ${GOLD}, ${GOLD_DK})`, color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 19, borderRadius: 999, padding: "7px 18px", whiteSpace: "nowrap" }}>BƯỚC 2 · TRỌN BỘ</div>
              <div style={{ background: "#FFFDF8", borderRadius: 20, padding: 10, border: `2px solid ${GOLD_DK}`, boxShadow: "0 10px 24px rgba(80,55,18,0.22)" }}>
                <Img src={staticFile("co6.png")} style={{ width: 376, borderRadius: 12, display: "block" }} />
              </div>
            </div>
            <div style={{ marginTop: 14, fontFamily: MF, fontWeight: 600, fontSize: 23, color: NAVY }}>Chăm da toàn diện</div>
          </div>
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", bottom: 158, width: "100%", display: "flex", justifyContent: "center", opacity: Math.min(1, pillIn * 1.3), transform: `scale(${interpolate(pillIn, [0, 1], [0.6, 1])})` }}>
        <div style={{ fontFamily: MF, fontWeight: 700, fontSize: 28, color: NAVY, background: "rgba(255,253,248,0.95)", borderRadius: 999, padding: "11px 30px", border: `1.5px solid ${GOLD_LT}`, boxShadow: "0 6px 16px rgba(80,55,18,0.16)" }}>Càng đủ bước · càng tiết kiệm</div>
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const GradeOverlay: React.FC = () => {
  const f = useCurrentFrame();
  const gx = (f * 7) % 160, gy = (f * 13) % 160;
  return <AbsoluteFill style={{ pointerEvents: "none" }}>
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 82% 72% at 50% 42%, transparent 54%, rgba(28,18,8,0.25))" }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(40,28,12,0.03), rgba(20,12,4,0.08))", mixBlendMode: "multiply" }} />
    <AbsoluteFill style={{ opacity: 0.05, mixBlendMode: "overlay", backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")`, backgroundPosition: `${gx}px ${gy}px` }} />
  </AbsoluteFill>;
};

const SHOTS: any[] = [
  { kind: "footage", src: "fx_hook.mp4", cap: "Da khô sần, sau mụn, thiếu_nước?", emph: ["KHÔ", "SẦN", "THIẾU NƯỚC"], grade: "cool", dur: 206, trans: "fade", td: 12 },
  { kind: "product", dur: 234, trans: "fade", td: 12 },
  { kind: "ingredients", dur: 200, trans: "fade", td: 12 },
  { kind: "footage", src: "fx_apply.mp4", cap: "Thoa vài giọt, vỗ nhẹ cho_thấm", emph: ["VÀI GIỌT", "THẤM"], grade: "warm", dur: 202, trans: "fade", td: 12 },
  { kind: "footage", src: "fx_glow.mp4", cap: "Da căng_bóng, mềm mượt hơn mỗi ngày", emph: ["CĂNG BÓNG", "MỀM MƯỢT"], grade: "bright", dur: 176, trans: "fade", td: 12 },
  { kind: "trust", dur: 182, trans: "fade", td: 12 },
  { kind: "combo", dur: 202, trans: "fade", td: 12 },
  { kind: "cta", dur: 208 },
];
const NARR = [
  { src: "vo_sa1_p.mp3", at: 8 }, { src: "vo_sa2_p.mp3", at: 202 }, { src: "vo_sa3_p.mp3", at: 424 },
  { src: "vo_sa4_p.mp3", at: 612 }, { src: "vo_sa6_p.mp3", at: 802 }, { src: "vo_sa5_p.mp3", at: 972 },
  { src: "vo_combo_p.mp3", at: 1136 }, { src: "vo_sa7_p.mp3", at: 1326 },
];
const CUTS = [194, 416, 604, 794, 964, 1128, 1318];

const ShotView: React.FC<{ shot: any }> = ({ shot }) => {
  switch (shot.kind) {
    case "footage": return <FootageScene src={shot.src} cap={shot.cap} emph={shot.emph} grade={shot.grade} dur={shot.dur} />;
    case "product": return <ProductScene dur={shot.dur} />;
    case "ingredients": return <IngredientMontage />;
    case "trust": return <TrustScene dur={shot.dur} />;
    case "combo": return <ComboScene dur={shot.dur} />;
    default: return <CTAScene />;
  }
};

export const BrandFilm8: React.FC = () => {
  const children: React.ReactNode[] = [];
  SHOTS.forEach((s, i) => {
    children.push(<TransitionSeries.Sequence key={`s${i}`} durationInFrames={s.dur}><ShotView shot={s} /></TransitionSeries.Sequence>);
    if (i < SHOTS.length - 1) children.push(<TransitionSeries.Transition key={`t${i}`} presentation={fade()} timing={linearTiming({ durationInFrames: s.td ?? 10 })} />);
  });
  return (
    <AbsoluteFill style={{ backgroundColor: CREAM }}>
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 40, 1482, 1526], [0, 0.1, 0.1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {NARR.map((n, i) => <Sequence key={`v${i}`} from={n.at}><Audio src={staticFile(n.src)} /></Sequence>)}
      {CUTS.map((c, i) => <Sequence key={`w${i}`} from={c - 4} durationInFrames={24}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.13} /><Audio src={staticFile("sfx/impact.wav")} volume={0.18} /></Sequence>)}
      {[430, 496, 562].map((p, i) => <Sequence key={`pop${i}`} from={p} durationInFrames={16}><Audio src={staticFile("sfx/pop.wav")} volume={0.26} /></Sequence>)}
      {[1134, 1162].map((p, i) => <Sequence key={`cpop${i}`} from={p} durationInFrames={16}><Audio src={staticFile("sfx/pop.wav")} volume={0.26} /></Sequence>)}
      <Sequence from={1286} durationInFrames={44}><Audio src={staticFile("sfx/riser.wav")} volume={0.26} /></Sequence>
      <Sequence from={1322} durationInFrames={42}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.3} /></Sequence>
      <TransitionSeries>{children}</TransitionSeries>
      <GradeOverlay />
      <Logo />
    </AbsoluteFill>
  );
};
