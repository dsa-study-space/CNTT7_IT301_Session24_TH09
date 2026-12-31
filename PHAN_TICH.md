# Phân tích và thiết kế: xếp hạng tài xế Lalamove

## 1. Input / Output

| Chức năng | Dữ liệu nhập (kiểu) | Kết quả in ra khi hợp lệ | Thông báo trong các bẫy |
|---|---|---|---|
| **1. Xem bảng xếp hạng** | Không nhập thêm (chọn `1`), dùng `ranking(drivers)` gọi `fast_ranks` | Từng dòng `Hạng <h> \| <mã> \| <c> chuyến` (xếp theo hạng tăng dần, cùng hạng theo mã tăng dần), cuối cùng `Có <n> tài xế` | **Bẫy 1** (đồng hạng): nhảy cóc `1, 2, 2, 2, 5, 5, 7, 8`. **Bẫy 2**: `drivers` và `counts` gốc không bị sửa. **Bẫy 3** (rỗng): in `Có 0 tài xế`; (tất cả bằng nhau): mọi người đều hạng `1` |
| **2. Thêm tài xế** | `mã` (`str`, dạng `LA` + 3 chữ số, nhận chữ thường và khoảng trắng hai đầu), `số chuyến` (`str` -> `int` trong `[0, 2000]`) | `Đã thêm <mã>: <c> chuyến` | Sai định dạng mã: `Lỗi: Mã tài xế phải có dạng LA và 3 chữ số`. Trùng mã: `Lỗi: Mã tài xế đã có: <mã>`. Sai số chuyến: `Lỗi: Số chuyến phải là số nguyên từ 0 đến 2000`. Không thêm vào list/set khi lỗi |
| **3. Đối chiếu bản cũ và bản mới** | `hạt giống` (`str` -> `int` trong `[0, 9999]`), `số bộ` (`str` -> `int` trong `[1, 5000]`) | `Hạt giống <s>: bản mới khớp bản cũ ở cả <r> bộ` hoặc `Hạt giống <s>: lệch <k>/<r> bộ, bộ lệch đầu tiên <list>` | Sai hạt giống: `Lỗi: Hạt giống phải là số nguyên từ 0 đến 9999`. Sai số bộ: `Lỗi: Số bộ phải là số nguyên từ 1 đến 5000`. **Bẫy 4**: tái lập bằng `random.Random(seed)`, mỗi hàm nhận bản sao `list(case)` |
| **4. Đo bản cũ và bản mới** | Không nhập thêm (chọn `4`) | Bảng `n \| bản cũ (ms) \| bản mới (ms)` cho `n = 500, 1000, 2000` | **Bẫy 5**: `fast_ranks` xử lý 200.000 tài xế trong dưới 2 giây, không gọi `.count()`, `.index()` hay `slow_ranks` |
| **5. Thoát** | Không nhập thêm (chọn `5`) | `Tạm biệt!` và kết thúc vòng lặp | Nhập menu ngoài `1-5`: `Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5.` |

## 2. Luồng chương trình

```text
Bắt đầu:
  drivers <- make_drivers()
  codes <- tập hợp các mã tài xế từ drivers

Lặp vô hạn:
  Hiển thị menu chính (1..5)
  choice <- đọc và .strip() lựa chọn

  Nếu choice == "1":
      Với mỗi (rank, code, count) trong ranking(drivers):
          In "Hạng <rank> | <code> | <count> chuyến"
      In "Có <len(drivers)> tài xế"
  Ngược lại nếu choice == "2":
      code <- input("Mã tài xế: ")
      count_text <- input("Số chuyến: ")
      Thử gọi add_driver(drivers, codes, code, count_text):
          In "Đã thêm <added_code>: <added_count> chuyến"
      Nếu ValueError: in "Lỗi: <thông báo>"
  Ngược lại nếu choice == "3":
      Thử:
          seed <- parse_number(input("Hạt giống: "), 0, 9999, "Hạt giống")
          rounds <- parse_number(input("Số bộ: "), 1, 5000, "Số bộ")
          mismatches, first_bad <- compare(slow_ranks, fast_ranks, seed, rounds)
          In kết quả khớp hoặc lệch
      Nếu ValueError: in "Lỗi: <thông báo>"
  Ngược lại nếu choice == "4":
      In tiêu đề bảng
      Với mỗi (size, ms_old, ms_new) trong benchmark():
          In "n=<size> | <ms_old> | <ms_new>"
  Ngược lại nếu choice == "5":
      In "Tạm biệt!" và thoát vòng lặp
  Ngược lại:
      In "Lựa chọn không hợp lệ, vui lòng nhập số từ 1 đến 5."
```

