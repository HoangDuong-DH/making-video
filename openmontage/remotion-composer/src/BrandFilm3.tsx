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

// BRAND FILM 3 — kinetic text + người thật (đau/an toàn) + brand color, 0 coin
const GREEN = "#456809";
const SAGE = "#c3d7b5";
const VIOLET = "#6B4C8A";
const VIOLET_LT = "#9b86b3";
const ORANGE = "#E8932E";

const kb = (index: number, f: number, dur: number): React.CSSProperties => {
  const p = interpolate(f, [0, dur], [0, 1], { extrapolateRight: "clamp" });
  const zoomIn = index % 3 !== 0;
  const scale = zoomIn ? interpolate(p, [0, 1], [1.04, 1.22]) : interpolate(p, [0, 1], [1.22, 1.04]);
  const dir = index % 2 === 0 ? 1 : -1;
  const tx = dir * interpolate(p, [0, 1], [0, 42]);
  const ty = (index % 4 < 2 ? -1 : 1) * interpolate(p, [0, 1], [0, 30]);
  return { transform: `scale(${scale}) translate(${tx}px, ${ty}px)` };
};

// continuous camera push cho shot graphic tĩnh (g_mint bg) — luôn chuyển động, chống slideshow
const pushF = (f: number, dir = 1): React.CSSProperties => ({
  transform: `scale(${1.06 + f * 0.0012}) translate(${dir * f * 0.2}px, ${f * -0.12}px)`,
});

const Sweep: React.FC<{ from?: number }> = ({ from = 12 }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [from, from + 38], [-170, 175], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 0, left: `${x}%`, width: "42%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.16), transparent)", transform: "skewX(-12deg)" }} />
    </AbsoluteFill>
  );
};

// KINETIC caption — chữ bung từng từ, nhấn từ khoá (to + cam)
const KCap: React.FC<{ text: string; emph?: string[]; bottom?: number }> = ({ text, emph = [], bottom = 150 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.split(" ").map(function (w) { return w.replace(/_/g, String.fromCharCode(160)); }); // "_" = nbsp giữ cụm chữ trên 1 dòng, chống nhảy dòng mất nghĩa
  const clean = (w: string) => w.toUpperCase().replace(/[?!,.·]/g, "");
  return (
    <>
      <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(20,35,12,0.66), transparent 32%)" }} />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: bottom }}>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "baseline", gap: "12px 16px", maxWidth: 920, padding: "0 50px", fontFamily: BVP, textShadow: "0 2px 12px rgba(0,0,0,0.6)" }}>
          {words.map((w, i) => {
            const s = spring({ frame: f - 4 - i * 3, fps, config: { damping: 18, stiffness: 140 } });
            const em = emph.some((e) => clean(w).includes(e.toUpperCase()));
            return (
              <span key={i} style={{ display: "inline-block", opacity: Math.min(1, s * 1.4), transform: `translateY(${interpolate(s, [0, 1], [28, 0])}px) scale(${interpolate(s, [0, 1], [0.55, 1])})`, color: em ? "#FFCf6b" : "#fff", fontWeight: em ? 800 : 700, fontSize: em ? 70 : 58 }}>
                {w}
              </span>
            );
          })}
        </div>
      </AbsoluteFill>
    </>
  );
};

// người thật — đau (dark) / an toàn (warm)
const HumanShot: React.FC<{ src: string; cap: string; emph?: string[]; tone: string; dur: number; index: number }> = ({ src, cap, emph, tone, dur, index }) => {
  const filt = tone === "dark" ? "brightness(0.6) saturate(0.85) contrast(1.1)" : tone === "warm" ? "brightness(1.08) saturate(1.12) contrast(1.02)" : "brightness(0.92) saturate(0.9) contrast(1.04) hue-rotate(-6deg)";
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ ...kb(index, useCurrentFrame(), dur), filter: filt }}>
        <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      {tone === "dark" ? <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,15,8,0.4), rgba(10,15,8,0.2) 45%, rgba(10,15,8,0.55))" }} /> : null}
      <KCap text={cap} emph={emph} />
    </AbsoluteFill>
  );
};

