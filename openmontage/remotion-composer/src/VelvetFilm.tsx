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

// VELVET FILM — cùng HỆ THỐNG (component + 7 khối) như Sả Chanh, chỉ đổi THEME hồng + asset + SHOTS
const PINK = "#E5006D";
const PINK_DK = "#9c0049";
const PURPLE = "#7B3FA0";
const GOLD = "#F2B705";
const BG = "linear-gradient(155deg, #FCE6F1 0%, #F4C9E6 45%, #E7C2EE 100%)";

const kb = (index: number, f: number, dur: number): React.CSSProperties => {
  const p = interpolate(f, [0, dur], [0, 1], { extrapolateRight: "clamp" });
  const zoomIn = index % 3 !== 0;
  const scale = zoomIn ? interpolate(p, [0, 1], [1.04, 1.22]) : interpolate(p, [0, 1], [1.22, 1.04]);
  const dir = index % 2 === 0 ? 1 : -1;
  const tx = dir * interpolate(p, [0, 1], [0, 42]);
  const ty = (index % 4 < 2 ? -1 : 1) * interpolate(p, [0, 1], [0, 30]);
  return { transform: `scale(${scale}) translate(${tx}px, ${ty}px)` };
};

// drifting glow → chuyển động liên tục cho shot nền-gradient tĩnh (chống slideshow)
const GlowFX: React.FC = () => {
  const f = useCurrentFrame();
  const x = 32 + Math.sin(f / 68) * 20;
  const y = 36 + Math.cos(f / 88) * 16;
  const s2 = 1 + Math.sin(f / 60) * 0.05;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${x}% ${y}%, rgba(255,255,255,0.5), transparent 46%)`, transform: `scale(${s2})` }} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${100 - x}% ${82 - y}%, rgba(229,0,109,0.12), transparent 50%)` }} />
    </AbsoluteFill>
  );
};

const Sweep: React.FC<{ from?: number }> = ({ from = 12 }) => {
  const f = useCurrentFrame();
  const x = interpolate(f, [from, from + 38], [-170, 175], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: 0, left: `${x}%`, width: "42%", height: "100%", background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.28), transparent)", transform: "skewX(-12deg)" }} />
    </AbsoluteFill>
  );
};