## 3. Số phép so sánh của bản cũ

Trong `slow_ranks(counts)`:
- Vòng lặp ngoài duyệt `n` tài xế (`mine`).
- Với mỗi tài xế, vòng lặp trong duyệt lại toàn bộ `n` tài xế (`other`) và thực hiện phép so sánh `other > mine`.
- Tổng số phép so sánh luôn là **`n × n = n²`** (độ phức tạp thời gian **`O(n²)`**, không phụ thuộc dữ liệu đầu vào).
- Ví dụ với `n = 200.000`, bản cũ thực hiện **`40.000.000.000` (40 tỉ)** phép so sánh.

## 4. Thiết kế bản mới và Big-O

### Ý tưởng `fast_ranks(counts)`
1. Tạo bản sao đã sắp xếp giảm dần bằng `sorted_counts = sorted(counts, reverse=True)` (không sửa `counts` gốc).
2. Duyệt `sorted_counts` một lượt, dùng dictionary `rank_map` để ghi nhớ **vị trí xuất hiện đầu tiên** (đánh số từ 1) của mỗi giá trị số chuyến.
   - Nhờ chỉ lưu lần đầu gặp (`if value not in rank_map`), các tài xế có cùng số chuyến tự động nhận cùng hạng, và hạng của nhóm kế tiếp tự động nhảy cóc đúng theo `index + 1` (quy tắc `1, 2, 2, 2, 5`).
3. Duyệt `counts` theo đúng thứ tự đầu vào để trả về `[rank_map[value] for value in counts]`.

### Độ phức tạp
- **Thời gian:** `sorted()` dùng Timsort tốn `O(n log n)`, dựng `rank_map` tốn `O(n)`, ánh xạ kết quả tốn `O(n)` → tổng **`O(n log n)`**.
- **Bộ nhớ phụ:** **`O(n)`** cho `sorted_counts` và `rank_map`.

## 5. Bằng chứng cùng kết quả

| Hạt giống | Số bộ | Kết quả |
|---|---|---|
| 7 | 300 | `Hạt giống 7: bản mới khớp bản cũ ở cả 300 bộ` — `(0, None)` |
| 42 | 500 | `Hạt giống 42: bản mới khớp bản cũ ở cả 500 bộ` — `(0, None)` |
| 2024 | 1000 | `Hạt giống 2024: bản mới khớp bản cũ ở cả 1000 bộ` — `(0, None)` |

## 6. Số đo bản cũ và bản mới

Phiên bản Python, máy đo: Python `3.11.9` (64-bit), Windows 10 (build 26200).

| `n` | Bản cũ (ms) | Tỉ lệ bản cũ khi `n` gấp đôi | Bản mới (ms) | Tỉ lệ bản mới khi `n` gấp đôi |
|---|---|---|---|---|
| 500 | 6.44 | — | 0.16 | — |
| 1.000 | 30.35 | ~4.71x (tiệm cận `4x`, `O(n²)`) | 0.27 | ~1.65x (tiệm cận `2x`, `O(n log n)`) |
| 2.000 | 146.72 | ~4.83x (tiệm cận `4x`, `O(n²)`) | 0.45 | ~1.66x (tiệm cận `2x`, `O(n log n)`) |

## 7. Nghiên cứu mở rộng: cProfile (nguồn đã đọc)

Chạy `python nghien_cuu.py` với `n = 3.000` tài xế (hạt giống 24):

| Hàm | Tổng số lời gọi hàm | Tổng thời gian | Hàm tốn thời gian nhất (`tottime`) |
|---|---|---|---|
| `slow_ranks` | `3.002` calls | `0.942 s` | `slow_ranks` (`0.940 s`, chiếm ~99.8%) |
| `fast_ranks` | `4` calls | `0.002 s` | `fast_ranks` (`0.001 s`), `builtins.sorted` (`< 0.001 s`), `<listcomp>` (`< 0.001 s`) |

### `cProfile` trả lời câu hỏi nào mà `timeit` không trả lời được?
- `timeit` chỉ cho biết **tổng thời gian chạy** của cả đoạn mã hoặc hàm (nhanh hay chậm bao nhiêu mili-giây).
- `cProfile` + `pstats` cho biết **bên trong chương trình tốn thời gian ở đâu**: hàm nào được gọi bao nhiêu lần (`ncalls`), thời gian chạy thuần trong từng hàm (`tottime`), thời gian tích lũy bao gồm các hàm con (`cumtime`), và điểm nghẽn (bottleneck) thực sự cần tối ưu.

### Nguồn tham khảo
- Python Documentation — *The Python Profilers (`cProfile` and `pstats`)*: https://docs.python.org/3/library/profile.html
