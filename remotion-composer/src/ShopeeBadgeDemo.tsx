import { AbsoluteFill, useCurrentFrame, useVideoConfig, interpolate, spring } from "remotion";
import { loadFont } from "@remotion/google-fonts/BeVietnamPro";

const { fontFamily: BVP } = loadFont();

// SHOPEE-VN badge/sticker system — cam/đỏ flash-sale, sunburst, ribbon, stamp, pulse
const SHOPEE = "#EE4D2D";
const FLASH = "#D0011B";
const GOLD = "#FFD200";

const Sparkle: React.FC<{ x: number; y: number; d: number }> = ({ x, y, d }) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const s = spring({ frame: f - d, fps, config: { damping: 10, stiffness: 160 } });
  const tw = 0.5 + 0.5 * Math.sin((f - d) / 5);
  return (
    <div style={{ position: "absolute", left: `${x}%`, top: `${y}%`, width: 26, height: 26, transform: `scale(${s * tw})`, background: "#fff", clipPath: "polygon(50% 0,60% 40%,100% 50%,60% 60%,50% 100%,40% 60%,0 50%,40% 40%)" }} />
  );
};

export const ShopeeBadgeDemo: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const tIn = (d: number) => spring({ frame: f - d, fps, config: { damping: 13, stiffness: 130 } });
  const burstRot = f * 0.6;
  const pulse = 1 + Math.sin(f / 6) * 0.05;
  const flashBlink = Math.sin(f / 6) > 0 ? 1 : 0.6;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(160deg,#FCE6F1,#F4C9E6 50%,#E7C2EE)", fontFamily: BVP, overflow: "hidden" }}>
      {/* FLASH SALE bar */}
      <div style={{ position: "absolute", top: 70, left: 0, right: 0, display: "flex", justifyContent: "center" }}>
        <div style={{ opacity: tIn(2), background: FLASH, color: "#fff", fontWeight: 800, fontSize: 40, letterSpacing: 3, padding: "12px 40px", borderRadius: 12, boxShadow: "0 8px 24px rgba(208,1,27,0.4)" }}>
          <span style={{ color: GOLD, opacity: flashBlink }}>⚡</span> FLASH SALE · SẮP KẾT THÚC
        </div>
      </div>

      {/* Sunburst -50% */}
      <div style={{ position: "absolute", top: 200, left: 90 }}>
        <div style={{ width: 300, height: 300, borderRadius: "50%", background: `repeating-conic-gradient(${SHOPEE} 0deg 11deg, #ff7a45 11deg 22deg)`, transform: `rotate(${burstRot}deg) scale(${tIn(6)})` }} />
        <div style={{ position: "absolute", inset: 0, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#fff", transform: `scale(${tIn(8)})` }}>
          <div style={{ fontSize: 38, fontWeight: 700, marginBottom: -10 }}>GIẢM</div>
          <div style={{ fontSize: 130, fontWeight: 800, lineHeight: 1 }}>50%</div>
        </div>
      </div>

      {/* FREESHIP stamp */}
      <div style={{ position: "absolute", top: 230, right: 80, transform: `rotate(-14deg) scale(${tIn(14)})` }}>
        <div style={{ width: 200, height: 200, borderRadius: "50%", border: "6px dashed #00a884", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", color: "#00a884", background: "rgba(255,255,255,0.9)" }}>
          <div style={{ fontSize: 52, fontWeight: 800, lineHeight: 1 }}>FREE</div>
          <div style={{ fontSize: 40, fontWeight: 800 }}>SHIP</div>
        </div>
      </div>

      {/* Price ribbon center */}
      <AbsoluteFill style={{ justifyContent: "center", alignItems: "center" }}>
        <div style={{ transform: `scale(${tIn(18)})`, textAlign: "center" }}>
          <div style={{ fontSize: 44, fontWeight: 600, color: "#888", textDecoration: "line-through" }}>237.998₫</div>
          <div style={{ background: SHOPEE, color: "#fff", fontWeight: 800, fontSize: 120, padding: "10px 46px", borderRadius: 18, display: "inline-block", boxShadow: "0 14px 40px rgba(238,77,45,0.45)", marginTop: 6 }}>118.999₫</div>
          <div style={{ marginTop: 22, display: "flex", gap: 14, justifyContent: "center" }}>
            <span style={{ background: "#fff", color: FLASH, fontWeight: 800, fontSize: 34, padding: "8px 22px", borderRadius: 999, border: `2px solid ${FLASH}` }}>★ 4.7</span>
            <span style={{ background: "#fff", color: SHOPEE, fontWeight: 800, fontSize: 34, padding: "8px 22px", borderRadius: 999, border: `2px solid ${SHOPEE}` }}>548 ĐÃ BÁN</span>
          </div>
        </div>
      </AbsoluteFill>

      {/* MUA NGAY pulsing */}
      <AbsoluteFill style={{ justifyContent: "flex-end", alignItems: "center", paddingBottom: 200 }}>
        <div style={{ transform: `scale(${tIn(28) * pulse})`, background: GOLD, color: FLASH, fontWeight: 800, fontSize: 56, padding: "22px 60px", borderRadius: 999, boxShadow: "0 14px 36px rgba(0,0,0,0.3)" }}>
          MUA NGAY →
        </div>
      </AbsoluteFill>

      <Sparkle x={20} y={26} d={20} />
      <Sparkle x={78} y={60} d={26} />
      <Sparkle x={30} y={72} d={32} />
      <Sparkle x={68} y={20} d={38} />
    </AbsoluteFill>
  );
};