const KCap: React.FC<{ text: string; emph?: string[] }> = ({ text, emph = [] }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const words = text.split(" ");
  const clean = (w: string) => w.toUpperCase().replace(/[?!,.·]/g, "");
  return (
    <>
      <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(60,10,40,0.66), transparent 32%)" }} />
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 150 }}>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", alignItems: "baseline", gap: "2px 14px", maxWidth: 940, padding: "0 50px", fontFamily: BVP, textShadow: "0 2px 12px rgba(0,0,0,0.6)" }}>
          {words.map((w, i) => {
            const s = spring({ frame: f - 4 - i * 3, fps, config: { damping: 13, stiffness: 150 } });
            const em = emph.some((e) => clean(w).includes(e.toUpperCase()));
            return (
              <span key={i} style={{ display: "inline-block", opacity: Math.min(1, s * 1.4), transform: `translateY(${interpolate(s, [0, 1], [28, 0])}px) scale(${interpolate(s, [0, 1], [0.55, 1])})`, color: em ? "#FF73B5" : "#fff", fontWeight: em ? 800 : 700, fontSize: em ? 62 : 50 }}>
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
  const filt = tone === "dark" ? "brightness(0.62) saturate(0.9) contrast(1.1)" : tone === "warm" ? "brightness(1.08) saturate(1.1) contrast(1.02)" : "brightness(0.98) saturate(1.0) contrast(1.03)";
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <AbsoluteFill style={{ ...kb(index, useCurrentFrame(), dur), filter: filt }}>
        <OffthreadVideo src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <KCap text={cap} emph={emph} />
    </AbsoluteFill>
  );
};

const ImgShot: React.FC<{ img: string; cap: string; emph?: string[]; dur: number; index: number }> = ({ img, cap, emph, dur, index }) => (
  <AbsoluteFill style={{ backgroundColor: "#000" }}>
    <AbsoluteFill style={{ ...kb(index, useCurrentFrame(), dur), filter: "brightness(0.8) saturate(1.0) contrast(1.06)" }}>
      <Img src={staticFile(img)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
    <KCap text={cap} emph={emph} />
  </AbsoluteFill>
);

const StarBadge: React.FC = () => (
  <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: PINK, color: "#fff", borderRadius: 999, padding: "9px 24px", fontFamily: BVP, fontWeight: 700, fontSize: 30, boxShadow: "0 6px 18px rgba(150,0,70,0.3)" }}>
    <span style={{ color: "#FFC83D", fontSize: 30 }}>★★★★★</span> 4.7
  </div>
);

const Check: React.FC = () => (
  <span style={{ display: "inline-flex", width: 34, height: 34, borderRadius: "50%", background: PINK, color: "#fff", alignItems: "center", justifyContent: "center", fontWeight: 800, fontSize: 20, marginRight: 14, flex: "0 0 auto" }}>✓</span>
);

const Branded: React.FC<{ cutout: string; top: string; big: string; sub: string; bullets: string[]; size?: number }> = ({ cutout, top, big, sub, bullets, size = 0.5 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const o = spring({ frame: f - 2, fps, config: { damping: 200 } });
  const botY = Math.sin(f / 24) * 5;
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const bigPop = spring({ frame: f - 4, fps, config: { damping: 12, stiffness: 130 } });
  return (
    <AbsoluteFill style={{ background: BG }}>
      <GlowFX />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", paddingTop: 150 }}>
        <Img src={staticFile(cutout)} style={{ width: `${size * 100}%`, transform: `translateY(${botY}px) scale(${1 + f * 0.0004}) rotate(${Math.sin(f / 44) * 1}deg)`, filter: "drop-shadow(0 28px 30px rgba(120,40,90,0.35))", opacity: o }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ flexDirection: "column", alignItems: "center", paddingTop: 64 }}>
        <div style={{ opacity: Math.min(1, bigPop * 1.3), transform: `scale(${interpolate(bigPop, [0, 1], [0.72, 1])})`, textAlign: "center", fontFamily: BVP }}>
          <div style={{ fontSize: 30, letterSpacing: 5, fontWeight: 600, color: PURPLE }}>{top}</div>
          <div style={{ fontSize: 120, fontWeight: 800, lineHeight: 1, color: PINK }}>{big}</div>
          <div style={{ fontSize: 26, letterSpacing: 5, fontWeight: 600, color: PURPLE }}>{sub}</div>
          <div style={{ width: 130, height: 6, background: PINK, borderRadius: 3, margin: "14px auto 0" }} />
        </div>
        <div style={{ marginTop: 16, opacity: tIn(10) }}><StarBadge /></div>
      </AbsoluteFill>
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 84 }}>
        <div>
          {bullets.map((b, i) => {
            const bi = tIn(16 + i * 7);
            return (
              <div key={i} style={{ display: "flex", alignItems: "center", marginBottom: 14, opacity: bi, transform: `translateX(${interpolate(bi, [0, 1], [-32, 0])}px)`, color: PINK_DK, fontFamily: BVP, fontSize: 38, fontWeight: 700 }}>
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
  const areas = ["Nách", "Chân", "Tay", "Bikini", "Body"];
  const pop = spring({ frame: f - 3, fps, config: { damping: 12, stiffness: 130 } });
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  return (
    <AbsoluteFill style={{ background: BG }}>
      <GlowFX />
      <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "center", padding: "0 50px" }}>
        <div style={{ opacity: Math.min(1, pop * 1.3), transform: `scale(${interpolate(pop, [0, 1], [0.7, 1])})`, textAlign: "center", fontFamily: BVP }}>
          <div style={{ fontSize: 88, fontWeight: 800, lineHeight: 1.05, color: PINK }}>DÙNG ĐƯỢC<br />MỌI VÙNG</div>
        </div>
        <div style={{ display: "flex", flexWrap: "wrap", justifyContent: "center", gap: 16, marginTop: 40, maxWidth: 900 }}>
          {areas.map((s, i) => {
            const c = spring({ frame: f - (18 + i * 5), fps, config: { damping: 14, stiffness: 130 } });
            return (
              <div key={i} style={{ transform: `scale(${c})`, background: "#fff", color: PINK, fontFamily: BVP, fontWeight: 700, fontSize: 42, padding: "12px 34px", borderRadius: 999, boxShadow: "0 6px 16px rgba(150,0,70,0.18)", border: `2px solid ${PINK}` }}>{s}</div>
            );
          })}
        </div>
        <div style={{ marginTop: 40, opacity: tIn(34), color: PURPLE, fontFamily: BVP, fontWeight: 700, fontSize: 38, textAlign: "center" }}>Chính hãng Nga · tem phụ tiếng Việt</div>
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
    <AbsoluteFill style={{ background: BG }}>
      <GlowFX />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ transform: `scale(${pop})`, textAlign: "center", fontFamily: BVP }}>
          <div style={{ opacity: tIn(8) }}><StarBadge /></div>
          <div style={{ fontSize: 84, fontWeight: 800, lineHeight: 1.05, marginTop: 18, color: PINK }}>ĐẶT NGAY<br />HÔM NAY</div>
          <div style={{ transform: `scale(${pulse})`, background: PINK, color: "#fff", fontFamily: BVP, fontWeight: 800, fontSize: 46, padding: "20px 48px", borderRadius: 999, marginTop: 26, display: "inline-block", boxShadow: "0 12px 32px rgba(150,0,70,0.42)" }}>
            Mua ngay — chỉ 118.999₫ →
          </div>
          <div style={{ fontSize: 32, fontWeight: 700, marginTop: 26, color: PURPLE, opacity: tIn(24) }}>Giảm 50% · Freeship · Số lượng có hạn!</div>
        </div>
      </AbsoluteFill>
      <Sweep from={20} />
    </AbsoluteFill>
  );
};

