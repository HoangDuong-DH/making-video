# Compliance rubric — provenance & grounding (research 2026-07-01)

> Grounds `pixelle_video/services/compliance.py` (RUBRIC constant). WHY semantic-not-hardcoded:
> the law churns and the specific "banned-word list" is still a DRAFT — a fixed keyword gate goes
> stale in months. The durable, binding rule is the **category / functional** test. Judge by MEANING.

## Current binding instruments (as of 2026-07-01 — verified, multi-source)
- **Luật Quảng cáo 2012** (16/2012/QH13), amended by **Luật 75/2025/QH15** (eff 01/01/2026): Điều 8.9 (misleading về công dụng), Điều 8.11 ("nhất/duy nhất/tốt nhất" cần chứng minh), Điều 20.4b (mỹ phẩm phải có phiếu công bố). Shift to hậu-kiểm + 24h takedown.
- **Nghị định 342/2025/NĐ-CP** (eff 15/02/2026) — **THAY THẾ Nghị định 181/2013 + 70/2021**. Điều 4: quảng cáo mỹ phẩm "không được gây hiểu nhầm sản phẩm đó là thuốc"; Điều 4.4: cấm dùng hình ảnh/tên/trang phục bác sĩ/dược sĩ/cơ sở y tế. Bỏ thủ tục "giấy xác nhận nội dung QC" cho mỹ phẩm.
- **Thông tư 06/2011/TT-BYT Điều 21.3** (amended by TT 34/2025): nội dung QC phải theo **Hướng dẫn công bố tính năng ASEAN** (Phụ lục 03-MP = ASEAN Cosmetic Claims Guideline).
- **Penalty**: NĐ 38/2021 Điều 51.4 = **30–40tr** "gây hiểu nhầm là thuốc"; danh nghĩa bác sĩ 15–20tr; superlative 10–20tr (NĐ 87/2026); KOL 60–100tr; health-sector NĐ 90/2026. (Landscape moving — cite current instrument, don't hardcode a §/figure.)
- **DRAFT (NOT yet binding)**: Bộ Y tế dự thảo Nghị định quản lý mỹ phẩm có LIỆT KÊ "từ cấm" cụ thể → treat as regulatory direction, **not** law. → reason to judge by category.

## The operative test = FUNCTIONAL (ASEAN 5-step), not a word list
Mỹ phẩm CHỈ: làm sạch / thơm / đổi vẻ NGOÀI / khử mùi / bảo vệ-giữ tốt bề mặt cơ thể. Là THUỐC (⇒ cấm) nếu: (b4) trình bày như điều trị/phòng bệnh, hoặc (b5) thay đổi VĨNH VIỄN chức năng sinh lý bằng cơ chế dược lý/miễn dịch/chuyển hoá. VN Công văn 2272/QLD-MP xác nhận "two-track": (1) hoạt chất là thuốc, (2) claim/trình bày gây hiểu nhầm là thuốc.

## 4 NHÓM claim cấm (dùng trong RUBRIC — judge theo nghĩa)
1. **Y tế/điều trị**: trị/chữa/đặc trị/chuyên trị + bệnh lý (mụn viêm/nội tiết, nám, sẹo, viêm da, corticoid, nấm); "phục hồi tổn thương", "đánh bay/xoá sổ"; danh nghĩa bác sĩ.
2. **Vĩnh viễn/tức thì/tuyệt đối**: vĩnh viễn, không tái phát, dứt điểm, khỏi hẳn, cấp tốc/thần tốc, "hết nám sau 7 ngày".
3. **Bảo đảm/siêu nhất**: "đảm bảo/cam kết 100% hiệu quả", "an toàn tuyệt đối", "không tác dụng phụ", "tốt nhất/số 1/duy nhất", "thần dược". (100% THÀNH PHẦN/xuất xứ ≠ 100% HIỆU QUẢ.)
4. **Ngoài phạm vi mỹ phẩm**: kích thích mọc tóc/mi, giảm cân/mỡ/size, ngăn tiết mồ hôi hoàn toàn, tái tạo tế bào, diệt khuẩn/virus/nấm.

## Cặp VIẾT LẠI hợp lệ (ASEAN "softening": bỏ động từ chữa/tuyệt đối, thêm giúp/hỗ trợ + hiệu ứng bề ngoài)
trị nám→"hỗ trợ làm mờ vết nám, làm đều màu da" · trị mụn→"hỗ trợ giảm mụn viêm, kiểm soát dầu" · khỏi hẳn→"cải thiện rõ sau vài tuần" · đảm bảo 100%→"đã được kiểm nghiệm" · trắng cấp tốc→"hỗ trợ làm sáng da" · tốt nhất→"được nhiều người tin dùng" · kích thích mọc tóc→"giúp tóc chắc khỏe" · giảm cân→"hỗ trợ cải thiện vóc dáng".

## Enforcement thật 2025-26 (răn đe, minh hoạ)
Đoàn Di Băng/Hanayuki (SPF giả → **hình sự**); Quang Minh/Vân Hugo (danh nghĩa bác sĩ + gây nhầm → 37.5tr/70tr); The Vigo (QC lệch hồ sơ → 112.5tr); Hoa Sen ("trị khỏi nám sau 7 ngày").

## Nguồn chính
- ASEAN Cosmetic Directive Art 2/7 + Claims Guideline (Appendix III): aseancosmetics.org/docdocs/directive.pdf ; fda.gov.ph/.../Appendix-III-ASEAN-Cosmetic-Claim-Guideline.pdf
- TT 06/2011/TT-BYT: english.luatvietnam.vn/circular-no-06-2011-tt-byt-... ; dav.gov.vn
- NĐ 342/2025: luatvietnam.vn/van-hoa/nghi-dinh-342-2025-nd-cp-... ; baochinhphu.vn/quang-cao-my-pham-khong-duoc-gay-hieu-nham-...
- Công văn 2272/QLD-MP: dav.gov.vn/upload_images/files/2272_QLD_MP_signed.pdf
- Rewrite pairs: miccreative.vn/cam-quang-cao-lo-my-pham ; bigseller.com/blog/.../3327

**Maintenance**: luật VN mỹ phẩm đang thay nhanh (342/2025, 87/2026, 90/2026, dự thảo NĐ mỹ phẩm ~2026). Cập nhật RUBRIC khi có bản ban hành mới; KHÔNG hardcode số điều/mức phạt vào code — chỉ nêu nguyên tắc + nhóm.
