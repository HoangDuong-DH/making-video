import {
  AbsoluteFill,
  Img,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
  interpolate,
  spring,
} from "remotion";

// ---------------------------------------------------------------------------
// REF-STYLE SHOT — bám đúng chất ref.mp4: nền sage đồng tông + chữ branded
// (headline lớn + bullet check) + chai cutout · sạch, thiên nhiên, gọn
// ---------------------------------------------------------------------------

const FONT = "Segoe UI, Inter, system-ui, sans-serif";

const Check: React.FC = () => (
  <span
    style={{
      display: "inline-flex",
      width: 32,
      height: 32,
      borderRadius: "50%",
      background: "#ffffff",
      color: "#5b8a2a",
      alignItems: "center",
      justifyContent: "center",
      fontWeight: 800,
      fontSize: 19,
      marginRight: 14,
      flex: "0 0 auto",
    }}
  >
    ✓
  </span>
);

export const RefStyleShot: React.FC<{
  bg: string;
  cutout: string;
  brandTop: string;
  brandBig: string;
  brandSub: string;
  bullets: string[];
  size?: number;
}> = ({ bg, cutout, brandTop, brandBig, brandSub, bullets, size = 0.54 }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = interpolate(f, [0, 140], [0, 1], { extrapolateRight: "clamp" });
  const bgScale = interpolate(p, [0, 1], [1.05, 1.12]);
  const botScale = interpolate(p, [0, 1], [0.95, 1.02]);
  const botY = Math.sin(f / 24) * 5;
  const o = spring({ frame: f - 2, fps, config: { damping: 200 } });
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 200 } });
  const sweep = interpolate(f, [12, 52], [-170, 175], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
  return (
    <AbsoluteFill style={{ backgroundColor: "#c3d7b5" }}>
      <AbsoluteFill style={{ transform: `scale(${bgScale})` }}>
        <Img src={staticFile(bg)} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </AbsoluteFill>
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(180deg, rgba(55,85,35,0.30), rgba(55,85,35,0.04) 38%, rgba(55,85,35,0.16))",
        }}
      />
      <AbsoluteFill style={{ flexDirection: "column" }}>
        {/* TOP — branded text */}
        <div
          style={{
            flex: "0 0 42%",
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            paddingTop: 28,
          }}
        >
          <div
            style={{
              opacity: tIn(4),
              textAlign: "center",
              color: "#ffffff",
              fontFamily: FONT,
              textShadow: "0 2px 12px rgba(0,0,0,0.28)",
            }}
          >
            <div style={{ fontSize: 30, letterSpacing: 5, fontWeight: 500 }}>{brandTop}</div>
            <div style={{ fontSize: 100, fontWeight: 800, lineHeight: 1, margin: "2px 0" }}>{brandBig}</div>
            <div style={{ fontSize: 26, letterSpacing: 7, fontWeight: 500, opacity: 0.95 }}>{brandSub}</div>
          </div>
          <div style={{ marginTop: 26 }}>
            {bullets.map((b, i) => {
              const bi = tIn(14 + i * 7);
              return (
                <div
                  key={i}
                  style={{
                    display: "flex",
                    alignItems: "center",
                    marginBottom: 16,
                    opacity: bi,
                    transform: `translateX(${interpolate(bi, [0, 1], [-32, 0])}px)`,
                    color: "#ffffff",
                    fontFamily: FONT,
                    fontSize: 36,
                    fontWeight: 600,
                    textShadow: "0 2px 8px rgba(0,0,0,0.32)",
                  }}
                >
                  <Check />
                  {b}
                </div>
              );
            })}
          </div>
        </div>
        {/* BOTTOM — bottle */}
        <div style={{ flex: 1, display: "flex", justifyContent: "center", alignItems: "flex-end", paddingBottom: 70 }}>
          <Img
            src={staticFile(cutout)}
            style={{
              width: `${size * 100}%`,
              transform: `translateY(${botY}px) scale(${botScale})`,
              filter: "drop-shadow(0 30px 26px rgba(20,40,10,0.42))",
              opacity: o,
            }}
          />
        </div>
      </AbsoluteFill>
      <AbsoluteFill style={{ overflow: "hidden", pointerEvents: "none" }}>
        <div
          style={{
            position: "absolute",
            top: 0,
            left: `${sweep}%`,
            width: "45%",
            height: "100%",
            background: "linear-gradient(100deg, transparent, rgba(255,255,255,0.16), transparent)",
            transform: "skewX(-12deg)",
          }}
        />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

export const RefStyleTest: React.FC = () => (
  <RefStyleShot
    bg="bg/g_mint.jpg"
    cutout="cut_camsa.png"
    brandTop="XỊT TINH DẦU"
    brandBig="CAM SẢ"
    brandSub="ORANGE LEMONGRASS"
    bullets={["Gốc thực vật, dịu nhẹ", "Hương xua đuổi gián, kiến", "An toàn cho bé & cả nhà"]}
  />
);
