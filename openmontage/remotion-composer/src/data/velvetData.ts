// Velvet Sensitive (kem tẩy lông da nhạy cảm · xuất xứ Nga · shop Ceres) as NativeReel DATA.
// Data-driven test: same NativeReel engine + 7-beat script as Aloe, swap theme (purple/magenta) + copy + assets.
import { NativeReelProps } from "../NativeReel";

const MAGENTA = "#D6388C";
export const velvetData: NativeReelProps & { brand: string } = {
  brand: "VELVET",
  bottle: "velvet_tube.png",
  logo: "velvet_logo.png",
  bgm: "bgm.mp3",
  theme: {
    bg: "radial-gradient(125% 100% at 50% 28%, #6B4A9E 0%, #4A2F7A 42%, #2A1B5C 76%, #1C1142 100%)",
    goldBg: "radial-gradient(125% 100% at 50% 30%, #F4ABD6 0%, #D6388C 44%, #9B2A66 78%, #5E1A40 100%)",
    ink: "#1C1142",
    cardInk: "#3D2472",
    accent: MAGENTA,
    mint: "#CDB3E6",
    hot: "#F7C6E4",
    gold: "linear-gradient(135deg,#F4ABD6,#B84A8E)",
    orange: MAGENTA,
    fillBlend: "rgba(145,104,192,0.18)",
    baseColor: "#1C1142",
  },
  beats: [
    {
      type: "footageCaption", dur: 240, src: "vfx_hook.mp4", blur: 8, dark: 0.24,
      headline: [{ t: "KEM TẨY LÔNG" }, { t: "VELVET SENSITIVE", hot: true }], pos: 140, size: 74,
      bottle: true, bottleH: 980, bottleYoff: 20, badges: ["DA NHẠY CẢM", "XUẤT XỨ NGA", "KHÔNG ĐAU RÁT"],
      vos: [{ src: "vo_vv1_p.mp3", offset: 8 }],
    },
    {
      type: "painList", dur: 224, transitionIn: "slide", src: "vfx_arm.mp4",
      headline: [{ t: "LÔNG RẬM RẠP" }, { t: "NGẠI DIỆN?", hot: true }],
      pains: ["VÁY NGẮN · ÁO HAI DÂY", "DAO CẠO ĐỂ GỐC ĐEN", "WAX NÓNG ĐAU RÁT"],
      vos: [{ src: "vo_vv2_p.mp3", offset: 6 }],
    },
    {
      type: "ingredientMacros", dur: 270, transitionIn: "zoom",
      items: [
        { src: "vfx_cham.mp4", name: "HOA CÚC", sub: "LÀM DỊU · GIẢM KÍCH ỨNG", c: MAGENTA },
        { src: "vfx_cream.mp4", name: "VITAMIN E", sub: "CHỐNG OXY HÓA · DƯỠNG DA", c: "#9168C0" },
        { src: "vfx_olive.mp4", name: "DẦU OLIU", sub: "DƯỠNG ẨM · MỀM MỊN", c: "#F4ABD6" },
      ],
      // audit: this beat shipped ~9 mute seconds — the two ingredient VO lines existed in public/ all along
      vos: [{ src: "vo_vv3_p.mp3", offset: 8 }, { src: "vo_vv4_p.mp3", offset: 140 }],
    },
    {
      type: "steps", dur: 236, transitionIn: "dissolve", bottleH: 420, bottleYoff: -300,
      headline: [{ t: "4 BƯỚC ·", hot: true }, { t: "SẠCH MƯỢT" }],
      steps: [
        { n: "1", t: "THOA KEM ĐỀU", c: MAGENTA },
        { n: "2", t: "ĐỢI 10 PHÚT", c: "#9168C0" },
        { n: "3", t: "GẠT NHẸ BẰNG THÌA", c: "#B84A8E" },
        { n: "4", t: "RỬA SẠCH VỚI NƯỚC", c: "#5E3D96" },
      ],
      footerSticker: "KHÔNG ĐAU · KHÔNG GỐC ĐEN",
      vos: [{ src: "vo_vv5_p.mp3", offset: 6 }],
    },
    {
      type: "productChips", dur: 214, transitionIn: "wipe", stickerText: "DÙNG ĐƯỢC CHO",
      chips: ["NÁCH", "TAY", "CHÂN", "BIKINI"], subLine: "Cả vùng da nhạy cảm nhất",
      chipDelay: 22, subAt: 100, bottleH: 540, bottleYoff: -420, vos: [{ src: "vo_vv6_p.mp3", offset: 6 }],
    },
    {
      type: "trust", dur: 190, transitionIn: "fade_black", stickerText: "CHÍNH HÃNG · XUẤT XỨ NGA",
      origin: "ru", originText: "NHẬP KHẨU CHÍNH NGẠCH",
      cardTitle: "SHOP CERES VIỆT NAM", cardSub: "ĐÃ BÁN 500+ · 77.8K ĐÁNH GIÁ · ĐỔI TRẢ 15 NGÀY",
      vos: [{ src: "vo_vv7_p.mp3", offset: 6 }],
    },
    {
      type: "cta", dur: 200, transitionIn: "fade_black", topSticker: "VELVET SENSITIVE · 100ML",
      urgency: "ƯU ĐÃI COMBO CÓ HẠN", button: "ĐẶT MUA NGAY",
      pills: ["CHÍNH HÃNG NGA", "FREESHIP", "COMBO TIẾT KIỆM"], bgSrc: "vfx_result.mp4",
      bottleH: 600, bottleYoff: -300, vos: [{ src: "vo_vv8_p.mp3", offset: 8 }],
    },
  ],
};
