/**
 * velvetFilmData — the Velvet (BrandFilm9) ShotPlan as a CommercialFilm props fixture.
 * Doubles as: (a) defaultProps for the CommercialFilm composition (regression baseline →
 * should render at parity with BrandFilm9, durationInFrames 1411), and (b) a canonical
 * ShotPlan JSON example that the Pixelle commercial_vn pipeline emits and feeds to the
 * remotion_render service. Field-for-field == commercialFilmSchema.
 */
import type { CommercialFilmProps } from "./CommercialFilm";

export const velvetFilmData: CommercialFilmProps = {
  theme: {
    lav: "#EFE6F6", navy: "#2A1B5C", navyDeep: "#1C1142",
    magenta: "#D6388C", purple: "#9168C0", purpleLt: "#CDB3E6",
    purpleDk: "#5E3D96", pinkLt: "#F4ABD6",
    silk: "radial-gradient(125% 112% at 50% 22%, #EFE6F6 0%, #D7C2EC 50%, #BC9FD8 100%)",
    product: "velvet_tube.png", logo: "velvet_logo.png", shopMall: true,
  },
  shots: [
    { kind: "footage", src: "vfx_hook.mp4", grade: "hook", dur: 182, td: 12, trans: "slideU" },
    { kind: "product", dur: 155, td: 12, trans: "fade", content: { eyebrow: "SẠCH LÔNG · DỊU NHẸ", line1: "KEM TẨY LÔNG", accentWord: "VELVET", postWord: " SENSITIVE", sub: "Cho cả làn da nhạy cảm" } },
    { kind: "compare", dur: 146, td: 12, trans: "fade", content: { eyebrow: "VÌ SAO CHỌN VELVET", heading: ["NHẸ NHÀNG HƠN", "HẲN CÁCH CŨ"], bads: [["Dao cạo", "dễ để lại gốc đen"], ["Wax nóng", "dễ gây đau rát"], ["Cách cũ", "dễ châm chích, khô da"]], goodName: "VELVET", goodDesc: "dịu nhẹ · không đau rát · dưỡng ẩm" } },
    { kind: "ingredients", dur: 188, td: 12, trans: "slideR", content: { header: "BỘ 3 THIÊN NHIÊN", items: [{ src: "vfx_cham.mp4", name: "Hoa cúc", benefit: "Làm dịu · giảm kích ứng" }, { src: "vfx_cream.mp4", name: "Vitamin E", benefit: "Chống oxy hóa · dưỡng da" }, { src: "vfx_olive.mp4", name: "Dầu Oliu", benefit: "Dưỡng ẩm · mềm mịn" }] } },
    { kind: "footage", src: "vfx_apply.mp4", grade: "warm", pills: ["Thoa kem", "Đợi 10'", "Gạt nhẹ", "Rửa sạch"], numbered: true, dur: 172, td: 12, trans: "wipeL" },
    { kind: "footage", src: "vfx_arm.mp4", grade: "warm", pills: ["Nách", "Tay", "Chân", "Bikini"], dur: 128, td: 12, trans: "fade" },
    { kind: "footage", src: "vfx_result.mp4", grade: "glow", dur: 168, td: 12, trans: "slideU" },
    { kind: "combo", dur: 184, td: 12, trans: "wipeU", content: { eyebrow: "— ƯU ĐÃI COMBO —", head1: "MUA CÀNG NHIỀU", head2: "CÀNG TIẾT KIỆM", hero: { badge: "COMBO 2", count: 2, h: 392, caption: "Đủ dùng cả mùa · 100ml x2" }, second: { badge: "COMBO 3", count: 3, h: 280, caption: "★ Tiết kiệm nhất" }, footer: "Càng nhiều tuýp · giá càng tốt" } },
    { kind: "cta", dur: 184, content: { eyebrow: "VELVET SENSITIVE · 100ML", line1: "DA MỊN MÀNG", line2: "TỰ TIN TỎA SÁNG", urgency: "ĐÃ BÁN 500+ · ƯU ĐÃI CÓ HẠN", button: "Đặt mua ngay", pills: ["Chính hãng Nga", "Freeship", "Đổi trả 15 ngày"], shop: "Ceres Việt Nam", stats: "77.8k đánh giá · 133.5k theo dõi", follow: "Theo dõi Shop để nhận thêm ưu đãi" } },
  ],
  audio: {
    narrationLines: [
      { src: "vo_vv1_p.mp3", at: 8 }, { src: "vo_vv2_p.mp3", at: 178 }, { src: "vo_vv3_p.mp3", at: 321 },
      { src: "vo_vv4_p.mp3", at: 455 }, { src: "vo_vv5_p.mp3", at: 631 }, { src: "vo_vv6_p.mp3", at: 791 },
      { src: "vo_vv7_p.mp3", at: 907 }, { src: "vo_vcombo_p.mp3", at: 1063 }, { src: "vo_vv8_p.mp3", at: 1235 },
    ],
    bgm: "bgm.mp3", bgmVol: 1,
    cuts: [170, 313, 447, 623, 783, 899, 1055, 1227],
    flashes: [170, 1055, 1227],
    sfx: [
      { file: "sfx/pop.wav", at: 455, dur: 16, vol: 0.26 }, { file: "sfx/pop.wav", at: 521, dur: 16, vol: 0.26 }, { file: "sfx/pop.wav", at: 587, dur: 16, vol: 0.26 },
      { file: "sfx/pop.wav", at: 639, dur: 12, vol: 0.15 }, { file: "sfx/pop.wav", at: 647, dur: 12, vol: 0.15 }, { file: "sfx/pop.wav", at: 655, dur: 12, vol: 0.15 }, { file: "sfx/pop.wav", at: 663, dur: 12, vol: 0.15 },
      { file: "sfx/pop.wav", at: 799, dur: 12, vol: 0.15 }, { file: "sfx/pop.wav", at: 807, dur: 12, vol: 0.15 }, { file: "sfx/pop.wav", at: 815, dur: 12, vol: 0.15 }, { file: "sfx/pop.wav", at: 823, dur: 12, vol: 0.15 },
      { file: "sfx/sparkle.wav", at: 174, dur: 36, vol: 0.2 }, { file: "sfx/sparkle.wav", at: 908, dur: 36, vol: 0.2 },
      { file: "sfx/pop.wav", at: 1061, dur: 16, vol: 0.26 }, { file: "sfx/pop.wav", at: 1089, dur: 16, vol: 0.26 },
      { file: "sfx/riser.wav", at: 1195, dur: 44, vol: 0.28 },
      { file: "sfx/impact.wav", at: 1227, dur: 20, vol: 0.32 },
      { file: "sfx/sparkle.wav", at: 1231, dur: 42, vol: 0.3 },
    ],
    karaokeKeywords: "LÔNG|SẠCH|BƯỚC|BIKINI|NHẠY|MỊN|MÀNG|TỎA|SÁNG|ĐAU|RÁT|RẬM|DỊU",
    karaoke: [
      { t: "LÔNG TAY", s: 11, e: 28 }, { t: "LÔNG CHÂN", s: 28, e: 44 }, { t: "RẬM RẠP", s: 44, e: 61 }, { t: "KHIẾN BẠN", s: 61, e: 77 }, { t: "NGẠI DIỆN", s: 77, e: 94 }, { t: "VÁY NGẮN", s: 94, e: 111 }, { t: "ÁO HAI", s: 111, e: 127 }, { t: "DÂY", s: 127, e: 135 }, { t: "HAY ĐI", s: 135, e: 152 }, { t: "BIỂN", s: 152, e: 160 },
      { t: "CHỈ BỐN", s: 631, e: 647 }, { t: "BƯỚC", s: 647, e: 654 }, { t: "THOA KEM", s: 654, e: 670 }, { t: "ĐỢI MƯỜI", s: 670, e: 685 }, { t: "ĐẾN MƯỜI", s: 685, e: 701 }, { t: "LĂM PHÚT", s: 701, e: 717 }, { t: "GẠT NHẸ", s: 717, e: 732 }, { t: "BẰNG THÌA", s: 732, e: 748 }, { t: "RỒI RỬA", s: 748, e: 763 }, { t: "SẠCH", s: 763, e: 771 },
      { t: "DÙNG ĐƯỢC", s: 794, e: 805 }, { t: "CHO VÙNG", s: 805, e: 815 }, { t: "NÁCH", s: 815, e: 821 }, { t: "TAY", s: 825, e: 831 }, { t: "CHÂN", s: 838, e: 843 }, { t: "VÀ CẢ", s: 849, e: 862 }, { t: "VÙNG BIKINI", s: 862, e: 875 }, { t: "NHẠY CẢM", s: 875, e: 888 },
      { t: "DA MỊN", s: 907, e: 925 }, { t: "MÀNG", s: 925, e: 934 }, { t: "ÊM ÁI", s: 949, e: 964 }, { t: "KHÔNG ĐAU", s: 971, e: 985 }, { t: "RÁT", s: 985, e: 991 }, { t: "ĐỂ BẠN", s: 1000, e: 1011 }, { t: "TỰ TIN", s: 1011, e: 1022 }, { t: "TỎA SÁNG", s: 1022, e: 1033 }, { t: "MỖI NGÀY", s: 1033, e: 1044 },
    ],
  },
  fps: 30, size: [1080, 1920],
};
