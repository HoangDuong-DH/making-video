"""Toy validation briefs + regression bad-plans for the VIDEO-PLAN domain (P-DD0). Small on purpose."""

# ProductBrief-like taskInfo — real products, enough facts for offline planning
TOY_BRIEFS = [
    {"product": "Nước tẩy trang Eveline Aloe + Collagen 500ml",
     "benefits": ["làm sạch dịu nhẹ", "cấp ẩm"], "tone": "thân thiện, đáng tin",
     "assets": ["aloe_bottle", "aloe_leaf", "aloe_texture", "aloe_model"],
     "target_seconds": 34.0, "cta_goal": "thêm giỏ"},
    {"product": "Serum Vitamin C Beauty Visage",
     "benefits": ["làm sáng da", "mờ thâm"], "tone": "trẻ trung",
     "assets": ["serum_drop", "serum_bottle", "serum_skin"],
     "target_seconds": 32.0, "cta_goal": "đặt mua"},
    {"product": "Kem chống nắng Aloe SPF50",
     "benefits": ["bảo vệ da", "thoáng nhẹ không bết"], "tone": "năng động",
     "assets": ["spf_tube", "spf_swatch", "spf_beach"],
     "target_seconds": 36.0, "cta_goal": "mua ngay"},
]

# plans that MUST be caught by the evaluator (mirrors test_vp_evaluator; kept here for dataset-level regression)
REGRESSION_BAD_PLANS = [
    {"expect": "too few shots (hard)",
     "plan": {"target_seconds": 20.0, "cta": {"text": "Mua ngay"},
              "shots": [{"role": "cta", "caption": "Mua ngay", "seconds": 20, "transition_in": "cut"}]}},
    {"expect": "no cta text (schema hard)",
     "plan": {"target_seconds": 20.0, "cta": {"text": ""},
              "shots": [{"role": "opening", "caption": "Xin chào", "seconds": 5, "transition_in": "cut"},
                        {"role": "benefit", "caption": "Cấp ẩm", "seconds": 5, "transition_in": "cut"},
                        {"role": "cta", "caption": "Mua", "seconds": 5, "transition_in": "cut"}]}},
    {"expect": "medical caption (compliance hard)",
     "plan": {"target_seconds": 34.0, "cta": {"text": "Mua ngay"},   # >=30s so COMPLIANCE is the firing gate
              "shots": [{"role": "opening", "caption": "Đặc trị nám tận gốc", "seconds": 11, "transition_in": "cut"},
                        {"role": "benefit", "caption": "Cấp ẩm", "seconds": 11, "transition_in": "cut"},
                        {"role": "cta", "caption": "Mua ngay", "seconds": 12, "transition_in": "fade_black"}]}},
    {"expect": "under 30s (video-min-duration hard)",
     "plan": {"target_seconds": 20.0, "cta": {"text": "Mua ngay"},
              "shots": [{"role": "opening", "caption": "Làm sạch dịu nhẹ", "seconds": 6, "transition_in": "cut"},
                        {"role": "benefit", "caption": "Cấp ẩm", "seconds": 7, "transition_in": "dissolve"},
                        {"role": "cta", "caption": "Mua ngay", "seconds": 7, "transition_in": "fade_black"}]}},
]
