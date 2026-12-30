# Phân tích và thiết kế: đọc phiếu nhập kho và bảng test báo lỗi

## 1. Input / Output

| Hàm | Đầu vào (kiểu dữ liệu) | Trả về khi hợp lệ | Trả về hoặc lỗi trong các bẫy |
|---|---|---|---|
| `parse_line` | `line: str` (dòng định dạng `mã;số lượng;đơn giá`) | `tuple[str, int, int]` gồm `(mã, số lượng, đơn giá)` đã bỏ khoảng trắng hai đầu và viết hoa mã. Ví dụ: `" sp07 ; 12 ; 0"` → `("SP07", 12, 0)` (Bẫy 2). | Báo `ValueError` với đúng 1 lời báo đầu tiên theo thứ tự kiểm tra:<br>- Bẫy 1 (`"AB1;x;y"`): báo `"mã hàng không hợp lệ"`.<br>- Bẫy 3 (`"SP01;-3;20"`, `"SP01;2.5;20"`): báo `"số lượng phải là số nguyên"`; `"SP01;000;20"`: báo `"số lượng phải lớn hơn 0"`.<br>- Bẫy 4 (`""`): báo `"dòng phải có 3 cột"`; `"SP01;5;"`: báo `"đơn giá phải là số nguyên"`. |
| `read_receipt` | `lines: list[str]` (danh sách các dòng phiếu) | `tuple[list[tuple[str, int, int]], list[str]]` gồm `(items, errors)`. Phiếu rỗng `[]` → `([], [])`. | Không dừng khi gặp dòng lỗi. Dòng hợp lệ vào `items`, dòng lỗi thứ `k` (đếm từ 1) vào `errors` dạng `"dòng k: <lời báo lỗi>"`. |
| `check_error_table` | `cases: list[tuple[str, str]]` (danh sách `(dòng phiếu, lời báo chờ đợi)`) | `[]` (mọi dòng đều báo đúng `ValueError` và đúng nguyên văn lời báo). | Bẫy 5: Trả `list[int]` là số thứ tự (đếm từ 1) các dòng **không đạt** (dòng hợp lệ không báo lỗi, hoặc báo sai nội dung lời báo). |
| `coverage` | `cases: list[tuple[str, str]]` (bảng test lỗi) | `dict[str, int]` có đủ 5 key từ `MESSAGES`, value là số dòng chờ lời báo đó. | Bảng rỗng `[]` trả về cả 5 key với value `0`. Lời báo lạ không nằm trong `MESSAGES` sẽ được bỏ qua. |

## 2. Giải thuật `parse_line` và lưu đồ

### Các bước giải thuật
- **B1 (Tách cột):** Tách chuỗi `line` theo dấu `;` thành `parts`. Nếu `len(parts) != 3` → báo `ValueError("dòng phải có 3 cột")`.
- **B2 (Chuẩn hóa):** Bỏ khoảng trắng hai đầu cho cả 3 cột; đổi cột mã (`code`) sang chữ hoa.
- **B3 (Kiểm tra mã hàng):** Nếu `code` không có độ dài 4, hoặc không bắt đầu bằng `"SP"`, hoặc 2 ký tự cuối không phải chữ số ASCII (`0-9`) → báo `ValueError("mã hàng không hợp lệ")`.
- **B4 (Kiểm tra kiểu số lượng):** Nếu `qty_text` rỗng hoặc không chỉ gồm chữ số ASCII → báo `ValueError("số lượng phải là số nguyên")`.
- **B5 (Kiểm tra số lượng > 0):** Chuyển `qty = int(qty_text)`. Nếu `qty == 0` → báo `ValueError("số lượng phải lớn hơn 0")`.
- **B6 (Kiểm tra đơn giá):** Nếu `price_text` rỗng hoặc không chỉ gồm chữ số ASCII → báo `ValueError("đơn giá phải là số nguyên")`.
- **B7 (Trả kết quả):** Chuyển `price = int(price_text)` và trả về `(code, qty, price)`.

### Lưu đồ 5 điểm kiểm tra

```text
Bắt đầu: line
   │
   ▼
[1] len(line.split(";")) == 3 ? ──Không──► ValueError("dòng phải có 3 cột")
   │ Có
   ▼
Chuẩn hóa: strip() 3 cột, upper() mã hàng
   │
   ▼
[2] Mã dạng "SP" + 2 chữ số ?   ──Không──► ValueError("mã hàng không hợp lệ")
   │ Có
   ▼
[3] Số lượng chỉ gồm chữ số ?   ──Không──► ValueError("số lượng phải là số nguyên")
   │ Có
   ▼
[4] int(số lượng) > 0 ?         ──Không──► ValueError("số lượng phải lớn hơn 0")
   │ Có
   ▼
[5] Đơn giá chỉ gồm chữ số ?    ──Không──► ValueError("đơn giá phải là số nguyên")
   │ Có
   ▼
Trả về (code, qty, price)
```

