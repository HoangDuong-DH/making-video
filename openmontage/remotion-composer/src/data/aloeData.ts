// Eveline Aloe + Collagen Micellar — reproduces AloeReel v3 entirely as DATA for NativeReel.
// A new product = copy this file, swap theme/assets/beats/VO. No new composition code.
import { NativeReelProps } from "../NativeReel";

const GREEN = "#34B377";
export const aloeData: NativeReelProps & { brand: string } = {
  brand: "EVELINE",
  bottle: "aloe_bottle.png",
  bgm: "bgm.mp3",
  theme: {
    bg: "radial-gradient(125% 100% at 50% 30%, #2E8A5E 0%, #1A6A47 40%, #0E4A32 74%, #083322 100%)",
    goldBg: "radial-gradient(125% 100% at 50% 30%, #E7C778 0%, #C99C40 42%, #997322 76%, #6A4F18 100%)",
    ink: "#06281A",
    cardInk: "#0C4A31",
    accent: GREEN,
    mint: "#7ED7A5",
    hot: "#FFE39A",
    gold: "linear-gradient(135deg,#F0D58A,#C99A38)",
    orange: "#F2683C",
    fillBlend: "rgba(20,90,60,0.16)",
    baseColor: "#083322",
  },
  beats: [
    {
      type: "footageCaption", dur: 264, src: "alo_leaf.mp4", blur: 10, dark: 0.22,
      headline: [{ t: "TẨY TRANG LÔ HỘI" }, { t: "+ COLLAGEN", hot: true }], pos: 150, size: 80,
      bottle: true, bottleH: 1000, bottleYoff: 20, badges: ["96% THIÊN NHIÊN", "VEGAN", "KHÔNG CỒN"],
      vos: [{ src: "avo1_hero_p.mp3", offset: 8 }],
    },
    {
      type: "painList", dur: 220, transitionIn: "slide", src: "aloe_pain.mp4",
      headline: [{ t: "TẨY TRANG XONG" }, { t: "DA KHÓ CHỊU?", hot: true }],
      pains: ["KHÔ CĂNG · CHÂM CHÍCH", "CAY XÈ MẮT", "LAU MÃI KHÔNG SẠCH"],
      vos: [{ src: "avo2_pain_p.mp3", offset: 6 }],
    },
    {
      type: "ingredientMacros", dur: 250, transitionIn: "zoom",
      items: [
        { src: "aloe_demo.mp4", name: "MICELLAR", sub: "DỊU NHẸ · pH CÂN BẰNG", c: GREEN },
        { src: "alo_leaf.mp4", name: "LÔ HỘI + COLLAGEN", sub: "DƯỠNG ẨM · PHỤC HỒI", c: "#3FB8A0" },
      ],
    },
    {
      type: "footageCaption", dur: 200, transitionIn: "dissolve", src: "aloe_demo.mp4",
      headline: [{ t: "SẠCH MAKEUP LÌ" }, { t: "CHỈ 1 LẦN LAU", hot: true }], pos: 150, size: 70,
      stickerText: "KHÔNG CHÀ XÁT MẠNH", stickerTop: 1480,
      vos: [{ src: "avo3_demo_p.mp3", offset: 6 }],
    },
    {
      type: "valueCards", dur: 258, transitionIn: "wipe",
      headline: [{ t: "3 TÁC ĐỘNG ·", hot: true }, { t: "1 BƯỚC" }],
      cards: [
        { n: "LÀM SẠCH SÂU", s: "MAKEUP LÌ · CHỐNG NƯỚC · BỤI · DẦU", c: GREEN },
        { n: "CẤP ẨM DƯỠNG", s: "LÔ HỘI + COLLAGEN, DA KHÔNG KHÔ CĂNG", c: "#3FB8A0" },
        { n: "DỊU NHẸ", s: "KHÔNG CỒN · pH CÂN BẰNG", c: "#67B23E" },
      ],
      subSticker: "96% THÀNH PHẦN THIÊN NHIÊN · VEGAN", bottleH: 500, bottleYoff: -470,
      vos: [{ src: "avo4_three_p.mp3", offset: 6 }],
    },
    {
      type: "trust", dur: 192, transitionIn: "fade_black", stickerText: "CHÍNH HÃNG NHẬP KHẨU CHÂU ÂU",
      cardTitle: "SẢN XUẤT TẠI EU · BA LAN", cardSub: "KIỂM NGHIỆM DA LIỄU · TEM CHỐNG GIẢ · CBMP",
      bottleH: 650, bottleYoff: -280, vos: [{ src: "avo5_trust_p.mp3", offset: 6 }],
    },
    {
      type: "cta", dur: 188, transitionIn: "fade_black", topSticker: "500ML · DÙNG BỀN 2-3 THÁNG", urgency: "ƯU ĐÃI COMBO CÓ HẠN",
      button: "BẤM GIỎ HÀNG", pills: ["CHÍNH HÃNG EU", "FREESHIP", "COMBO TIẾT KIỆM"], bgSrc: "aloe_skin.mp4",
      bottleH: 600, bottleYoff: -300, vos: [{ src: "avo6_cta_p.mp3", offset: 8 }],
    },
  ],
};
