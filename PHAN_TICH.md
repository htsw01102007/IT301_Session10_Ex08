# Phân tích và thiết kế: công thức khuyến mãi Haravan

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| 1 (Xem giá khuyến mãi) | Chọn `"1"` từ menu chính | `"Công thức: <công_thức>"` và từng dòng `"SPxx \| <tên> \| <giá_gốc> -> <giá_KM>"` | Không đổi công thức nếu chưa nhập mới; mặc định ban đầu công thức là `gia`. |
| 2 (Đổi công thức) | `text: str` (công thức hậu tố) | Chuẩn hóa khoảng trắng thừa và in `"Đã áp dụng: <công_thức>"` | **Bẫy 2, 3, 4, 5**: biểu thức trống/lạ/thiếu-thừa toán hạng (`"Lỗi: Biểu thức không hợp lệ"`), chia cho 0 (`"Lỗi: Không chia được cho 0"`), hoặc có sản phẩm bị giá âm (`"Lỗi: Giá sau khuyến mãi của <mã> bị âm"`). Mọi trường hợp lỗi đều **giữ nguyên công thức cũ**. |
| 3 (Thử một giá) | Chọn GP `"1"`/`"2"`, `text: str`, `price_text: str` | `"Kết quả: <tiền>"` | **Bẫy 1**: đúng thứ tự toán hạng (`5 3 -` là `2`, `10 3 /` là `3`). **Bẫy 4**: `1 0 / +` báo chia cho 0; `1 + 0 /` báo không hợp lệ. **Bẫy 5**: menu phụ sai in `"Lựa chọn không hợp lệ."`; giá gốc không phải số nguyên không âm báo lỗi nhập liệu. |
| 4 (Đo so sánh) | Chọn `"4"` từ menu chính | Bảng thời gian (ms) `eval_v1` và `eval_v2` với `n = 1000, 2000, 4000` toán tử | Không có dữ liệu nhập từ người dùng. |
| 5 & Menu chính | Lựa chọn `str` | Chọn `"5"`: `"Đã lưu công thức. Tạm biệt!"` | Nhập khác `1..5`: `"Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."` |

## 2. Luồng chương trình

```text
Khởi tạo shop = Shop()  # gồm 3 sản phẩm và formula = "gia"
Lặp vô hạn:
    In menu chính (1..5), đọc choice
    Nếu choice == "1": gọi promo_prices(shop) -> in công thức và bảng giá trước/sau khuyến mãi
    Nếu choice == "2": đọc công thức -> gọi set_formula(shop, text) (dùng eval_v2 kiểm tra toàn bộ SP và giá >= 0) -> in "Đã áp dụng: ..." hoặc "Lỗi: ..."
    Nếu choice == "3": chọn giải pháp 1 hoặc 2 (sai báo "Lựa chọn không hợp lệ."), đọc công thức & giá gốc -> gọi eval_v1/eval_v2 -> in kết quả hoặc lỗi
    Nếu choice == "4": gọi benchmark((1000, 2000, 4000)) -> in bảng so sánh ms
    Nếu choice == "5": in "Đã lưu công thức. Tạm biệt!" -> kết thúc
    Ngược lại: báo "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Hai giải pháp

### Giải pháp 1: Rút gọn lặp tại toán tử đầu tiên (`eval_v1`)
- **Ý tưởng:** Tách chuỗi thành list `tokens`. Chừng nào list còn nhiều hơn 1 phần tử, quét từ trái sang phải tìm toán tử đầu tiên; nếu đứng trước nó không đủ 2 toán hạng (`op_idx < 2`) thì báo `Biểu thức không hợp lệ`, ngược lại tính `apply(op, a, b)` và ghép thành list mới ngắn đi 2 phần tử rồi lặp lại.
- **Chạy tay trên `gia 3 + 2 * 1 - 4 /` với `gia = 1000` (`[1000, 3, '+', 2, '*', 1, '-', 4, '/']`):**
  1. Tìm thấy `'+'` ở vị trí `2`: tính `1000 + 3 = 1003` -> `[1003, 2, '*', 1, '-', 4, '/']`
  2. Tìm thấy `'*'` ở vị trí `2`: tính `1003 * 2 = 2006` -> `[2006, 1, '-', 4, '/']`
  3. Tìm thấy `'-'` ở vị trí `2`: tính `2006 - 1 = 2005` -> `[2005, 4, '/']`
  4. Tìm thấy `'/'` ở vị trí `2`: tính `2005 // 4 = 501` -> `[501]` -> kết quả **`501`**.
