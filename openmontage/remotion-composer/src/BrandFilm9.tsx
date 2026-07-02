import {
  AbsoluteFill, Img, OffthreadVideo, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring,
} from "remotion";
import { TransitionSeries, linearTiming } from "@remotion/transitions";
import { fade } from "@remotion/transitions/fade";
import { slide } from "@remotion/transitions/slide";
import { wipe } from "@remotion/transitions/wipe";
import { loadFont } from "@remotion/google-fonts/Montserrat";
import { KARAOKE_VV } from "./karaokeVV";

// returns mixed presentation kinds — a union of TransitionPresentation<T> breaks the generic; any is correct here
const transFor = (name: string): import("@remotion/transitions").TransitionPresentation<any> => {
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

const { fontFamily: MF } = loadFont("normal", { weights: ["400", "500", "600", "700", "800", "900"], subsets: ["latin", "vietnamese"] });

// BRAND FILM 9 — Kem Tẩy Lông Velvet Sensitive. Tông LAVENDER/NAVY/MAGENTA. Footage châu Á + macro hoa cúc/oliu + tube thật.
const LAV = "#EFE6F6";
const NAVY = "#2A1B5C";
const NAVY_DEEP = "#1C1142";
const MAGENTA = "#D6388C";
const PURPLE = "#9168C0";
const PURPLE_LT = "#CDB3E6";
const PURPLE_DK = "#5E3D96";
const PINK_LT = "#F4ABD6";
const SILK = `radial-gradient(125% 112% at 50% 22%, #EFE6F6 0%, #D7C2EC 50%, #BC9FD8 100%)`;

const SoftGlow: React.FC = () => {
  const f = useCurrentFrame();
  return <AbsoluteFill style={{ pointerEvents: "none", overflow: "hidden" }}>
    <div style={{ position: "absolute", left: `${42 + Math.sin(f / 90) * 8}%`, top: `${30 + Math.cos(f / 110) * 6}%`, width: 760, height: 760, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,250,255,0.32), transparent 66%)", transform: "translate(-50%,-50%)" }} />
  </AbsoluteFill>;
};

const Logo: React.FC = () => (
  <div style={{ position: "absolute", top: 32, left: 0, width: "100%", display: "flex", justifyContent: "center", pointerEvents: "none", zIndex: 20 }}>
    <div style={{ background: "rgba(255,253,255,0.9)", borderRadius: 999, padding: "9px 28px", boxShadow: "0 4px 14px rgba(70,40,110,0.18)", display: "flex", alignItems: "center", fontFamily: MF }}>
      <Img src={staticFile("velvet_logo.png")} style={{ height: 30, display: "block" }} />
      <span style={{ fontSize: 17, color: PURPLE, margin: "0 12px" }}>✕</span>
      <span style={{ fontWeight: 800, fontSize: 23, color: "#EE4D2D" }}>Shopee</span>
      <span style={{ fontWeight: 600, fontSize: 23, color: "#EE4D2D", marginLeft: 5 }}>Mall</span>
    </div>
  </div>
);

const Eyebrow: React.FC<{ children: React.ReactNode; delay?: number; light?: boolean }> = ({ children, delay = 2, light }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const p = spring({ frame: f - delay, fps, config: { damping: 18, stiffness: 120 } });
  return <div style={{ display: "inline-flex", alignItems: "center", gap: 14, opacity: Math.min(1, p * 1.3), transform: `translateY(${interpolate(p, [0, 1], [-12, 0])}px)` }}>
    <span style={{ width: 30, height: 1.5, background: light ? PINK_LT : MAGENTA }} />
    <span style={{ fontFamily: MF, fontWeight: 700, fontSize: 25, letterSpacing: 6, color: light ? PINK_LT : MAGENTA }}>{children}</span>
    <span style={{ width: 30, height: 1.5, background: light ? PINK_LT : MAGENTA }} />
  </div>;
};

const KCap: React.FC<{ text: string; emph?: string[] }> = ({ text, emph = [] }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const words = text.split(" ").map((w) => w.replace(/_/g, String.fromCharCode(160)));
  const clean = (w: string) => w.toUpperCase().replace(/[?!,.·—]/g, "");
  return <>
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(20,8,40,0.8), transparent 36%)" }} />
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 172 }}>
      <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "baseline", gap: "22px 14px", maxWidth: 950, padding: "0 56px", fontFamily: MF, textShadow: "0 3px 18px rgba(0,0,0,0.66)" }}>
        {words.map((w, i) => {
          const s = spring({ frame: f - 4 - i * 3, fps, config: { damping: 18, stiffness: 140 } });
          const em = emph.some((e) => clean(w).includes(e.toUpperCase()));
          return <span key={i} style={{ display: "inline-block", opacity: Math.min(1, s * 1.4), transform: `translateY(${interpolate(s, [0, 1], [22, 0])}px)`, color: em ? PINK_LT : "#fff", fontWeight: em ? 800 : 600, fontSize: em ? 64 : 52 }}>{w}</span>;
        })}
      </div>
    </AbsoluteFill>
  </>;
};

