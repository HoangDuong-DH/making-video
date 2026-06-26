import {
  AbsoluteFill, Img, OffthreadVideo, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/BeVietnamPro";

const { fontFamily: BVP } = loadFont();

// SẢ CHANH FLASH — phong cách Shopee/TikTok native: nhạc+chữ+SFX dẫn nhịp, sản phẩm forward, offer đập mạnh, 0 stock người, 0 voice
const GREEN = "#456809";
const ORANGE = "#E8932E";
const RED = "#D0011B";
const GOLD = "#FFCf3b";
const SAGE = "#c3d7b5";

const punch = (f: number, amt = 0.12, dur = 8) => interpolate(f, [0, dur], [1 + amt, 1], { extrapolateRight: "clamp" });

// grade điện ảnh + grain (gắn kết)
const Grade: React.FC = () => {
  const f = useCurrentFrame();
  const gx = (f * 9) % 160, gy = (f * 13) % 160;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 84% 74% at 50% 46%, transparent 46%, rgba(8,16,4,0.58))" }} />
      <AbsoluteFill style={{ opacity: 0.07, mixBlendMode: "overlay", backgroundImage: `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='160' height='160'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.8' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E")`, backgroundPosition: `${gx}px ${gy}px` }} />
    </AbsoluteFill>
  );
};

// texture động + scrim cho chữ nổi
const TexBG: React.FC<{ src: string; tint?: string; dur: number; dir?: number }> = ({ src, tint = "rgba(18,28,8,0.52)", dur, dir = -1 }) => {
  const f = useCurrentFrame();
  const s = interpolate(f, [0, dur], [1.16, 1.32]);
  const tx = dir * interpolate(f, [0, dur], [0, 36]);
  return (
    <>
      <AbsoluteFill style={{ transform: `scale(${s}) translateX(${tx}px)`, filter: "saturate(1.12) contrast(1.05)" }}>
        <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(150,176,112,0.30)", mixBlendMode: "multiply" }} />
      <AbsoluteFill style={{ background: tint }} />
    </>
  );
};

// headline slam (từng dòng đập vào)
const Slam: React.FC<{ lines: { t: string; c?: string; s?: number; w?: number }[]; y?: "center" | "lower"; delay?: number }> = ({ lines, y = "center", delay = 0 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return (
    <AbsoluteFill style={{ flexDirection: "column", justifyContent: y === "center" ? "center" : "flex-end", alignItems: "center", padding: y === "center" ? "0 56px" : "0 56px 200px", fontFamily: BVP, textAlign: "center" }}>
      {lines.map((ln, i) => {
        const sp = spring({ frame: f - delay - i * 5, fps, config: { damping: 16, stiffness: 160 } });
        return (
          <div key={i} style={{
            fontSize: ln.s ?? 112, fontWeight: ln.w ?? 800, lineHeight: 1.2, color: ln.c ?? "#fff",
            opacity: Math.min(1, sp * 1.5),
            transform: `translateY(${interpolate(sp, [0, 1], [54, 0])}px) scale(${interpolate(sp, [0, 1], [0.66, 1])})`,
            textShadow: "0 4px 24px rgba(0,0,0,0.6)", letterSpacing: -1, whiteSpace: "pre-line",
          }}>{ln.t}</div>
        );
      })}
    </AbsoluteFill>
  );
};

const BadgeSlam: React.FC<{ text: string; color: string; rot?: number; top?: number; right?: number; left?: number; delay?: number }> = ({ text, color, rot = -8, top, right, left, delay = 6 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - delay, fps, config: { damping: 10, stiffness: 150 } });
  const wob = Math.sin(f / 14) * 2;
  return (
    <div style={{ position: "absolute", top, right, left, transform: `rotate(${rot + wob}deg) scale(${Math.max(0, p)})`, fontFamily: BVP }}>
      <div style={{ background: color, color: "#fff", fontWeight: 800, fontSize: 42, padding: "14px 30px", borderRadius: 18, border: "5px solid #fff", boxShadow: "0 12px 30px rgba(0,0,0,0.4)", whiteSpace: "nowrap" }}>✓ {text}</div>
    </div>
  );
};

