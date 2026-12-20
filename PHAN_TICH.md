# Phân tích và thiết kế: An Khang Prescription CLI

## 1. Cấu trúc dữ liệu

Sổ đơn gồm ba thành phần:

- `orders`: dict có dạng `mã_đơn -> {"phone": số_điện_thoại, "items": [(mã_thuốc, số_lượng), ...]}`.
- `by_phone`: dict có dạng `số_điện_thoại -> [mã_đơn, ...]`. List giữ đúng thứ tự tạo đơn.
- `next`: số thứ tự sẽ cấp cho đơn hợp lệ tiếp theo.

`parse_items` chuẩn hóa mã thuốc thành chữ hoa và dùng `set` để nhận ra thuốc trùng dù cách viết khác hoa/thường.

## 2. Input / Output và trường hợp biên

| Chức năng | Input | Output khi hợp lệ | Trường hợp lỗi / bẫy |
|---|---|---|---|
| Tạo đơn | Số điện thoại và chuỗi thuốc, ví dụ `0912345678`, `PARA x2, VITC x1` | Trả mã `DTxxxx`, thêm đơn vào `orders` và mã vào list của khách trong `by_phone` | SĐT không đủ 10 chữ số, không bắt đầu bằng 0 hoặc có ký tự không phải số: `Số điện thoại phải gồm 10 chữ số, bắt đầu bằng 0`. Dòng thuốc thiếu `x`, mã ngoài 2-8 chữ/số, số lượng ngoài 1-10, có ký tự lạ hoặc dòng rỗng: `Dòng thuốc sai dạng: <phần sai>`. Mã thuốc lặp sau chuẩn hóa: `Thuốc lặp trong đơn: <MÃ>`. Không lỗi nào được làm tăng `next`. |
| Tra danh sách đơn | Số điện thoại | List mã đơn theo thứ tự tạo | Khách chưa có đơn: `Khách <số> chưa có đơn`. Số điện thoại được bỏ khoảng trắng trước khi kiểm tra. |
| Tra thuốc mua nhiều nhất | Số điện thoại | `(mã thuốc, tổng số lượng)`; nếu hòa, chọn thuốc xuất hiện trước trong các đơn theo thứ tự tạo | Khách chưa có đơn: `Khách <số> chưa có đơn`. |
| Hủy đơn | Mã đơn | Trả số điện thoại; xóa đơn khỏi `orders` và mã khỏi `by_phone` | Mã không tồn tại hoặc đã hủy: `Không có đơn <MÃ>`. Nếu khách hết đơn, xóa luôn khóa số điện thoại trong `by_phone`. |
| Thoát | Chọn `4` | In số đơn còn lưu và kết thúc | Lựa chọn ngoài 1-4: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 4.` |

## 3. Luồng xử lý

1. `make_book()` tạo dict rỗng và thêm ba đơn mẫu thông qua `add_order()`.
2. Khi tạo đơn: bỏ khoảng trắng của số điện thoại, kiểm tra số điện thoại; phân tích toàn bộ dòng thuốc; chuẩn hóa mã và kiểm tra trùng bằng `set`; chỉ khi mọi dữ liệu hợp lệ mới lấy `next` làm mã đơn, cập nhật cả hai dict rồi tăng `next`.
3. Khi tra cứu: chuẩn hóa số điện thoại rồi lấy trực tiếp list mã từ `by_phone`. Menu phụ chọn liệt kê mã hoặc tính tổng từng thuốc qua những đơn của riêng khách đó.
4. Khi hủy: chuẩn hóa mã đơn, lấy đơn trong `orders`, xóa mã tương ứng khỏi list của khách; nếu list rỗng thì xóa khóa khách.
5. Menu chính nằm trong vòng lặp. Mỗi thao tác bắt `ValueError`, in `Lỗi: ...` và quay lại menu, không làm chương trình dừng.

## 4. Hai dict sau từng thao tác màn hình mẫu

Ký hiệu `orders` viết gọn thành `mã: (số_điện_thoại, danh_sách_thuốc)`.

| Thao tác | `orders` | `by_phone` |
|---|---|---|
| Sau khi nạp sổ mẫu | `DT0001: (0912345678, [(PARA,2),(VITC,1)])`; `DT0002: (0987654321, [(AMOX,1)])`; `DT0003: (0912345678, [(VITC,3)])` | `0912345678: [DT0001, DT0003]`; `0987654321: [DT0002]` |
| Tra danh sách khách 0912345678 | Không đổi | Không đổi |
| Tra thuốc mua nhiều nhất khách 0912345678 | Không đổi | Không đổi; VITC tổng 4, PARA tổng 2 |
| Tạo đơn lỗi do PARA bị lặp | Không đổi; `next` vẫn là 4 | Không đổi |
| Tạo đơn lỗi do `AMOX 2` thiếu x | Không đổi; `next` vẫn là 4 | Không đổi |
| Tạo đơn hợp lệ cho 0987654321: `AMOX x2` | Thêm `DT0004: (0987654321, [(AMOX,2)])` | `0912345678: [DT0001,DT0003]`; `0987654321: [DT0002,DT0004]` |
| Hủy `DT0001` | Xóa `DT0001`, còn `DT0002`, `DT0003`, `DT0004` | `0912345678: [DT0003]`; `0987654321: [DT0002,DT0004]` |
| Hủy `DT0009` không tồn tại | Không đổi | Không đổi |

## 5. Vì sao chỉ tạo mã sau khi kiểm tra dữ liệu?

Nếu tăng `next` hoặc ghi đơn trước khi kiểm tra xong, một đơn sai có thể làm số đơn bị nhảy hoặc để lại dữ liệu dở dang. Vì vậy chương trình kiểm tra số điện thoại và phân tích toàn bộ thuốc trước. Sau khi hợp lệ mới tạo mã, ghi vào `orders`, thêm mã vào `by_phone` và tăng `next`. Nhờ đó đơn sai không chiếm mã.

## 6. Big-O

Gọi `N` là tổng số đơn của toàn chuỗi và `k` là số đơn của một khách.

- Cách cũ duyệt list toàn bộ đơn để lọc khách: mỗi lần tra cứu cần `O(N)`.
- Cách mới dùng `by_phone[phone]`: tra khóa dict trung bình `O(1)`, sau đó lấy list kết quả `O(k)`; tổng `O(1 + k)`, không phụ thuộc việc phải duyệt `N` đơn.
- Tính thuốc mua nhiều nhất cần duyệt các dòng thuốc trong `k` đơn của khách, gọi tổng số dòng thuốc đó là `r`, nên `O(r)`.
- Thêm đơn: cập nhật dict trung bình `O(1)` ngoài chi phí phân tích chuỗi thuốc. Hủy đơn cần tìm/xóa mã trong list của khách, `O(k)`.
- Bộ nhớ dùng `O(N + M)` với `M` là số khách, vì lưu mỗi đơn và một mã tham chiếu trong list khách.