const Pills: React.FC<{ items: string[]; numbered?: boolean }> = ({ items, numbered }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  return <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 378 }}>
    <div style={{ display: "flex", justifyContent: "center", gap: 12, flexWrap: "wrap", maxWidth: 980 }}>
      {items.map((b, i) => {
        const p = spring({ frame: f - (12 + i * 8), fps, config: { damping: 13, stiffness: 150 } });
        return <div key={i} style={{ display: "inline-flex", alignItems: "center", gap: 9, fontFamily: MF, fontWeight: 700, fontSize: 30, color: "#fff", background: "rgba(42,27,92,0.82)", borderRadius: 999, padding: "10px 24px", border: `1.5px solid ${PINK_LT}`, boxShadow: "0 6px 16px rgba(20,8,40,0.34)", opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.4, 1])})` }}>
          {numbered ? <span style={{ display: "inline-flex", width: 30, height: 30, borderRadius: "50%", background: MAGENTA, alignItems: "center", justifyContent: "center", fontSize: 18, fontWeight: 800 }}>{i + 1}</span> : null}{b}
        </div>;
      })}
    </div>
  </AbsoluteFill>;
};

const FootageScene: React.FC<{ src: string; cap: string; emph?: string[]; grade: string; dur: number; pills?: string[]; numbered?: boolean }> = ({ src, cap, emph, grade, dur, pills, numbered }) => {
  const f = useCurrentFrame();
  const z = interpolate(f, [0, dur], [1.05, 1.13]);
  const GR: Record<string, { filt: string; wash: string; blend: any }> = {
    cool: { filt: "brightness(0.8) saturate(0.85) contrast(1.05)", wash: "linear-gradient(180deg, rgba(60,30,100,0.3), rgba(30,12,66,0.4))", blend: "multiply" },
    warm: { filt: "brightness(1.04) saturate(1.0) contrast(1.02)", wash: "linear-gradient(180deg, rgba(150,90,190,0.14), rgba(110,60,150,0.16))", blend: "soft-light" },
    // hook: kéo nền vàng cháy về tông lavender thương hiệu (desat mạnh + multiply tím) để mở đầu cùng một "thế giới phim"
    hook: { filt: "brightness(0.99) saturate(0.6) contrast(1.05)", wash: "linear-gradient(180deg, rgba(150,108,196,0.32), rgba(96,63,152,0.42))", blend: "multiply" },
    // glow: cảnh kết quả — giữ độ sáng da rạng rỡ nhưng mát nhẹ để bớt lệch tông ấm
    glow: { filt: "brightness(1.02) saturate(0.9) contrast(1.03)", wash: "linear-gradient(180deg, rgba(150,108,192,0.16), rgba(112,72,160,0.2))", blend: "soft-light" },
  };
  const g = GR[grade] || GR.warm;
  return <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <AbsoluteFill style={{ transform: `scale(${z})`, filter: g.filt }}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} muted />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: g.wash, mixBlendMode: g.blend }} />
    {pills ? <Pills items={pills} numbered={numbered} /> : null}
    {/* phụ đề tĩnh KCap đã thay bằng KaraokeOverlay toàn cục (pop từng chữ khớp giọng) */}
  </AbsoluteFill>;
};

// PRODUCT — tube Velvet thật trên lavender
const ProductScene: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 16, stiffness: 80 } });
  const float = Math.sin(f / 27) * 9, sweepX = interpolate(f % 96, [0, 96], [-28, 130]);
  const glow = 0.4 + Math.sin(f / 18) * 0.15;
  const burst = interpolate(f, [0, 9, 30], [0, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ background: SILK }}>
    <SoftGlow />
    <div style={{ position: "absolute", top: 152, width: "100%", textAlign: "center" }}>
      <Eyebrow delay={4}>SẠCH LÔNG · DỊU NHẸ</Eyebrow>
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 76, color: NAVY, lineHeight: 1.04, marginTop: 14 }}>KEM TẨY LÔNG<br /><span style={{ color: MAGENTA }}>VELVET</span> SENSITIVE</div>
      <div style={{ fontFamily: MF, fontWeight: 500, fontSize: 34, color: PURPLE_DK, marginTop: 8 }}>Cho cả làn da nhạy cảm</div>
    </div>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 150 }}>
      <div style={{ position: "absolute", width: 600, height: 600, borderRadius: "50%", background: `radial-gradient(circle, rgba(255,250,255,${glow}), rgba(205,179,230,0.4) 52%, transparent 70%)`, transform: `scale(${0.9 + intro * 0.1})` }} />
      {/* tia sáng bùng nổ lúc lộ chai */}
      <div style={{ position: "absolute", width: 760, height: 760, borderRadius: "50%", opacity: burst * 0.9, mixBlendMode: "screen", filter: "blur(2px)", transform: `scale(${0.55 + burst * 0.75}) rotate(${f * 1.6}deg)`, background: "conic-gradient(from 0deg, transparent 0deg, rgba(255,255,255,0.55) 4deg, transparent 14deg, transparent 56deg, rgba(255,221,244,0.5) 60deg, transparent 70deg, transparent 112deg, rgba(255,255,255,0.55) 116deg, transparent 126deg, transparent 168deg, rgba(255,221,244,0.5) 172deg, transparent 182deg, transparent 236deg, rgba(255,255,255,0.5) 240deg, transparent 250deg, transparent 300deg, rgba(255,221,244,0.5) 304deg, transparent 314deg)" }} />
      <div style={{ position: "absolute", bottom: 300, width: 360, height: 70, borderRadius: "50%", background: "radial-gradient(ellipse at 50% 40%, rgba(94,61,150,0.34), transparent 72%)", filter: "blur(6px)" }} />
      <div style={{ position: "relative", height: "50%", transform: `translateY(${-14 + float}px) rotate(-4deg) scale(${0.8 + intro * 0.2})`, filter: "drop-shadow(0 26px 38px rgba(70,40,110,0.42))" }}>
        <Img src={staticFile("velvet_tube.png")} style={{ height: "100%" }} />
        <div style={{ position: "absolute", top: 0, left: `${sweepX}%`, width: "28%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.55), transparent)", transform: "skewX(-14deg)", mixBlendMode: "screen" }} />
      </div>
      {/* glint lấp lánh quanh chai */}
      {[[-205, -150, 0], [195, -70, 8], [-160, 175, 16], [180, 150, 5], [0, -250, 12]].map(([x, y, d], i) => {
        const tw = Math.max(0, Math.sin((f - (d as number)) / 8));
        return <div key={i} style={{ position: "absolute", left: `calc(50% + ${x}px)`, top: `calc(50% + ${y}px)`, width: 11, height: 11, borderRadius: "50%", background: "#fff", opacity: tw * 0.9, boxShadow: "0 0 14px 4px rgba(255,245,255,0.85)", transform: `scale(${0.4 + tw})` }} />;
      })}
    </AbsoluteFill>
  </AbsoluteFill>;
};

// SO SÁNH — Velvet khác biệt (graphic)
const ComparisonScene: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const head = spring({ frame: f - 2, fps, config: { damping: 16 } });
  const row = (d: number) => spring({ frame: f - d, fps, config: { damping: 15, stiffness: 110 } });
  const bads = [["Dao cạo", "dễ để lại gốc đen"], ["Wax nóng", "dễ gây đau rát"], ["Cách cũ", "dễ châm chích, khô da"]];
  return <AbsoluteFill style={{ background: SILK }}>
    <SoftGlow />
    <div style={{ position: "absolute", top: 158, width: "100%", textAlign: "center", opacity: Math.min(1, head * 1.3), transform: `translateY(${interpolate(head, [0, 1], [-16, 0])}px)` }}>
      <Eyebrow delay={3}>VÌ SAO CHỌN VELVET</Eyebrow>
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 72, color: NAVY, lineHeight: 1.05, marginTop: 12 }}>NHẸ NHÀNG HƠN<br />HẲN CÁCH CŨ</div>
    </div>
    <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", gap: 18, paddingTop: 130 }}>
      {bads.map((b, i) => (
        <div key={i} style={{ display: "flex", alignItems: "center", gap: 18, width: 800, background: "rgba(255,253,255,0.8)", borderRadius: 22, padding: "16px 30px", border: "2px solid rgba(214,56,140,0.3)", opacity: Math.min(1, row(12 + i * 8) * 1.3), transform: `translateX(${interpolate(row(12 + i * 8), [0, 1], [-44, 0])}px)` }}>
          <span style={{ flex: "0 0 auto", width: 52, height: 52, borderRadius: "50%", background: "#E8628F", color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontSize: 30, fontWeight: 800 }}>✕</span>
          <div style={{ fontFamily: MF, textAlign: "left" }}>
            <span style={{ fontSize: 38, fontWeight: 800, color: NAVY }}>{b[0]}: </span>
            <span style={{ fontSize: 32, fontWeight: 500, color: PURPLE_DK }}>{b[1]}</span>
          </div>
        </div>
      ))}
      <div style={{ display: "flex", alignItems: "center", gap: 18, width: 800, background: `linear-gradient(135deg, ${PURPLE}, ${PURPLE_DK})`, borderRadius: 22, padding: "18px 30px", boxShadow: "0 14px 30px rgba(94,61,150,0.4)", opacity: Math.min(1, row(40) * 1.3), transform: `scale(${interpolate(row(40), [0, 1], [0.84, 1])})` }}>
        <span style={{ flex: "0 0 auto", width: 56, height: 56, borderRadius: "50%", background: "#fff", color: PURPLE_DK, display: "flex", alignItems: "center", justifyContent: "center", fontSize: 32, fontWeight: 900 }}>✓</span>
        <div style={{ fontFamily: MF, textAlign: "left", color: "#fff" }}>
          <span style={{ fontSize: 40, fontWeight: 900 }}>VELVET: </span>
          <span style={{ fontSize: 33, fontWeight: 600 }}>dịu nhẹ · không đau rát · dưỡng ẩm</span>
        </div>
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

// INGREDIENTS — montage macro (hoa cúc · Vitamin E · dầu oliu)
const MacroSub: React.FC<{ src: string; name: string; benefit: string; dur: number }> = ({ src, name, benefit, dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const z = interpolate(f, [0, dur], [1.06, 1.14]);
  const o = interpolate(f, [0, 8, dur - 10, dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lab = spring({ frame: f - 6, fps, config: { damping: 16, stiffness: 110 } });
  return <AbsoluteFill style={{ opacity: o }}>
    <AbsoluteFill style={{ transform: `scale(${z})`, filter: "saturate(1.0) contrast(1.04) brightness(0.96)" }}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} muted />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(20,8,40,0.74), transparent 40%)" }} />
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 188 }}>
      <div style={{ textAlign: "center", fontFamily: MF, opacity: Math.min(1, lab * 1.3), transform: `translateY(${interpolate(lab, [0, 1], [18, 0])}px)` }}>
        <div style={{ fontSize: 24, fontWeight: 600, letterSpacing: 6, color: PINK_LT }}>THÀNH PHẦN</div>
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
      <Sequence durationInFrames={74}><MacroSub src="vfx_cham.mp4" name="Hoa cúc" benefit="Làm dịu · giảm kích ứng" dur={74} /></Sequence>
      <Sequence from={66} durationInFrames={74}><MacroSub src="vfx_cream.mp4" name="Vitamin E" benefit="Chống oxy hóa · dưỡng da" dur={74} /></Sequence>
      <Sequence from={132} durationInFrames={74}><MacroSub src="vfx_olive.mp4" name="Dầu Oliu" benefit="Dưỡng ẩm · mềm mịn" dur={74} /></Sequence>
      <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center" }}>
        <div style={{ fontFamily: MF, fontWeight: 800, fontSize: 40, color: "#fff", letterSpacing: 1, textShadow: "0 3px 14px rgba(0,0,0,0.7)", opacity: interpolate(f, [4, 18], [0, 1], { extrapolateRight: "clamp" }) }}>BỘ 3 THIÊN NHIÊN</div>
      </div>
    </AbsoluteFill>
  );
};

const CTAScene: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 16, stiffness: 80 } });
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const pulse = 1 + Math.sin(f / 9) * 0.032, btnGlow = 0.4 + Math.sin(f / 10) * 0.2, float = Math.sin(f / 27) * 8;
  return <AbsoluteFill style={{ background: SILK }}>
    <SoftGlow />
    <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center" }}>
      <Eyebrow delay={2}>VELVET SENSITIVE · 100ML</Eyebrow>
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 66, color: NAVY, lineHeight: 1.16, marginTop: 12 }}>DA MỊN MÀNG<br /><span style={{ color: MAGENTA }}>TỰ TIN TỎA SÁNG</span></div>
    </div>
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 92 }}>
      <div style={{ position: "absolute", bottom: 254, width: 320, height: 60, borderRadius: "50%", background: "radial-gradient(ellipse at 50% 40%, rgba(94,61,150,0.32), transparent 72%)", filter: "blur(5px)" }} />
      <Img src={staticFile("velvet_tube.png")} style={{ height: "42%", transform: `translateY(${float}px) rotate(-4deg) scale(${0.82 + intro * 0.18})`, opacity: intro, filter: "drop-shadow(0 22px 32px rgba(70,40,110,0.4))" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 216 }}>
      <div style={{ marginBottom: 16, display: "inline-flex", alignItems: "center", gap: 10, fontFamily: MF, fontWeight: 800, fontSize: 27, color: "#fff", background: "linear-gradient(135deg, #E0479B, #B12A72)", borderRadius: 999, padding: "8px 24px", boxShadow: "0 8px 18px rgba(180,40,110,0.4)", transform: `scale(${1 + Math.sin(f / 7) * 0.04})`, opacity: tIn(5) }}>ĐÃ BÁN 500+ · ƯU ĐÃI CÓ HẠN</div>
      <div style={{ position: "relative", transform: `scale(${pulse})`, opacity: tIn(10) }}>
        <div style={{ position: "absolute", inset: -14, borderRadius: 999, background: `radial-gradient(circle, ${PINK_LT}, transparent 70%)`, filter: "blur(24px)", opacity: 0.5 + btnGlow }} />
        <div style={{ position: "relative", overflow: "hidden", background: `linear-gradient(135deg, ${MAGENTA}, #B12A72)`, color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 52, padding: "23px 64px", borderRadius: 999, boxShadow: "0 18px 38px rgba(150,30,90,0.5)", border: "2.5px solid #fff" }}>
          <span style={{ position: "relative", zIndex: 2 }}>Đặt mua ngay <span style={{ display: "inline-block", transform: `translateX(${Math.sin(f / 7) * 7}px)` }}>→</span></span>
          <div style={{ position: "absolute", top: 0, left: `${interpolate(f % 78, [0, 78], [-45, 135])}%`, width: "34%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.5), transparent)", transform: "skewX(-16deg)" }} />
        </div>
      </div>
      <div style={{ marginTop: 24, display: "flex", gap: 11 }}>
        {["Chính hãng Nga", "Freeship", "Đổi trả 15 ngày"].map((t, i) => {
          const p = spring({ frame: f - (22 + i * 7), fps, config: { damping: 13, stiffness: 140 } });
          return <div key={i} style={{ fontFamily: MF, fontWeight: 700, fontSize: 28, color: NAVY, background: "rgba(255,253,255,0.95)", borderRadius: 999, padding: "9px 24px", border: `1.5px solid ${PURPLE_LT}`, boxShadow: "0 5px 12px rgba(70,40,110,0.15)", opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.5, 1])})` }}>{t}</div>;
        })}
      </div>
      <div style={{ marginTop: 14, fontFamily: MF, fontWeight: 700, fontSize: 25, color: NAVY, opacity: tIn(36) }}>Shop <span style={{ color: MAGENTA }}>Ceres Việt Nam</span> · 77.8k đánh giá · 133.5k theo dõi</div>
      <div style={{ marginTop: 7, fontFamily: MF, fontWeight: 700, fontSize: 24, color: NAVY, opacity: tIn(42) }}>Theo dõi Shop để nhận thêm ưu đãi</div>
    </AbsoluteFill>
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

// COMBO — bậc thang giá trị: Combo 2 (2 tube, hero) → Combo 3 (3 tube). Dựng từ tube thật, không lỗi 10ml.
const ComboScene: React.FC<{ dur: number }> = ({ dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const head = spring({ frame: f - 2, fps, config: { damping: 16 } });
  const heroIn = spring({ frame: f - 6, fps, config: { damping: 16, stiffness: 120 } });
  const arrowIn = spring({ frame: f - 26, fps, config: { damping: 13, stiffness: 140 } });
  const card2In = spring({ frame: f - 32, fps, config: { damping: 15, stiffness: 110 } });
  const pillIn = spring({ frame: f - 46, fps, config: { damping: 13, stiffness: 140 } });
  const kb = interpolate(f, [0, dur], [1.0, 1.03]);
  const tubes = (n: number, h: number) => Array.from({ length: n }).map((_, i) => (
    <Img key={i} src={staticFile("velvet_tube.png")} style={{ height: h, marginLeft: i ? -h * 0.14 : 0, filter: "drop-shadow(0 10px 18px rgba(70,40,110,0.3))", zIndex: n - i }} />
  ));
  return <AbsoluteFill style={{ background: SILK }}>
    <SoftGlow />
    <AbsoluteFill style={{ transform: `scale(${kb})` }}>
      <div style={{ position: "absolute", top: 150, width: "100%", textAlign: "center", opacity: Math.min(1, head * 1.3), transform: `translateY(${interpolate(head, [0, 1], [-14, 0])}px)` }}>
        <Eyebrow delay={3}>— ƯU ĐÃI COMBO —</Eyebrow>
        <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 60, color: NAVY, lineHeight: 1.12, marginTop: 12 }}>MUA CÀNG NHIỀU<br /><span style={{ color: MAGENTA }}>CÀNG TIẾT KIỆM</span></div>
      </div>
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: 92 }}>
        <div style={{ display: "flex", alignItems: "flex-end", gap: 4 }}>
          <div style={{ position: "relative", display: "flex", flexDirection: "column", alignItems: "center", opacity: Math.min(1, heroIn * 1.3), transform: `translateY(${interpolate(heroIn, [0, 1], [28, 0])}px) scale(${interpolate(heroIn, [0, 1], [0.85, 1])})` }}>
            <div style={{ position: "absolute", top: 30, width: 470, height: 470, borderRadius: "50%", background: `radial-gradient(circle, ${PINK_LT}, transparent 66%)`, filter: "blur(34px)", opacity: 0.5 }} />
            <div style={{ position: "relative" }}>
              <div style={{ position: "absolute", top: -18, left: "50%", transform: "translateX(-50%)", zIndex: 6, background: MAGENTA, color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 22, borderRadius: 999, padding: "8px 26px", whiteSpace: "nowrap", boxShadow: "0 8px 18px rgba(150,30,90,0.42)" }}>COMBO 2</div>
              <div style={{ background: "rgba(255,253,255,0.95)", borderRadius: 26, padding: "46px 34px 24px", border: `3px solid ${MAGENTA}`, boxShadow: "0 18px 42px rgba(70,40,110,0.3)", display: "flex", justifyContent: "center", alignItems: "flex-end" }}>{tubes(2, 392)}</div>
            </div>
            <div style={{ marginTop: 16, fontFamily: MF, fontWeight: 700, fontSize: 27, color: PURPLE_DK }}>Đủ dùng cả mùa · 100ml x2</div>
          </div>
          <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 54, color: MAGENTA, margin: "0 2px 130px", opacity: Math.min(1, arrowIn * 1.3), transform: `translateX(${Math.sin(f / 7) * 6}px) scale(${Math.max(0, arrowIn)})` }}>→</div>
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", marginBottom: 40, opacity: Math.min(1, card2In * 1.3), transform: `translateY(${interpolate(card2In, [0, 1], [28, 0])}px) scale(${interpolate(card2In, [0, 1], [0.85, 1])})` }}>
            <div style={{ position: "relative" }}>
              <div style={{ position: "absolute", top: -16, left: "50%", transform: "translateX(-50%)", zIndex: 6, background: `linear-gradient(135deg, ${PURPLE}, ${PURPLE_DK})`, color: "#fff", fontFamily: MF, fontWeight: 800, fontSize: 19, borderRadius: 999, padding: "7px 20px", whiteSpace: "nowrap" }}>COMBO 3</div>
              <div style={{ background: "rgba(255,253,255,0.95)", borderRadius: 22, padding: "36px 24px 18px", border: `2px solid ${PURPLE_DK}`, boxShadow: "0 10px 24px rgba(70,40,110,0.22)", display: "flex", justifyContent: "center", alignItems: "flex-end" }}>{tubes(3, 280)}</div>
            </div>
            <div style={{ marginTop: 16, fontFamily: MF, fontWeight: 800, fontSize: 23, color: "#fff", background: MAGENTA, borderRadius: 999, padding: "7px 22px", boxShadow: "0 8px 18px rgba(150,30,90,0.4)" }}>★ Tiết kiệm nhất</div>
          </div>
        </div>
      </AbsoluteFill>
      <div style={{ position: "absolute", bottom: 158, width: "100%", display: "flex", justifyContent: "center", opacity: Math.min(1, pillIn * 1.3), transform: `scale(${interpolate(pillIn, [0, 1], [0.6, 1])})` }}>
        <div style={{ fontFamily: MF, fontWeight: 700, fontSize: 28, color: NAVY, background: "rgba(255,253,255,0.95)", borderRadius: 999, padding: "11px 30px", border: `1.5px solid ${PURPLE_LT}`, boxShadow: "0 6px 16px rgba(70,40,110,0.16)" }}>Càng nhiều tuýp · giá càng tốt</div>
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const SHOTS: any[] = [
  { kind: "footage", src: "vfx_hook.mp4", cap: "Ngại diện áo hai dây vì lông tay_chân?", emph: ["ÁO HAI DÂY", "LÔNG"], grade: "hook", dur: 182, td: 12, trans: "slideU" },
  { kind: "product", dur: 155, td: 12, trans: "fade" },
  { kind: "compare", dur: 146, td: 12, trans: "fade" },
  { kind: "ingredients", dur: 188, td: 12, trans: "slideR" },
  { kind: "footage", src: "vfx_apply.mp4", cap: "Da mịn màng chỉ 4 bước, tại nhà", emph: ["4 BƯỚC"], grade: "warm", pills: ["Thoa kem", "Đợi 10'", "Gạt nhẹ", "Rửa sạch"], numbered: true, dur: 172, td: 12, trans: "wipeL" },
  { kind: "footage", src: "vfx_arm.mp4", cap: "Dịu nhẹ cho cả vùng nhạy_cảm", emph: ["NHẠY CẢM"], grade: "warm", pills: ["Nách", "Tay", "Chân", "Bikini"], dur: 128, td: 12, trans: "fade" },
  { kind: "footage", src: "vfx_result.mp4", cap: "Da mịn màng, tự tin tỏa_sáng mỗi ngày", emph: ["MỊN MÀNG", "TỎA SÁNG"], grade: "glow", dur: 168, td: 12, trans: "slideU" },
  { kind: "combo", dur: 184, td: 12, trans: "wipeU" },
  { kind: "cta", dur: 184 },
];
const NARR = [
  { src: "vo_vv1_p.mp3", at: 8 }, { src: "vo_vv2_p.mp3", at: 178 }, { src: "vo_vv3_p.mp3", at: 321 },
  { src: "vo_vv4_p.mp3", at: 455 }, { src: "vo_vv5_p.mp3", at: 631 }, { src: "vo_vv6_p.mp3", at: 791 },
  { src: "vo_vv7_p.mp3", at: 907 }, { src: "vo_vcombo_p.mp3", at: 1063 }, { src: "vo_vv8_p.mp3", at: 1235 },
];
const CUTS = [170, 313, 447, 623, 783, 899, 1055, 1227];

// Flash transition — vệt sáng nhanh tại điểm cut lớn (reveal sản phẩm / combo / CTA), cảm giác editor
const Flash: React.FC<{ peak?: number }> = ({ peak = 0.34 }) => {
  const f = useCurrentFrame();
  const op = interpolate(f, [0, 2, 8], [0, peak, 0], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ background: "#fff", opacity: op, pointerEvents: "none", mixBlendMode: "screen" }} />;
};

// KARAOKE — phụ đề pop từng cụm 1-2 chữ khớp giọng (style reviewer/CapCut), keyword bật màu
const KW_RE = /LÔNG|SẠCH|BƯỚC|BIKINI|NHẠY|MỊN|MÀNG|TỎA|SÁNG|ĐAU|RÁT|RẬM|DỊU/;
const KaraokeOverlay: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const a = KARAOKE_VV.find((c) => f >= c.s && f < c.e);
  if (!a) return null;
  const p = spring({ frame: f - a.s, fps, config: { damping: 12, stiffness: 220, mass: 0.5 } });
  const scale = interpolate(p, [0, 1], [0.66, 1]);
  const rise = interpolate(p, [0, 1], [16, 0]);
  const hot = KW_RE.test(a.t);
  return <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 232, pointerEvents: "none" }}>
    <div style={{ transform: `translateY(${rise}px) scale(${scale})`, fontFamily: MF, fontWeight: 900, fontSize: 80, letterSpacing: 1, textAlign: "center", lineHeight: 1.02, color: hot ? "#FF2E92" : "#fff", WebkitTextStroke: "1.5px rgba(24,10,44,0.9)", textShadow: "0 4px 16px rgba(12,4,30,0.9), 0 2px 4px rgba(12,4,30,0.95)", maxWidth: 940, padding: "0 40px" }}>{a.t}</div>
  </AbsoluteFill>;
};

const ShotView: React.FC<{ shot: any }> = ({ shot }) => {
  switch (shot.kind) {
    case "footage": return <FootageScene src={shot.src} cap={shot.cap} emph={shot.emph} grade={shot.grade} dur={shot.dur} pills={shot.pills} numbered={shot.numbered} />;
    case "product": return <ProductScene />;
    case "compare": return <ComparisonScene />;
    case "ingredients": return <IngredientMontage />;
    case "combo": return <ComboScene dur={shot.dur} />;
    default: return <CTAScene />;
  }
};

export const BrandFilm9: React.FC = () => {
  const children: React.ReactNode[] = [];
  SHOTS.forEach((s, i) => {
    children.push(<TransitionSeries.Sequence key={`s${i}`} durationInFrames={s.dur}><ShotView shot={s} /></TransitionSeries.Sequence>);
    if (i < SHOTS.length - 1) children.push(<TransitionSeries.Transition key={`t${i}`} presentation={transFor(s.trans)} timing={linearTiming({ durationInFrames: s.td ?? 10 })} />);
  });
  return (
    <AbsoluteFill style={{ backgroundColor: LAV }}>
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 40, 1050, 1200, 1226, 1240, 1360, 1411], [0, 0.09, 0.09, 0.115, 0.045, 0.15, 0.13, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {NARR.map((n, i) => <Sequence key={`v${i}`} from={n.at}><Audio src={staticFile(n.src)} /></Sequence>)}
      {CUTS.map((c, i) => <Sequence key={`w${i}`} from={c - 4} durationInFrames={24}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.13} /><Audio src={staticFile("sfx/impact.wav")} volume={0.18} /></Sequence>)}
      {[455, 521, 587].map((p, i) => <Sequence key={`pop${i}`} from={p} durationInFrames={16}><Audio src={staticFile("sfx/pop.wav")} volume={0.26} /></Sequence>)}
      {/* tap nhẹ theo từng chip 4 bước + vùng cơ thể */}
      {[639, 647, 655, 663, 799, 807, 815, 823].map((p, i) => <Sequence key={`tap${i}`} from={p} durationInFrames={12}><Audio src={staticFile("sfx/pop.wav")} volume={0.15} /></Sequence>)}
      {/* sparkle khi lộ chai + cảnh kết quả mịn màng */}
      {[174, 908].map((p, i) => <Sequence key={`sp${i}`} from={p} durationInFrames={36}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.2} /></Sequence>)}
      {[1061, 1089].map((p, i) => <Sequence key={`cpop${i}`} from={p} durationInFrames={16}><Audio src={staticFile("sfx/pop.wav")} volume={0.26} /></Sequence>)}
      <Sequence from={1195} durationInFrames={44}><Audio src={staticFile("sfx/riser.wav")} volume={0.28} /></Sequence>
      <Sequence from={1227} durationInFrames={20}><Audio src={staticFile("sfx/impact.wav")} volume={0.32} /></Sequence>
      <Sequence from={1231} durationInFrames={42}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.3} /></Sequence>
      <TransitionSeries>{children}</TransitionSeries>
      <GradeOverlay />
      {[170, 1055, 1227].map((c, i) => <Sequence key={`fl${i}`} from={c} durationInFrames={9}><Flash peak={c === 1227 ? 0.42 : 0.3} /></Sequence>)}
      <KaraokeOverlay />
      <Logo />
    </AbsoluteFill>
  );
};
