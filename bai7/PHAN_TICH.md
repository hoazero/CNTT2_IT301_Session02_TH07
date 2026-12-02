
# Phân tích và thiết kế: đối soát VNPAY

## 1. Input / Output

| **Chức năng** | **Dữ liệu nhập (kiểu)** | **Kết quả in ra khi hợp lệ** | **Thông báo trong các bẫy** |
|---|---|---|---|
| 1. Xem tóm tắt hai sổ | Không cần nhập thêm dữ liệu. Sử dụng hai list giao dịch. | In số lượng giao dịch và tổng tiền của sổ hệ thống, ngân hàng. | Nếu một hoặc cả hai sổ rỗng thì số giao dịch và tổng tiền tương ứng bằng 0. |
| 2. Thêm giao dịch | Chọn sổ (số nguyên), mã giao dịch (chuỗi), số tiền (số nguyên). | Thêm giao dịch `[mã giao dịch, số tiền]` vào sổ được chọn. | Mã không đúng định dạng `VP` + 4 chữ số, mã bị trùng hoặc số tiền không phải số nguyên dương: hiển thị đúng thông báo theo docstring của hàm `add_tx`. |
| 3. Đối soát | Chọn giải pháp 1 hoặc 2 (số nguyên). | In ba nhóm: chỉ có ở hệ thống, chỉ có ở ngân hàng và lệch số tiền. Mã giao dịch được sắp xếp tăng dần. | Nếu một sổ rỗng, toàn bộ giao dịch của sổ còn lại thuộc nhóm chỉ có ở sổ đó. Nếu cả hai sổ rỗng, cả ba nhóm đều in `(không có)`. Nếu chọn sai giải pháp, in `Lựa chọn không hợp lệ.` |
| 4. Đo so sánh hai giải pháp | Không cần nhập dữ liệu. Sử dụng các bộ dữ liệu giả lập với n = 1.000, 2.000, 4.000. | In bảng thời gian chạy của hai giải pháp và tỉ lệ thời gian so với lần đo trước. | Nếu dữ liệu lớn, giải pháp 1 có thể chạy chậm hơn đáng kể. Giải pháp 2 cần đáp ứng yêu cầu xử lý 100.000 giao dịch trong 2 giây. |
| 5. Thoát | Chọn số 5. | In `Đã lưu biên bản đối soát. Tạm biệt!` và kết thúc chương trình. | Nếu nhập lựa chọn không thuộc 1–5, in `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

**Các quy tắc chung:**
- Mỗi giao dịch có dạng `[mã giao dịch, số tiền]`.
- Mã giao dịch không được trùng trong cùng một sổ.
- Số tiền phải là số nguyên dương.
- Hai sổ có thể chứa giao dịch theo thứ tự khác nhau.
- Các hàm nghiệp vụ không sử dụng `input()` và `print()`.
- Không sử dụng `dict`, `set` hoặc `collections`.
- Hai hàm đối soát không được làm thay đổi dữ liệu đầu vào.

## 2. Luồng chương trình

### Các bước hoạt động

1. Khởi tạo hai sổ giao dịch bằng hàm `make_books()`.
2. Hiển thị menu chính gồm 5 chức năng.
3. Nhận lựa chọn của người dùng.
4. Xử lý theo từng chức năng:
   - Chức năng 1: Tính số giao dịch và tổng tiền của từng sổ, sau đó hiển thị.
   - Chức năng 2: Cho phép chọn sổ, nhập mã và số tiền, kiểm tra dữ liệu rồi thêm giao dịch nếu hợp lệ.
   - Chức năng 3: Cho phép chọn giải pháp đối soát, gọi `reconcile_v1()` hoặc `reconcile_v2()` và hiển thị kết quả.
   - Chức năng 4: Gọi `benchmark()` để đo thời gian chạy hai giải pháp trên dữ liệu giả lập.
   - Chức năng 5: In thông báo kết thúc và thoát chương trình.
5. Nếu lựa chọn không hợp lệ, hiển thị thông báo lỗi và quay lại menu chính.
6. Lặp lại cho đến khi người dùng chọn thoát.

### Mã giả

```text
BẮT ĐẦU

    hệ_thống, ngân_hàng = make_books()

    LẶP:
        HIỂN THỊ MENU CHÍNH
        NHẬP lựa_chọn

        NẾU lựa_chọn = 1:
            HIỂN THỊ TÓM TẮT HAI SỔ

        NẾU lựa_chọn = 2:
            CHỌN SỔ
            NHẬP MÃ VÀ SỐ TIỀN
            KIỂM TRA VÀ THÊM GIAO DỊCH

        NẾU lựa_chọn = 3:
            HIỂN THỊ MENU ĐỐI SOÁT
            NHẬP giải_pháp

            NẾU giải_pháp = 1:
                KẾT QUẢ = reconcile_v1()

            NẾU giải_pháp = 2:
                KẾT QUẢ = reconcile_v2()

            HIỂN THỊ KẾT QUẢ

        NẾU lựa_chọn = 4:
            GỌI benchmark()
            HIỂN THỊ BẢNG THỜI GIAN

        NẾU lựa_chọn = 5:
            IN THÔNG BÁO TẠM BIỆT
            THOÁT VÒNG LẶP

        NẾU KHÔNG:
            IN THÔNG BÁO LỖI