- **Số phần tử bị duyệt và chép theo `n`:** Sau bước tách `O(n)`, mỗi lần rút gọn phải tạo và chép lại danh sách mới kích thước giảm dần (`n - 2, n - 4, ..., 1`), dẫn đến tổng cộng `~ n² / 4` phần tử bị chép (và nếu nhiều toán hạng nằm đầu thì còn quét thêm `O(n²)` phần tử để tìm toán tử) -> **`O(n²)`**.
- **Mã giả:**
  ```text
  tokens = to_tokens(text, price)
  Trong khi len(tokens) > 1:
      Tìm vị trí op_idx đầu tiên là toán tử trong tokens
      Nếu op_idx < 2: báo ValueError("Biểu thức không hợp lệ")
      val = apply(tokens[op_idx], tokens[op_idx - 2], tokens[op_idx - 1])
      tokens = tokens[:op_idx - 2] + [val] + tokens[op_idx + 1:]
  Nếu tokens[0] là toán tử: báo ValueError("Biểu thức không hợp lệ")
  Trả về tokens[0]
  ```

### Giải pháp 2: Dùng ngăn xếp — Stack (`eval_v2`)
- **Ý tưởng:** Duyệt `tokens` **đúng một lượt** từ trái sang phải và dùng `stack` lưu các toán hạng chờ tính: gặp số thì `append` vào đỉnh stack; gặp toán tử thì kiểm tra `len(stack) >= 2`, `pop` hai toán hạng (`b` trước, `a` sau để giữ đúng thứ tự `a op b`), tính kết quả rồi đẩy lại vào stack. Kết thúc vòng lặp, stack hợp lệ phải còn đúng 1 phần tử.
- **Chạy tay trên `gia 3 + 2 * 1 - 4 /` với `gia = 1000`:**
  1. `1000` -> `stack = [1000]`; `3` -> `stack = [1000, 3]`
  2. `'+'` -> pop `b=3, a=1000`, tính `1003` -> `stack = [1003]`
  3. `2` -> `stack = [1003, 2]`; `'*'` -> pop `b=2, a=1003`, tính `2006` -> `stack = [2006]`
  4. `1` -> `stack = [2006, 1]`; `'-'` -> pop `b=1, a=2006`, tính `2005` -> `stack = [2005]`
  5. `4` -> `stack = [2005, 4]`; `'/'` -> pop `b=4, a=2005`, tính `501` -> `stack = [501]` -> kết quả **`501`**.
- **Số phần tử bị duyệt và chép theo `n`:** Duyệt qua danh sách `tokens` đúng **`n` phần tử** (`O(n)`), không hề cắt ghép hay chép lại danh sách; mỗi thao tác `append`/`pop` trên cuối `stack` tốn **`O(1)`**.
- **Mã giả:**
  ```text
  tokens = to_tokens(text, price)
  stack = []
  Cho mỗi tok trong tokens:
      Nếu tok là toán tử:
          Nếu len(stack) < 2: báo ValueError("Biểu thức không hợp lệ")
          b = stack.pop(); a = stack.pop()
          stack.append(apply(tok, a, b))
      Ngược lại:
          stack.append(tok)
  Nếu len(stack) != 1: báo ValueError("Biểu thức không hợp lệ")
  Trả về stack[0]
  ```

## 4. So sánh

| Tiêu chí | Giải pháp 1 (`eval_v1`) | Giải pháp 2 (`eval_v2`) |
|---|---|---|
| Tốc độ (Big-O, số đo) | `O(n²)` — `n` gấp đôi thì thời gian tăng ~3,5–4 lần (`25.84 ms` ở `n = 4.000`) | **`O(n)`** — `n` gấp đôi thì thời gian chỉ tăng ~2 lần (`1.35 ms` ở `n = 4.000`, `200.001` phần dưới `0.1 giây`) |
| Bộ nhớ phụ | `O(n)` (nhiều bản sao danh sách trung gian liên tiếp) | `O(n)` (một list `tokens` và một `stack` duy nhất) |
| Độ dễ đọc | Dễ hiểu cách gom từng cặp từ trái | Rất gọn, chuẩn mực của thuật toán tính biểu thức hậu tố |
| Dễ bảo trì | Kém hơn khi phải xử lý vị trí cắt ghép | Rõ ràng, tách bạch đẩy số và rút 2 toán hạng khỏi stack |
| Phù hợp công thức dài | Không phù hợp (`200.001` phần sẽ mất hàng chục giây) | **Rất phù hợp**: chạy `200.001` phần trong ~`0.05 giây`, dưới hạn `1 giây` |

Phiên bản Python, máy đo: Python 3.13, Windows 11 (CPU Intel64)

| n | Giải pháp 1 (ms) | Giải pháp 2 (ms) |
|---|---|---|
| 1.000 | `2.27` | `0.35` |
| 2.000 | `7.12` (x3.1) | `0.73` (x2.1) |
| 4.000 | `25.84` (x3.6) | `1.35` (x1.8) |

Lựa chọn và lý do: Chọn **Giải pháp 2 (`eval_v2` dùng stack)** cho hệ thống Haravan vì mọi công thức hợp lệ lẫn sai (kể cả bẫy thứ tự chia cho 0) đều cho kết quả và thông báo lỗi giống hệt Giải pháp 1, nhưng giảm độ phức tạp từ `O(n²)` xuống **`O(n)`** — loại bỏ hoàn toàn chi phí cắt ghép list lặp lại và xử lý công thức dài `200.001` phần trong chưa đầy `0,1 giây`.
