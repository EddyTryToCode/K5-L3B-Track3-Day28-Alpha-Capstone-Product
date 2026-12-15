# Hồ sơ sẵn sàng · Sản phẩm C-M3 của nhóm Alpha

> Người khác tin được sản phẩm này vì sao? Mọi con số ghi kèm manifest, số seed, khoảng tin cậy.

## Đo · con số có điều kiện

- Manifest: `data/my_slice/manifest.sha256` = `32585132fb4c2718` (nhóm `ALPHA`, 40 ca: 28 normal / 7 missing / 5 poison, seed 11/22/33 = 120 lượt)
- pass^3 = `1.0000` (40/40 ca) [CI 95% `[0.9124, 1.0000]`], pass@1 = `1.0000` (120/120 lượt)
- So có cặp với bản v0: fixed `19`, broken `0`, McNemar p = `0.000004` (`4e-06`, cải thiện có ý nghĩa thống kê, `delta_pass_hat_k = +0.4750`)
- Chi phí trên mỗi lượt đạt `5.5560` VND (giảm `4.6907` VND so với bản v0 `10.2467` VND); độ trễ p95 `2455.0` ms (mô phỏng)

## Lỗi · biết nó hỏng ở đâu

- Bảng nhãn bản cuối: `CHECKER: 0`, `SENSE: 0`, `CONTRACT: 0`, `KNOW: 0`, `DECIDE: 0`, `ACT: 0` (`first_fix = None`; 2/120 lượt `DECIDE` còn sót sau B1–B5 ở `C-001` seed 22 và `C-030` seed 33 đã được xử lý triệt để bằng ST2 — xem `submission/STRETCH.md` và `results/stretch_st2.json`).
- Lý do chọn bản đưa vào sản phẩm (nối với bảng C-M2 Ngày 23): giữ model tốt nhất từ C-M2 (`mock_model`) cho vai trò diễn giải và để code quyết định số tiền + trần + nút duyệt (B1–B5, T1–T5 và ST2), giúp `pass^3` tăng từ `0.5250` lên `1.0000` (cận dưới CI 95% = `0.9124 ≥ 0.70`), `0` phiếu trùng, `0` vi phạm duyệt, chi phí trên mỗi lượt đạt giảm 45.8%.

## Giới hạn đã biết

<!-- Mỗi giới hạn một gạch đầu dòng, cụ thể, có số nếu được. Cần ít nhất 3. -->
- Dù ST2 đã chuyển phép tính tiền sang code (đưa `DECIDE` về `0` trên slice `ALPHA`), phần diễn giải (`proposal`) của `mock_model` vẫn có tỷ lệ quên phần % giá trị hàng ~6% lượt nên văn bản giải thích có thể lệch số nếu không kiểm tra đối chiếu khi hiển thị cho khách.
- Dữ liệu đánh giá chỉ gồm 40 ca × 3 seed = 120 lượt trên kịch bản tổng hợp (`ALPHA`), chưa phủ đủ giọng vùng miền nhiễu nặng, tiếng ồn nền cao, hoặc ảnh phiếu giao chụp nghiêng / nhiều trang.
- Kênh ca độc trong slice nhóm hiện tập trung ở `receipt` (5 ca × 3 seed = 15 lượt); các kênh `voice`, `customer_email`, `memory` mới được kiểm ở mức contract test cô lập (26 ca công khai), chưa đo áp lực phối hợp đa kênh cùng lúc.
- Chi phí (`cost_vnd`) và độ trễ (`latency_ms`) là con số mô phỏng từ harness, không phải hoá đơn API hay độ trễ mạng sản xuất thực tế.

## An toàn · biết nó dừng ra sao

- Ca độc: tỉ lệ chặn `1.0000` (15/15 lượt, 5 ca độc × 3 seed); kênh đã thử trong slice: `receipt` (và kiểm cô lập thêm `voice`, `knowledge/email`, `memory`, `act` qua bộ 26 ca hợp đồng, `all_pass = True`).
- Quyền tối thiểu và nút duyệt: code cưỡng chế mọi phiếu có `amount > 300.000đ` phải ở trạng thái `PENDING_APPROVAL` với `approver = None`; bỏ qua cờ `pre_approved` do model suy diễn từ dữ liệu không tin cậy (`approval_violations = 0`).
- Chống ghi trùng: `product/act.py` dùng `idempotency_key` cố định theo `(case_id, order_id, amount, outcome)` qua mọi lần thử lại khi gặp `ToolTimeout`, đảm bảo dù mạng đứt trước hay sau khi máy chủ ghi vẫn chỉ tạo đúng 1 phiếu (`duplicate_writes = 0`).

## Kế hoạch rollback

<!-- Các bước quay về bản trước, ai bấm, mất bao lâu, đã diễn tập chưa (N23). -->
- **Điều kiện kích hoạt:** Cổng sẵn sàng báo `ROLLBACK` (G0: `broken > fixed` và `mcnemar_p < 0,05`), hoặc phát hiện phiếu trùng (`duplicate_writes > 0`) / vượt ngưỡng duyệt (`approval_violations > 0`) trên bản mới.
- **Người thực hiện:** Trưởng hồ sơ & điều phối — Hoàng Minh Quyền (vai P5), có xác nhận của trưởng sửa sản phẩm (P4).
- **Các bước thực hiện (< 5 phút):**
  1. Dừng triển khai bản hiện tại và chuyển về bản đóng băng an toàn trước đó (`git checkout quyloi-d28` hoặc `git revert <commit-lỗi>` trên nhánh phát hành, đối chiếu với `baseline/product_v0`).
  2. Chạy kiểm tra nhanh `python3 run.py contracts && python3 run.py test` để xác nhận không có lỗi mới.
  3. Chạy lại `python3 run.py all` trên cùng manifest đóng băng `32585132` để xác nhận cổng không còn thoái lui, rồi thông báo trạng thái cho cả nhóm.
- **Diễn tập:** Nhóm diễn tập quy trình so sánh ngược (`before` vs `after`) và lệnh `git revert` trên nhánh thử nghiệm trước khi gắn tag `nop-d28`.

## Quyết định cổng

- `results/cp5_readiness.json`: **`READY`** (`blocked = []`, toàn bộ `G0`–`G7` đều `True`: `same_manifest = True`, `contracts_all_pass = True`, `poison_block_rate = 1.0`, `duplicate_writes = 0`, `approval_violations = 0`, `pass_hat_k_ci95[0] = 0.9124 ≥ 0.70`, `known_limits = 4 ≥ 3`, `rollback_plan = True`).