const ProofCard: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 3, fps, config: { damping: 12, stiffness: 130 } });
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const sold = Math.round(spring({ frame: f - 12, fps, config: { damping: 200 } }) * 548);
  return (
    <AbsoluteFill style={{ background: BG }}>
      <GlowFX />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", fontFamily: BVP, textAlign: "center" }}>
        <div style={{ transform: `scale(${pop})` }}>
          <div style={{ opacity: tIn(4) }}><StarBadge /></div>
          <div style={{ fontSize: 136, fontWeight: 800, color: PINK, lineHeight: 1, marginTop: 16 }}>{sold}+</div>
          <div style={{ fontSize: 44, fontWeight: 700, color: PURPLE }}>khách đã mua</div>
          <div style={{ marginTop: 26, fontSize: 36, fontWeight: 700, color: PINK_DK, opacity: tIn(22) }}>Chính hãng Nga · Trả hàng 15 ngày</div>
        </div>
      </AbsoluteFill>
      <Sweep from={14} />
    </AbsoluteFill>
  );
};

const OfferCard: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame: f - 3, fps, config: { damping: 12, stiffness: 120 } });
  const pulse = 1 + Math.sin(f / 7) * 0.04;
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  return (
    <AbsoluteFill style={{ background: "linear-gradient(155deg, #E5006D, #9c0049 60%, #7B3FA0)" }}>
      <GlowFX />
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", fontFamily: BVP, color: "#fff", textAlign: "center" }}>
        <div style={{ transform: `scale(${pop})` }}>
          <div style={{ transform: `scale(${pulse})`, background: GOLD, color: "#7a0038", fontWeight: 800, fontSize: 58, padding: "10px 36px", borderRadius: 18, display: "inline-block" }}>GIẢM SỐC 50%</div>
          <div style={{ marginTop: 22, fontSize: 42, fontWeight: 600, textDecoration: "line-through", opacity: 0.85 }}>237.998₫</div>
          <div style={{ fontSize: 132, fontWeight: 800, lineHeight: 1, color: GOLD }}>118.999₫</div>
          <div style={{ marginTop: 22, display: "flex", gap: 12, justifyContent: "center", flexWrap: "wrap", opacity: tIn(16) }}>
            {["+ Voucher 50k", "Freeship", "Hoàn tiền 15 ngày"].map((c, i) => (
              <span key={i} style={{ background: "rgba(255,255,255,0.95)", color: PINK_DK, fontWeight: 700, fontSize: 30, padding: "8px 22px", borderRadius: 999 }}>{c}</span>
            ))}
          </div>
        </div>
      </AbsoluteFill>
      <Sweep from={10} />
    </AbsoluteFill>
  );
};