const ProductI2V: React.FC<{ src: string; cap?: string; emph?: string[]; dur: number; index: number }> = ({ src, cap, emph, dur, index }) => (
  <AbsoluteFill style={{ backgroundColor: "#b8c9a8" }}>
    <AbsoluteFill style={kb(index, useCurrentFrame(), dur)}>
      <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ backgroundColor: "rgba(150,176,112,0.44)", mixBlendMode: "multiply" }} />
    <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 45%, transparent 52%, rgba(40,60,25,0.3))" }} />
    {cap ? <KCap text={cap} emph={emph} /> : null}
  </AbsoluteFill>
);

// HERO composite — chai SẮC NÉT (cutout) + mist THẬT (stock) blend screen ở vòi → "đang toả hương / xịt" mà ko softness AI
const SprayHero: React.FC<{ cap?: string; emph?: string[]; dur: number }> = ({ cap, emph, dur }) => {
  const f = useCurrentFrame();
  const mistOp = interpolate(f, [8, 28, dur - 14, dur], [0, 0.96, 0.96, 0.5], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: SAGE }}>
      <AbsoluteFill style={pushF(f, 1)}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(45,70,28,0.28), transparent 38%, rgba(45,70,28,0.3))" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <Img src={staticFile("cut_sachanh.png")} style={{ height: "84%", transform: `translateY(${-20 + Math.sin(f / 26) * 6}px) scale(${1.02 + f * 0.0004})`, filter: "drop-shadow(0 32px 36px rgba(20,40,10,0.5))" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: mistOp, mixBlendMode: "screen", pointerEvents: "none" }}>
        <OffthreadVideo src={staticFile("fx/mist.mp4")} style={{ position: "absolute", top: "14%", left: "-8%", width: "116%", height: "58%", objectFit: "cover" }} />
        <OffthreadVideo src={staticFile("fx/mist.mp4")} startFrom={45} style={{ position: "absolute", top: "24%", left: "-6%", width: "112%", height: "46%", objectFit: "cover", transform: "scaleX(-1)" }} />
      </AbsoluteFill>
      {cap ? <KCap text={cap} emph={emph} /> : null}
      <Sweep from={10} />
    </AbsoluteFill>
  );
};

const StarBadge: React.FC = () => (
  <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: VIOLET, color: "#fff", borderRadius: 999, padding: "10px 28px", fontFamily: BVP, fontWeight: 700, fontSize: 34, boxShadow: "0 6px 18px rgba(0,0,0,0.22)" }}>
    <span style={{ color: "#FFC83D", fontSize: 34 }}>★★★★★</span> 5.0
  </div>
);

const Check: React.FC = () => (
  <span style={{ display: "inline-flex", width: 34, height: 34, borderRadius: "50%", background: GREEN, color: "#fff", alignItems: "center", justifyContent: "center", fontWeight: 800, fontSize: 20, marginRight: 14, flex: "0 0 auto" }}>✓</span>
);

