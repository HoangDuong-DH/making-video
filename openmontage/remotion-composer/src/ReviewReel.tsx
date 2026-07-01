/**
 * ReviewReel v7 — natural review voice (no over-hype), DISTINCT footage per context
 * (pain=razor, demo=cream, result=smooth — not the same clip), SHOPEE-style review proof,
 * de-branded over-footage beats, dynamic-but-calm pacing, diverse-but-tasteful SFX. ~39s.
 * Beats: HOOK → RELATE(old way) → PRODUCT → DEMO(×2) → INGREDIENTS → RESULT → PROOF(Shopee) → CTA.
 */
import {
  AbsoluteFill, OffthreadVideo, Img, Audio, Sequence, staticFile,
  useCurrentFrame, useVideoConfig, interpolate, spring, Easing,
} from "remotion";
import { loadFont } from "@remotion/google-fonts/Montserrat";

const { fontFamily: MF } = loadFont("normal", { weights: ["600", "700", "800", "900"], subsets: ["latin", "vietnamese"] });
const NAVY = "#2A1B5C", MAGENTA = "#E5318C", YEL = "#FFE14D", PURPLE = "#9168C0", ORANGE = "#EE4D2D";

const Clip: React.FC<{ src: string; dur: number; zoomFrom?: number; zoomTo?: number; rate?: number; blur?: number; dark?: number; punch?: boolean }> =
  ({ src, dur, zoomFrom = 1.05, zoomTo = 1.12, rate = 1, blur = 0, dark = 0, punch }) => {
    const f = useCurrentFrame();
    const base = interpolate(f, [0, dur], [zoomFrom, zoomTo]);
    const pk = punch ? interpolate(f, [0, 11], [1.2, 1], { extrapolateRight: "clamp", easing: Easing.out(Easing.cubic) }) : 1;
    const intro = interpolate(f, [0, 8], [0, 1], { extrapolateRight: "clamp" });
    return <AbsoluteFill style={{ backgroundColor: "#000", opacity: intro }}>
      <AbsoluteFill style={{ transform: `scale(${base * pk})`, filter: blur ? `blur(${blur}px)` : undefined }}>
        <OffthreadVideo src={staticFile(src)} playbackRate={rate} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 78% 66% at 50% 44%, transparent 46%, rgba(24,10,44,0.4))" }} />
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(150,90,190,0.10), rgba(80,40,130,0.13)), rgba(15,6,30,${dark})`, mixBlendMode: dark ? "normal" : "soft-light" }} />
    </AbsoluteFill>;
  };

const KCap: React.FC<{ lines: { t: string; hot?: boolean }[]; pos: number; size?: number }> =
  ({ lines, pos, size = 86 }) => {
    const f = useCurrentFrame(); const { fps } = useVideoConfig();
    const p = spring({ frame: f, fps, config: { damping: 16, stiffness: 150, mass: 0.7 } });
    const s = interpolate(p, [0, 1], [0.76, 1]);
    return <AbsoluteFill style={{ justifyContent: "flex-start", alignItems: "center", paddingTop: pos, pointerEvents: "none" }}>
      <div style={{ transform: `scale(${s}) translateY(${interpolate(p, [0, 1], [12, 0])}px)`, textAlign: "center", fontFamily: MF, fontWeight: 900, fontSize: size, lineHeight: 1.04, letterSpacing: 0.5, padding: "0 40px" }}>
        {lines.map((ln, i) => (
          <div key={i} style={{ color: ln.hot ? YEL : "#fff", WebkitTextStroke: "2.5px #1a0a2e", textShadow: "0 4px 0 #1a0a2e, 0 8px 22px rgba(10,4,30,0.55)", paintOrder: "stroke fill" } as any}>{ln.t}</div>
        ))}
      </div>
    </AbsoluteFill>;
  };

const Sticker: React.FC<{ children: React.ReactNode; top: number; rot?: number; bg?: string; col?: string; delay?: number }> =
  ({ children, top, rot = -3, bg = "#fff", col = NAVY, delay = 0 }) => {
    const f = useCurrentFrame(); const { fps } = useVideoConfig();
    const p = spring({ frame: f - delay, fps, config: { damping: 15, stiffness: 160, mass: 0.7 } });
    return <div style={{ position: "absolute", top, left: "50%", transform: `translateX(-50%) rotate(${rot}deg) scale(${interpolate(p, [0, 1], [0.6, 1])})`, opacity: Math.min(1, p * 1.3), background: bg, color: col, fontFamily: MF, fontWeight: 900, fontSize: 44, padding: "12px 26px", borderRadius: 14, boxShadow: "0 8px 22px rgba(20,8,40,0.38)", whiteSpace: "nowrap" }}>{children}</div>;
  };

const ProductBeat: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 15, stiffness: 100 } });
  const float = Math.sin(f / 26) * 10;
  return <AbsoluteFill>
    <Clip src="rv4_arm.mp4" dur={145} blur={14} dark={0.46} zoomFrom={1.08} zoomTo={1.2} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <Img src={staticFile("velvet_tube.png")} style={{ height: "58%", transform: `translateY(${float}px) rotate(-5deg) scale(${0.82 + intro * 0.18})`, opacity: intro, filter: "drop-shadow(0 26px 40px rgba(0,0,0,0.6))" }} />
    </AbsoluteFill>
    <Sticker top={214} rot={-4} bg={YEL} col={NAVY} delay={6}>Kem tẩy lông VELVET</Sticker>
    <Sticker top={1370} rot={3} bg={MAGENTA} col="#fff" delay={20}>Hàng Nga · dịu nhẹ</Sticker>
  </AbsoluteFill>;
};

const MacroSub: React.FC<{ src: string; name: string; dur: number }> = ({ src, name, dur }) => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const z = interpolate(f, [0, dur], [1.06, 1.16]);
  const o = interpolate(f, [0, 8, dur - 9, dur], [0, 1, 1, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  const lab = spring({ frame: f - 4, fps, config: { damping: 15, stiffness: 150 } });
  return <AbsoluteFill style={{ opacity: o }}>
    <AbsoluteFill style={{ transform: `scale(${z})`, filter: "saturate(1.04) contrast(1.04) brightness(0.96)" }}>
      <OffthreadVideo src={staticFile(src)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(0deg, rgba(20,8,40,0.5), transparent 46%)" }} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
      <div style={{ fontFamily: MF, fontWeight: 900, fontSize: 90, color: YEL, WebkitTextStroke: "2.5px #1a0a2e", textShadow: "0 4px 0 #1a0a2e", paintOrder: "stroke fill", transform: `scale(${interpolate(lab, [0, 1], [0.7, 1])}) rotate(-2deg)` } as any}>{name}</div>
    </AbsoluteFill>
  </AbsoluteFill>;
};
const IngredientsBeat: React.FC = () => {
  const f = useCurrentFrame();
  const items = [{ src: "vfx_cham.mp4", name: "HOA CÚC" }, { src: "vfx_cream.mp4", name: "VITAMIN E" }, { src: "vfx_olive.mp4", name: "DẦU OLIU" }];
  return <AbsoluteFill style={{ backgroundColor: "#000" }}>
    {items.map((it, i) => <Sequence key={i} from={i * 62} durationInFrames={70}><MacroSub src={it.src} name={it.name} dur={70} /></Sequence>)}
    <Sequence from={180}><AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 300 }}><KCap pos={0} size={58} lines={[{ t: "DỊU NHẸ CHO" }, { t: "DA NHẠY CẢM", hot: true }]} /></AbsoluteFill></Sequence>
  </AbsoluteFill>;
};

// PROOF — SHOPEE-style review cards (orange stars, "Đã mua hàng", phân loại) over softly-moving footage
const SStars: React.FC = () => <span style={{ color: "#FFA322", fontSize: 24, letterSpacing: 1 }}>★★★★★</span>;
const ShopeeReview: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const card = (d: number) => spring({ frame: f - d, fps, config: { damping: 16, stiffness: 150 } });
  const revs = [
    { u: "n***a", c: "#EE4D2D", t: "Da sạch lông mịn, không đau rát. Đóng gói cẩn thận.", v: "Phân loại: 100ml" },
    { u: "h***n", c: "#F69113", t: "Xài dễ, nhanh gọn, mùi dễ chịu. Sẽ ủng hộ tiếp.", v: "Phân loại: Combo 2" },
    { u: "m***e", c: "#9168C0", t: "Lần đầu xài mà ưng, da mịn hơn hẳn. Giao nhanh.", v: "Phân loại: 100ml" },
  ];
  return <AbsoluteFill>
    <Clip src="rv_result.mp4" dur={116} blur={16} dark={0.55} zoomFrom={1.08} zoomTo={1.16} />
    <div style={{ position: "absolute", top: 152, width: "100%", textAlign: "center", opacity: Math.min(1, card(0) * 1.3) }}>
      <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: "#fff", borderRadius: 12, padding: "10px 26px", fontFamily: MF, boxShadow: "0 8px 20px rgba(20,8,40,0.3)" }}>
        <span style={{ fontWeight: 900, fontSize: 36, color: ORANGE }}>★ Đánh giá</span>
        <span style={{ fontWeight: 700, fontSize: 30, color: NAVY }}>từ khách đã mua</span>
      </div>
    </div>
    <AbsoluteFill style={{ flexDirection: "column", justifyContent: "center", alignItems: "stretch", gap: 18, padding: "0 56px", marginTop: 70 }}>
      {revs.map((r, i) => {
        const p = card(8 + i * 12);
        return <div key={i} style={{ background: "#fff", borderRadius: 18, padding: "20px 26px", boxShadow: "0 10px 26px rgba(20,8,40,0.28)", opacity: Math.min(1, p * 1.3), transform: `translateY(${interpolate(p, [0, 1], [26, 0])}px)` }}>
          <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
            <div style={{ flex: "0 0 auto", width: 58, height: 58, borderRadius: "50%", background: r.c, color: "#fff", display: "flex", alignItems: "center", justifyContent: "center", fontFamily: MF, fontWeight: 900, fontSize: 26 }}>{r.u[0].toUpperCase()}</div>
            <div style={{ flex: 1, fontFamily: MF }}>
              <div style={{ fontSize: 26, fontWeight: 700, color: NAVY }}>{r.u}</div>
              <SStars />
            </div>
            <span style={{ fontSize: 20, fontWeight: 700, color: "#26AA99", background: "rgba(38,170,153,0.12)", borderRadius: 8, padding: "5px 12px" }}>Đã mua hàng</span>
          </div>
          <div style={{ fontSize: 21, color: "#9a8fb0", fontFamily: MF, marginTop: 8 }}>{r.v}</div>
          <div style={{ fontSize: 30, color: "#333", fontFamily: MF, fontWeight: 600, marginTop: 5 }}>{r.t}</div>
        </div>;
      })}
    </AbsoluteFill>
  </AbsoluteFill>;
};

const CTA: React.FC = () => {
  const f = useCurrentFrame(); const { fps } = useVideoConfig();
  const intro = spring({ frame: f - 2, fps, config: { damping: 15 } });
  const float = Math.sin(f / 24) * 9, btn = 1 + Math.sin(f / 9) * 0.03;
  return <AbsoluteFill>
    <Clip src="rv_result.mp4" dur={175} blur={15} dark={0.5} zoomFrom={1.08} zoomTo={1.18} />
    <AbsoluteFill style={{ justifyContent: "center", alignItems: "center", marginTop: -60 }}>
      <Img src={staticFile("velvet_tube.png")} style={{ height: "54%", transform: `translateY(${float}px) rotate(-5deg) scale(${0.84 + intro * 0.16})`, opacity: intro, filter: "drop-shadow(0 22px 36px rgba(0,0,0,0.6))" }} />
    </AbsoluteFill>
    <Sticker top={232} rot={-3} bg="linear-gradient(135deg,#FBD96E,#E3A938)" col={NAVY} delay={2}>Mua ở đâu?</Sticker>
    <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 240 }}>
      <div style={{ transform: `scale(${btn}) rotate(-2deg)`, position: "relative", overflow: "hidden", background: `linear-gradient(135deg,${ORANGE},#C13A1E)`, color: "#fff", fontFamily: MF, fontWeight: 900, fontSize: 54, padding: "22px 54px", borderRadius: 18, boxShadow: "0 18px 38px rgba(180,50,20,0.6)", border: "3px solid #fff", opacity: intro }}>
        Bấm giỏ hàng <span style={{ display: "inline-block", transform: `translateY(${Math.sin(f / 7) * 6}px)` }}>↓</span>
        <div style={{ position: "absolute", top: 0, left: `${interpolate(f % 72, [0, 72], [-45, 135])}%`, width: "34%", height: "100%", background: "linear-gradient(100deg,transparent,rgba(255,255,255,0.5),transparent)", transform: "skewX(-16deg)" }} />
      </div>
      <div style={{ marginTop: 18, display: "flex", gap: 11, fontFamily: MF, fontWeight: 800, fontSize: 27 }}>
        {["Chính hãng Nga", "Freeship", "Đổi trả 15 ngày"].map((t, i) => {
          const p = spring({ frame: f - (16 + i * 7), fps, config: { damping: 14, stiffness: 150 } });
          return <span key={i} style={{ background: "linear-gradient(135deg,#FBD96E,#E3A938)", color: NAVY, borderRadius: 999, padding: "9px 22px", border: "2px solid #fff", boxShadow: "0 6px 16px rgba(150,105,15,0.45)", opacity: Math.min(1, p * 1.3), transform: `scale(${interpolate(p, [0, 1], [0.6, 1])})` }}>{t}</span>;
        })}
      </div>
    </AbsoluteFill>
  </AbsoluteFill>;
};

