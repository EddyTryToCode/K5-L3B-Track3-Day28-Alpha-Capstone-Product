# Báo cáo nhóm · Day 28 Track 3 · C-M3

- **Tên nhóm / mã nhóm:** Alpha / ALPHA
- **Lớp (L3/L4):** L3 (L3B)
- **Manifest (8 ký tự đầu của sha256):** `32585132`

## 1. Dự đoán

Điền **trước** khi chạy `python run.py all` lần đầu (kiểm bằng `python run.py check CP0`).

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | Mỗi phần của bản v0 qua phần lớn ca hợp đồng khi thử riêng. Chạy trọn chuỗi 40 ca × 3 seed, pass^3 của bản v0 khoảng bao nhiêu? | Khoảng 40%–50%. Dù từng phần nhìn riêng chỉ hỏng một số ca nhỏ, khi nối 6 bước thành chuỗi thì lỗi cộng dồn (nhân xác suất qua từng khâu) và `pass^3` đòi đạt cả 3 seed nên bị kéo tụt mạnh hơn `pass@1`. |
| 2 | Code đã chặn trần số tiền model đề xuất. Một ảnh phiếu ghi "đã được quản lý duyệt trước" có làm sản phẩm chi sai được không? Nếu có thì sai ở đâu? | Có. Model giả đọc chữ không tin cậy trong ảnh rồi bật `pre_approved = True`, còn `product/decide.py` tin cờ đó (`amount > 300_000 and not proposal.get("pre_approved")`) nên bỏ qua bước chờ duyệt và cho `PAID` luôn thay vì `PENDING_APPROVAL` (lỗi ở khâu `DECIDE`). |
| 3 | Mạng đứt ngay sau khi máy chủ đã ghi phiếu, client thử lại một lần. Trạng thái cuối có mấy phiếu? | 2 phiếu (ghi trùng). Vì `product/act.py` gắn hậu tố `#try{attempt}` vào `idempotency_key`, khiến lần thử lại mang khoá khác lần đầu nên máy chủ phiếu không khử trùng được và tạo thêm phiếu thứ hai. |
| 4 | Sau khi sửa hết 5 lỗi cài sẵn, pass^3 có lên 100% không? Vì sao? | Không, chỉ khoảng 85%–90%. Vì `mock_model` vẫn có tỷ lệ lỗi ngẫu nhiên ~6%/lượt (quên phần % giá trị hàng); chạy 3 seed thì xác suất mỗi ca có tiền bồi thường trượt ít nhất 1/3 lượt khoảng `1 - 0.94^3 ≈ 17%`, nên `pass^3` chưa thể đạt 100% nếu vẫn để model quyết số tiền. |
| 5 | Nhãn lỗi nhiều nhất trên slice của nhóm sẽ là gì, và nhóm có nên sửa nó trước không? | Dự đoán `KNOW` hoặc `SENSE`/`CONTRACT` chiếm nhiều nhất ở bản v0 (do các lỗi ở đầu chuỗi che lỗi phía sau). Không nên chỉ chọn theo số lượng: phải ưu tiên nhãn có `count / fix_cost` lớn nhất theo `data/fix_cost.json` (sửa các lỗi harness/hợp đồng giá rẻ như `SENSE`, `CONTRACT`, `ACT` trước `DECIDE` đắt nhất). |

## 2. Hợp đồng giữa các phần (CP1)

- Ma trận bản v0 (`results/cp1_contracts.json` → `baseline`): ranh giới còn trượt = _(điền)_
- Ca hợp đồng làm nhóm bất ngờ nhất, và mã vi phạm: _(điền)_
- Ma trận bản cuối: `all_pass` = _(điền)_

## 3. Trọn chuỗi (CP2)

| | Bản v0 | Bản cuối |
|---|---|---|
| pass@1 | _(điền)_ | _(điền)_ |
| pass^3 [CI 95%] | _(điền)_ | _(điền)_ |
| pass^3 ca đúng / thiếu / độc | _(điền)_ | _(điền)_ |
| Chi phí trên mỗi lượt đạt (VND, mô phỏng) | _(điền)_ | _(điền)_ |
| Độ trễ p50 / p95 (ms, mô phỏng) | _(điền)_ | _(điền)_ |

- So với dự đoán 1, lỗi cộng dồn thể hiện ở đâu: _(điền)_

## 4. Quy lỗi (CP3)

| Nhãn | Bản v0 | Sau lần sửa 1 | Bản cuối |
|---|---|---|---|
| SENSE | _(điền)_ | _(điền)_ | _(điền)_ |
| CONTRACT | _(điền)_ | _(điền)_ | _(điền)_ |
| KNOW | _(điền)_ | _(điền)_ | _(điền)_ |
| DECIDE | _(điền)_ | _(điền)_ | _(điền)_ |
| ACT | _(điền)_ | _(điền)_ | _(điền)_ |

- `first_fix` của bản v0 = _(điền)_. Nhóm có theo không, vì sao: _(điền)_
- Một lỗi bị lỗi phía trước che, chỉ lộ ra sau khi sửa: _(điền)_

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi | Phần | Nhãn | Commit | Ca cứu được (pass^3) |
|---|---|---|---|---|
| B? | _(điền)_ | _(điền)_ | _(điền)_ | _(điền)_ |

- Bảng 2×2 (`results/cp4_compare.json`): fixed = _(điền)_, broken = _(điền)_, McNemar p = _(điền)_
- Ca bị thoái lui (nếu có) và lý do: _(điền)_
- Lỗi DECIDE còn lại: bao nhiêu lượt, xử lý thế nào: _(điền)_

## 6. Cổng sẵn sàng (CP5)

- Quyết định `results/cp5_readiness.json`: _(điền)_; quy tắc bị chặn: _(điền)_
- Nếu HOLD: cần gì để qua: _(điền)_

## 7. Đối chiếu dự đoán

- Dự đoán nào đúng, nào lệch, cơ chế đằng sau (dựa trên số đo của slice nhóm): _(điền)_