// texture macro + headline + bullets (kinetic)
const TextureText: React.FC<{ tex: string; big: string; sub: string; bullets: string[]; dur: number; index: number }> = ({ tex, big, sub, bullets, dur, index }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const pop = spring({ frame: f - 3, fps, config: { damping: 13, stiffness: 130 } });
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ ...kb(index, f, dur), filter: "brightness(1.04) saturate(1.12) contrast(1.02) sepia(0.08) hue-rotate(-6deg)" }}>
        <OffthreadVideo src={staticFile(tex)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ backgroundColor: "rgba(150,176,112,0.36)", mixBlendMode: "multiply" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(28,42,16,0.5), rgba(28,42,16,0.1) 45%, rgba(28,42,16,0.55))" }} />
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", padding: "0 60px" }}>
        <div style={{ opacity: Math.min(1, pop * 1.3), transform: `scale(${interpolate(pop, [0, 1], [0.7, 1])})`, textAlign: "center", color: "#fff", fontFamily: BVP, textShadow: "0 2px 14px rgba(0,0,0,0.5)" }}>
          <div style={{ fontSize: 92, fontWeight: 800, lineHeight: 1.18, whiteSpace: "pre-line" }}>{big}</div>
          <div style={{ fontSize: 38, letterSpacing: 4, fontWeight: 600, marginTop: 10, color: "#FFCf6b" }}>{sub}</div>
        </div>
        <div style={{ marginTop: 34 }}>
          {bullets.map((b, i) => {
            const bi = tIn(20 + i * 9);
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", marginBottom: 16, opacity: bi, transform: `translateX(${interpolate(bi, [0, 1], [-34, 0])}px)`, color: "#fff", fontFamily: BVP, fontSize: 46, fontWeight: 600, textShadow: "0 2px 8px rgba(0,0,0,0.4)" }}>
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

// branded — chai TO hơn, bố cục cân, 5★, kinetic headline
const Branded: React.FC<{ cutout: string; top: string; big: string; sub: string; bullets: string[]; size?: number }> = ({ cutout, top, big, sub, bullets, size = 0.66 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = spring({ frame: f - 2, fps, config: { damping: 200 } });
  const botY = Math.sin(f / 24) * 5;
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const bigPop = spring({ frame: f - 4, fps, config: { damping: 12, stiffness: 130 } });
  return (
    <AbsoluteFill style={{ backgroundColor: SAGE }}>
      <AbsoluteFill style={pushF(f, 1)}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(55,85,35,0.32), rgba(55,85,35,0.04) 40%, rgba(55,85,35,0.2))" }} />
      {/* product BIG, hơi lệch phải, chiếm khung */}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 120 }}>
        <Img src={staticFile(cutout)} style={{ height: `${size * 100}%`, transform: `translateY(${botY}px) scale(${1 + f * 0.0004}) rotate(${Math.sin(f / 42) * 1.1}deg)`, filter: "drop-shadow(0 30px 30px rgba(20,40,10,0.45))", opacity: o }} />
      </AbsoluteFill>
      {/* text overlay top */}
      <AbsoluteFill style={{ flexDirection: "column", alignItems: "center", paddingTop: 60 }}>
        <div style={{ opacity: Math.min(1, bigPop * 1.3), transform: `scale(${interpolate(bigPop, [0, 1], [0.72, 1])})`, textAlign: "center", color: "#fff", fontFamily: BVP, textShadow: "0 2px 14px rgba(0,0,0,0.3)" }}>
          <div style={{ fontSize: 36, letterSpacing: 5, fontWeight: 500 }}>{top}</div>
          <div style={{ fontSize: 112, fontWeight: 800, lineHeight: 1.02 }}>{big}</div>
          <div style={{ fontSize: 30, letterSpacing: 6, fontWeight: 500, opacity: 0.95 }}>{sub}</div>
          <div style={{ width: 130, height: 6, background: VIOLET_LT, borderRadius: 3, margin: "14px auto 0" }} />
        </div>
        <div style={{ marginTop: 16, opacity: tIn(10) }}><StarBadge /></div>
      </AbsoluteFill>
      {/* bullets bottom */}
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 80 }}>
        <div>
          {bullets.map((b, i) => {
            const bi = tIn(16 + i * 7);
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", marginBottom: 14, opacity: bi, transform: `translateX(${interpolate(bi, [0, 1], [-32, 0])}px)`, color: "#fff", fontFamily: BVP, fontSize: 46, fontWeight: 700, textShadow: "0 2px 10px rgba(0,0,0,0.5)" }}>
                <Check />{b}
              </div>
            );
          })}
        </div>
      </AbsoluteFill>
      <Sweep from={14} />
    </AbsoluteFill>
  );
};