## 3. Thiết kế bảng `ERROR_CASES`

| Dòng phiếu | Kiểu sai | Lời báo chờ đợi | Vì sao các kiểm tra trước không báo |
|---|---|---|---|
| `"SP01;5"` | Thiếu cột đơn giá (2 cột) | `dòng phải có 3 cột` | Đây là kiểm tra đầu tiên (bước 1). |
| `"SP01;5;20;ghi_chu"` | Thừa cột (4 cột) | `dòng phải có 3 cột` | Đây là kiểm tra đầu tiên (bước 1). |
| `""` | Dòng rỗng (1 cột) | `dòng phải có 3 cột` | Đây là kiểm tra đầu tiên (bước 1). |
| `"SP1;5;20"` | Mã hàng thiếu chữ số | `mã hàng không hợp lệ` | Đủ 3 cột (`SP1`, `5`, `20`). |
| `"AB01;5;20"` | Mã hàng sai tiền tố | `mã hàng không hợp lệ` | Đủ 3 cột (`AB01`, `5`, `20`). |
| `"SP001;5;20"` | Mã hàng thừa chữ số | `mã hàng không hợp lệ` | Đủ 3 cột (`SP001`, `5`, `20`). |
| `"SP01;-3;20"` | Số lượng âm (có dấu `-`) | `số lượng phải là số nguyên` | Đủ 3 cột; mã `SP01` hợp lệ. |
| `"SP01;2.5;20"` | Số lượng thập phân (có dấu `.`) | `số lượng phải là số nguyên` | Đủ 3 cột; mã `SP01` hợp lệ. |
| `"SP01;0;20"` | Số lượng bằng 0 | `số lượng phải lớn hơn 0` | Đủ 3 cột; mã `SP01` hợp lệ; `"0"` chỉ gồm chữ số. |
| `"SP01;000;20"` | Số lượng bằng 0 (nhiều số 0) | `số lượng phải lớn hơn 0` | Đủ 3 cột; mã `SP01` hợp lệ; `"000"` chỉ gồm chữ số. |
| `"SP01;5;"` | Cột đơn giá rỗng | `đơn giá phải là số nguyên` | Đủ 3 cột; mã `SP01` hợp lệ; `"5"` là số nguyên > 0. |
| `"SP01;5;-10"` | Đơn giá âm (có dấu `-`) | `đơn giá phải là số nguyên` | Đủ 3 cột; mã `SP01` hợp lệ; `"5"` là số nguyên > 0. |

## 4. Ba dòng của bảng viết bằng pytest

```python
import pytest
from dong_nhap_kho import MESSAGES, parse_line


@pytest.mark.parametrize("line, expected_msg", [
    ("SP01;5", MESSAGES[0]),
    ("SP1;5;20", MESSAGES[1]),
    ("SP01;0;20", MESSAGES[3]),
])
def test_ba_dong_loi_mau(line, expected_msg):
    with pytest.raises(ValueError, match=expected_msg):
        parse_line(line)
```

**Vì sao không dùng `pytest.raises(Exception)`?**
- `Exception` quá rộng: mọi lỗi lập trình ngoài ý muốn (như `NameError` do gõ nhầm tên biến, `TypeError` do truyền sai kiểu, hay `AttributeError`) đều kế thừa từ `Exception` và sẽ làm test vẫn "xanh" (dương tính giả), che giấu lỗi thật trong mã nguồn.
- Chỉ định đúng `ValueError` kèm `match=` đảm bảo hàm báo đúng loại lỗi nghiệp vụ đã quy ước và đúng thông báo lỗi.

## 5. Một bản viết sai thứ tự kiểm tra và dòng bắt được nó

- **Bản viết sai:** Kiểm tra **đơn giá** trước khi kiểm tra **mã hàng** (hoặc kiểm tra số lượng bằng `int()` trước khi kiểm tra chuỗi chỉ gồm chữ số).
- **Cụ thể:** Nếu kiểm tra `qty = int(qty_text); if qty <= 0:` **trước** bước kiểm tra `_is_ascii_digits(qty_text)`:
  - Với dòng **`"SP01;-3;20"`** trong `ERROR_CASES`, bản viết sai sẽ vào nhánh `qty <= 0` và báo `"số lượng phải lớn hơn 0"` thay vì `"số lượng phải là số nguyên"`.
  - Do đó dòng `"SP01;-3;20"` trong bảng `ERROR_CASES` sẽ bắt được ngay lỗi sai thứ tự này.