KẾT THÚC
```

## 3. Hai giải pháp đối soát

### Giải pháp 1: Duyệt lồng nhau (Brute Force)

**Ý tưởng:**

Duyệt từng giao dịch trong sổ hệ thống, tìm mã giao dịch tương ứng trong sổ ngân hàng.

- Nếu không tìm thấy mã trong sổ ngân hàng: giao dịch chỉ có ở hệ thống.
- Nếu tìm thấy nhưng số tiền khác nhau: giao dịch thuộc nhóm lệch số tiền.
- Tiếp tục duyệt sổ ngân hàng để tìm những giao dịch không tồn tại trong sổ hệ thống.

Để tránh sử dụng `dict` hoặc `set`, có thể sử dụng vòng lặp lồng nhau và danh sách kết quả.

**Minh họa trên dữ liệu mẫu:**

Sổ hệ thống:

```text
VP1001: 1.000.000đ
VP1002: 2.000.000đ
VP1003: 89.000đ
VP1005: 500.000đ
VP1006: 710.000đ
```

Sổ ngân hàng:

```text
VP1006: 710.000đ
VP1003: 98.000đ
VP1002: 2.000.000đ
VP1001: 1.000.000đ
VP1004: 500.000đ
```

Kết quả:

```text
Chỉ có ở hệ thống: VP1005
Chỉ có ở ngân hàng: VP1004
Lệch số tiền: VP1003 hệ thống 89.000đ, ngân hàng 98.000đ
```

**Mã giả:**

```text
TẠO BA DANH SÁCH KẾT QUẢ RỖNG

VỚI MỖI giao_dịch TRONG sổ_hệ_thống:
    TÌM mã giao dịch trong sổ_ngân_hàng

    NẾU KHÔNG TÌM THẤY:
        THÊM giao dịch vào nhóm chỉ có ở hệ thống

    NẾU TÌM THẤY:
        NẾU số tiền khác nhau:
            THÊM giao dịch vào nhóm lệch số tiền

VỚI MỖI giao_dịch TRONG sổ_ngân_hàng:
    TÌM mã giao dịch trong sổ_hệ_thống

    NẾU KHÔNG TÌM THẤY:
        THÊM giao dịch vào nhóm chỉ có ở ngân hàng

SẮP XẾP CÁC NHÓM THEO MÃ TĂNG DẦN

TRẢ VỀ BA DANH SÁCH KẾT QUẢ
```

**Độ phức tạp:**

- Thời gian: O(n × m), với n và m là số giao dịch của hai sổ.
- Bộ nhớ phụ: O(n + m) trong trường hợp kết quả lưu tất cả giao dịch.

Ưu điểm là cách làm đơn giản, dễ hiểu và dễ triển khai. Nhược điểm là tốc độ giảm mạnh khi số lượng giao dịch tăng.

### Giải pháp 2: Sắp xếp và hai con trỏ (Sorting + Two Pointers)

**Ý tưởng:**

Sao chép hai sổ giao dịch, sau đó sắp xếp bản sao theo mã giao dịch tăng dần.

Sử dụng hai con trỏ `i` và `j` để duyệt đồng thời hai danh sách đã sắp xếp:

- Nếu mã giao dịch ở hệ thống nhỏ hơn mã ở ngân hàng: giao dịch chỉ có ở hệ thống.
- Nếu mã giao dịch ở ngân hàng nhỏ hơn mã ở hệ thống: giao dịch chỉ có ở ngân hàng.
- Nếu hai mã bằng nhau: so sánh số tiền để xác định giao dịch có lệch hay không.
- Khi một danh sách hết phần tử, các giao dịch còn lại thuộc nhóm chỉ có ở danh sách chưa hết.

**Minh họa:**

Sau khi sắp xếp:

```text
Hệ thống: VP1001, VP1002, VP1003, VP1005, VP1006
Ngân hàng: VP1001, VP1002, VP1003, VP1004, VP1006
```

Quá trình so sánh:

```text
VP1001 = VP1001 -> Cùng số tiền
VP1002 = VP1002 -> Cùng số tiền
VP1003 = VP1003 -> Lệch số tiền
VP1005 > VP1004 -> VP1004 chỉ có ở ngân hàng
VP1005 < VP1006 -> VP1005 chỉ có ở hệ thống
VP1006 = VP1006 -> Cùng số tiền
```

Kết quả:

```text
Chỉ có ở hệ thống: VP1005
Chỉ có ở ngân hàng: VP1004
Lệch số tiền: VP1003 hệ thống 89.000đ, ngân hàng 98.000đ
```

**Mã giả:**

```text
SAO CHÉP sổ_hệ_thống VÀ sổ_ngân_hàng

SẮP XẾP HAI BẢN SAO THEO MÃ GIAO DỊCH

ĐẶT i = 0
ĐẶT j = 0

TẠO BA DANH SÁCH KẾT QUẢ RỖNG