const Chips: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scents = ["Sả chanh", "Cam sả", "Bạc hà", "Bạc hà lục", "Sả java", "Trà trắng", "Oải hương", "Rừng thông"];
  const pop = spring({ frame: f - 3, fps, config: { damping: 12, stiffness: 130 } });
  return (
    <AbsoluteFill style={{ backgroundColor: SAGE }}>
      <AbsoluteFill style={pushF(f, -1)}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(70,100,45,0.2)" }} />
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", padding: "0 50px", transform: `translateY(${Math.sin(f / 50) * 5}px)` }}>
        <div style={{ opacity: Math.min(1, pop * 1.3), transform: `scale(${interpolate(pop, [0, 1], [0.7, 1])})`, textAlign: "center", color: "#fff", fontFamily: BVP, textShadow: "0 2px 12px rgba(0,0,0,0.3)" }}>
          <div style={{ fontSize: 96, fontWeight: 800, lineHeight: 1.1 }}>8 SỰ LỰA CHỌN</div>
          <div style={{ fontSize: 40, fontWeight: 500, letterSpacing: 1, marginTop: 12 }}>mỗi loại — một công dụng &amp; hương riêng</div>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 16, marginTop: 44, maxWidth: 940 }}>
          {scents.map((s, i) => {
            const c = spring({ frame: f - (18 + i * 5), fps, config: { damping: 14, stiffness: 130 } });
            return (
              <div key={i} style={{ transform: `scale(${c})`, background: "#fff", color: VIOLET, fontFamily: BVP, fontWeight: 700, fontSize: 46, padding: "13px 34px", borderRadius: 999, boxShadow: "0 6px 16px rgba(0,0,0,0.18)", border: `2px solid ${VIOLET_LT}` }}>{s}</div>
            );
          })}
        </div>
      </AbsoluteFill>
      <Sweep from={16} />
    </AbsoluteFill>
  );
};

const CTA: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 4, fps, config: { damping: 14, stiffness: 110 } });
  const pulse = 1 + Math.sin(f / 8) * 0.03;
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  return (
    <AbsoluteFill style={{ backgroundColor: SAGE }}>
      <AbsoluteFill style={pushF(f, 1)}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(70,100,45,0.22)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ transform: `scale(${pop})`, textAlign: "center", color: "#fff", fontFamily: BVP, textShadow: "0 2px 14px rgba(0,0,0,0.32)" }}>
          <div style={{ opacity: tIn(8) }}><StarBadge /></div>
          <div style={{ fontSize: 74, fontWeight: 800, lineHeight: 1.16, marginTop: 18 }}>XUA ĐUỔI GIÁN KIẾN<br />AN TÂM TỪNG GÓC BẾP</div>
          <div style={{ transform: `scale(${pulse})`, background: ORANGE, color: "#3a2208", fontFamily: BVP, fontWeight: 800, fontSize: 54, padding: "22px 54px", borderRadius: 999, marginTop: 26, display: "inline-block", boxShadow: "0 12px 32px rgba(120,70,10,0.4)" }}>
            Đặt mua ngay →
          </div>
          <div style={{ fontSize: 38, fontWeight: 600, marginTop: 28, opacity: tIn(24), maxWidth: 880, lineHeight: 1.45 }}><span style={{ whiteSpace: "nowrap" }}>Hàng chính hãng</span> · <span style={{ whiteSpace: "nowrap" }}>Freeship toàn quốc</span> · <span style={{ whiteSpace: "nowrap" }}>Hoàn tiền 14 ngày</span></div>
          <div style={{ fontSize: 34, fontWeight: 700, letterSpacing: 3, marginTop: 22, opacity: tIn(30) }}>tdsc · tinhdausachanh.com</div>
        </div>
      </AbsoluteFill>
      <Sweep from={20} />
    </AbsoluteFill>
  );
};