const Flash: React.FC<{ peak?: number }> = ({ peak = 0.24 }) => {
  const f = useCurrentFrame();
  const op = interpolate(f, [0, 2, 8], [0, peak, 0], { extrapolateRight: "clamp" });
  return <AbsoluteFill style={{ background: "#fff", opacity: op, mixBlendMode: "screen", pointerEvents: "none" }} />;
};

const NARR = [
  { src: "rvo1_hook_p.mp3", at: 6 }, { src: "rvo2_relate_p.mp3", at: 124 }, { src: "rvo_prod_p.mp3", at: 270 },
  { src: "rvo3_demo_p.mp3", at: 409 }, { src: "rvo_ingr_p.mp3", at: 583 }, { src: "rvo4_result_p.mp3", at: 777 },
  { src: "rvo5_cta_p.mp3", at: 997 },
];

export const ReviewReel: React.FC = () => {
  return (
    <AbsoluteFill style={{ backgroundColor: "#000" }}>
      <Audio src={staticFile("bgm.mp3")} volume={(f) => interpolate(f, [0, 30, 980, 1010, 1166], [0, 0.085, 0.085, 0.12, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
      {NARR.map((n, i) => <Sequence key={`v${i}`} from={n.at}><Audio src={staticFile(n.src)} /></Sequence>)}
      {/* diverse but tasteful SFX */}
      <Sequence from={0} durationInFrames={18}><Audio src={staticFile("sfx/impact.wav")} volume={0.18} /></Sequence>
      {[264, 577, 771, 881, 991].map((c, i) => <Sequence key={`wh${i}`} from={c - 4} durationInFrames={20}><Audio src={staticFile("sfx/whoosh.wav")} volume={0.14} /></Sequence>)}
      {[270, 777].map((c, i) => <Sequence key={`sp${i}`} from={c} durationInFrames={34}><Audio src={staticFile("sfx/sparkle.wav")} volume={0.18} /></Sequence>)}
      {[6, 124, 409, 493, 777].map((p, i) => <Sequence key={`pop${i}`} from={p} durationInFrames={12}><Audio src={staticFile("sfx/pop.wav")} volume={0.14} /></Sequence>)}
      <Sequence from={963} durationInFrames={40}><Audio src={staticFile("sfx/riser.wav")} volume={0.2} /></Sequence>
      <Sequence from={991} durationInFrames={18}><Audio src={staticFile("sfx/impact.wav")} volume={0.2} /></Sequence>

      {/* SCENES — DISTINCT footage per context */}
      <Sequence from={0} durationInFrames={124}><Clip src="rv2_legs.mp4" dur={124} punch zoomFrom={1.1} zoomTo={1.2} /></Sequence>
      <Sequence from={118} durationInFrames={152}><Clip src="rv_pain.mp4" dur={152} zoomFrom={1.1} zoomTo={1.04} /></Sequence>
      <Sequence from={264} durationInFrames={145}><ProductBeat /></Sequence>
      <Sequence from={403} durationInFrames={96}><Clip src="rv_demo_arm.mp4" dur={96} zoomFrom={1.06} zoomTo={1.16} /></Sequence>
      <Sequence from={493} durationInFrames={90}><Clip src="rv_demo3.mp4" dur={90} rate={0.85} zoomFrom={1.05} zoomTo={1.13} /></Sequence>
      <Sequence from={577} durationInFrames={200}><IngredientsBeat /></Sequence>
      <Sequence from={771} durationInFrames={116}><Clip src="rv_result.mp4" dur={116} zoomFrom={1.06} zoomTo={1.16} /></Sequence>
      <Sequence from={881} durationInFrames={116}><ShopeeReview /></Sequence>
      <Sequence from={991} durationInFrames={175}><CTA /></Sequence>

      {/* CAPTIONS — calm, factual (no over-hype) */}
      <Sequence from={6} durationInFrames={108}><KCap pos={224} size={86} lines={[{ t: "LÔNG TAY CHÂN" }, { t: "RẬM RẠP", hot: true }]} /></Sequence>
      <Sequence from={124} durationInFrames={138}><KCap pos={306} size={76} lines={[{ t: "CÁCH CŨ DỄ ĐAU RÁT", hot: true }]} /></Sequence>
      <Sequence from={409} durationInFrames={84}><KCap pos={1240} size={78} lines={[{ t: "THOA KEM LÊN", hot: true }]} /></Sequence>
      <Sequence from={493} durationInFrames={86}><KCap pos={1240} size={74} lines={[{ t: "ĐỢI 10 PHÚT, GẠT NHẸ" }]} /></Sequence>
      <Sequence from={777} durationInFrames={104}><KCap pos={236} size={90} lines={[{ t: "DA MỊN," }, { t: "KHÔNG RÁT", hot: true }]} /></Sequence>

      {[0, 264, 991].map((c, i) => <Sequence key={`fl${i}`} from={c} durationInFrames={9}><Flash peak={0.24} /></Sequence>)}

      <div style={{ position: "absolute", top: 30, left: 0, width: "100%", display: "flex", justifyContent: "center", zIndex: 30 }}>
        <div style={{ background: "rgba(255,253,255,0.9)", borderRadius: 999, padding: "7px 22px", display: "flex", alignItems: "center", fontFamily: MF }}>
          <Img src={staticFile("velvet_logo.png")} style={{ height: 24 }} />
          <span style={{ fontSize: 14, color: PURPLE, margin: "0 9px" }}>✕</span>
          <span style={{ fontWeight: 800, fontSize: 19, color: ORANGE }}>Shopee</span>
          <span style={{ fontWeight: 600, fontSize: 19, color: ORANGE, marginLeft: 4 }}>Mall</span>
        </div>
      </div>
    </AbsoluteFill>
  );
};
