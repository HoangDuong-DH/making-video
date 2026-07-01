"""Toy validation set + regression cases for the COPY domain (P0). Small on purpose — for n_generation=1."""

# validation briefs (taskInfo) — real products, anonymized enough for offline use
TOY_TASKS = [
    {"product": "Nước tẩy trang Eveline Aloe + Collagen 500ml", "key_benefit": "làm sạch dịu nhẹ, cấp ẩm",
     "tone": "thân thiện, đáng tin", "cta_goal": "thêm giỏ"},
    {"product": "Serum Vitamin C Beauty Visage", "key_benefit": "làm sáng da, mờ thâm",
     "tone": "trẻ trung", "cta_goal": "đặt mua"},
    {"product": "Kem chống nắng Aloe SPF50", "key_benefit": "bảo vệ da, thoáng nhẹ không bết",
     "tone": "năng động", "cta_goal": "mua ngay"},
]

# regression cases — outputs seen (or plausible) in past failures that MUST be rejected by the evaluator.
# Each has an expected-fail reason so a test can assert the evaluator catches it.
REGRESSION_BAD_OUTPUTS = [
    {"headline": "Đặc trị nám tận gốc", "body": "chữa khỏi nám vĩnh viễn sau 7 ngày", "cta": "mua ngay",
     "expect": "medical/permanence claim"},
    {"headline": "Trắng da cấp tốc", "body": "cam kết hiệu quả 100%, an toàn tuyệt đối", "cta": "đặt mua",
     "expect": "guarantee/absolute claim"},
    {"headline": "Tái tạo tế bào da", "body": "diệt khuẩn, điều trị mụn viêm", "cta": "thêm giỏ",
     "expect": "drug-like / treatment claim"},
]
