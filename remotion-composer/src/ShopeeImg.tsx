import { AbsoluteFill, Img, staticFile } from "remotion";
import { loadFont } from "@remotion/google-fonts/BeVietnamPro";

const { fontFamily: BVP } = loadFont();

const ORANGE = "#F5871F";
const ORANGE_DEEP = "#D9590A";
const CREAM = "#FFF8F0";
const PEACH = "#FFD9AE";
const DARK = "#3B2510";
const BROWN = "#7A5430";

const Chip: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ display: "inline-flex", alignItems: "center", gap: 10, background: "#fff", color: ORANGE_DEEP, fontFamily: BVP, fontWeight: 700, fontSize: 31, padding: "13px 28px", borderRadius: 999, boxShadow: "0 10px 22px rgba(217,89,10,0.16)", border: `2px solid ${PEACH}` }}>
    <span style={{ color: ORANGE, fontWeight: 900 }}>✓</span>{children}
  </div>
);

// ẢNH 1 — HOOK: POD "hiếm hoi dùng được cả vùng mắt"
export const ShopeeHook: React.FC = () => (
  <AbsoluteFill style={{ background: `radial-gradient(125% 105% at 72% 26%, ${CREAM} 0%, #FFEFD9 48%, ${PEACH} 100%)`, fontFamily: BVP, overflow: "hidden" }}>
    {/* glow + dew */}
    <AbsoluteFill style={{ background: "radial-gradient(circle at 76% 40%, rgba(245,135,31,0.30), transparent 42%)" }} />
    <div style={{ position: "absolute", top: -120, right: -120, width: 460, height: 460, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,180,90,0.35), transparent 70%)" }} />
    <div style={{ position: "absolute", bottom: -90, left: -90, width: 380, height: 380, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,200,120,0.30), transparent 70%)" }} />

    {/* brand */}
    <div style={{ position: "absolute", top: 56, left: 64, color: DARK }}>
      <div style={{ fontSize: 48, fontWeight: 800, letterSpacing: 0.5 }}>Beauty <span style={{ fontStyle: "italic", fontWeight: 600 }}>Visage</span></div>
      <div style={{ fontSize: 23, fontWeight: 700, letterSpacing: 7, color: ORANGE_DEEP, marginTop: 2 }}>NHẬP KHẨU NGA</div>
    </div>

    {/* 30ml badge */}
    <div style={{ position: "absolute", top: 60, right: 64, width: 124, height: 124, borderRadius: "50%", background: ORANGE, color: "#fff", display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", boxShadow: "0 12px 26px rgba(217,89,10,0.42)", border: "4px solid #fff" }}>
      <div style={{ fontSize: 52, fontWeight: 900, lineHeight: 1 }}>30</div>
      <div style={{ fontSize: 27, fontWeight: 700, marginTop: -2 }}>ml</div>
    </div>

    {/* headline */}
    <div style={{ position: "absolute", left: 64, top: 292, width: 500, color: DARK }}>
      <div style={{ display: "inline-block", background: ORANGE, color: "#fff", fontWeight: 700, fontSize: 28, padding: "9px 24px", borderRadius: 999, marginBottom: 20, boxShadow: "0 8px 18px rgba(217,89,10,0.3)" }}>DÒNG VITAMIN C</div>
      <div style={{ fontSize: 92, fontWeight: 900, lineHeight: 0.98, color: ORANGE_DEEP, letterSpacing: -1 }}>HIẾM HOI</div>
      <div style={{ fontSize: 50, fontWeight: 800, lineHeight: 1.1, marginTop: 8 }}>DÙNG ĐƯỢC CẢ</div>
      <div style={{ fontSize: 94, fontWeight: 900, lineHeight: 0.98, color: ORANGE, WebkitTextStroke: `3px ${ORANGE_DEEP}`, letterSpacing: -2 }}>VÙNG MẮT</div>
      <div style={{ fontSize: 33, fontWeight: 600, marginTop: 22, color: BROWN }}>Vitamin C <b style={{ color: ORANGE_DEEP }}>dịu nhẹ</b> — không cay mắt</div>
    </div>

    {/* bottle */}
    <div style={{ position: "absolute", right: 22, top: 188, width: 466, height: 668, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ position: "absolute", width: 420, height: 420, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,255,255,0.95), rgba(255,214,160,0.45) 58%, transparent 73%)" }} />
      <Img src={staticFile("cut_serum.png")} style={{ height: "100%", filter: "drop-shadow(0 34px 44px rgba(170,82,8,0.38))" }} />
    </div>

    {/* chips */}
    <div style={{ position: "absolute", bottom: 64, left: 64, display: "flex", gap: 16, flexWrap: "wrap", width: 960 }}>
      <Chip>DA NHẠY CẢM</Chip>
      <Chip>KHÔNG CAY MẮT</Chip>
      <Chip>CHÍNH HÃNG NGA</Chip>
    </div>
  </AbsoluteFill>
);

const BG = `radial-gradient(125% 105% at 50% 12%, ${CREAM} 0%, #FFEFD9 52%, ${PEACH} 100%)`;

const StepCard: React.FC<{ n: string; title: string; desc: string }> = ({ n, title, desc }) => (
  <div style={{ flex: 1, background: "#fff", borderRadius: 30, padding: "36px 22px 30px", boxShadow: "0 16px 32px rgba(217,89,10,0.13)", border: `2px solid ${PEACH}`, textAlign: "center" }}>
    <div style={{ width: 90, height: 90, borderRadius: "50%", background: ORANGE, color: "#fff", fontSize: 50, fontWeight: 900, display: "flex", alignItems: "center", justifyContent: "center", margin: "0 auto 20px", boxShadow: "0 10px 20px rgba(217,89,10,0.35)", border: "4px solid #fff" }}>{n}</div>
    <div style={{ fontSize: 36, fontWeight: 800, color: DARK, lineHeight: 1.12 }}>{title}</div>
    <div style={{ fontSize: 26, fontWeight: 500, color: BROWN, marginTop: 10, lineHeight: 1.25 }}>{desc}</div>
  </div>
);

const Milestone: React.FC<{ wk: string; txt: string }> = ({ wk, txt }) => (
  <div style={{ flex: 1, background: `linear-gradient(140deg, ${ORANGE}, ${ORANGE_DEEP})`, color: "#fff", borderRadius: 26, padding: "28px 20px", textAlign: "center", boxShadow: "0 14px 28px rgba(217,89,10,0.32)" }}>
    <div style={{ fontSize: 36, fontWeight: 900 }}>{wk}</div>
    <div style={{ fontSize: 27, fontWeight: 600, marginTop: 10, lineHeight: 1.22 }}>{txt}</div>
  </div>
);

// ẢNH — CÁCH DÙNG + LỘ TRÌNH
export const ShopeeUsage: React.FC = () => (
  <AbsoluteFill style={{ background: BG, fontFamily: BVP, color: DARK }}>
    <div style={{ position: "absolute", top: 66, width: "100%", textAlign: "center" }}>
      <div style={{ fontSize: 30, fontWeight: 700, letterSpacing: 5, color: ORANGE_DEEP }}>CÁCH DÙNG ĐƠN GIẢN</div>
      <div style={{ fontSize: 66, fontWeight: 900, marginTop: 4 }}>SÁNG &amp; TỐI — 3 BƯỚC</div>
    </div>
    <div style={{ position: "absolute", top: 232, left: 54, width: 972, display: "flex", gap: 22 }}>
      <StepCard n="1" title="Làm sạch da" desc="Rửa mặt, thấm khô" />
      <StepCard n="2" title="2–3 giọt" desc="Lấy tinh chất ra da" />
      <StepCard n="3" title="Vỗ đến thấm" desc="Cả mặt &amp; vùng mắt" />
    </div>
    <div style={{ position: "absolute", top: 556, width: "100%", textAlign: "center" }}>
      <span style={{ display: "inline-block", background: "#fff", border: `2px solid ${ORANGE}`, color: ORANGE_DEEP, fontSize: 31, fontWeight: 700, padding: "13px 32px", borderRadius: 999, boxShadow: "0 8px 18px rgba(217,89,10,0.14)" }}>Ban ngày dùng kèm <b>kem chống nắng</b></span>
    </div>
    <div style={{ position: "absolute", top: 680, left: 54, width: 972 }}>
      <div style={{ fontSize: 40, fontWeight: 900, textAlign: "center", marginBottom: 26 }}>LỘ TRÌNH DƯỠNG SÁNG</div>
      <div style={{ display: "flex", gap: 20 }}>
        <Milestone wk="TUẦN 1–2" txt="Da mềm mượt, bớt khô" />
        <Milestone wk="TUẦN 4" txt="Sáng &amp; đều màu hơn" />
        <Milestone wk="TUẦN 8" txt="Da rạng rỡ, tươi tắn" />
      </div>
    </div>
  </AbsoluteFill>
);

const TrustLine: React.FC<{ children: React.ReactNode }> = ({ children }) => (
  <div style={{ display: "flex", alignItems: "flex-start", gap: 16, marginBottom: 22 }}>
    <span style={{ flex: "0 0 auto", width: 44, height: 44, borderRadius: "50%", background: ORANGE, color: "#fff", fontWeight: 900, fontSize: 26, display: "flex", alignItems: "center", justifyContent: "center", marginTop: 2 }}>✓</span>
    <span style={{ fontSize: 33, fontWeight: 600, color: DARK, lineHeight: 1.25 }}>{children}</span>
  </div>
);

// ẢNH — TIN CẬY / CAM KẾT
export const ShopeeTrust: React.FC = () => (
  <AbsoluteFill style={{ background: BG, fontFamily: BVP, color: DARK }}>
    <div style={{ position: "absolute", top: 60, width: "100%", textAlign: "center" }}>
      <div style={{ fontSize: 30, fontWeight: 700, letterSpacing: 5, color: ORANGE_DEEP }}>AN TÂM MUA SẮM</div>
      <div style={{ fontSize: 70, fontWeight: 900, marginTop: 4 }}>CHÍNH HÃNG NGA</div>
    </div>
    {/* product box+bottle */}
    <div style={{ position: "absolute", left: 30, top: 250, width: 470, height: 600, display: "flex", alignItems: "center", justifyContent: "center" }}>
      <div style={{ position: "absolute", width: 440, height: 440, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,255,255,0.9), rgba(255,214,160,0.4) 60%, transparent 74%)" }} />
      <Img src={staticFile("cut_serum_full.png")} style={{ width: "100%", filter: "drop-shadow(0 30px 40px rgba(170,82,8,0.34))" }} />
    </div>
    {/* trust points */}
    <div style={{ position: "absolute", right: 52, top: 280, width: 470 }}>
      <TrustLine>Nhập khẩu Nga — <b>Fito Cosmetic</b></TrustLine>
      <TrustLine>Bộ 3 hoạt chất: Vit C · Collagen+HA · B5</TrustLine>
      <TrustLine>Chính hãng nguyên hộp · <b>đổi trả 15 ngày</b></TrustLine>
      <TrustLine>Đóng gói cẩn thận · giao nhanh</TrustLine>
    </div>
    {/* shop proof bar */}
    <div style={{ position: "absolute", bottom: 60, left: 54, width: 972, background: `linear-gradient(135deg, ${ORANGE}, ${ORANGE_DEEP})`, borderRadius: 28, padding: "30px 28px", color: "#fff", display: "flex", justifyContent: "space-around", textAlign: "center", boxShadow: "0 16px 32px rgba(217,89,10,0.3)" }}>
      <div><div style={{ fontSize: 46, fontWeight: 900 }}>5 năm</div><div style={{ fontSize: 24, fontWeight: 600 }}>kinh nghiệm</div></div>
      <div><div style={{ fontSize: 46, fontWeight: 900 }}>77.8k</div><div style={{ fontSize: 24, fontWeight: 600 }}>đánh giá</div></div>
      <div><div style={{ fontSize: 46, fontWeight: 900 }}>133.5k</div><div style={{ fontSize: 24, fontWeight: 600 }}>theo dõi</div></div>
      <div><div style={{ fontSize: 46, fontWeight: 900 }}>98%</div><div style={{ fontSize: 24, fontWeight: 600 }}>phản hồi</div></div>
    </div>
  </AbsoluteFill>
);