const SHOTS: any[] = [
  // HOOK 3 beat ~10s: gián kiến → mất vệ sinh → ngại hoá chất (ghim vấn đề, dễ nhớ)
  { kind: "human", src: "stock/as_worried.mp4", cap: "Gián, kiến lại bò ra bếp?", emph: ["GIÁN", "KIẾN"], tone: "dark", dur: 100, trans: "slideR", td: 10 },
  { kind: "human", src: "stock/nook.mp4", cap: "Góc khuất tủ bếp, kiến_gián trú_ẩn", emph: ["KIẾN", "GIÁN"], tone: "dark", dur: 105, trans: "slideL", td: 10 },
  { kind: "human", src: "stock/as_cook.mp4", cap: "Mà ngại xịt hoá_chất ngay trong bếp", emph: ["HOÁ", "CHẤT"], tone: "cool", dur: 110, trans: "fade", td: 10 },
  { kind: "sprayhero", cap: "Đã có Xịt Tinh Dầu Sả_Chanh", emph: ["SẢ", "CHANH"], dur: 76, trans: "fade", td: 10 },
  { kind: "branded", cutout: "cut_sachanh.png", top: "XỊT TINH DẦU", big: "SẢ CHANH", sub: "LEMONGRASS", bullets: ["Xịt là thơm, không xộc mũi", "Tiện xịt mọi ngóc ngách"], size: 0.58, badge: { text: "GỐC THIÊN NHIÊN", color: "#456809", pos: "bl" }, dur: 96, trans: "slideL", td: 10 },
  { kind: "texture", tex: "stock/14_mist_spray.mp4", big: "XUA ĐUỔI\nCÔN TRÙNG", sub: "TỪ ĐẶC TÍNH TINH DẦU", bullets: ["Xịt nhẹ quanh khu vực bếp", "Trả lại không gian sạch sẽ"], badge: { text: "DỊU NHẸ · KHÔNG HẮC", color: "#3FA9A0", pos: "tr" }, dur: 118, trans: "fade", td: 10 },
  { kind: "texture", tex: "stock/lemongrass_macro.mp4", big: "KHỬ MÙI", sub: "TANH CÁ · DẦU MỠ", bullets: ["Lưu hương thơm lâu", "Cho bếp luôn dễ chịu"], badge: { text: "KHỬ MÙI TANH", color: "#0f6e56", pos: "tr" }, dur: 175, trans: "fade", td: 10 },
  { kind: "human", src: "stock/babycat.mp4", cap: "An toàn cho bé & thú_cưng", emph: ["AN", "TOÀN", "THÚ", "CƯNG"], tone: "warm", badge: { text: "BÉ & THÚ CƯNG", color: "#456809", pos: "tr" }, dur: 105, trans: "slideL", td: 10 },
  { kind: "chips", dur: 146, trans: "wipeR", td: 10 },
  { kind: "cta", dur: 164 },
];

// voice theo từng shot (frame tuyệt đối) + SFX whoosh tại điểm cắt — khớp với SHOTS ở trên
const NARR = [
  { src: "vo_n1_p.mp3", at: 8 }, { src: "vo_hyg_p.mp3", at: 98 }, { src: "vo_n2_p.mp3", at: 193 },
  { src: "vo_n3_p.mp3", at: 293 }, { src: "vo_n4_p.mp3", at: 359 }, { src: "vo_n5_p.mp3", at: 445 },
  { src: "vo_n6_p.mp3", at: 553 }, { src: "vo_n7_p.mp3", at: 718 }, { src: "vo_n8_p.mp3", at: 813 },
  { src: "vo_n9_p.mp3", at: 949 },
];
const CUTS = [90, 185, 285, 351, 437, 545, 710, 805, 941];

// cắt có momentum: push/slide giữ chuyển động qua cú cắt (chống slideshow); fade chỉ cho 2 khoảnh khắc mềm
const transFor = (name: string) => {
  if (name === "fade") return fade();
  if (name === "slideR") return slide({ direction: "from-right" });
  if (name === "slideL") return slide({ direction: "from-left" });
  if (name === "wipeB") return slide({ direction: "from-bottom" });
  if (name === "wipeR") return slide({ direction: "from-top" });
  return slide({ direction: "from-right" });
};