// ---- SHOTS ----
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const blink = Math.sin(f / 5) > -0.3 ? 1 : 0.4;
  const s = interpolate(f, [0, 50], [1.12, 1.28]);
  return (
    <AbsoluteFill style={{ background: "#0e0a06", transform: `scale(${punch(f, 0.12)})` }}>
      <AbsoluteFill style={{ transform: `scale(${s})`, filter: "contrast(1.06) saturate(0.95)" }}>
        <OffthreadVideo src={staticFile("fx/pest.mp4")} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(22,8,4,0.5), rgba(22,8,4,0.12) 38%, rgba(22,8,4,0.74))" }} />
      <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: 200 }}>
        <div style={{ opacity: 0.86 + blink * 0.14, background: RED, color: "#fff", fontFamily: BVP, fontWeight: 800, fontSize: 38, letterSpacing: 4, padding: "11px 34px", borderRadius: 999, boxShadow: "0 8px 24px rgba(208,1,27,0.45)" }}>⚠ BÁO ĐỘNG BẾP NHÀ</div>
      </AbsoluteFill>
      <Slam lines={[{ t: "GIÁN, KIẾN", c: "#fff", s: 142 }, { t: "lại bò ra bếp?", c: GOLD, s: 64, w: 700 }]} />
    </AbsoluteFill>
  );
};

const Problem: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#0e1606", transform: `scale(${punch(f, 0.1)})` }}>
      <TexBG src="stock/14_mist_spray.mp4" dur={46} tint="rgba(14,22,6,0.5)" dir={1} />
      <Slam lines={[{ t: "Mà NGẠI xịt", c: "#fff", s: 96 }, { t: "HOÁ CHẤT", c: ORANGE, s: 140 }, { t: "ngay trong bếp?", c: "#fff", s: 56, w: 700 }]} />
    </AbsoluteFill>
  );
};

const ProductSlam: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = spring({ frame: f - 2, fps, config: { damping: 18, stiffness: 90 } });
  const mistOp = interpolate(f, [10, 28, 50, 60], [0, 0.78, 0.78, 0.45], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const zoom = interpolate(o, [0, 1], [0.4, 1]); // chai zoom nhỏ → lớn (scale=1 ↔ width 60%)
  return (
    <AbsoluteFill style={{ background: SAGE }}>
      <AbsoluteFill style={{ transform: `scale(${1.06 + f * 0.001})` }}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(40,64,20,0.34), transparent 30%, rgba(40,64,20,0.62))" }} />
      {/* chai: zoom nhỏ→60%, nâng lên để chừa đáy cho chữ */}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <Img src={staticFile("cut_camsa.png")} style={{ width: "60%", transform: `translateY(-150px) scale(${zoom})`, filter: "drop-shadow(0 34px 38px rgba(20,40,10,0.55))", opacity: Math.min(1, o * 1.4) }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: mistOp, mixBlendMode: "screen", pointerEvents: "none" }}>
        <OffthreadVideo src={staticFile("fx/mist.mp4")} muted style={{ position: "absolute", top: "4%", left: "-8%", width: "116%", height: "44%", objectFit: "cover" }} />
      </AbsoluteFill>
      {/* tên ở ĐÁY, không đè chai */}
      <Slam lines={[{ t: "XỊT TINH DẦU", c: "#fff", s: 48, w: 700 }, { t: "CAM SẢ", c: "#fff", s: 122 }]} y="lower" delay={8} />
      <BadgeSlam text="GỐC THỰC VẬT" color={GREEN} top={196} right={56} rot={8} delay={18} />
    </AbsoluteFill>
  );
};

const Benefit: React.FC<{ tex: string; lines: any[]; badge?: { t: string; c: string }; dir?: number }> = ({ tex, lines, badge, dir = -1 }) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: "#0e1606", transform: `scale(${punch(f, 0.1)})` }}>
      <TexBG src={tex} dur={44} dir={dir} />
      <Slam lines={lines} />
      {badge ? <BadgeSlam text={badge.t} color={badge.c} top={250} left={56} rot={-8} delay={10} /> : null}
    </AbsoluteFill>
  );
};

