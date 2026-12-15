# Báo cáo đối chiếu & gắn mã hồ sơ kèm theo (MSHSKT) — UBND Phường Thanh Bình

- **Spreadsheet:** [5. MỤC LỤC UBND PHƯỜNG THANH BÌNH MỚI (từ 25 trở đi)](https://docs.google.com/spreadsheets/d/1xD5-aAKaOiB9tDapfdLMR2c05B1LladN0dvqyPZR35E/edit?gid=804918037#gid=804918037)
- **Nguyên tắc xử lý:**
  - Giữ nguyên **100% giá trị** cột `H` (`MSHSKT`, riêng tab `45-215` nằm ở cột `I`), không thêm/sửa/xóa.
  - Các dòng hợp lệ hoàn toàn được nối thêm `(Kèm theo: ...)` vào cuối cột `D` theo đúng thứ tự mã ghi ở `MSHSKT`, giữ nguyên các tên giấy tờ đã ghi sẵn bằng chữ.
  - Các dòng có mã số chưa có trong bảng mã hoặc sai cú pháp số: **vẫn tô nền đỏ (`#FF0000`) ô `MSHSKT`** để theo dõi; đồng thời **vẫn ghép các mã/tên hợp lệ đang có** vào cột `D` (bỏ qua mã chưa có/sai cú pháp). Riêng các dòng không có mã hợp lệ nào hoặc thuộc nhóm chưa có bảng mã riêng thì giữ nguyên cột `D`.

## 1. Thống kê tổng hợp

- **Tổng số tab trong file:** 214
- **Số tab Tư pháp – Hộ tịch có cột `MSHSKT` chứa dữ liệu:** 171 (170 tab ở cột `H`, 1 tab `45-215` ở cột `I`)
- **Số tab đã cập nhật cột `D`:** 162
- **Số tab có ô `MSHSKT` bị bôi đỏ:** 109
- **Tổng số dòng có `MSHSKT`:** 5226
  - **Tổng số dòng đã ghép `(Kèm theo: ...)` vào cột `D`:** 5161
    - Đủ 100% mã hợp lệ (đợt 1): 4651
    - Bị bôi đỏ cột `MSHSKT` nhưng đã ghép phần mã hợp lệ vào cột `D` (đợt 2): 510
  - **Bị bôi đỏ cột `MSHSKT` và giữ nguyên cột `D` (không có mã hợp lệ hoặc nhóm chưa có bảng mã):** 63
  - **Tổng số ô `MSHSKT` bôi đỏ:** 573
  - **Ghi rõ không có hồ sơ đính kèm (bỏ qua hợp lệ, không bôi đỏ):** 2
- **Số dòng trống `MSHSKT` nằm trong 171 tab trên:** 39

| Loại hồ sơ | Tổng dòng có `MSHSKT` | Đủ mã (đợt 1) | Bôi đỏ đã ghép mã hợp lệ (đợt 2) | Bôi đỏ giữ nguyên cột `D` | Không có HS đính kèm |
|---|---:|---:|---:|---:|---:|
| KHAI SINH | 2500 | 2376 | 122 | 0 | 2 |
| KHAI TỬ | 960 | 832 | 81 | 47 | 0 |
| TRÍCH LỤC HỘ TỊCH | 666 | 585 | 81 | 0 | 0 |
| KẾT HÔN | 603 | 390 | 213 | 0 | 0 |
| XÁC NHẬN TÌNH TRẠNG HÔN NHÂN | 431 | 431 | 0 | 0 | 0 |
| CẢI CHÍNH HỘ TỊCH | 51 | 37 | 13 | 1 | 0 |
| NHẬN CHA MẸ CON | 13 | 0 | 0 | 13 | 0 |
| NUÔI CON NUÔI | 1 | 0 | 0 | 1 | 0 |
| GIÁM HỘ | 1 | 0 | 0 | 1 | 0 |

## 2. Tổng hợp các mã số chưa có trong bảng mã (theo loại hồ sơ)

| Loại hồ sơ | Mã số chưa có | Số dòng xuất hiện | Ghi chú đề xuất |
|---|---|---:|---|
| CẢI CHÍNH HỘ TỊCH | `8` | 5 | Cần bổ sung định nghĩa mã `8` cho bảng **CẢI CHÍNH HỘ TỊCH** |
| CẢI CHÍNH HỘ TỊCH | `9` | 5 | Cần bổ sung định nghĩa mã `9` cho bảng **CẢI CHÍNH HỘ TỊCH** |
| CẢI CHÍNH HỘ TỊCH | `11` | 9 | Cần bổ sung định nghĩa mã `11` cho bảng **CẢI CHÍNH HỘ TỊCH** |
| KHAI SINH | `12` | 95 | Cần bổ sung định nghĩa mã `12` cho bảng **KHAI SINH** |
| KHAI SINH | `13` | 7 | Cần bổ sung định nghĩa mã `13` cho bảng **KHAI SINH** |
| KHAI SINH | `14` | 5 | Cần bổ sung định nghĩa mã `14` cho bảng **KHAI SINH** |
| KHAI SINH | `15` | 1 | Cần bổ sung định nghĩa mã `15` cho bảng **KHAI SINH** |
| KHAI SINH | `16` | 18 | Cần bổ sung định nghĩa mã `16` cho bảng **KHAI SINH** |
| KHAI SINH | `17` | 3 | Cần bổ sung định nghĩa mã `17` cho bảng **KHAI SINH** |
| KHAI SINH | `2004` | 3 | Cần bổ sung định nghĩa mã `2004` cho bảng **KHAI SINH** |
| KHAI TỬ | `6` | 88 | Cần bổ sung định nghĩa mã `6` cho bảng **KHAI TỬ** |
| KHAI TỬ | `7` | 4 | Cần bổ sung định nghĩa mã `7` cho bảng **KHAI TỬ** |
| KHAI TỬ | `8` | 30 | Cần bổ sung định nghĩa mã `8` cho bảng **KHAI TỬ** |
| KHAI TỬ | `9` | 7 | Cần bổ sung định nghĩa mã `9` cho bảng **KHAI TỬ** |
| KHAI TỬ | `10` | 7 | Cần bổ sung định nghĩa mã `10` cho bảng **KHAI TỬ** |
| KHAI TỬ | `11` | 2 | Cần bổ sung định nghĩa mã `11` cho bảng **KHAI TỬ** |
| KHAI TỬ | `12` | 1 | Cần bổ sung định nghĩa mã `12` cho bảng **KHAI TỬ** |
| KẾT HÔN | `8` | 1 | Cần bổ sung định nghĩa mã `8` cho bảng **KẾT HÔN** |
| KẾT HÔN | `9` | 5 | Cần bổ sung định nghĩa mã `9` cho bảng **KẾT HÔN** |
| KẾT HÔN | `10` | 142 | Cần bổ sung định nghĩa mã `10` cho bảng **KẾT HÔN** |
| KẾT HÔN | `11` | 2 | Cần bổ sung định nghĩa mã `11` cho bảng **KẾT HÔN** |
| KẾT HÔN | `12` | 52 | Cần bổ sung định nghĩa mã `12` cho bảng **KẾT HÔN** |
| KẾT HÔN | `13` | 6 | Cần bổ sung định nghĩa mã `13` cho bảng **KẾT HÔN** |
| KẾT HÔN | `14` | 8 | Cần bổ sung định nghĩa mã `14` cho bảng **KẾT HÔN** |
| KẾT HÔN | `15` | 11 | Cần bổ sung định nghĩa mã `15` cho bảng **KẾT HÔN** |
| TRÍCH LỤC HỘ TỊCH | `8` | 23 | Cần bổ sung định nghĩa mã `8` cho bảng **TRÍCH LỤC HỘ TỊCH** |
| TRÍCH LỤC HỘ TỊCH | `9` | 1 | Cần bổ sung định nghĩa mã `9` cho bảng **TRÍCH LỤC HỘ TỊCH** |
| TRÍCH LỤC HỘ TỊCH | `10` | 26 | Cần bổ sung định nghĩa mã `10` cho bảng **TRÍCH LỤC HỘ TỊCH** |
| TRÍCH LỤC HỘ TỊCH | `11` | 26 | Cần bổ sung định nghĩa mã `11` cho bảng **TRÍCH LỤC HỘ TỊCH** |
| TRÍCH LỤC HỘ TỊCH | `12` | 11 | Cần bổ sung định nghĩa mã `12` cho bảng **TRÍCH LỤC HỘ TỊCH** |
| TRÍCH LỤC HỘ TỊCH | `17` | 1 | Cần bổ sung định nghĩa mã `17` cho bảng **TRÍCH LỤC HỘ TỊCH** |
| TRÍCH LỤC HỘ TỊCH | `22` | 1 | Cần bổ sung định nghĩa mã `22` cho bảng **TRÍCH LỤC HỘ TỊCH** |

## 3. Nhóm hồ sơ chưa có bảng mã riêng (bôi đỏ, giữ nguyên cột `D`)

Tổng cộng **15 dòng** thuộc các nhóm `NHẬN CHA MẸ CON`, `NUÔI CON NUÔI`, `GIÁM HỘ` (đã giữ nguyên cột `D` và bôi đỏ cột `MSHSKT`):

| Tab | Dòng | STT | Số, ký hiệu | Loại hồ sơ | Trích yếu (cột D) | Cột `MSHSKT` |
|---|---:|---|---|---|---|---|
| 59-281 | 5 | 1 | 46/QĐ-UBND | NHẬN CHA MẸ CON | Về việc công nhận việc nhận cha, con giữa Nguyễn Thanh Phong và Võ Nguyễn Thanh Ngân | `1, 4` |
| 59-282 | 5 | 1 | 20/QĐ-UBND | NHẬN CHA MẸ CON | Về việc công nhận việc nhận cha, con giữa Huỳnh Văn Hoàng và Huỳnh Nguyễn Trung Hảo | `1, 2` |
| 59-282 | 6 | 2 | 72/QĐ-UBND | NHẬN CHA MẸ CON | Về việc công nhận việc nhận cha, con giữa Trần Minh Hùng và Trần Minh An | `1, 2` |
| 59-283 | 5 | 1 | 46/QĐ-UBND | NHẬN CHA MẸ CON | Về việc công nhận việc nhận cha, con giữa Nguyễn Văn Ngà và Nguyễn Văn Châu | `1, 2, 3` |
| 59-284 | 5 | 1 | 55/QĐ-UBND | NHẬN CHA MẸ CON | Về việc công nhận việc nhận cha, con giữa Hồ Thanh Hiếu và Hồ Thanh Sang | `1, 3, ĐXNQH thân nhân` |
| 59-284 | 6 | 2 | 19/QĐ-UBND | NHẬN CHA MẸ CON | Về việc công nhận việc nhận cha, con giữa Nguyễn Hải Vân và Nguyễn Thành Anh | `1, 2, 3` |
| 59-285 | 5 | 1 | 01/TLCMC | NHẬN CHA MẸ CON | Trích lục đăng ký nhận con giữa Nguyễn Xuân Lâm và Triệu Nguyễn Xuân Thành | `1, 4, 2, 3` |
| 59-285 | 6 | 2 | 02/TLCMC | NHẬN CHA MẸ CON | Trích lục đăng ký nhận con giữa Vưu Huệ Ân và Vưu Bảo Trân | `1, 2, 3` |
| 59-285 | 7 | 3 | 03/TLCMC | NHẬN CHA MẸ CON | Trích lục đăng ký nhận con giữa Phan Ngọc Sông Thương và Phan Ngọc Tấn Đạt | `1, 2, 3, 4, 5, 6` |
| 59-285 | 8 | 4 | 05/TLCMC | NHẬN CHA MẸ CON | Trích lục đăng ký nhận con giữa Ngô Minh Trí và Đỗ Hoàng Long | `1, 2, 3, 4` |
| 59-286 | 5 | 1 | 01/2019/TLCMC | NHẬN CHA MẸ CON | Trích lục đăng ký nhận cha, con giữa Nguyễn Đức Thắng và Nguyễn Mẫn Thanh | `1, 2, 3, 8, 9, 10` |
| 59-287 | 5 | 1 | 01/2023/TLCMC | NHẬN CHA MẸ CON | Trích lục đăng ký nhận cha, con giữa Nguyễn Đức Thuần và Lê Tuyết Nhi | `1, 2, 4, 10` |
| 59-287 | 6 | 2 | 03/2023/TLCMC | NHẬN CHA MẸ CON | Trích lục đăng ký nhận cha, con giữa Trần Duy Hùng và Trần Kim Ngân | `1, 2, 8, 10` |
| 59-288 | 5 | 1 | 001/HTUB | NUÔI CON NUÔI | Về việc công nhận nuôi con nuôi của bà Nguyễn Thị Em | `1, 4` |
| 59-291 | 5 | 1 | 01/2023/TLGH | GIÁM HỘ | Trích lục đăng ký giám hộ giữa Ngô Kim Ngân và Mai Kim Huệ | `1, 2, 3, 4, 5` |

## 4. Danh sách chi tiết toàn bộ ô `MSHSKT` bị bôi đỏ (tổng 573 dòng)

| # | Tab | Dòng | Cột | STT | Số, ký hiệu | Loại hồ sơ | Giá trị `MSHSKT` | Lý do bôi đỏ | Trạng thái cột `D` |
|---:|---|---:|:---:|---|---|---|---|---|---|
| 1 | 25-142 | 31 | H | 27 | 026/KS.TP | KHAI SINH | `2, 14, 8` | Mã chưa có trong bảng: 14 | Đã ghép mã hợp lệ |
| 2 | 25-144 | 23 | H | 19 | 089/HTUB | KHAI SINH | `2, 3, 13` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 3 | 25-144 | 44 | H | 40 | 110/HTUB | KHAI SINH | `1, 2, 3, 8, 13` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 4 | 25-146 | 26 | H | 22 | 017/HTTP | KHAI SINH | `10, 1, 6, 13, 14` | Mã chưa có trong bảng: 13, 14 | Đã ghép mã hợp lệ |
| 5 | 26-147 | 41 | H | 37 | 074/HTUB | KHAI SINH | `10, 1, 2, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 6 | 27-153 | 36 | H | 32 | 043/HTUB | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 7 | 28-159 | 22 | H | 18 | 18/HTUB | KHAI SINH | `1, 2, 8, 3, 13, 4` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 8 | 29-163 | 9 | H | 5 | 005/HTUB | KHAI SINH | `1, 13, 4, 9` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 9 | 29-163 | 25 | H | 21 | 022/HTUB | KHAI SINH | `1,3,2004` | Mã chưa có trong bảng: 2004 | Đã ghép mã hợp lệ |
| 10 | 34-177 | 22 | H | 18 | 91 /2011 | KHAI SINH | `1, 2 3, 4, 8` | Sai cú pháp mã số: 2 3 | Đã ghép mã hợp lệ |
| 11 | 35-179 | 28 | H | 24 | 60/2012 | KHAI SINH | `1, 3, 13, 7` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 12 | 37-186 | 37 | H | 33 | 66/2014 | KHAI SINH | `1, 14, 3, 4` | Mã chưa có trong bảng: 14 | Đã ghép mã hợp lệ |
| 13 | 37-188 | 11 | H | 7 | 007/2015 | KHAI SINH | `1, 13` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 14 | 38-189 | 45 | H | 41 | 087/2015 | KHAI SINH | `1, 2, 17, 4, 8` | Mã chưa có trong bảng: 17 | Đã ghép mã hợp lệ |
| 15 | 39-192 | 18 | H | 14 | 58/2016 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 16 | 39-193 | 5 | H | 1 | 87/2016 | KHAI SINH | `1, 14, 3, 4` | Mã chưa có trong bảng: 14 | Đã ghép mã hợp lệ |
| 17 | 39-194 | 17 | H | 13 | 13/2017 | KHAI SINH | `1, 3, 4, 16, 6` | Mã chưa có trong bảng: 16 | Đã ghép mã hợp lệ |
| 18 | 39-194 | 50 | H | 46 | 46/2017 | KHAI SINH | `1, 12, 3, 4` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 19 | 40-196 | 15 | H | 11 | 118/2017 | KHAI SINH | `1, 3, 4, 12, 7` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 20 | 40-197 | 21 | H | 17 | 18/2018 | KHAI SINH | `1, 6, 3, 4, 9, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 21 | 40-197 | 24 | H | 20 | 21/2018 | KHAI SINH | `1, 16, 10, 3, 4` | Mã chưa có trong bảng: 16 | Đã ghép mã hợp lệ |
| 22 | 40-197 | 26 | H | 22 | 23/2018 | KHAI SINH | `1, 3, 4, 12, 7` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 23 | 40-197 | 32 | H | 28 | 29/2018 | KHAI SINH | `1, 16, 7, 3, 14, 12` | Mã chưa có trong bảng: 16, 14, 12 | Đã ghép mã hợp lệ |
| 24 | 40-198 | 6 | H | 2 | 31/2018 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 25 | 40-198 | 7 | H | 3 | 32/2018 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 26 | 40-198 | 8 | H | 4 | 33/2018 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 27 | 40-198 | 16 | H | 12 | 41/2018 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 28 | 40-198 | 17 | H | 13 | 42/2018 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 29 | 40-198 | 30 | H | 26 | 55/2018 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 30 | 40-198 | 33 | H | 29 | 58/2018 | KHAI SINH | `1, 15, 7, 3, 4` | Mã chưa có trong bảng: 15 | Đã ghép mã hợp lệ |
| 31 | 40-198 | 38 | H | 34 | 63/2018 | KHAI SINH | `1, 17, 4, 7` | Mã chưa có trong bảng: 17 | Đã ghép mã hợp lệ |
| 32 | 40-199 | 26 | H | 22 | 89/2018 | KHAI SINH | `1, 3, 4, 5, 6, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 33 | 40-199 | 30 | H | 26 | 93/2018 | KHAI SINH | `1, 3, 7, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 34 | 41-200 | 11 | H | 7 | 07/2019 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 35 | 41-200 | 24 | H | 20 | 21/2019 | KHAI SINH | `1, 4, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 36 | 41-200 | 36 | H | 32 | 33/2019 | KHAI SINH | `2, 4, 1, 6, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 37 | 41-201 | 6 | H | 2 | 39/2019 | KHAI SINH | `1, 3, 4, 9, 6, 16` | Mã chưa có trong bảng: 16 | Đã ghép mã hợp lệ |
| 38 | 41-201 | 13 | H | 9 | 46/2019 | KHAI SINH | `1, 3, 4, 9, 11, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 39 | 41-201 | 17 | H | 13 | 50/2019 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 40 | 41-201 | 31 | H | 27 | 65/2019 | KHAI SINH | `1, 2, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 41 | 41-201 | 41 | H | 37 | 75/2019 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 42 | 41-202 | 10 | H | 6 | 85/2019 | KHAI SINH | `1, 4, 17` | Mã chưa có trong bảng: 17 | Đã ghép mã hợp lệ |
| 43 | 41-202 | 11 | H | 7 | 86/2019 | KHAI SINH | `1, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 44 | 41-202 | 17 | H | 13 | 92/2019 | KHAI SINH | `1, 3, 4, 5, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 45 | 41-202 | 20 | H | 16 | 95/2019 | KHAI SINH | `1, 3, 4, 5, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 46 | 41-202 | 21 | H | 17 | 96/2019 | KHAI SINH | `1, 6, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 47 | 41-202 | 23 | H | 19 | 98/2019 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 48 | 41-202 | 30 | H | 26 | 105/2019 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 49 | 41-202 | 35 | H | 31 | 110/2019 | KHAI SINH | `1, 2, 6, 16` | Mã chưa có trong bảng: 16 | Đã ghép mã hợp lệ |
| 50 | 42-203 | 9 | H | 5 | 05/2020 | KHAI SINH | `1, 4, 12, 7` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 51 | 42-203 | 21 | H | 17 | 17/2020 | KHAI SINH | `1, 16, 9, 6` | Mã chưa có trong bảng: 16 | Đã ghép mã hợp lệ |
| 52 | 42-203 | 26 | H | 22 | 22/2020 | KHAI SINH | `1, 3, 4, 12, 5` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 53 | 42-203 | 30 | H | 26 | 26/2020 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 54 | 42-203 | 35 | H | 31 | 31/2020 | KHAI SINH | `1, 12, 3, 4` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 55 | 42-203 | 36 | H | 32 | 32/2020 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 56 | 42-203 | 37 | H | 33 | 33/2020 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 57 | 42-203 | 38 | H | 34 | 34/2020 | KHAI SINH | `1, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 58 | 42-204 | 8 | H | 4 | 40/2020 | KHAI SINH | `3, 4, 1, 6, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 59 | 42-204 | 13 | H | 9 | 45/2020 | KHAI SINH | `3, 1, 9, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 60 | 42-204 | 16 | H | 12 | 48/2020 | KHAI SINH | `1, 3, 2004` | Mã chưa có trong bảng: 2004 | Đã ghép mã hợp lệ |
| 61 | 42-204 | 17 | H | 13 | 49/2020 | KHAI SINH | `1, 3, 2004` | Mã chưa có trong bảng: 2004 | Đã ghép mã hợp lệ |
| 62 | 42-204 | 19 | H | 15 | 51/2020 | KHAI SINH | `1, 3, 16, 3, 4, 12` | Mã chưa có trong bảng: 16, 12 | Đã ghép mã hợp lệ |
| 63 | 42-204 | 26 | H | 22 | 58/2020 | KHAI SINH | `1, 12, 10, 6, 3, 4` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 64 | 42-204 | 27 | H | 23 | 59/2020 | KHAI SINH | `1, 9, 12, 3, 4, 6` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 65 | 42-204 | 31 | H | 27 | 63/2020 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 66 | 42-205 | 5 | H | 1 | 69/2020 | KHAI SINH | `1, 7, 12, 3, 4` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 67 | 42-205 | 7 | H | 3 | 72/2020 | KHAI SINH | `1, 3, 4, 6, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 68 | 42-205 | 14 | H | 10 | 79/2020 | KHAI SINH | `1, 7, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 69 | 42-205 | 21 | H | 17 | 86/2020 | KHAI SINH | `1, 7, 3, 4, 6, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 70 | 42-205 | 27 | H | 23 | 94/2020 | KHAI SINH | `1, 3, 4, 9, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 71 | 42-205 | 28 | H | 24 | 95/2020 | KHAI SINH | `1, 3, 4, 9, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 72 | 42-205 | 35 | H | 31 | 102/2020 | KHAI SINH | `1, 6, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 73 | 43-206 | 9 | H | 5 | 05/2022 | KHAI SINH | `1, 2, 12, 3, 4` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 74 | 43-206 | 19 | H | 15 | 15/2022 | KHAI SINH | `1, 3, 4, 9, 12, 6` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 75 | 43-206 | 26 | H | 22 | 22/2022 | KHAI SINH | `1, 2, 3, 4, 8, 12, 7` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 76 | 43-207 | 6 | H | 2 | 32/2022 | KHAI SINH | `7, 12, 1, 3, 4` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 77 | 43-207 | 8 | H | 4 | 34/2022 | KHAI SINH | `1, 3, 7, 6, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 78 | 43-207 | 13 | H | 9 | 39/2022 | KHAI SINH | `1, 2, 12, 3, 4` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 79 | 43-207 | 15 | H | 11 | 41/2022 | KHAI SINH | `1, 3, 4, 6, 7, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 80 | 43-207 | 16 | H | 12 | 42/2022 | KHAI SINH | `1, 3, 4, 7, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 81 | 43-207 | 18 | H | 14 | 44/2022 | KHAI SINH | `1, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 82 | 43-207 | 19 | H | 15 | 45/2022 | KHAI SINH | `1, 5, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 83 | 43-207 | 21 | H | 17 | 47/2022 | KHAI SINH | `1, 3, 4, 7, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 84 | 43-207 | 29 | H | 25 | 55/2022 | KHAI SINH | `1, 3, 4, 6, 7, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 85 | 43-208 | 8 | H | 4 | 64/2022 | KHAI SINH | `1, 3, 4, 7, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 86 | 43-208 | 10 | H | 6 | 66/2022 | KHAI SINH | `1, 16, 12, 7, 3, 4` | Mã chưa có trong bảng: 16, 12 | Đã ghép mã hợp lệ |
| 87 | 43-208 | 13 | H | 9 | 69/2022 | KHAI SINH | `1, 12, 3` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 88 | 43-208 | 16 | H | 12 | 72/2022 | KHAI SINH | `1, 6, 7, 12, 3, 4` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 89 | 43-208 | 19 | H | 15 | 75/2022 | KHAI SINH | `1, 3, 4, 12, 16` | Mã chưa có trong bảng: 12, 16 | Đã ghép mã hợp lệ |
| 90 | 43-208 | 21 | H | 17 | 77/2022 | KHAI SINH | `1, 16, 3, 4, 5, 7` | Mã chưa có trong bảng: 16 | Đã ghép mã hợp lệ |
| 91 | 43-209 | 11 | H | 7 | 07/2023 | KHAI SINH | `1, 12, 3, 6` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 92 | 43-209 | 12 | H | 8 | 08/2023 | KHAI SINH | `1, 3, 6, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 93 | 43-209 | 15 | H | 11 | 11/2023 | KHAI SINH | `1, 3, 7, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 94 | 43-209 | 26 | H | 24 | 23/2023 | KHAI SINH | `1, 12, 7, 16, 3` | Mã chưa có trong bảng: 12, 16 | Đã ghép mã hợp lệ |
| 95 | 43-209 | 29 | H | 27 | 26/2023 | KHAI SINH | `1, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 96 | 43-209 | 33 | H | 31 | 30/2023 | KHAI SINH | `3, 1, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 97 | 43-209 | 34 | H | 32 | 31/2023 | KHAI SINH | `1, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 98 | 43-209 | 35 | H | 33 | 32/2023 | KHAI SINH | `1, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 99 | 43-209 | 36 | H | 34 | 33/2023 | KHAI SINH | `1, 3, 6, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 100 | 44-210 | 5 | H | 1 | 38/2023 | KHAI SINH | `12, 3, 10, 1` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 101 | 44-210 | 7 | H | 3 | 40/2023 | KHAI SINH | `1, 3, 6, 12, 16` | Mã chưa có trong bảng: 12, 16 | Đã ghép mã hợp lệ |
| 102 | 44-210 | 8 | H | 4 | 41/2023 | KHAI SINH | `1, 3, 12, 6` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 103 | 44-210 | 18 | H | 14 | 51/2023 | KHAI SINH | `1, 5, 3, 12, 6` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 104 | 44-210 | 19 | H | 15 | 52/2023 | KHAI SINH | `1, 12, 3` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 105 | 44-210 | 23 | H | 19 | 56/2023 | KHAI SINH | `1, 12, 2, 3` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 106 | 44-211 | 6 | H | 2 | 02/2024 | KHAI SINH | `1, 3, 6, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 107 | 44-211 | 10 | H | 6 | 06/2024 | KHAI SINH | `1, 12, 3, 6` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 108 | 44-211 | 16 | H | 12 | 12/2024 | KHAI SINH | `3, 1, 12, 9` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 109 | 44-211 | 17 | H | 13 | 13/2024 | KHAI SINH | `1, 16, 3, 12, 5` | Mã chưa có trong bảng: 16, 12 | Đã ghép mã hợp lệ |
| 110 | 44-211 | 19 | H | 15 | 15/2024 | KHAI SINH | `3, 1, 7, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 111 | 44-211 | 20 | H | 16 | 16/2024 | KHAI SINH | `12, 1, 7` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 112 | 44-211 | 27 | H | 23 | 23/2024 | KHAI SINH | `1, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 113 | 44-211 | 28 | H | 24 | 24/2024 | KHAI SINH | `1, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 114 | 44-211 | 30 | H | 26 | 26/2024 | KHAI SINH | `1, 12, 3` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 115 | 44-212 | 5 | H | 1 | 28/2024 | KHAI SINH | `3, 6, 1, 16, 12` | Mã chưa có trong bảng: 16, 12 | Đã ghép mã hợp lệ |
| 116 | 44-212 | 7 | H | 3 | 30/2024 | KHAI SINH | `1, 9, 12, 16, 4` | Mã chưa có trong bảng: 12, 16 | Đã ghép mã hợp lệ |
| 117 | 44-212 | 8 | H | 4 | 31/2024 | KHAI SINH | `1, 16, 3` | Mã chưa có trong bảng: 16 | Đã ghép mã hợp lệ |
| 118 | 44-212 | 9 | H | 5 | 32/2024 | KHAI SINH | `1, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 119 | 44-212 | 18 | H | 14 | 41/2024 | KHAI SINH | `1, 3, 12, 5` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 120 | 44-213 | 5 | H | 1 | 43/2024 | KHAI SINH | `1, 2, 3, 8, 6, 16` | Mã chưa có trong bảng: 16 | Đã ghép mã hợp lệ |
| 121 | 44-213 | 14 | H | 10 | 53/2024 | KHAI SINH | `3, 1, 5, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 122 | 44-213 | 18 | H | 14 | 57/2024 | KHAI SINH | `1, 8, 3, 16, 9, 10` | Mã chưa có trong bảng: 16 | Đã ghép mã hợp lệ |
| 123 | 46-220 | 13 | H | 9 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 3, 8, 10, 11` | Mã chưa có trong bảng: 8, 10, 11 | Đã ghép mã hợp lệ |
| 124 | 46-220 | 44 | H | 40 |  | TRÍCH LỤC HỘ TỊCH | `1, 4, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 125 | 46-220 | 52 | H | 48 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 126 | 46-220 | 66 | H | 62 |  | TRÍCH LỤC HỘ TỊCH | `1, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 127 | 46-220 | 79 | H | 75 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 3, 4, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 128 | 46-221 | 7 | H | 3 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 3, 10, Công văn xác minh sổ bộ đăng ký khai sinh` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 129 | 46-221 | 10 | H | 6 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 130 | 46-221 | 15 | H | 11 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 131 | 46-222 | 6 | H | 2 | 04/2021/TLCCHT | CẢI CHÍNH HỘ TỊCH | `2, 3, 4, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 132 | 46-222 | 7 | H | 3 | 05/2021/TLBSHT | CẢI CHÍNH HỘ TỊCH | `9, 2, 3, 4` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 133 | 46-222 | 8 | H | 4 | 06/2021/TLBSHT | CẢI CHÍNH HỘ TỊCH | `9, 2, 3, 4` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 134 | 46-222 | 9 | H | 5 | 07/2021/TLBSHT | CẢI CHÍNH HỘ TỊCH | `2, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 135 | 46-224 | 9 | H | 5 |  | TRÍCH LỤC HỘ TỊCH | `1, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 136 | 46-224 | 10 | H | 6 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 3, 4, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 137 | 46-224 | 16 | H | 12 |  | TRÍCH LỤC HỘ TỊCH | `1, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 138 | 46-224 | 32 | H | 28 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 5, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 139 | 46-224 | 35 | H | 31 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 140 | 46-224 | 39 | H | 35 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 141 | 46-225 | 31 | H | 27 | 05/2022/TLCCHT | CẢI CHÍNH HỘ TỊCH | `1, 2, 3, 5, 7, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 142 | 47-226 | 12 | H | 8 |  | TRÍCH LỤC HỘ TỊCH | `1, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 143 | 47-226 | 14 | H | 10 |  | TRÍCH LỤC HỘ TỊCH | `1, 12, Bản di chúc` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 144 | 47-226 | 15 | H | 11 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 145 | 47-226 | 16 | H | 12 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 146 | 47-226 | 17 | H | 13 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 3, 4, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 147 | 47-226 | 18 | H | 14 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 3, 4, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 148 | 47-226 | 27 | H | 23 |  | TRÍCH LỤC HỘ TỊCH | `1, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 149 | 47-226 | 29 | H | 25 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 8, 10` | Mã chưa có trong bảng: 8, 10 | Đã ghép mã hợp lệ |
| 150 | 47-226 | 42 | H | 38 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 12, 11` | Mã chưa có trong bảng: 12, 11 | Đã ghép mã hợp lệ |
| 151 | 47-226 | 49 | H | 45 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 152 | 47-226 | 53 | H | 49 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 3, 8, 10` | Mã chưa có trong bảng: 8, 10 | Đã ghép mã hợp lệ |
| 153 | 47-226 | 57 | H | 53 |  | TRÍCH LỤC HỘ TỊCH | `1, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 154 | 47-227 | 8 | H | 4 |  | TRÍCH LỤC HỘ TỊCH | `1, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 155 | 47-227 | 11 | H | 7 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 156 | 47-227 | 12 | H | 8 |  | TRÍCH LỤC HỘ TỊCH | `1, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 157 | 47-227 | 13 | H | 9 |  | TRÍCH LỤC HỘ TỊCH | `1, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 158 | 47-227 | 23 | H | 19 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 159 | 47-227 | 29 | H | 25 |  | TRÍCH LỤC HỘ TỊCH | `1, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 160 | 47-227 | 34 | H | 30 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 161 | 47-227 | 46 | H | 42 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 162 | 47-227 | 53 | H | 49 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 163 | 47-227 | 59 | H | 55 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 164 | 47-227 | 60 | H | 56 |  | TRÍCH LỤC HỘ TỊCH | `1, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 165 | 47-227 | 61 | H | 57 |  | TRÍCH LỤC HỘ TỊCH | `1, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 166 | 47-227 | 62 | H | 58 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 167 | 47-227 | 71 | H | 67 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 7, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 168 | 47-227 | 72 | H | 68 |  | TRÍCH LỤC HỘ TỊCH | `1, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 169 | 47-227 | 80 | H | 76 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 170 | 47-227 | 83 | H | 79 |  | TRÍCH LỤC HỘ TỊCH | `1, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 171 | 47-227 | 85 | H | 81 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 172 | 47-227 | 89 | H | 85 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 173 | 47-227 | 96 | H | 92 | 02/2023/TLCCHT | CẢI CHÍNH HỘ TỊCH | `2, 7, 8, 11, 9` | Mã chưa có trong bảng: 8, 11, 9 | Đã ghép mã hợp lệ |
| 174 | 47-227 | 99 | H | 95 |  | TRÍCH LỤC HỘ TỊCH | `1, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 175 | 47-227 | 102 | H | 98 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 7, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 176 | 47-228 | 5 | H | 1 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 177 | 47-228 | 16 | H | 12 |  | TRÍCH LỤC HỘ TỊCH | `1, 11, 4` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 178 | 47-228 | 23 | H | 19 |  | TRÍCH LỤC HỘ TỊCH | `1, 11, 2` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 179 | 47-228 | 27 | H | 23 |  | TRÍCH LỤC HỘ TỊCH | `1, 4, 2, 7, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 180 | 47-228 | 34 | H | 30 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 181 | 47-228 | 48 | H | 44 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 11, 5` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 182 | 47-228 | 71 | H | 67 |  | TRÍCH LỤC HỘ TỊCH | `1, 11, 7` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 183 | 47-228 | 79 | H | 75 |  | TRÍCH LỤC HỘ TỊCH | `1, 22, 11, 7` | Mã chưa có trong bảng: 22, 11 | Đã ghép mã hợp lệ |
| 184 | 48-229 | 5 | H | 1 | 01/2024/TLCCHT | CẢI CHÍNH HỘ TỊCH | `11, 2, 8` | Mã chưa có trong bảng: 11, 8 | Đã ghép mã hợp lệ |
| 185 | 48-229 | 6 | H | 2 | 02/2024/TLCCHT | CẢI CHÍNH HỘ TỊCH | `4, 2, 8, 11, Hình ảnh` | Mã chưa có trong bảng: 8, 11 | Đã ghép mã hợp lệ |
| 186 | 48-229 | 7 | H | 3 | 03/2024/TLCCHT | CẢI CHÍNH HỘ TỊCH | `1, 11, 2, 8, 5, 4, Đơn tường trình` | Mã chưa có trong bảng: 11, 8 | Đã ghép mã hợp lệ |
| 187 | 48-229 | 8 | H | 4 | 04/2024/TLBSHT | CẢI CHÍNH HỘ TỊCH | `11, 4` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 188 | 48-229 | 9 | H | 5 | 05/2024/TLCCHT | CẢI CHÍNH HỘ TỊCH | `11` | Mã chưa có trong bảng: 11 | Chưa ghép (không có mã hợp lệ) |
| 189 | 48-229 | 10 | H | 6 | 06/2024/TLCCHT | CẢI CHÍNH HỘ TỊCH | `11, 2, 4` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 190 | 48-229 | 11 | H | 7 | 07/2024/TLCCHT | CẢI CHÍNH HỘ TỊCH | `11, 2` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 191 | 48-230 | 7 | H | 3 |  | TRÍCH LỤC HỘ TỊCH | `10, 2` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 192 | 48-230 | 10 | H | 6 |  | TRÍCH LỤC HỘ TỊCH | `1, 4, 11, 2` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 193 | 48-230 | 13 | H | 9 |  | TRÍCH LỤC HỘ TỊCH | `1, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 194 | 48-230 | 15 | H | 11 |  | TRÍCH LỤC HỘ TỊCH | `1, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 195 | 48-230 | 17 | H | 13 |  | TRÍCH LỤC HỘ TỊCH | `1, 10, 4, 2` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 196 | 48-230 | 23 | H | 19 |  | TRÍCH LỤC HỘ TỊCH | `1, 11, 12` | Mã chưa có trong bảng: 11, 12 | Đã ghép mã hợp lệ |
| 197 | 48-230 | 24 | H | 20 | 102/TLCCHT | CẢI CHÍNH HỘ TỊCH | `1, 11, 2` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 198 | 48-230 | 32 | H | 28 |  | TRÍCH LỤC HỘ TỊCH | `1, 7, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 199 | 48-230 | 37 | H | 33 |  | TRÍCH LỤC HỘ TỊCH | `1, 10, 7, 2` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 200 | 48-230 | 42 | H | 38 |  | TRÍCH LỤC HỘ TỊCH | `1, 10, 4` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 201 | 48-230 | 43 | H | 39 |  | TRÍCH LỤC HỘ TỊCH | `1, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 202 | 48-230 | 61 | H | 57 |  | TRÍCH LỤC HỘ TỊCH | `1, 10, 2` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 203 | 48-230 | 62 | H | 58 |  | TRÍCH LỤC HỘ TỊCH | `1, 10, 2, 7` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 204 | 48-231 | 8 | H | 4 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 10, 4` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 205 | 48-231 | 30 | H | 26 |  | TRÍCH LỤC HỘ TỊCH | `1, 8, 2, 11` | Mã chưa có trong bảng: 8, 11 | Đã ghép mã hợp lệ |
| 206 | 48-231 | 36 | H | 32 |  | TRÍCH LỤC HỘ TỊCH | `1, 7, 2, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 207 | 48-231 | 43 | H | 39 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 208 | 48-231 | 48 | H | 44 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 7, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 209 | 48-231 | 52 | H | 48 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 210 | 48-231 | 53 | H | 49 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 211 | 48-232 | 7 | H | 3 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 212 | 48-232 | 9 | H | 5 |  | TRÍCH LỤC HỘ TỊCH | `1, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 213 | 48-232 | 10 | H | 6 |  | TRÍCH LỤC HỘ TỊCH | `1, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 214 | 48-232 | 21 | H | 17 |  | TRÍCH LỤC HỘ TỊCH | `1, 2, 4, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 215 | 48-232 | 24 | H | 20 |  | TRÍCH LỤC HỘ TỊCH | `1, 17` | Mã chưa có trong bảng: 17 | Đã ghép mã hợp lệ |
| 216 | 48-232 | 59 | H | 55 |  | TRÍCH LỤC HỘ TỊCH | `1, 4, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 217 | 49-234 | 5 | H | 1 | 01 | KẾT HÔN | `1, 3, 10, 2` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 218 | 49-235 | 6 | H | 2 | 002/KH.TP | KẾT HÔN | `1, 10, 2, 3` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 219 | 49-235 | 7 | H | 3 | 003/KH.TP | KẾT HÔN | `1, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 220 | 49-235 | 18 | H | 14 | 014/KH.TP | KẾT HÔN | `1, 2, 3, 12, 14` | Mã chưa có trong bảng: 12, 14 | Đã ghép mã hợp lệ |
| 221 | 49-235 | 19 | H | 15 | 015/KH.TP | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 222 | 49-235 | 21 | H | 17 | 017/KH.TP | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 223 | 49-235 | 24 | H | 20 | 020/KH.TP | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 224 | 49-235 | 32 | H | 28 | 029/KH.TP | KẾT HÔN | `1, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 225 | 49-236 | 10 | H | 5 | 036/KHTP | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 226 | 49-236 | 13 | H | 8 | 039/KH.HT | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 227 | 49-236 | 14 | H | 9 | 040/KHHT | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 228 | 49-236 | 15 | H | 10 | 041/KH.HT | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 229 | 49-236 | 18 | H | 13 | 044/HT.UB | KẾT HÔN | `1, 2, 3, 14` | Mã chưa có trong bảng: 14 | Đã ghép mã hợp lệ |
| 230 | 49-236 | 23 | H | 18 | 049/HT/UB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 231 | 49-236 | 24 | H | 19 | 050/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 232 | 49-236 | 25 | H | 20 | 051/HTUB | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 233 | 49-236 | 27 | H | 22 | 053/HT.UB | KẾT HÔN | `1, 13` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 234 | 49-236 | 29 | H | 24 | 055/HTUB | KẾT HÔN | `1, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 235 | 49-236 | 30 | H | 25 | 056/HTUB | KẾT HÔN | `1, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 236 | 49-236 | 32 | H | 27 | 058/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 237 | 49-236 | 33 | H | 29 | 059/HTUB | KẾT HÔN | `1, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 238 | 49-236 | 34 | H | 28 | 059/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 239 | 49-237 | 5 | H | 1 | 060/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 240 | 49-237 | 6 | H | 2 | 061/HTUB | KẾT HÔN | `1, 2, 3, 10, 5` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 241 | 49-237 | 13 | H | 9 | 068/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 242 | 49-237 | 14 | H | 10 | 069/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 243 | 49-237 | 16 | H | 12 | 071/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 244 | 49-237 | 17 | H | 13 | 072/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 245 | 49-237 | 18 | H | 14 | 073/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 246 | 49-237 | 19 | H | 15 | 074/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 247 | 49-237 | 20 | H | 16 | 075/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 248 | 49-237 | 21 | H | 17 | 076/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 249 | 49-237 | 22 | H | 18 | 077/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 250 | 49-238 | 6 | H | 2 | 002/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 251 | 49-238 | 9 | H | 5 | 006/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 252 | 49-238 | 10 | H | 6 | 007/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 253 | 49-238 | 11 | H | 7 | 008/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 254 | 49-238 | 13 | H | 9 | 010/HTUB | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 255 | 49-238 | 15 | H | 11 | 012/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 256 | 49-238 | 17 | H | 13 | 014/HTUB | KẾT HÔN | `1, 6, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 257 | 49-238 | 18 | H | 14 | 015/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 258 | 49-238 | 20 | H | 16 | 017/HTUB | KẾT HÔN | `1, 15` | Mã chưa có trong bảng: 15 | Đã ghép mã hợp lệ |
| 259 | 49-238 | 21 | H | 17 | 018/HTUB | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 260 | 49-238 | 22 | H | 18 | 019/HTUB | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 261 | 49-238 | 23 | H | 19 | 020/HTUB | KẾT HÔN | `1, 2, 3, 15, 10` | Mã chưa có trong bảng: 15, 10 | Đã ghép mã hợp lệ |
| 262 | 49-238 | 25 | H | 21 | 022/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 263 | 49-238 | 26 | H | 22 | 023/HTUB | KẾT HÔN | `1, 2, 10, 6` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 264 | 49-238 | 28 | H | 24 | 025/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 265 | 49-238 | 29 | H | 25 | 026/HTUB | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 266 | 49-238 | 30 | H | 26 | 027/HTUB | KẾT HÔN | `1, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 267 | 49-238 | 32 | H | 28 | 029/HTUB | KẾT HÔN | `1, 2, 3, 10, 6` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 268 | 49-238 | 33 | H | 29 | 027 | KẾT HÔN | `1, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 269 | 49-238 | 35 | H | 31 | 031/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 270 | 49-238 | 38 | H | 34 | 036/HTUB | KẾT HÔN | `1, 2, 3, 10, 15` | Mã chưa có trong bảng: 10, 15 | Đã ghép mã hợp lệ |
| 271 | 49-238 | 39 | H | 35 | 037/HTUB | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 272 | 50-239 | 5 | H | 1 | 038 | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 273 | 50-239 | 7 | H | 3 | 040 | KẾT HÔN | `1, 2, 3, 10, 5` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 274 | 50-239 | 12 | H | 8 | 046 | KẾT HÔN | `1, 2, 3, 6, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 275 | 50-239 | 16 | H | 12 | 051/HTUB | KẾT HÔN | `1, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 276 | 50-239 | 20 | H | 16 | 055/HTUB | KẾT HÔN | `1, 2, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 277 | 50-239 | 23 | H | 19 | 059/HTUB | KẾT HÔN | `1, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 278 | 50-239 | 24 | H | 20 | 061/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 279 | 50-239 | 25 | H | 21 | 062/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 280 | 50-239 | 26 | H | 22 | 68/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 281 | 50-240 | 6 | H | 2 | 002/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 282 | 50-240 | 7 | H | 3 | 003/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 283 | 50-240 | 8 | H | 4 | 004/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 284 | 50-240 | 9 | H | 5 | 005/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 285 | 50-240 | 10 | H | 6 | 006/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 286 | 50-240 | 13 | H | 9 | 012/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 287 | 50-240 | 14 | H | 10 | 013/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 288 | 50-240 | 15 | H | 11 | 014/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 289 | 50-240 | 16 | H | 12 | 016/HTUB | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 290 | 50-240 | 17 | H | 13 | 017/HTUB | KẾT HÔN | `1, 2, 3, 15, 11` | Mã chưa có trong bảng: 15, 11 | Đã ghép mã hợp lệ |
| 291 | 50-240 | 18 | H | 14 | 018/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 292 | 50-240 | 19 | H | 15 | 019/HTUB | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 293 | 50-240 | 20 | H | 16 | 021/HTUB | KẾT HÔN | `1, 3, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 294 | 50-240 | 21 | H | 17 | 022/HTUB | KẾT HÔN | `1, 2, 6, 15` | Mã chưa có trong bảng: 15 | Đã ghép mã hợp lệ |
| 295 | 50-241 | 5 | H | 1 | 025/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 296 | 50-241 | 8 | H | 4 | 027/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 297 | 50-241 | 11 | H | 7 | 030/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 298 | 50-241 | 12 | H | 8 | 031/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 299 | 50-241 | 13 | H | 9 | 032/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 300 | 50-241 | 14 | H | 10 | 033/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 301 | 50-241 | 17 | H | 13 | 036/HTUB | KẾT HÔN | `1, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 302 | 50-241 | 20 | H | 16 | 039/HTUB | KẾT HÔN | `1, 2, 3, 5, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 303 | 50-241 | 21 | H | 17 | 040/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 304 | 50-241 | 22 | H | 18 | 041/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 305 | 50-241 | 23 | H | 19 | 044/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 306 | 50-241 | 24 | H | 20 | 045/HTUB | KẾT HÔN | `1, 2, 3, 15, 10` | Mã chưa có trong bảng: 15, 10 | Đã ghép mã hợp lệ |
| 307 | 50-241 | 25 | H | 21 |  | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 308 | 50-241 | 31 | H | 27 | 053/HTUB | KẾT HÔN | `1, 14` | Mã chưa có trong bảng: 14 | Đã ghép mã hợp lệ |
| 309 | 50-242 | 5 | H | 1 | 054/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 310 | 50-242 | 6 | H | 2 | 055/HTUB | KẾT HÔN | `1, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 311 | 50-242 | 7 | H | 3 | 056/HTUB | KẾT HÔN | `1, 2, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 312 | 50-242 | 8 | H | 4 | 057/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 313 | 50-242 | 9 | H | 5 | 058/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 314 | 50-242 | 10 | H | 6 | 059/HTUB | KẾT HÔN | `1, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 315 | 50-242 | 11 | H | 7 | 060/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 316 | 50-242 | 12 | H | 8 | 061/HTUB | KẾT HÔN | `1, 2, 15` | Mã chưa có trong bảng: 15 | Đã ghép mã hợp lệ |
| 317 | 50-242 | 13 | H | 9 | 062/HTUB | KẾT HÔN | `1, 2, 3, 7, 9, 6` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 318 | 50-242 | 14 | H | 10 | 063/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 319 | 50-242 | 15 | H | 11 | 064/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 320 | 50-242 | 16 | H | 12 | 067/HTUB | KẾT HÔN | `1, 2, 3, 10, 6` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 321 | 50-242 | 17 | H | 13 | 068/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 322 | 50-242 | 20 | H | 16 | 072/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 323 | 50-242 | 21 | H | 17 | 073/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 324 | 50-242 | 22 | H | 18 | 074/HTUB | KẾT HÔN | `1, 2, 3, 10, 5` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 325 | 50-243 | 5 | H | 1 | 075/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 326 | 50-243 | 6 | H | 2 | 076/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 327 | 50-243 | 7 | H | 3 | 077/HTUB | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 328 | 50-243 | 11 | H | 7 | 081/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 329 | 50-243 | 12 | H | 8 | 083/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 330 | 50-243 | 13 | H | 9 | 084/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 331 | 50-243 | 14 | H | 10 | 085/HTUB | KẾT HÔN | `1, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 332 | 50-243 | 15 | H | 11 | 087/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 333 | 50-243 | 16 | H | 12 | 088/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 334 | 50-243 | 17 | H | 13 | 089/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 335 | 51-244 | 6 | H | 2 |  | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 336 | 51-244 | 12 | H | 8 |  | KẾT HÔN | `1, 2, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 337 | 51-244 | 15 | H | 11 |  | KẾT HÔN | `1, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 338 | 51-245 | 5 | H | 1 | 003/HTUB | KẾT HÔN | `1, 13` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 339 | 51-245 | 7 | H | 3 | 006/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 340 | 51-245 | 8 | H | 4 | 008/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 341 | 51-245 | 9 | H | 5 | 008/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 342 | 51-245 | 10 | H | 6 | 010/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 343 | 51-245 | 11 | H | 7 | 011/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 344 | 51-245 | 15 | H | 11 | 015/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 345 | 51-245 | 16 | H | 12 | 016/HTUB | KẾT HÔN | `1, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 346 | 51-245 | 17 | H | 13 | 018/HTUB | KẾT HÔN | `1, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 347 | 51-245 | 19 | H | 15 | 020/HTUB | KẾT HÔN | `1, 2, 3, 6, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 348 | 51-246 | 12 | H | 8 | 039/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 349 | 51-246 | 14 | H | 10 | 041/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 350 | 51-246 | 15 | H | 11 | 042/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 351 | 51-246 | 16 | H | 12 | 043/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 352 | 51-246 | 17 | H | 13 | 044/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 353 | 51-246 | 18 | H | 14 | 045/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 354 | 51-246 | 20 | H | 16 | 046/HTUB | KẾT HÔN | `1, 2, 3, 10, 5` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 355 | 51-246 | 23 | H | 19 | 050/HTUB | KẾT HÔN | `1, 2, 3, 5, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 356 | 51-246 | 24 | H | 20 | 051/HTUB | KẾT HÔN | `1, 2, 3, 4, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 357 | 51-246 | 25 | H | 21 | 053/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 358 | 51-246 | 26 | H | 22 | 056/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 359 | 51-246 | 27 | H | 23 | 057/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 360 | 51-246 | 28 | H | 24 | 059/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 361 | 51-247 | 5 | H | 1 | 001/HTUB | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 362 | 51-247 | 6 | H | 2 | 003/HTUB | KẾT HÔN | `1, 2, 3, 10, 12` | Mã chưa có trong bảng: 10, 12 | Đã ghép mã hợp lệ |
| 363 | 51-248 | 7 | H | 3 | 27/HTUB | KẾT HÔN | `1, 2, 3, 6, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 364 | 52-251 | 7 | H | 3 | 026/HTUB | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 365 | 52-251 | 8 | H | 4 | 027/HTUB | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 366 | 52-251 | 10 | H | 6 | 029/HTUB | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 367 | 52-251 | 11 | H | 7 | 030/HTUB | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 368 | 52-251 | 12 | H | 8 | 031/HTUB | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 369 | 52-251 | 13 | H | 9 | 032/HTUB | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 370 | 52-251 | 15 | H | 11 | 034/HTUB | KẾT HÔN | `1, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 371 | 52-251 | 25 | H | 21 | 044/HTUB | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 372 | 52-252 | 10 | H | 6 |  | KẾT HÔN | `1, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 373 | 52-252 | 11 | H | 7 |  | KẾT HÔN | `1, 2, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 374 | 52-253 | 6 | H | 2 | 02 | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 375 | 52-253 | 12 | H | 8 | 09 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 376 | 52-253 | 16 | H | 12 | 13 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 377 | 52-253 | 19 | H | 15 | 16 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 378 | 52-253 | 20 | H | 16 | 17 | KẾT HÔN | `1, 2, 3, 5, 12, CV` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 379 | 52-253 | 24 | H | 20 | 21 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 380 | 52-253 | 26 | H | 22 | 23 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 381 | 52-253 | 31 | H | 27 | 28 | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 382 | 52-253 | 33 | H | 29 | 30 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 383 | 52-253 | 34 | H | 30 | 31 | KẾT HÔN | `1, 2, 3, 4, 14` | Mã chưa có trong bảng: 14 | Đã ghép mã hợp lệ |
| 384 | 52-253 | 35 | H | 31 | 32 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 385 | 52-253 | 37 | H | 33 | 34 | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 386 | 53-254 | 5 | H | 1 | 36 | KẾT HÔN | `1, 2, 3, 12, 4` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 387 | 53-254 | 6 | H | 2 | 37 | KẾT HÔN | `1, 12, 2, 3` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 388 | 53-254 | 7 | H | 3 | 38 | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 389 | 53-254 | 10 | H | 6 | 41 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 390 | 53-254 | 11 | H | 7 | 42 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 391 | 53-254 | 18 | H | 14 | 49 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 392 | 53-254 | 22 | H | 18 | 53 | KẾT HÔN | `1, 2, 3, 5, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 393 | 53-254 | 23 | H | 19 | 54 | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 394 | 53-254 | 24 | H | 20 | 55 | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 395 | 53-255 | 7 | H | 3 | 05 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 396 | 53-255 | 9 | H | 5 | 07 | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 397 | 53-255 | 12 | H | 8 | 10 | KẾT HÔN | `1, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 398 | 53-255 | 23 | H | 19 | 21 | KẾT HÔN | `1, 2, 3, 14` | Mã chưa có trong bảng: 14 | Đã ghép mã hợp lệ |
| 399 | 53-256 | 5 | H | 1 | 29 | KẾT HÔN | `1, 4, 2, 3, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 400 | 53-256 | 11 | H | 7 | 36 | KẾT HÔN | `1, 2, 3, 4, 11, 5` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 401 | 54-258 | 6 | H | 2 | 22/2012 | KẾT HÔN | `1, 4, 12, 2, 3` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 402 | 54-258 | 10 | H | 6 | 26/2012 | KẾT HÔN | `1, 2, 3, 13` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 403 | 54-259 | 12 | H | 8 | 49/2012 | KẾT HÔN | `1, 4, 2, 3, 14` | Mã chưa có trong bảng: 14 | Đã ghép mã hợp lệ |
| 404 | 55-263 | 7 | H | 3 | 03/2014 | KẾT HÔN | `1, 14, 4, 2, 3` | Mã chưa có trong bảng: 14 | Đã ghép mã hợp lệ |
| 405 | 55-264 | 20 | H | 16 | 16/2015 | KẾT HÔN | `1, 4, 12, 2, 3` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 406 | 56-266 | 12 | H | 8 | 35/2016 | KẾT HÔN | `1, 14, 4, 2, 3` | Mã chưa có trong bảng: 14 | Đã ghép mã hợp lệ |
| 407 | 56-269 | 13 | H | 9 | 09/2018 | KẾT HÔN | `1, 3, 2, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 408 | 57-273 | 11 | H | 7 | 07/2020 | KẾT HÔN | `1, 4, 9, 2, 3` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 409 | 57-273 | 18 | H | 14 | 14/2020 | KẾT HÔN | `1, 10, 3, 2` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 410 | 57-273 | 28 | H | 24 | 25/2020 | KẾT HÔN | `1, 3, 2, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 411 | 57-273 | 31 | H | 27 | 28/2020 | KẾT HÔN | `1, 4, 8, 6, 2, 3` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 412 | 57-274 | 21 | H | 17 | 17/2022 | KẾT HÔN | `1, 13, 2, 3` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 413 | 57-274 | 28 | H | 24 | 26/2022 | KẾT HÔN | `1, 2, 13` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 414 | 57-274 | 30 | H | 26 | 28/2022 | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 415 | 57-274 | 33 | H | 29 | 31/2022 | KẾT HÔN | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 416 | 58-275 | 31 | H | 27 | 28/2023 | KẾT HÔN | `1, 2, 4, 13` | Mã chưa có trong bảng: 13 | Đã ghép mã hợp lệ |
| 417 | 58-276 | 24 | H | 20 | 20/2024 | KẾT HÔN | `1, 2, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 418 | 58-276 | 29 | H | 25 | 25/2024 | KẾT HÔN | `1, 2, 10, 15` | Mã chưa có trong bảng: 10, 15 | Đã ghép mã hợp lệ |
| 419 | 58-278 | 5 | H | 1 |  | KẾT HÔN | `1, 3, 12, 15, 4, 5, hộ chiếu` | Mã chưa có trong bảng: 12, 15 | Đã ghép mã hợp lệ |
| 420 | 58-279 | 5 | H | 1 |  | KẾT HÔN | `1, 2, 3, 12, 4, 10` | Mã chưa có trong bảng: 12, 10 | Đã ghép mã hợp lệ |
| 421 | 58-279 | 7 | H | 3 |  | KẾT HÔN | `1, 4, 12, 5` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 422 | 58-279 | 8 | H | 4 |  | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 423 | 58-279 | 9 | H | 5 |  | KẾT HÔN | `1, 2, 3, 4, 10, 12` | Mã chưa có trong bảng: 10, 12 | Đã ghép mã hợp lệ |
| 424 | 58-279 | 10 | H | 6 |  | KẾT HÔN | `1, 2, 4, 12, bản tuyên thệ độc thân` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 425 | 58-280 | 5 | H | 1 |  | KẾT HÔN | `1, 3, 4, 12, 5, 15, công văn, bản tuyên thệ độc thân, hộ chiếu` | Mã chưa có trong bảng: 12, 15 | Đã ghép mã hợp lệ |
| 426 | 58-280 | 6 | H | 2 |  | KẾT HÔN | `1, 4, 3, 5, 10, 12, công văn, hộ chiếu` | Mã chưa có trong bảng: 10, 12 | Đã ghép mã hợp lệ |
| 427 | 58-280 | 7 | H | 3 |  | KẾT HÔN | `1, 12, 4, công văn, 10` | Mã chưa có trong bảng: 12, 10 | Đã ghép mã hợp lệ |
| 428 | 58-280 | 8 | H | 4 |  | KẾT HÔN | `1, 2, 3, 4, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 429 | 58-280 | 9 | H | 5 |  | KẾT HÔN | `1, 12, 4, 15, công văn` | Mã chưa có trong bảng: 12, 15 | Đã ghép mã hợp lệ |
| 430 | 59-281 | 5 | H | 1 | 46/QĐ-UBND | NHẬN CHA MẸ CON | `1, 4` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 431 | 59-282 | 5 | H | 1 | 20/QĐ-UBND | NHẬN CHA MẸ CON | `1, 2` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 432 | 59-282 | 6 | H | 2 | 72/QĐ-UBND | NHẬN CHA MẸ CON | `1, 2` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 433 | 59-283 | 5 | H | 1 | 46/QĐ-UBND | NHẬN CHA MẸ CON | `1, 2, 3` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 434 | 59-284 | 5 | H | 1 | 55/QĐ-UBND | NHẬN CHA MẸ CON | `1, 3, ĐXNQH thân nhân` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 435 | 59-284 | 6 | H | 2 | 19/QĐ-UBND | NHẬN CHA MẸ CON | `1, 2, 3` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 436 | 59-285 | 5 | H | 1 | 01/TLCMC | NHẬN CHA MẸ CON | `1, 4, 2, 3` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 437 | 59-285 | 6 | H | 2 | 02/TLCMC | NHẬN CHA MẸ CON | `1, 2, 3` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 438 | 59-285 | 7 | H | 3 | 03/TLCMC | NHẬN CHA MẸ CON | `1, 2, 3, 4, 5, 6` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 439 | 59-285 | 8 | H | 4 | 05/TLCMC | NHẬN CHA MẸ CON | `1, 2, 3, 4` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 440 | 59-286 | 5 | H | 1 | 01/2019/TLCMC | NHẬN CHA MẸ CON | `1, 2, 3, 8, 9, 10` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 441 | 59-287 | 5 | H | 1 | 01/2023/TLCMC | NHẬN CHA MẸ CON | `1, 2, 4, 10` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 442 | 59-287 | 6 | H | 2 | 03/2023/TLCMC | NHẬN CHA MẸ CON | `1, 2, 8, 10` | Loại hồ sơ chưa có bảng mã (NHẬN CHA MẸ CON) | Chưa ghép (nhóm chưa có bảng mã) |
| 443 | 59-288 | 5 | H | 1 | 001/HTUB | NUÔI CON NUÔI | `1, 4` | Loại hồ sơ chưa có bảng mã (NUÔI CON NUÔI) | Chưa ghép (nhóm chưa có bảng mã) |
| 444 | 59-291 | 5 | H | 1 | 01/2023/TLGH | GIÁM HỘ | `1, 2, 3, 4, 5` | Loại hồ sơ chưa có bảng mã (GIÁM HỘ) | Chưa ghép (nhóm chưa có bảng mã) |
| 445 | 59-292 | 6 | H | 2 | 27 | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 446 | 59-292 | 8 | H | 4 | 29 | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 447 | 59-293 | 7 | H | 3 | 003/KT.TP | KHAI TỬ | `8` | Mã chưa có trong bảng: 8 | Chưa ghép (không có mã hợp lệ) |
| 448 | 59-293 | 8 | H | 4 | 004/KT.TP | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 449 | 59-293 | 9 | H | 5 | 007 | KHAI TỬ | `2, 3, 6, 1` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 450 | 59-293 | 10 | H | 6 | 008/KT.TP | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 451 | 59-293 | 11 | H | 7 | 009/KT.TP | KHAI TỬ | `4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 452 | 59-293 | 12 | H | 8 | 010/KT.TP | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 453 | 59-293 | 13 | H | 9 | 011/KT.TP | KHAI TỬ | `8, 6` | Mã chưa có trong bảng: 8, 6 | Chưa ghép (không có mã hợp lệ) |
| 454 | 59-293 | 15 | H | 11 | 013/KT.TP | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 455 | 59-293 | 16 | H | 12 | 014/KT.TP | KHAI TỬ | `2, 3, 4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 456 | 59-293 | 17 | H | 13 | 015/KT.TP | KHAI TỬ | `2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 457 | 59-293 | 18 | H | 14 | 016/KT.TP | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 458 | 59-293 | 21 | H | 17 | 020/KT.TP | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 459 | 59-293 | 24 | H | 20 | 022/KT.TP | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 460 | 59-293 | 25 | H | 21 | 023/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 461 | 59-293 | 27 | H | 23 | 025/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 462 | 59-293 | 28 | H | 24 | 027/HTUB | KHAI TỬ | `6, 8` | Mã chưa có trong bảng: 6, 8 | Chưa ghép (không có mã hợp lệ) |
| 463 | 59-293 | 29 | H | 25 | 028/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 464 | 59-293 | 31 | H | 27 | 030/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 465 | 59-293 | 32 | H | 28 | 031/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 466 | 59-293 | 33 | H | 29 | 032/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 467 | 59-293 | 35 | H | 31 | 033/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 468 | 59-294 | 5 | H | 1 | 001/HTUB | KHAI TỬ | `2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 469 | 59-294 | 6 | H | 2 | 002/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 470 | 59-294 | 9 | H | 5 | 004/2002 | KHAI TỬ | `4, 2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 471 | 59-294 | 10 | H | 6 | 005/HTUB | KHAI TỬ | `3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 472 | 59-294 | 11 | H | 7 | 006/HT | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 473 | 59-294 | 12 | H | 8 | 007/HTUB | KHAI TỬ | `6, 8` | Mã chưa có trong bảng: 6, 8 | Chưa ghép (không có mã hợp lệ) |
| 474 | 59-294 | 13 | H | 9 | 008/HTUB | KHAI TỬ | `2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 475 | 59-294 | 14 | H | 10 | 009/HTUB | KHAI TỬ | `6, 8` | Mã chưa có trong bảng: 6, 8 | Chưa ghép (không có mã hợp lệ) |
| 476 | 59-294 | 15 | H | 11 | 010/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 477 | 59-294 | 16 | H | 12 | 011 | KHAI TỬ | `7, 8` | Mã chưa có trong bảng: 7, 8 | Chưa ghép (không có mã hợp lệ) |
| 478 | 59-294 | 17 | H | 13 | 012/HTUB | KHAI TỬ | `6, 8` | Mã chưa có trong bảng: 6, 8 | Chưa ghép (không có mã hợp lệ) |
| 479 | 59-294 | 18 | H | 14 | 013/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 480 | 59-294 | 20 | H | 16 | 015 | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 481 | 59-294 | 21 | H | 17 | 016 | KHAI TỬ | `2, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 482 | 59-294 | 23 | H | 19 | 019/HTUB | KHAI TỬ | `2, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 483 | 59-294 | 25 | H | 21 | 020 | KHAI TỬ | `3, 6, 8` | Mã chưa có trong bảng: 6, 8 | Đã ghép mã hợp lệ |
| 484 | 59-294 | 27 | H | 23 | 022/HTUB | KHAI TỬ | `2, 4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 485 | 59-294 | 28 | H | 24 | 022/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 486 | 59-294 | 31 | H | 27 | 025/HTUB | KHAI TỬ | `2, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 487 | 59-294 | 32 | H | 28 | 26/HTUB | KHAI TỬ | `2, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 488 | 59-294 | 33 | H | 29 | 027/HTUB | KHAI TỬ | `7` | Mã chưa có trong bảng: 7 | Chưa ghép (không có mã hợp lệ) |
| 489 | 59-294 | 35 | H | 31 | 029/HTUB | KHAI TỬ | `8` | Mã chưa có trong bảng: 8 | Chưa ghép (không có mã hợp lệ) |
| 490 | 59-294 | 36 | H | 32 | 030/HTUB | KHAI TỬ | `3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 491 | 59-295 | 5 | H | 1 | 001/HTUB | KHAI TỬ | `3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 492 | 59-295 | 7 | H | 3 | 003/HTUB | KHAI TỬ | `4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 493 | 59-295 | 10 | H | 6 | 006/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 494 | 59-295 | 11 | H | 7 | 007/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 495 | 59-295 | 13 | H | 9 | 009/2003/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 496 | 59-295 | 15 | H | 11 | 011/HTUB | KHAI TỬ | `3, 2, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 497 | 59-295 | 19 | H | 15 | 014/HTUB | KHAI TỬ | `2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 498 | 59-295 | 20 | H | 16 | 015/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 499 | 59-295 | 21 | H | 17 | 016/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 500 | 59-295 | 22 | H | 18 | 017/HTUB | KHAI TỬ | `2, 4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 501 | 59-295 | 24 | H | 20 | 019 | KHAI TỬ | `4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 502 | 59-295 | 26 | H | 22 | 021/HTUB | KHAI TỬ | `6, 4` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 503 | 59-295 | 28 | H | 24 | 023/HTUB | KHAI TỬ | `3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 504 | 59-295 | 29 | H | 25 | 024/HTUB | KHAI TỬ | `2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 505 | 59-295 | 31 | H | 27 | 027/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 506 | 59-295 | 32 | H | 28 | 028/HTUB | KHAI TỬ | `2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 507 | 59-295 | 40 | H | 36 | 036/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 508 | 59-295 | 43 | H | 39 | 039/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 509 | 59-295 | 47 | H | 43 | 042/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 510 | 59-296 | 6 | H | 2 | 002/HTUB | KHAI TỬ | `4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 511 | 59-296 | 8 | H | 4 | 004/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 512 | 59-296 | 9 | H | 5 | 005/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 513 | 59-296 | 11 | H | 7 | 006/HTUB | KHAI TỬ | `3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 514 | 59-296 | 13 | H | 9 | 008/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 515 | 59-296 | 14 | H | 10 | 009/HTUB | KHAI TỬ | `4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 516 | 59-296 | 15 | H | 11 | 010/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 517 | 59-296 | 18 | H | 14 | 013/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 518 | 59-296 | 20 | H | 16 | 014/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 519 | 59-296 | 21 | H | 17 | 015/HTUB | KHAI TỬ | `2, 6, 8` | Mã chưa có trong bảng: 6, 8 | Đã ghép mã hợp lệ |
| 520 | 59-296 | 25 | H | 21 | 019/HTUB | KHAI TỬ | `2, 4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 521 | 59-296 | 28 | H | 24 | 022/HTUB | KHAI TỬ | `4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 522 | 59-296 | 33 | H | 29 | 026/HTUB | KHAI TỬ | `1, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 523 | 59-296 | 35 | H | 31 | 029/HTUB | KHAI TỬ | `3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 524 | 59-296 | 36 | H | 32 | 030/HTUB | KHAI TỬ | `6` | Mã chưa có trong bảng: 6 | Chưa ghép (không có mã hợp lệ) |
| 525 | 60-297 | 7 | H | 3 | 03/HTUB | KHAI TỬ | `6, 3, 8` | Mã chưa có trong bảng: 6, 8 | Đã ghép mã hợp lệ |
| 526 | 60-297 | 8 | H | 4 | 04/HTUB | KHAI TỬ | `2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 527 | 60-297 | 10 | H | 6 | 06/HTUB | KHAI TỬ | `1, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 528 | 60-297 | 19 | H | 15 | 15/HTUB | KHAI TỬ | `1, 6, 3` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 529 | 60-297 | 31 | H | 27 | 29/HTUB | KHAI TỬ | `3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 530 | 60-297 | 38 | H | 34 | 36/HTUB | KHAI TỬ | `1, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 531 | 60-297 | 43 | H | 39 | 41/HTUB | KHAI TỬ | `1, 2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 532 | 60-298 | 14 | H | 10 | 10/HTUB | KHAI TỬ | `1, 2, 4, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 533 | 60-298 | 16 | H | 12 | 12/HTUB | KHAI TỬ | `1, 2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 534 | 60-298 | 22 | H | 18 | 18/HTUB | KHAI TỬ | `1, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 535 | 60-298 | 36 | H | 32 | 33/HTUB | KHAI TỬ | `1, 2, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 536 | 60-298 | 38 | H | 34 | 35/HTUB | KHAI TỬ | `1, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 537 | 60-298 | 40 | H | 36 | 37/HTUB | KHAI TỬ | `1, 2, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 538 | 60-299 | 9 | H | 5 | 06/HTUB | KHAI TỬ | `1, 8, 6, 3` | Mã chưa có trong bảng: 8, 6 | Đã ghép mã hợp lệ |
| 539 | 60-299 | 12 | H | 8 | 09/HTUB | KHAI TỬ | `1, 2, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 540 | 60-299 | 28 | H | 24 | 27/HTUB | KHAI TỬ | `1, 8, 3` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 541 | 60-300 | 35 | H | 31 | 031 | KHAI TỬ | `1, 8, 3, 2` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 542 | 61-301 | 12 | H | 8 | 08 | KHAI TỬ | `1, 4, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 543 | 61-301 | 41 | H | 37 | 38 | KHAI TỬ | `1, 8, 3` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 544 | 61-301 | 45 | H | 41 | 42 | KHAI TỬ | `1, 8, 3` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 545 | 61-301 | 46 | H | 42 | 43 | KHAI TỬ | `1, 2, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 546 | 61-302 | 5 | H | 1 | 001 | KHAI TỬ | `1, 8, 3` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 547 | 61-304 | 7 | H | 3 | 04/2014 | KHAI TỬ | `1, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 548 | 61-304 | 10 | H | 6 | 07/2014 | KHAI TỬ | `1, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 549 | 61-304 | 14 | H | 10 | 11/2014 | KHAI TỬ | `4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 550 | 61-304 | 18 | H | 14 | 15/2014 | KHAI TỬ | `1, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 551 | 61-304 | 42 | H | 38 | 40/2014 | KHAI TỬ | `1, 2, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 552 | 61-304 | 47 | H | 43 | 44/2014 | KHAI TỬ | `1, 2, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 553 | 61-305 | 11 | H | 7 | 07/2015 | KHAI TỬ | `1, 2, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 554 | 62-308 | 6 | H | 2 | 71/2018/TLKT-BS | TRÍCH LỤC HỘ TỊCH | `9, Tờ khai cấp bản sao trích lục hộ tịch` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 555 | 63-311 | 7 | H | 3 | 02/2019/TLKT | KHAI TỬ | `1, 10, 2, 3` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 556 | 63-311 | 8 | H | 4 | 03/2019/TLKT | KHAI TỬ | `1, 10, 2, 3` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 557 | 63-311 | 9 | H | 5 | 04/2019/TLKT | KHAI TỬ | `1, 10, 2, 3` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 558 | 63-311 | 10 | H | 6 | 05/2019/TLKT | KHAI TỬ | `1, 10, 2, 3` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 559 | 63-311 | 11 | H | 7 | 06/2019/TLKT | KHAI TỬ | `1, 10, 2, 3` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 560 | 63-311 | 17 | H | 13 | 12/2019/TLKT | KHAI TỬ | `1, 2, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 561 | 63-312 | 27 | H | 23 | 49/2019/TLKT | KHAI TỬ | `1, 4, 2, 3, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 562 | 63-312 | 34 | H | 30 | 56/2019/TLKT | KHAI TỬ | `1, 10, 2, 3` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 563 | 63-313 | 27 | H | 23 | 25/2020/TLKT | KHAI TỬ | `1, 2, 3, 6, 7` | Mã chưa có trong bảng: 6, 7 | Đã ghép mã hợp lệ |
| 564 | 63-313 | 32 | H | 28 | 30/2020/TLKT | KHAI TỬ | `1, 2, 3, 8` | Mã chưa có trong bảng: 8 | Đã ghép mã hợp lệ |
| 565 | 63-313 | 35 | H | 31 | 33/2020/TLKT | KHAI TỬ | `1, 2, 3, 4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 566 | 63-313 | 44 | H | 40 | 43/2020/TLKT | KHAI TỬ | `1, 2, 3, 7` | Mã chưa có trong bảng: 7 | Đã ghép mã hợp lệ |
| 567 | 63-313 | 52 | H | 48 | 51/2020/TLKT | KHAI TỬ | `1, 2, 3, 9` | Mã chưa có trong bảng: 9 | Đã ghép mã hợp lệ |
| 568 | 63-314 | 8 | H | 4 | 04/2021/TLKT | KHAI TỬ | `1, 2, 3, 10` | Mã chưa có trong bảng: 10 | Đã ghép mã hợp lệ |
| 569 | 64-316 | 17 | H | 13 | 13/2022/TLKT | KHAI TỬ | `1, 2, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 570 | 64-317 | 19 | H | 15 | 15/2023/TLKT | KHAI TỬ | `1, 2, 12` | Mã chưa có trong bảng: 12 | Đã ghép mã hợp lệ |
| 571 | 64-318 | 27 | H | 23 | 23/2024/TLKT | KHAI TỬ | `1, 2, 4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |
| 572 | 64-318 | 28 | H | 24 | 24/2024/TLKT | KHAI TỬ | `1, 2, 11` | Mã chưa có trong bảng: 11 | Đã ghép mã hợp lệ |
| 573 | 64-318 | 38 | H | 34 | 34/2024/TLKT | KHAI TỬ | `1, 2, 3, 4, 6` | Mã chưa có trong bảng: 6 | Đã ghép mã hợp lệ |

## 5. Ghi chú thông tin (không bôi đỏ)

- **Tab có cột `MSHSKT` nằm ở cột `I` thay vì cột `H`:** 45-215.
- **Các dòng ghi rõ không có hồ sơ đính kèm (2 dòng):**
  - Tab `25-143` dòng 8 (STT `4`, Số `038/KS.TP`): `Không kèm hs đính kèm`
  - Tab `26-148` dòng 34 (STT `30`, Số `571`): `không có hs đính kèm`
- **Các dòng tách bỏ ghi chú hành chính sau dấu `;` khi ghép vào cột `D` (4 dòng, cột `H` vẫn giữ nguyên):**
  - Tab `25-143` dòng 7: `MSHSKT` gốc = `Tờ khai, Giấy khai sinh cũ, CCCD, Hộ khẩu; Đăng ký lại` → phần tài liệu ghép = `Tờ khai, Giấy khai sinh cũ, CCCD, Hộ khẩu` (bỏ ghi chú `Đăng ký lại`)
  - Tab `25-143` dòng 15: `MSHSKT` gốc = `Giấy chứng sinh; Dãy số giấy khai sinh trong PDF nhảy từ 042/KS.TP đến 044/KS.TP` → phần tài liệu ghép = `Giấy chứng sinh` (bỏ ghi chú `Dãy số giấy khai sinh trong PDF nhảy từ 042/KS.TP đến 044/KS.TP`)
  - Tab `25-143` dòng 18: `MSHSKT` gốc = `CV xác minh nhân thân; Đăng ký quá hạn` → phần tài liệu ghép = `CV xác minh nhân thân` (bỏ ghi chú `Đăng ký quá hạn`)
  - Tab `25-143` dòng 34: `MSHSKT` gốc = `Giấy chứng sinh, Kết hôn - Trích lục kết hôn; Sinh đôi cấp 1 giấy sinh (060/KS.TP)` → phần tài liệu ghép = `Giấy chứng sinh, Kết hôn - Trích lục kết hôn` (bỏ ghi chú `Sinh đôi cấp 1 giấy sinh (060/KS.TP)`)
- **Các dòng có dấu `;` khác giữ nguyên toàn bộ các phần làm tài liệu (6 dòng):**
  - Tab `32-170` dòng 23: `1, Hộ chiếu; Giấy ủy quyền`
  - Tab `33-173` dòng 29: `1, 2, 3, 4, Quyết định việc nhận cha mẹ con; Tờ khai đăng ký việc nhận con`
  - Tab `33-173` dòng 35: `1, 2, 3, 4, Quyết định công nhận cha mẹ con; Tờ khai đăng ký nhận con`
  - Tab `33-175` dòng 26: `1, 2, 3, 4, Quyết định nhận cha con; Tờ khai đăng ký nhận con`
  - Tab `35-180` dòng 36: `1, 3, 4, 5, Giấy chứng nhận đăng ký kinh doanh hộ kinh doanh cá thể; Giấy chứng nhận quyền sở hữu nhà ở và quyền sử dụng đất ở`
  - Tab `36-182` dòng 6: `1, 2, 3, 4, Tờ khai đăng ký việc nhận con; Quyết định về việc công nhận việc nhận con`
- **Các tab có dòng để trống `MSHSKT` (23 tab, tổng 39 dòng):**
  - `25-142` (1), `26-148` (1), `26-149` (1), `26-150` (1), `27-152` (1), `43-206` (1), `43-209` (1), `46-221` (1), `46-225` (1), `47-228` (1), `48-230` (3), `50-241` (2), `50-243` (1), `56-270` (1), `58-275` (1), `59-292` (1), `59-293` (4), `59-294` (6), `59-295` (5), `59-296` (1), `61-302` (2), `62-306` (1), `64-318` (1)