TRONG KHI i < số_giao_dịch_hệ_thống
VÀ j < số_giao_dịch_ngân_hàng:

    NẾU mã_hệ_thống < mã_ngân_hàng:
        THÊM giao dịch hệ thống vào nhóm chỉ có ở hệ thống
        i = i + 1

    NGƯỢC LẠI NẾU mã_hệ_thống > mã_ngân_hàng:
        THÊM giao dịch ngân hàng vào nhóm chỉ có ở ngân hàng
        j = j + 1

    NGƯỢC LẠI:
        NẾU số tiền khác nhau:
            THÊM vào nhóm lệch số tiền

        i = i + 1
        j = j + 1

THÊM CÁC GIAO DỊCH CÒN LẠI CỦA SỔ HỆ THỐNG
VÀO NHÓM CHỈ CÓ Ở HỆ THỐNG

THÊM CÁC GIAO DỊCH CÒN LẠI CỦA SỔ NGÂN HÀNG
VÀO NHÓM CHỈ CÓ Ở NGÂN HÀNG

TRẢ VỀ BA DANH SÁCH KẾT QUẢ
```

**Độ phức tạp:**

- Sắp xếp hai danh sách: O(n log n + m log m).
- Duyệt bằng hai con trỏ: O(n + m).
- Tổng thời gian: O(n log n + m log m).
- Bộ nhớ phụ: O(n + m) do cần bản sao của hai sổ và các danh sách kết quả.

Ưu điểm là hiệu quả với dữ liệu lớn, không cần sử dụng cấu trúc dữ liệu nâng cao và không làm thay đổi thứ tự của hai sổ gốc. Nhược điểm là phải thực hiện bước sắp xếp trước khi đối soát.

## 4. So sánh

| **Tiêu chí** | **Giải pháp 1** | **Giải pháp 2** |
|---|---|---|
| Tốc độ (Big-O, số đo) | O(n × m). Chậm khi số giao dịch lớn. | O(n log n + m log m). Nhanh hơn với dữ liệu lớn. |
| Bộ nhớ phụ | O(n + m) nếu lưu các nhóm kết quả. | O(n + m) do sao chép và lưu kết quả. |
| Độ dễ đọc | Rất dễ hiểu, sử dụng vòng lặp lồng nhau. | Cần hiểu sắp xếp và kỹ thuật hai con trỏ. |
| Dễ bảo trì | Dễ sửa đổi nhưng có thể chậm khi dữ liệu tăng. | Dễ mở rộng, các bước xử lý rõ ràng. |
| Phù hợp ngày sale | Không phù hợp với hàng trăm nghìn giao dịch. | Phù hợp hơn với dữ liệu lớn và yêu cầu tốc độ. |

### Kết quả benchmark

**Phiên bản Python:** Python 3.10

**Máy đo:** ............................................................

| **n** | **Giải pháp 1 (ms)** | **Giải pháp 2 (ms)** |
|---|---:|---:|
| 1.000 | ... | ... |
| 2.000 | ... (x...) | ... (x...) |
| 4.000 | ... (x...) | ... (x...) |

**Nhận xét kết quả:**

- Giải pháp 1 có thời gian chạy tăng nhanh khi số lượng giao dịch tăng. Khi kích thước dữ liệu tăng gấp đôi, thời gian chạy có xu hướng tăng khoảng 4 lần nếu hai sổ có kích thước tương đương.
- Giải pháp 2 có tốc độ tốt hơn nhờ sắp xếp và duyệt tuần tự. Khi kích thước dữ liệu tăng gấp đôi, thời gian chạy thường tăng khoảng 2 lần hoặc hơn một chút.
- Kết quả thực tế có thể thay đổi tùy cấu hình máy tính, phiên bản Python và dữ liệu kiểm thử.

### Lựa chọn và lý do

Lựa chọn **giải pháp 2 – Sắp xếp và hai con trỏ** làm giải pháp chính cho hệ thống đối soát VNPAY.

Lý do:

1. Có độ phức tạp thời gian thấp hơn so với giải pháp 1 khi dữ liệu tăng lớn.
2. Có khả năng xử lý hiệu quả hàng trăm nghìn giao dịch.
3. Không sử dụng `dict`, `set` hoặc `collections`, đáp ứng yêu cầu của đề bài.
4. Không làm thay đổi dữ liệu gốc, đảm bảo giữ nguyên thứ tự giao dịch phục vụ kiểm toán.
5. Dễ kiểm thử và cho kết quả giống giải pháp 1.

Giải pháp 1 vẫn được giữ lại để làm phương án đối chứng trong quá trình benchmark, chứng minh sự khác biệt về hiệu năng giữa hai cách tiếp cận.

**Kết luận:** Giải pháp 2 phù hợp hơn cho nghiệp vụ đối soát cuối ngày, đặc biệt trong những ngày sale có số lượng giao dịch tăng đột biến. Tuy nhiên, cần kiểm tra benchmark với 100.000 giao dịch trên máy thực tế để xác nhận yêu cầu thời gian xử lý dưới 2 giây.