const ProductMulti: React.FC = () => {
  const f = useCurrentFrame();
  // 3 punch-zoom crisp cuts vào cùng cutout (nozzle / full / label)
  const seg = f < 18 ? 0 : f < 36 ? 1 : 2;
  const lf = seg === 0 ? f : seg === 1 ? f - 18 : f - 36;
  const cfg = [
    { scale: 2.2, x: -8, y: -34 },   // nozzle
    { scale: 1.25, x: 0, y: 0 },     // full
    { scale: 2.0, x: 4, y: 18 },     // label
  ][seg];
  const pz = cfg.scale * interpolate(lf, [0, 10], [1.08, 1], { extrapolateRight: "clamp" });
  const cap = ["Vòi xịt tiện tay", "100 · 250 · 500 ml", "Gốc thực vật · dịu nhẹ"][seg];
  const capPop = interpolate(lf, [0, 6], [0.55, 1], { extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ background: SAGE }}>
      <AbsoluteFill style={{ transform: `scale(${1.08 + f * 0.001})` }}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(40,64,20,0.28)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", overflow: "hidden" }}>
        <Img src={staticFile("cut_camsa.png")} style={{ width: "62%", transform: `translate(${cfg.x}%, ${cfg.y}%) scale(${pz})`, filter: "drop-shadow(0 30px 34px rgba(20,40,10,0.5))" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 180, fontFamily: BVP }}>
        <div style={{ transform: `scale(${capPop})`, background: "rgba(14,28,7,0.52)", border: "1.5px solid rgba(255,255,255,0.42)", color: "#fff", fontWeight: 700, fontSize: 44, padding: "12px 36px", borderRadius: 999 }}>{cap}</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Proof: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 2, fps, config: { damping: 12, stiffness: 130 } });
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  return (
    <AbsoluteFill style={{ background: SAGE, transform: `scale(${punch(f, 0.08)})` }}>
      <AbsoluteFill style={{ transform: `scale(${1.08 + f * 0.001})` }}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(40,64,20,0.34)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", fontFamily: BVP, textAlign: "center" }}>
        <div style={{ transform: `scale(${pop})` }}>
          <div style={{ color: GOLD, fontSize: 70 }}>★★★★★</div>
          <div style={{ color: "#fff", fontSize: 150, fontWeight: 800, lineHeight: 1, textShadow: "0 4px 20px rgba(0,0,0,0.4)" }}>5.0</div>
          <div style={{ color: "#fff", fontSize: 46, fontWeight: 700, opacity: tIn(14) }}>khách hàng YÊU THÍCH</div>
          <div style={{ marginTop: 22, display: "inline-block", background: "rgba(255,255,255,0.14)", border: "1.5px solid rgba(255,255,255,0.62)", color: "#fff", fontWeight: 700, fontSize: 38, padding: "11px 30px", borderRadius: 999, opacity: tIn(24) }}>Gốc thực vật · Dịu nhẹ</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Scents: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const scents = ["Sả chanh", "Cam sả", "Quế", "Bạc hà", "Oải hương", "Sả java", "Hương nhu", "Tràm"];
  const pop = spring({ frame: f - 2, fps, config: { damping: 12, stiffness: 130 } });
  return (
    <AbsoluteFill style={{ background: SAGE, transform: `scale(${punch(f, 0.08)})` }}>
      <AbsoluteFill style={{ transform: `scale(${1.08 + f * 0.001})` }}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(40,64,20,0.3)" }} />
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", padding: "0 50px", fontFamily: BVP }}>
        <div style={{ transform: `scale(${pop})`, color: "#fff", fontSize: 116, fontWeight: 800, textShadow: "0 3px 16px rgba(0,0,0,0.35)" }}>8 MÙI HƯƠNG</div>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 16, marginTop: 38, maxWidth: 940 }}>
          {scents.map((s, i) => {
            const c = spring({ frame: f - (10 + i * 4), fps, config: { damping: 14, stiffness: 140 } });
            return <div key={i} style={{ transform: `scale(${c})`, background: "rgba(255,255,255,0.14)", border: "1.5px solid rgba(255,255,255,0.55)", color: "#fff", fontWeight: 700, fontSize: 42, padding: "11px 28px", borderRadius: 999 }}>{s}</div>;
          })}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const Offer: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 18, stiffness: 130 } });
  const pop = spring({ frame: f - 2, fps, config: { damping: 16, stiffness: 120 } });
  return (
    <AbsoluteFill style={{ background: "linear-gradient(165deg, #34520f, #1f350a 58%, #131f08)" }}>
      {/* sản phẩm mờ phía sau — sang + lấp khoảng trống */}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", opacity: 0.18 }}>
        <Img src={staticFile("cut_camsa.png")} style={{ width: "74%", transform: `translateY(-30px) scale(${1.02 + f * 0.0003})`, filter: "blur(3px)" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 72% 62% at 50% 50%, transparent 38%, rgba(8,16,4,0.55))" }} />
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", fontFamily: BVP, textAlign: "center", padding: "0 80px" }}>
        <div style={{ opacity: tIn(2), color: GOLD, fontSize: 34, fontWeight: 700, letterSpacing: 7, border: `2px solid ${GOLD}`, padding: "9px 30px", borderRadius: 999 }}>ƯU ĐÃI HÔM NAY</div>
        <div style={{ transform: `scale(${pop})`, marginTop: 28, color: "#fff", fontSize: 92, fontWeight: 800, lineHeight: 1.12 }}>GIẢM <span style={{ color: GOLD }}>50%</span></div>
        <div style={{ marginTop: 16, opacity: tIn(12) }}>
          <div style={{ color: "#aec48f", fontSize: 46, fontWeight: 600, textDecoration: "line-through" }}>195.998₫</div>
          <div style={{ color: GOLD, fontSize: 158, fontWeight: 800, lineHeight: 1.08, textShadow: "0 6px 26px rgba(0,0,0,0.45)" }}>97.999₫</div>
        </div>
        <div style={{ width: 120, height: 3, background: "rgba(255,255,255,0.35)", borderRadius: 2, marginTop: 24, opacity: tIn(18) }} />
        <div style={{ marginTop: 24, display: "flex", gap: 14, justifyContent: "center", flexWrap: "wrap", opacity: tIn(22) }}>
          {["Voucher 30k", "Freeship", "Hoàn tiền 7 ngày"].map((c, i) => (
            <span key={i} style={{ border: "1.5px solid rgba(255,255,255,0.55)", color: "#fff", fontWeight: 600, fontSize: 30, padding: "9px 24px", borderRadius: 999 }}>{c}</span>
          ))}
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const CTA: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 2, fps, config: { damping: 14, stiffness: 120 } });
  const pulse = 1 + Math.sin(f / 6) * 0.045;
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  return (
    <AbsoluteFill style={{ background: SAGE }}>
      <AbsoluteFill style={{ transform: `scale(${1.06 + f * 0.0012})` }}>
        <Img src={staticFile("bg/g_mint.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "rgba(30,50,14,0.4)" }} />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", fontFamily: BVP, textAlign: "center" }}>
        <div style={{ transform: `scale(${pop})` }}>
          <div style={{ color: "#fff", fontSize: 96, fontWeight: 800, lineHeight: 1.16, textShadow: "0 4px 20px rgba(0,0,0,0.4)" }}>ĐẶT NGAY<br />HÔM NAY!</div>
          <div style={{ transform: `scale(${pulse})`, background: ORANGE, color: "#2a1806", fontWeight: 800, fontSize: 52, padding: "22px 56px", borderRadius: 999, marginTop: 28, display: "inline-block", boxShadow: "0 14px 36px rgba(120,70,10,0.45)" }}>Thêm vào giỏ — 97.999₫ →</div>
          <div style={{ color: "#fff", fontSize: 38, fontWeight: 700, marginTop: 28, opacity: tIn(20) }}>Freeship toàn quốc · Số lượng có hạn!</div>
          <div style={{ color: GOLD, fontSize: 34, fontWeight: 800, letterSpacing: 3, marginTop: 18, opacity: tIn(28) }}>tdsc · tinhdausachanh.com</div>
        </div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

const SH: { c: React.FC; from: number; dur: number }[] = [
  { c: Hook, from: 0, dur: 50 },
  { c: Problem, from: 50, dur: 46 },
  { c: ProductSlam, from: 96, dur: 60 },
  { c: () => <Benefit tex="stock/02_orange_macro_hq.mp4" dir={-1} lines={[{ t: "XUA ĐUỔI", c: "#fff", s: 130 }, { t: "BẰNG HƯƠNG", c: GOLD, s: 96 }, { t: "không phải hoá chất", c: "#fff", s: 46, w: 700 }]} badge={{ t: "DỊU NHẸ · AN TOÀN", c: "#3FA9A0" }} />, from: 156, dur: 44 },
  { c: () => <Benefit tex="stock/14_mist_spray.mp4" dir={1} lines={[{ t: "KHỬ MÙI TANH", c: "#fff", s: 104 }, { t: "AN TOÀN CHO BÉ", c: GOLD, s: 92 }, { t: "& cả nhà", c: "#fff", s: 54, w: 700 }]} badge={{ t: "KHỬ MÙI", c: "#0f6e56" }} />, from: 200, dur: 44 },
  { c: ProductMulti, from: 244, dur: 54 },
  { c: Proof, from: 298, dur: 48 },
  { c: Scents, from: 346, dur: 50 },
  { c: Offer, from: 396, dur: 96 },
  { c: CTA, from: 492, dur: 92 },
];

export const BrandFilm4: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#0e1606" }}>
      {SH.map((s, i) => (
        <Sequence key={i} from={s.from} durationInFrames={s.dur}>
          <s.c />
        </Sequence>
      ))}
      <Grade />
      {/* AUDIO: nhạc bed + SFX bắt nhịp (không voice) */}
      <Audio src={staticFile("bgm.mp3")} volume={(f) => {
        const base = interpolate(f, [0, 24, 552, 584], [0, 0.44, 0.44, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
        const inVO = (f >= 2 && f <= 118) || (f >= 396 && f <= 575);
        return base * (inVO ? 0.4 : 1);
      }} />
      {/* VO ngắn-gắt: hook + offer + CTA */}
      <Sequence from={2}><Audio src={staticFile("vo_hook_p.mp3")} volume={1} /></Sequence>
      <Sequence from={396}><Audio src={staticFile("vo_offer_p.mp3")} volume={1} /></Sequence>
      <Sequence from={498}><Audio src={staticFile("vo_cta_p.mp3")} volume={1} /></Sequence>
      <Sequence from={0} durationInFrames={30}><Audio src={staticFile("sfx/impact.wav")} volume={0.7} /></Sequence>
      <Sequence from={50} durationInFrames={20}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.5} /></Sequence>
      <Sequence from={96} durationInFrames={30}><Audio src={staticFile("sfx/impact.wav")} volume={0.7} /></Sequence>
      <Sequence from={96} durationInFrames={20}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.55} /></Sequence>
      <Sequence from={156} durationInFrames={16}><Audio src={staticFile("sfx/pop.wav")} volume={0.5} /></Sequence>
      <Sequence from={200} durationInFrames={16}><Audio src={staticFile("sfx/pop.wav")} volume={0.5} /></Sequence>
      <Sequence from={244} durationInFrames={20}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.5} /></Sequence>
      <Sequence from={298} durationInFrames={20}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.55} /></Sequence>
      <Sequence from={380} durationInFrames={20}><Audio src={staticFile("sfx/riser.wav")} volume={0.55} /></Sequence>
      <Sequence from={396} durationInFrames={30}><Audio src={staticFile("sfx/impact.wav")} volume={0.8} /></Sequence>
      <Sequence from={492} durationInFrames={30}><Audio src={staticFile("sfx/impact.wav")} volume={0.65} /></Sequence>
    </AbsoluteFill>
  );
};