const SHOTS: any[] = [
  { kind: "human", src: "vstock/vl_shave.mp4", cap: "Lông tay, chân — ngại diện đồ?", emph: ["NGẠI"], tone: "cool", dur: 80, trans: "fade", td: 7 },
  { kind: "img", img: "velvet_pain.jpg", cap: "Cạo, wax — đau rát, thâm da!", emph: ["ĐAU", "RÁT"], dur: 80, trans: "wipeB", td: 10 },
  { kind: "branded", cutout: "cut_velvet.png", top: "KEM TẨY LÔNG", big: "VELVET", sub: "SENSITIVE · DA NHẠY CẢM", bullets: ["Sạch lông chỉ 10 phút", "Mịn như nhung, không đau rát"], badge: { text: "DA NHẠY CẢM", color: "#6B4C8A", pos: "bl" }, dur: 118, trans: "slideR", td: 9 },
  { kind: "human", src: "vstock/vl_applyleg.mp4", cap: "Thoa kem · chỉ 10 PHÚT", emph: ["10", "PHÚT"], tone: "warm", badge: { text: "CHỈ 10 PHÚT", color: "#E5006D", pos: "tr" }, dur: 90, trans: "fade", td: 7 },
  { kind: "human", src: "vstock/vl_legs.mp4", cap: "Gạt nhẹ — lông sạch bong, da mịn", emph: ["SẠCH"], tone: "warm", badge: { text: "DA MỊN MÀNG", color: "#6B4C8A", pos: "tr" }, dur: 84, trans: "slideL", td: 9 },
  { kind: "human", src: "vstock/vl_cream.mp4", cap: "Chiết xuất ô-liu · hoa cúc · vitamin E", emph: ["VITAMIN"], tone: "warm", badge: { text: "DƯỠNG ẨM DỊU DA", color: "#E5006D", pos: "tr" }, dur: 90, trans: "fade", td: 7 },
  { kind: "chips", dur: 98, trans: "wipeR", td: 10 },
  { kind: "proof", dur: 98, trans: "fade", td: 7 },
  { kind: "offer", dur: 118, trans: "fade", td: 7 },
  { kind: "cta", dur: 128 },
];

const transFor = (name: string) => {
  if (name === "slideR") return slide({ direction: "from-right" });
  if (name === "slideL") return slide({ direction: "from-left" });
  if (name === "wipeB") return slide({ direction: "from-bottom" });
  if (name === "wipeR") return slide({ direction: "from-top" });
  return fade();
};

const SceneBadge: React.FC<{ badge: any }> = ({ badge }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: f - 12, fps, config: { damping: 11, stiffness: 140 } });
  const wob = Math.sin(f / 16) * 2;
  const tr = badge.pos === "tr", tl = badge.pos === "tl", br = badge.pos === "br", bl = badge.pos === "bl";
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", top: tr || tl ? 150 : undefined, bottom: br || bl ? 360 : undefined, right: tr || br ? 44 : undefined, left: tl || bl ? 44 : undefined, transform: `rotate(${-7 + wob}deg) scale(${Math.max(0, p)})` }}>
        <div style={{ background: badge.color, color: "#fff", fontFamily: BVP, fontWeight: 800, fontSize: 38, padding: "13px 26px", borderRadius: 16, border: "4px solid #fff", boxShadow: "0 10px 26px rgba(0,0,0,0.32)", whiteSpace: "nowrap" }}>✓ {badge.text}</div>
      </div>
    </AbsoluteFill>
  );
};

const ShotView: React.FC<{ shot: any; index: number }> = ({ shot, index }) => {
  let inner: React.ReactNode;
  switch (shot.kind) {
    case "human": inner = <HumanShot src={shot.src} cap={shot.cap} emph={shot.emph} tone={shot.tone} dur={shot.dur} index={index} />; break;
    case "img": inner = <ImgShot img={shot.img} cap={shot.cap} emph={shot.emph} dur={shot.dur} index={index} />; break;
    case "branded": inner = <Branded cutout={shot.cutout} top={shot.top} big={shot.big} sub={shot.sub} bullets={shot.bullets} size={shot.size} />; break;
    case "chips": inner = <Chips />; break;
    case "proof": inner = <ProofCard />; break;
    case "offer": inner = <OfferCard />; break;
    default: inner = <CTA />;
  }
  return (<AbsoluteFill>{inner}{shot.badge ? <SceneBadge badge={shot.badge} /> : null}</AbsoluteFill>);
};

export const VelvetFilm: React.FC = () => {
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
    <AbsoluteFill style={{ background: BG }}>
      <Sequence from={48}>
        <Audio src={staticFile("vieneu_velvet2.mp3")} />
      </Sequence>
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 40, 880, 911], [0, 0.12, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      <TransitionSeries>{children}</TransitionSeries>
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "flex-start", padding: "0 0 34px 28px", pointerEvents: "none" }}>
        <div style={{ fontSize: 19, fontStyle: "italic", color: "rgba(255,255,255,0.85)", fontFamily: BVP, textShadow: "0 1px 5px rgba(0,0,0,0.5)" }}>Hình ảnh &amp; voice trong video do AI thực hiện</div>
      </AbsoluteFill>
    </AbsoluteFill>
  );
};