// badge-góc theo scene (Shopee-style sticker, không che chữ chính)
const SceneBadge: React.FC<{ badge: any }> = ({ badge }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - 12, fps, config: { damping: 11, stiffness: 140 } });
  const wob = Math.sin(f / 16) * 2;
  const tr = badge.pos === "tr", tl = badge.pos === "tl", br = badge.pos === "br", bl = badge.pos === "bl";
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: tr || tl ? 150 : undefined, bottom: br || bl ? 360 : undefined, right: tr || br ? 44 : undefined, left: tl || bl ? 44 : undefined, transform: `rotate(${-7 + wob}deg) scale(${Math.max(0, p)})` }}>
        <div style={{ background: badge.color, color: "#fff", fontFamily: BVP, fontWeight: 800, fontSize: 44, padding: "14px 30px", borderRadius: 16, border: "4px solid #fff", boxShadow: "0 10px 26px rgba(0,0,0,0.32)", whiteSpace: "nowrap" }}>✓ {badge.text}</div>
      </div>
    </AbsoluteFill>
  );
};

// GRADE điện ảnh toàn phim — vignette + wash màu đồng bộ + bloom + film grain động (gắn kết stock thành 1 thước phim)
const GradeOverlay: React.FC = () => {
  const f = useCurrentFrame();
  const gx = (f * 7) % 160, gy = (f * 13) % 160;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 80% 70% at 50% 44%, transparent 50%, rgba(10,20,5,0.52))" }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(150,170,90,0.10), rgba(80,50,20,0.09))", mixBlendMode: "soft-light" }} />
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 6%, rgba(255,240,205,0.12), transparent 42%)", mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ opacity: 0.08, mixBlendMode: "overlay", backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")`, backgroundPosition: `${gx}px ${gy}px` }} />
    </AbsoluteFill>
  );
};

const ShotView: React.FC<{ shot: any; index: number }> = ({ shot, index }) => {
  const f = useCurrentFrame();
  const punch = interpolate(f, [0, 7], [1.035, 1], { extrapolateRight: "clamp" });
  let inner: React.ReactNode;
  switch (shot.kind) {
    case "human": inner = <HumanShot src={shot.src} cap={shot.cap} emph={shot.emph} tone={shot.tone} dur={shot.dur} index={index} />; break;
    case "i2v": inner = <ProductI2V src={shot.src} cap={shot.cap} emph={shot.emph} dur={shot.dur} index={index} />; break;
    case "sprayhero": inner = <SprayHero cap={shot.cap} emph={shot.emph} dur={shot.dur} />; break;
    case "texture": inner = <TextureText tex={shot.tex} big={shot.big} sub={shot.sub} bullets={shot.bullets} dur={shot.dur} index={index} />; break;
    case "branded": inner = <Branded cutout={shot.cutout} top={shot.top} big={shot.big} sub={shot.sub} bullets={shot.bullets} size={shot.size} />; break;
    case "chips": inner = <Chips />; break;
    default: inner = <CTA />;
  }
  return (<AbsoluteFill style={{ transform: `scale(${punch})` }}>{inner}{shot.badge ? <SceneBadge badge={shot.badge} /> : null}</AbsoluteFill>);
};

export const BrandFilm3: React.FC = () => {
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
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 40, 1061, 1105], [0, 0.13, 0.13, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {NARR.map((n, i) => (
        <Sequence key={`v${i}`} from={n.at}>
          <Audio src={staticFile(n.src)} />
        </Sequence>
      ))}
      {CUTS.map((c, i) => (
        <Sequence key={`w${i}`} from={c} durationInFrames={20}>
          <Audio src={staticFile("sfx/whoosh.wav")} volume={0.3} />
        </Sequence>
      ))}
      <TransitionSeries>{children}</TransitionSeries>
      <GradeOverlay />
    </AbsoluteFill>
  );
};
