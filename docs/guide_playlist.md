# Guide Playlist — Danh sách đề xuất cập nhật `guide.md`

> **Mục đích:** Lưu lại mọi quy luật mới, ngoại lệ thực tế, hoặc đề xuất cải tiến phát hiện trong quá trình chạy PDF → Excel để người dùng đọc, cân nhắc và duyệt trước khi đưa vào [guide.md](guide.md).
> **Nguyên tắc:**
> - **Không tự ý sửa `guide.md`** khi đang chạy hồ sơ (trừ khi người dùng yêu cầu trực tiếp).
> - Chỉ ghi các mẫu lặp lại, ngoại lệ chưa có trong `guide.md`, hoặc điểm dễ gây sai sót mang tính hệ thống; không ghi lỗi chính tả đơn lẻ.
> - **Trạng thái mỗi mục:** `[ ] Chờ duyệt` · `[x] Đã thêm vào guide.md` · `[-] Bỏ qua`

---

## Mẫu ghi chi tiết từng mục

```markdown
### [ ] GP-XXX | <Tiêu đề ngắn gọn>
- **Nguồn phát hiện:** `<Xã/Phường>` — `<tên_file.pdf>` (trang `...`)
- **Tình huống thực tế:** Mô tả chính xác văn bản/ảnh gốc gặp phải.
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu không chuẩn hóa thì dễ sai/thiếu gì khi chạy hàng loạt.
- **Đề xuất nội dung thêm vào `guide.md` (Mục ...):**
  > Đoạn quy tắc đề xuất + ví dụ `Trước → Sau` cụ thể.
```

---

## 1. Số, ký hiệu văn bản (Cột `B`)

### [x] GP-001 | Hậu tố chữ cái viết tay kiểu số mũ (`125A`, `222A/B/C/D`) & số sửa đè (`206` đè `205`) *(Đã cập nhật vào `guide.md`)*
- **Nguồn phát hiện:** `Xã An Hòa` — `7-33.pdf` (tr.27, 86, 89), `9-41.pdf` (tr.4, 10, 28, 48, 63, 66–69, 74, 78, 79, 84, 85)
- **Tình huống thực tế:** Văn bản có số hiệu đóng dấu/in máy rồi viết tay thêm chữ cái nhỏ phía trên bên phải (`125^A`, `184^A`, `186^A`, `222^A..D`, `228^A`, `232^A/B`), hoặc viết tay sửa đè chữ số cuối (`206` đè lên `205` ở `9-41.pdf` tr.48).
- **Vấn đề / Rủi ro nếu chưa có rule:** OCR gần như luôn bỏ sót chữ cái viết tay nhỏ phía trên, dẫn đến nhận nhầm thành trùng số với văn bản gốc (`125`, `184`, `186`, `222`, `228`, `232`) hoặc đọc sai số bị sửa đè.
- **Đã cập nhật vào `guide.md` (Phần 1 – Mục 1 & Mục 6):**
  > Khi số hiệu có chữ cái viết tay nhỏ/số mũ ở phía trên bên phải (ví dụ `222^A/QĐ-UBND`, `184^A/BC-UBND`), bắt buộc soi ảnh zoom và giữ nguyên thành chuỗi liền không dấu mũ (`222A/QĐ-UBND`, `184A/BC-UBND`), không bỏ qua và không đánh dấu nhầm là trùng số. Nếu số có vết sửa đè rõ ràng (ví dụ `206` viết đè rõ lên `205`), lấy số sau khi sửa và không cần ghi vào `Ghi chú` (chỉ để trống và ghi chú khi viết đè/tẩy xóa mờ không đọc chắc chắn 100%); đồng thời lược bỏ các ghi chú không cần thiết/không quan trọng ở cột `G`.

---

## 2. Ngày tháng văn bản (Cột `C`)

### [ ] GP-014 | Ngày văn bản khuyết chữ số cuối năm ở mép scan (`năm 202`) hoặc khuyết tháng giữa ngày và năm
- **Nguồn phát hiện:** `Xã An Viễn` — `55-211.pdf` (`03/TTr-UBND`, `56/TTr-UBND`), `55-212.pdf` (`225/TTr-UBND` tr.96)
- **Tình huống thực tế:** Phần ngày ký góc phải tiêu đề ghi `ngày 04 tháng 01 năm 202` / `ngày 13 tháng 5 năm 202` (bị cắt mép phải mất chữ số cuối năm), hoặc `ngày 10 tháng [trống] năm 2022` (khuyết tháng nhưng còn ngày và năm).
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ tự suy đoán năm từ văn bản liền kề/thân văn bản (trái quy tắc không suy đoán ngày) hoặc ghi sai định dạng khi chỉ thiếu tháng.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 2):**
  > Khi dòng ngày tháng văn bản bị cắt mép mất chữ số cuối của năm (VD `năm 202`), tuyệt đối không tự suy đoán chữ số bị mất; để trống cột `Ngày tháng văn bản` (`None`) và ghi rõ hiện trạng vào `Ghi chú`. Khi khuyết tháng nhưng còn rõ năm (VD `ngày 10 tháng [trống] năm 2022`), ghi `yyyy` (`2022`) ở cột `C` và ghi chú rõ bị khuyết tháng.

---

## 3. Tên loại và trích yếu nội dung văn bản (Cột `D`)

### [ ] GP-002 | Công văn trả lời/thực hiện công văn cấp trên không nêu tên công dân/thửa đất ở tiêu đề
- **Nguồn phát hiện:** `Xã An Hòa` — `3-14.pdf` (nhiều trang, vd tr.114–117, 121–123, 126, 128, 130, 136–139, 141–144, 146, 148, 155, 159, 171–173, 181, 188, 191, 193)
- **Tình huống thực tế:** Phần trích yếu gốc dưới số hiệu chỉ ghi *"Về việc trả lời Công văn số 1655/VPĐK-ĐKNĐ ngày 27/7/2007 của Văn phòng Đăng ký QSD đất TP Biên Hòa"*, nhưng đoạn 1 nội dung lại nêu cụ thể hồ sơ đất của từng công dân/thửa đất (*ông Đặng Hiếu Dũng*, *bà Trần Thị Lan*, *thửa đất số 115 tờ bản đồ số 27*...).
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu chỉ chép đúng dòng trích yếu gốc thì nhiều dòng liên tiếp giống hệt nhau về cấu trúc, người tra cứu không biết công văn giải quyết cho ai/thửa nào.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 3, Nhóm B):**
  > Với Công văn trả lời/thực hiện văn bản của cơ quan chuyên môn (như VPĐKĐĐ, Trung tâm PTQĐ) mà tiêu đề chỉ ghi số công văn đến, cần đọc đoạn mở đầu để bổ sung tên công dân hoặc số thửa/tờ bản đồ liên quan trong ngoặc ở cuối trích yếu.
  > - *Ví dụ:* `Số: 113/UBND` + *"Về việc trả lời Công văn số 1655/VPĐK-ĐKNĐ ngày 27/7/2007 của Văn phòng Đăng ký QSD đất TP Biên Hòa"* (đoạn 1 nêu hồ sơ của ông/bà Đặng Hiếu Dũng) → **`Công văn về việc trả lời Công văn số 1655/VPĐK-ĐKNĐ ngày 27/7/2007 của Văn phòng Đăng ký QSD đất TP Biên Hòa (ông Đặng Hiếu Dũng)`**.

### [ ] GP-003 | Quyết định có nhiều hơn 4 đối tượng được khen thưởng/công nhận kèm số lượng tổng hợp & văn bản phê duyệt BCKTKT có tổ chức lập dự án
- **Nguồn phát hiện:** `Xã An Hòa` — `9-41.pdf` (tr.49, 56, 60, 72, 78, 87)
- **Tình huống thực tế:**
  1. Quyết định khen thưởng/công nhận tập thể, cá nhân, hộ gia đình ghi *"có danh sách kèm theo"* và `Điều 1` nêu rõ số lượng (`04 tập thể và 06 cá nhân`, `06 cá nhân`, `4.211 hộ gia đình trên địa bàn 04 ấp`, `38 cá nhân đạt "Lao động tiên tiến", 49 cá nhân và 33 tập thể nhận giấy khen`).
  2. Quyết định phê duyệt Báo cáo KTKT (`228A/QĐ-UBND`, tr.78) không phải quyết định trúng thầu nhưng `Điều 1` ghi rõ *Tổ chức lập dự án: Công ty TNHH Xây dựng Hùng Thiên Long*.
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ nhầm lẫn giữa việc đưa cụm tóm tắt số lượng hay bỏ qua hoàn toàn khi `> 4` người, và dễ dùng nhầm từ nối `đối với` cho đơn vị lập BCKTKT thay vì `do ... lập`.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 3, Nhóm B):**
  > - Khi Quyết định khen thưởng/công nhận có danh sách `> 4` đối tượng nhưng `Điều 1` nêu rõ tổng số lượng, ưu tiên mở ngoặc tóm tắt quy mô ở cuối trích yếu (ví dụ: `(04 tập thể và 06 cá nhân)`, `(4.211 hộ gia đình trên địa bàn 04 ấp)`).
  > - Phân biệt từ nối với công ty/tổ chức: chỉ dùng **`đối với <Tên công ty/nhà thầu>`** khi công ty đó là đối tượng được chọn/trao gói thầu/xử phạt; nếu là đơn vị lập hồ sơ thiết kế/BCKTKT trong quyết định phê duyệt hồ sơ kỹ thuật, ghi rõ vai trò `(do <Tên công ty> lập)` (hoặc không gán `đối với`).

### [x] GP-008 | Ghi rõ ai nhận ai làm con / làm cha, mẹ trong Quyết định `Nhận cha, mẹ, con`
- **Nguồn phát hiện:** `Phường Long Bình Tân` — `10-45.pdf` (tr.71 `70/QĐ-UBND`, tr.124 `120/QĐ-UBND` và các QĐ nhận cha, mẹ, con)
- **Tình huống thực tế:** Mẫu cũ chỉ ghi `Về việc đăng ký nhận cha, mẹ, con cho <Họ và tên con>` khiến không biết ai nhận ai (nhất là khi có trường hợp con thành niên nhận cha/mẹ như `120/QĐ-UBND`: `bà Nguyễn Thị Loan` nhận `ông Nguyễn Văn Tính` làm cha).
- **Vấn đề / Rủi ro nếu chưa có rule:** Trích yếu thiếu nghĩa, dễ nhầm vai trò người nhận và người được nhận.
- **Đã cập nhật vào `guide.md` (Phần 1 – Mục 3, Nhóm A):**
  > Ghi rõ đầy đủ `Về việc đăng ký nhận cha, mẹ, con cho <Người nhận> nhận <Người được nhận> làm con/cha/mẹ`.

### [x] GP-009 | Ghi rõ ai giám hộ cho ai trong Quyết định `Công nhận việc giám hộ`
- **Nguồn phát hiện:** `Phường Long Bình Tân` — `10-45.pdf` (tr.28–42, `28/QĐ-UBND`..`42/QĐ-UBND`)
- **Tình huống thực tế:** Mẫu cũ chỉ ghi `Về việc đăng ký giám hộ cho <Họ và tên người được giám hộ>`, bỏ sót tên người/cặp vợ chồng giám hộ ở bảng `ÔNG`/`BÀ` trong `Điều 1` (ví dụ `30/QĐ-UBND`: `ông Trần Quốc Bảo` và `bà Võ Thị Nga` giám hộ cho `Trần Quốc Oai`; `39/QĐ-UBND`: `bà Hoàng Thị Mong` giám hộ cho `Lê Hoàng`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Khi nhiều quyết định giám hộ có cùng người giám hộ hoặc chỉ ghi 1 tên thì trích yếu thiếu ý nghĩa, không tra cứu được ai giám hộ cho ai.
- **Đã cập nhật vào `guide.md` (Phần 1 – Mục 3, Nhóm A):**
  > Ghi rõ đầy đủ `Về việc đăng ký giám hộ cho <Người giám hộ> giám hộ cho <Người được giám hộ>`.

### [ ] GP-010 | Ghi rõ ai nhận ai làm con nuôi trong Quyết định `Công nhận việc nuôi con nuôi`
- **Nguồn phát hiện:** `Phường Long Bình Tân` — `10-46.pdf` (tr.83–84, `231/QĐ-UBND`, `232/QĐ-UBND`)
- **Tình huống thực tế:** Quyết định `Công nhận việc nuôi con nuôi` (`Mẫu STP/HT-2006-CN.2`) ghi 2 bên ở phần `Xét việc thỏa thuận cho và nhận con nuôi của ...` và chỉ định rõ người cha/mẹ nuôi ở bảng `ÔNG`/`BÀ` cùng tên con nuôi ở mục `Là cha/mẹ nuôi của người có tên dưới đây:`.
- **Vấn đề / Rủi ro nếu chưa có rule:** `guide.md` chưa có mẫu câu riêng cho `Nuôi con nuôi`; nếu chỉ ghi 1 tên sẽ thiếu ý nghĩa tương tự `Nhận cha, mẹ, con` và `Giám hộ`.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 3, Nhóm A):**
  > Bổ sung mục **Nuôi con nuôi:** `Về việc đăng ký nuôi con nuôi cho <ông/bà Họ và tên cha/mẹ nuôi> nhận <Họ và tên con nuôi> làm con nuôi` *(ví dụ: `Về việc đăng ký nuôi con nuôi cho ông Trần Đình Khắc nhận Nguyễn Hoàng Công Đức làm con nuôi`)*.

### [ ] GP-021 | `GIẤY KHAI SINH (BẢN SAO)` (`Mẫu TP/HT-1999-A.2.a` / số phụ `.../GKS-BS` góc dưới trái)
- **Nguồn phát hiện:** `Phường Trung Dũng` — `13-75.pdf`, `13-76.pdf`, `47-186.pdf` (tr.16–18, 22–26), `47-187.pdf` (tr.1, 15, 25), `47-188.pdf` (tr.19)
- **Tình huống thực tế:** Các tờ `GIẤY KHAI SINH (BẢN SAO)` (`Sao từ Sổ Đăng ký khai sinh`) mang đồng thời số sổ chính ở góc trên phải (`Số: .../2020`) và số ký hiệu bản sao ở góc dưới trái (`Số: .../2020/GKS-BS`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ thêm tiền tố `Bản sao:` vào cột `Trích yếu`, hoặc lấy nhầm số `.../GKS-BS` ở cuối trang làm đứt mạch liên tục của cột `Số, ký hiệu văn bản` (`B`).
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 1, Mục 3 Nhóm A & Mục 6):**
  > Với `GIẤY KHAI SINH (BẢN SAO)`, lấy `Số, ký hiệu văn bản` theo **số đăng ký chính ở góc trên bên phải** để giữ mạch liên tục của sổ hộ tịch; `Trích yếu` giữ đúng chuẩn `Về việc đăng ký [lại] khai sinh cho <Họ và tên>` (không thêm tiền tố `Bản sao:`), và ghi `Bản sao` vào cột `Ghi chú` (`G`).

### [ ] GP-015 | Tiêu đề chính thức kèm dòng `Kính gửi:` phía dưới & lỗi đánh máy lặp từ/thiếu ngoặc trên bản in gốc
- **Nguồn phát hiện:** `Xã An Viễn` — `54-210.pdf` (`23/KH-UBND` tr.15, `45/KH-UBND` tr.16)
- **Tình huống thực tế:** Văn bản hành chính (`Kế hoạch`) có cả tiêu đề trích yếu đầy đủ lẫn dòng `Kính gửi: <Đơn vị>` phía dưới, đồng thời bản in gốc có lỗi đánh máy cơ học rõ ràng (`về về Chương trình "..."` lặp từ `về`, thiếu dấu đóng ngoặc kép `"`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Không thống nhất việc có nối `(Gửi <Đơn vị>)` khi đã có trích yếu chính hay không, và giữ nguyên lỗi đánh máy lặp từ hay chuẩn hóa sạch chính tả.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 3, Nhóm B):**
  > Khi văn bản hành chính có tiêu đề đầy đủ kèm dòng `Kính gửi: <Đơn vị>` ở dưới, bổ sung `(Gửi <Đơn vị>)` ở cuối trích yếu nếu cần thể hiện rõ nơi nhận; đồng thời được phép sửa lỗi đánh máy cơ học hiển nhiên trên bản in gốc (như lặp từ `về về`, thiếu dấu đóng ngoặc kép) để câu trích yếu sạch, đúng chính tả.

---

## 4. Tác giả văn bản (Cột `E`)

### [x] GP-013 | Ký hiệu `-BCĐ` nhưng góc trên bên trái ghi `ỦY BAN NHÂN DÂN ...` *(Đã cập nhật vào `guide.md`)*
- **Nguồn phát hiện:** `Xã An Viễn` — `54-210.pdf` (tr.10, `16/KH-BCĐ`)
- **Tình huống thực tế:** Số hiệu văn bản mang hậu tố `-BCĐ` (`16/KH-BCĐ`), nhưng tiêu đề cơ quan góc trên bên trái ghi `ỦY BAN NHÂN DÂN XÃ AN VIỄN` (không phải dòng `BAN CHỈ ĐẠO...`) và nội dung ghi `UBND xã An Viễn lập Kế hoạch...`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ máy móc suy từ hậu tố `-BCĐ` sang tác giả `Ban Chỉ đạo...` dù cơ quan ban hành trên đầu trang và con dấu là `UBND xã`.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 4):**
  > Phân biệt với trường hợp góc trái ghi rõ `BAN CHỈ ĐẠO...` / `HỘI ĐỒNG...`: nếu số hiệu có hậu tố `-BCĐ` nhưng góc trên bên trái và phần ký/thân văn bản thể hiện trực tiếp `ỦY BAN NHÂN DÂN xã ...`, vẫn giữ `Tác giả văn bản` là `UBND xã ...`.

### [x] GP-004 | Phân biệt cơ quan ban hành là Ban Chỉ đạo / Hội đồng / Công an xã trực thuộc UBND xã *(Đã cập nhật vào `guide.md`)*
- **Nguồn phát hiện:** `Xã An Hòa` — `7-33.pdf` (tr.22, 69, 81, 91, 97), `9-41.pdf` (tr.3, 19, 24, 46)
- **Tình huống thực tế:** Trong cùng một tập hồ sơ UBND xã có xen lẫn văn bản mà góc trên bên trái ghi đơn vị cấp dưới/kiêm nhiệm (`UBND XÃ AN HÒA / BCĐ- CMC PCGD`, `UBND XÃ AN HÒA / BCĐ BẦU CỬ TRƯỞNG ẤP`, `UBND XÃ AN HÒA / HỘI ĐỒNG TĐKT`, `UBND XÃ AN HÒA / HỘI ĐỒNG NVQS`, `UBND XÃ AN HÒA / BAN CHỈ ĐẠO HÈ`, `CÔNG AN TP BIÊN HÒA / CÔNG AN XÃ AN HOÀ`) kèm mã số tương ứng (`.../BC-BCĐ`, `.../BC-HĐTĐKT`, `.../QĐ-HĐ`, `.../QĐ-BCĐ`, `.../BC-CAX`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu gán hàng loạt `UBND xã <Tên xã>` cho cả file PDF thì sẽ sai `Tác giả văn bản` với các văn bản của Hội đồng, Ban chỉ đạo hoặc Công an xã.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 4):**
  > Không điền cứng một tên `Tác giả văn bản` cho toàn bộ file PDF nếu trong tập có văn bản mang tên Ban Chỉ đạo, Hội đồng hoặc Công an xã ở góc trái (kèm ký hiệu `/BC-BCĐ`, `/QĐ-HĐ`, `/BC-HĐTĐKT`, `/BC-CAX`...); phải đối chiếu góc trái từng văn bản để ghi đúng cơ quan ban hành thực tế (ví dụ: `Hội đồng NVQS xã An Hòa`, `Ban Chỉ đạo hè xã An Hòa`, `Hội đồng Thi đua - Khen thưởng xã An Hòa`, `Công an xã An Hòa`).

### [x] GP-023 | Tập hồ sơ lưu trong thư mục đơn vị này nhưng giấy tờ do phường/đơn vị khác ban hành (`49-192.pdf`) *(Đã cập nhật vào `guide.md` — `Tác giả` luôn là cơ quan/đơn vị, không lấy tên cá nhân)*
- **Nguồn phát hiện:** `Phường Trung Dũng` — `49-192.pdf` (tr.1–32)
- **Tình huống thực tế:** File `49-192.pdf` nằm trong thư mục `Trung Dũng\Tư Pháp\input`, nhưng toàn bộ 31 `GIẤY KHAI SINH` (`62/2021`–`94/2021`) đều ghi nơi đăng ký và đóng dấu của `UBND phường Thanh Bình` (và tr.5 là `Tờ khai đăng ký khai sinh` gửi `UBND phường Thanh Bình`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu điền mặc định `Tác giả văn bản` theo tên thư mục đơn vị (`UBND phường Trung Dũng`) sẽ sai toàn bộ cột `E` của tập hồ sơ.
- **Quy tắc đã cập nhật vào `guide.md` (Phần 1 – Mục 4):**
  > Luôn xác định `Tác giả văn bản` trực tiếp từ cơ quan/đơn vị ban hành, thụ lý, nơi đăng ký hoặc con dấu trên chính văn bản (`UBND xã ...`, `UBND phường ...`, `Ban ... xã/phường ...`), tuyệt đối không ghi tên cá nhân và không suy đoán/điền cứng theo tên thư mục chứa file PDF.

---

## 5. Tờ số / Trang số (Cột `F`)

### [ ] GP-005 | Quy ước xử lý bản scan trùng 100% cùng tờ số & Phụ lục tách rời ở cuối báo cáo
- **Nguồn phát hiện:** `Xã An Hòa` — `3-14.pdf` (tr.29–30), `7-33.pdf` (tr.92–93 và tr.95)
- **Tình huống thực tế:**
  1. Một tờ giấy bị scan thành 2 trang PDF liên tiếp giống hệt nhau và cùng một tờ số (`28/UBND` tờ `34` ở `3-14.pdf`; `189/BC-UBND` tờ `229` ở `7-33.pdf`).
  2. `Phụ lục 2` (`7-33.pdf` tr.95, ghi tờ `240`) được scan tách thành 1 trang riêng ngay sau Báo cáo `190/BC-UBND` (tr.94, ghi tờ `230`), bỏ qua các trang ruột `231–239`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Chưa thống nhất nên giữ nguyên dòng scan trùng trong Excel kèm ghi chú hay bỏ dòng trùng, và với Phụ lục đính kèm không có số/ngày (như `Phụ lục 2`) nên tách thành 1 dòng riêng ở tờ `240` hay gộp vào khoảng tờ `230-240` của Báo cáo chính.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 5 & Mục 6):**
  > - **Bản scan trùng 100% một tờ văn bản:** Giữ đủ dòng theo thứ tự trang PDF để đối soát 1–1 không sót trang, ghi nguyên tờ số bị trùng và ghi rõ ở `Ghi chú`: `Bản scan trùng văn bản <Số> và tờ số <Tờ>` (hoặc thống nhất loại bỏ nếu người dùng yêu cầu lọc trùng).
  > - **Phụ lục / Biểu tách rời sau văn bản nhiều trang:** Tách thành 1 dòng riêng tại đúng tờ số của Phụ lục, để trống `Số, ký hiệu` và `Ngày tháng`, văn bản chính trước đó lấy khoảng tờ đến `(tờ phụ lục - 1)`, và ghi chú rõ ở dòng phụ lục: `Phụ lục đính kèm <Số văn bản chính>, không có số, ký hiệu và ngày tháng`.

### [-] GP-007 | Văn bản kết thúc trọn vẹn trong 1 trang nhưng `Tờ số` văn bản kế tiếp bị nhảy cóc
- **Nguồn phát hiện:** `Phường Long Bình Tân` — `6-28.pdf` (tr.94 tờ `113` → tr.95 tờ `134`; tr.95 tờ `134` → tr.96 tờ `137`)
- **Tình huống thực tế:** Văn bản `98-TB/UBND` (tờ `113`) và `99/TB-UBND` (tờ `134`) đều đã hiển thị đầy đủ phần kết thúc, chữ ký và con dấu đỏ ngay cuối trang đầu tiên, nhưng văn bản kế tiếp lại đánh số tờ nhảy cách (`134`, `137`).
- **Lý do bỏ qua (`[-]`):** Người dùng đã chốt quy tắc mặc định trong `guide.md` (Phần 1 – Mục 5): trang 1 đánh số `A`, trang 2 đánh số `B` (`B > A + 1`) thì **mặc định phải ghi khoảng `A-(B-1)`** (ví dụ `1` → `4` ghi `1-3`, không tô đỏ), kể cả khi trang đầu đã có chữ ký/con dấu do các tờ danh sách, phụ lục hoặc tài liệu đính kèm phía sau của văn bản đó không scan lên PDF.

### [ ] GP-012 | Trang bìa tập tài liệu được đánh số `Tờ 1` và quét ở trang đầu PDF
- **Nguồn phát hiện:** `Xã Hố Nai 3` — `2-N22.pdf` (tr.1), `2-N23.pdf` (tr.1)
- **Tình huống thực tế:** Trang 1 của file PDF là tờ bìa đóng gáy tập tài liệu kỳ họp HĐND (`KỲ HỌP THỨ HAI HĐND XÃ KHÓA X`), có viết tay số tờ `1` ở góc trên bên phải; văn bản hành chính đầu tiên (`03/TB-HĐND` ở `2-N22.pdf`) nằm ở trang 2 với số tờ `2`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu coi trang bìa là 1 dòng văn bản sẽ làm sai lệch tổng số văn bản thực tế; ngược lại nếu bỏ qua không chú thích thì dòng `STT 1` lại bắt đầu từ `Tờ 2`, dễ bị hiểu nhầm là sót trang đầu.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 5 & Mục 6):**
  > Khi trang đầu PDF là **trang bìa đóng gáy tập tài liệu** (không phải văn bản hành chính/tờ khai/danh sách) dù có đánh số tờ `1`, bỏ qua không lập thành dòng văn bản riêng và ghi chú rõ ở dòng `STT 1` (`Trang 1 PDF là bìa tập tài liệu (đánh tờ số 1)`).

---

## 6. Ghi chú & MSHSKT (Cột `G`, `H`)

### [ ] GP-018 | Ký hiệu `MSHSKT` viết tay dạng gạch chéo (`1/4`, `1/5`, `1/4/5`, `1/2`) trên phôi Hộ tịch dễ bị đọc nhầm thành `114`, `115`
- **Nguồn phát hiện:** `Phường Long Hưng` — `65-265.pdf` (tr.1–38), `65-266.pdf` (tr.1–37)
- **Tình huống thực tế:** Trên Giấy chứng nhận kết hôn có nền hoa văn dày, mã hồ sơ kèm theo ở góc trên bên trái thường viết tay bằng dấu gạch chéo ngắn kiểu `1/4`, `1/5`, `1/2`, `1/4/5` hoặc `1/4,5`. Do nét gạch `/` dựng đứng gần giống chữ số `1`, worker rất dễ đọc nhầm `1/4` → `114`, `1/5` → `115`, hoặc bỏ sót hoàn toàn khi đứng trên nền hoa văn.
- **Vấn đề / Rủi ro nếu chưa có rule:** Cột `MSHSKT` (`H`) bị sai lệch không đồng nhất giữa các shard (shard đọc `1, 4`, shard đọc `114`, shard bỏ trống) và không khớp chuẩn phân tách `, ` trong `guide.md`.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 6):**
  > Khi kiểm tra `MSHSKT` góc trên trái trên phôi Hộ tịch (Giấy chứng nhận kết hôn, Khai sinh...), lưu ý phân biệt nét gạch chéo `/` giữa các chữ số đơn (`1/4`, `1/5`, `1/2`, `1/4/5`) với số `1`: không ghép thành `114`/`115`, mà tách thành chuỗi số phân cách bằng dấu `, ` (`1, 4`, `1, 5`, `1, 2`, `1, 4, 5`). Đồng thời lưu ý khi `--auto-orient` lật nhầm phôi có nền hoa văn dày (`--zoom-pages`), dùng thêm `--auto-orient off` để soi thẳng đứng chính xác.

### [ ] GP-022 | Góc trên trái viết lẫn mã số `Hồ sơ kèm theo` và cụm chữ mô tả giấy tờ kèm theo
- **Nguồn phát hiện:** `Phường Trung Dũng` — `13-75.pdf` (tr.97), `13-76.pdf` (tr.11, 48), `43-172.pdf` (tr.14–15, 17–18), `43-173.pdf` (tr.13), `47-187.pdf` (tr.6), `49-192.pdf` (tr.9, 31), `49-193.pdf` (tr.12)
- **Tình huống thực tế:** Ở góc trên bên trái phôi Hộ tịch, ngay sau hoặc dưới dãy số đánh dấu hồ sơ kèm theo có ghi tay thêm tên giấy tờ/thủ tục bằng chữ (ví dụ: `1, 2, 3, 4, 11, 16 thỏa thuận con chung`, `1, 2, 3, 4, 5 VB thỏa thuận quê quán cho con`, `1, 2 QĐ ly hôn`, `1, 11, Đơn nhận con`, `1, Giấy ra viện`, `Trích lục khai sinh`, `TLKH`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ gộp cả chữ vào cột `H` (`Hồ sơ kèm theo`) làm sai định dạng danh sách mã số, hoặc bỏ sót phần chữ ghi chú nghiệp vụ.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 6):**
  > Khi góc trên trái ghi lẫn cả dãy số `Hồ sơ kèm theo` và cụm chữ mô tả giấy tờ/lưu ý viết tay, tách phần dãy số phân cách bởi `, ` vào cột `H` (`Hồ sơ kèm theo` / `MSHSKT`) và đưa nguyên phần cụm chữ viết tay sang cột `G` (`Ghi chú`).

---

## 7. Nhận diện chữ viết tay, tên riêng & dấu thanh

*(Chưa có đề xuất chờ duyệt mới.)*

---

## 8. Xuất Excel, kiểm tra trùng & quy trình chạy

### [ ] GP-006 | Tự động tạo sheet kiểm tra header (`hdr-*.jpg`) & ảnh zoom ngày/số (`dates_zoom.jpg`) khi file trên 50 trang
- **Nguồn phát hiện:** `Xã An Hòa` — `3-14.pdf` (193 trang), `7-33.pdf` (99 trang), `9-41.pdf` (94 trang)
- **Tình huống thực tế:** Ảnh `montage-*.jpg` (8 trang/tấm) đọc tốt bố cục tổng thể, nhưng khi một hồ sơ dài (90–200 trang) có nhiều số viết tay nét mảnh, chữ ký/số mũ (`125A`, `222B`) hoặc ngày viết tay nhỏ, ghép thêm ảnh strip `top 23%` (`hdr-*.jpg`) và ảnh zoom `dates_zoom.jpg` trong `temp/<ten_ho_so>/` giúp đối soát gần như tuyệt đối mà tốn rất ít lượt đọc ảnh.
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu chỉ nhìn ảnh thu nhỏ 8 trang/tấm hoặc xuất từng trang lẻ `--pages` cho 30–40 trang sẽ tốn nhiều lượt đọc và dễ sót chữ số nhỏ (`06` vs `08`, `14` vs `24`, `228A` vs `229`).
- **Đề xuất nội dung thêm vào `guide.md` (Phần 2 – Quy trình 3 tầng):**
  > Bổ sung gợi ý bước phụ trong `temp/<ten_ho_so>/`: đối với hồ sơ dài có nhiều số/ngày viết tay mờ hoặc nhiều Quyết định cần đọc `Điều 1`, gom crop vùng header (`hdr-*.jpg`) và vùng `Điều 1` (`dieu1-*.jpg`) vào `temp/<ten_ho_so>/` để đối chiếu hàng loạt nhanh và chính xác hơn.

### [ ] GP-016 | Trang scan mờ/nhòe lỗi là bản scan trùng của trang rõ kế tiếp cùng tờ số
- **Nguồn phát hiện:** `Xã An Viễn` — `55-212.pdf` (tr.33–34, `161/TTr-UBND`, tờ `46-47`)
- **Tình huống thực tế:** Trang 33 PDF bị scan nhòe/mờ hoàn toàn khiến OCR ra ký tự rác, nhưng đối chiếu ảnh gốc cho thấy đó là bản scan lỗi trùng khớp 100% cùng tờ văn bản với trang 34 PDF rõ nét ngay sau đó.
- **Vấn đề / Rủi ro nếu chưa có rule:** Khác với bản scan rõ lặp lại 2 lần (`GP-005`), nếu tách 1 bản scan bị lỗi nhòe ra thành 1 dòng riêng sẽ tạo `STT` thừa không có giá trị tra cứu.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 5 & 6):**
  > Khi một trang scan bị nhòe/lỗi hoàn toàn là bản quét lại của chính tờ văn bản rõ nét ngay liền kề (cùng số hiệu, ngày, đối tượng và tờ số), gộp thành 1 dòng mục lục theo trang rõ nét và ghi nhận ở `Ghi chú` (`Trang X PDF là bản scan mờ trùng của trang Y PDF`).

### [ ] GP-011 | Trang scan bị lộn ngược 180° khiến OCR gắn nhầm `[---]` và dễ bị bỏ sót thành trang nối tiếp
- **Nguồn phát hiện:** `Phường Long Bình Tân` — `25-96.pdf` (tr.45, 56, 58, 60)
- **Tình huống thực tế:** Các trang `45` (`156/QĐ-UBND` tờ `70`), `56` (`177/QĐ-UBND` tờ `82`), `58` (`179/QĐ-UBND` tờ `84`) và `60` (`182/QĐ-UBND` tờ `86`) bị scan ngược đầu `180°`, khiến Tesseract OCR không đọc được Quốc hiệu/Số hiệu và gắn nhãn `[---]` trong `ocr_index.txt`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu dựa vào `ocr_index.txt` `[---]` hoặc nhìn thoáng qua bảng montage nhỏ có con dấu/nội dung ở trên cùng, rất dễ nhầm các trang lộn ngược này thành trang phụ nối tiếp của văn bản trước đó và bỏ sót hoàn toàn khỏi mục lục Excel.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 2 – Mục 2 & 3):**
  > Khi kiểm tra `montage-*.jpg`, mọi trang có văn bản bị **xoay ngược `180°`** (đặc biệt các trang bị OCR gắn nhãn `[---]`) bắt buộc phải xoay lại `180°` khi ghép ảnh kiểm tra `--pages` để xác định chắc chắn là văn bản độc lập mới hay trang nối tiếp (`Điều 2, 3...`).

### [x] GP-017 | Trang phụ lục/biểu/danh sách khổ ngang bị scan xoay 90° trong PDF dọc & cách tách dòng kèm theo văn bản mẹ
- **Nguồn phát hiện:** `Xã An Viễn` — `54-209.pdf` (tr.8, 12, 13, 17, 31, 41, 48, 70, 85, 97–99, 106), `61-231.pdf` (tr.13 `18/KH-UBND`, tr.50–51 `61/KH-UBND`, tr.62–63 `74/KH-UBND`)
- **Tình huống thực tế:** Các biểu tổng hợp, bảng kê, danh sách đính kèm báo cáo/kế hoạch có khổ ngang được đặt xoay `90°` trong file PDF kích thước dọc (`595×842`), khiến OCR không đọc được tiêu đề và gắn nhãn `[---]`, dẫn đến việc gom nhầm toàn bộ tờ số của các biểu/bảng kê này vào văn bản mẹ phía trước làm hụt số dòng mục lục.
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu không tự động xoay `90°` (`--auto-orient sideways` của `fast_pdf_prep.py`) và tách dòng riêng, rất dễ bỏ sót toàn bộ các bảng/biểu/danh sách đính kèm và làm sai khoảng `Tờ số/ Trang số` của văn bản chính.
- **Đã cập nhật vào `guide.md` (Phần 1 – Mục 1, Mục 3 Nhóm B, Mục 5 & Phần 2 – Mục 4):**
  > Mọi trang `Danh sách / Bảng kê / Thống kê / Biểu / Phụ lục` có đánh `Tờ số` riêng (bao gồm khổ ngang đã xoay đứng) bắt buộc tách thành dòng mục lục riêng ngay sau văn bản chính (ngắt `Tờ số` văn bản chính tại `tờ đầu bảng kê - 1`). Khi bảng kê ghi rõ `(Kèm theo <Loại VB> số: ... ngày ...)`, lấy đúng `Số, ký hiệu` và `Ngày tháng` của văn bản mẹ vào cột `B` và `C` và giữ nguyên cụm `(Kèm theo ...)` ở cột `D`; chỉ để trống cột `B` + `Ghi chú` khi bảng/danh sách độc lập không dẫn chiếu số, ký hiệu văn bản mẹ.

### [x] GP-019 | `build_excel_from_json.py` chưa tự tô đỏ các bước nhảy tiến `Số, ký hiệu` (`n > prev + 1`) và số nguyên thuần không có `/ký_hiệu`
- **Nguồn phát hiện:** `Phường Trung Dũng` — `13-75.pdf`, `13-76.pdf`, `13-77.pdf`, `26-121.pdf`, `28-125.pdf`, `43-172.pdf`, `47-186.pdf`, `47-188.pdf`, `49-192.pdf`, `49-193.pdf`, `56-211.pdf`
- **Tình huống thực tế:** Hàm `evaluate_cell_red_flags` trong `tools/build_excel_from_json.py` dùng `DOC_NUM_SPLIT_RE` (yêu cầu dạng `số/hậu_tố`) và chỉ tự gắn cờ đỏ khi trùng hoặc đi lùi (`num_val < last_num_by_suffix[suffix]`), nên bỏ sót các bước nhảy tiến `n > prev + 1` (ví dụ `71/2021 → 73/2021`, `203/2021 → 205/2021`, `76/2024 → 78/2024`) và số nguyên thuần trên phôi hộ tịch cũ (`13 → 15`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu tin hoàn toàn vào auto-red mặc định của `build_excel_from_json.py` mà không kiểm tra nhảy số tiến, ô `B` đứng sau chỗ khuyết số sẽ thiếu nền đỏ (`FFFF0000`) theo quy tắc `guide.md` Phần 1 – Mục 1.
- **Đã cập nhật vào `tools/build_excel_from_json.py`:**
  > Bổ sung `_parse_doc_num_parts` và cập nhật `evaluate_cell_red_flags` để tự bắt cả bước nhảy số tiến (`n > prev + 1`) lẫn số nguyên thuần không có hậu tố `/...`, đồng thời tự động ghi lý do cho mọi ô tô đỏ (`B`, `C`, `F`) vào cột `Ghi chú` (`G`).

### [ ] GP-020 | `fast_pdf_prep.py --auto-orient sideways` có thể xoay nhầm `270°` trên trang `Giấy khai sinh` đứng có nền hoa văn dày
- **Nguồn phát hiện:** `Phường Trung Dũng` — `28-126.pdf` (tr.23, 26, 33)
- **Tình huống thực tế:** Một số trang `Giấy khai sinh` đã quét thẳng đứng nhưng có nền hoa văn guilloche dày đặc khiến heuristic nhận diện hướng chữ trong `--auto-orient sideways` nhận nhầm và xoay `270°` thành nằm ngang.
- **Vấn đề / Rủi ro nếu chưa có rule:** Ảnh montage/zoom bị xoay ngang giả tạo gây khó đọc hoặc hiểu nhầm là trang scan nằm ngang.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 2 – Mục 1):**
  > Khi thấy trang phôi Hộ tịch hoa văn dày bị `--auto-orient sideways` xoay nhầm sang ngang, đối chiếu lại với `--rotate-pages <trang>:0` (hoặc `--auto-orient off` khi chạy `--zoom-pages`) để giữ trang ở hướng thẳng đứng gốc.

### [ ] GP-021 | Số văn bản phụ viết mũ/nhỏ ngay trước dấu `/` (`17A`, `18B`, `124A`, `152b`, `231A`) dễ bị bỏ sót trên montage
- **Nguồn phát hiện:** `Phường Quyết Thắng` — `22-129_1.pdf` (`124A`, `140A`, `140B/QĐ-UBND`), `22-129_2.pdf` (tr.7 `152b/QĐ-UBND`), `22-130_1.pdf` (tr.12 `17A`, tr.15 `18B`, tr.23–28 `31A`–`34A`, tr.41 `48A`), `22-131_2.pdf` (tr.34 `231A/BC-UBND`)
- **Tình huống thực tế:** Văn thư chèn chữ cái nhỏ/viết mũ (`A`, `B`, `b`) ngay sát dấu `/` của số văn bản (ví dụ `17^A/QĐ-XPVPHC`). Ở độ phân giải montage `2×2`, ký tự mũ dễ bị lẫn với số chính hoặc nhìn nhầm thành vết mực, khiến worker đọc thiếu chữ cái và tạo cờ trùng số giả với văn bản liền trước.
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu không zoom kiểm tra vùng `Số:` trước khi chốt trùng số, dễ ghi nhầm thành 2 văn bản trùng số gốc.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 1 & Phần 2):**
  > Khi phát hiện 2 văn bản liên tiếp có dấu hiệu trùng số nguyên (đặc biệt trên dòng chấm điền tay), bắt buộc zoom vùng `Số, ký hiệu` để kiểm tra ký tự phụ viết mũ/viết nhỏ (`A`, `B`, `a`, `b`) ngay trước dấu `/`.

### [ ] GP-022 | Dãy số văn bản đi dùng chung giữa nhiều hậu tố khác nhau & lỗi in khuyết loại VB (`187/-UBND`)
- **Nguồn phát hiện:** `Phường Quyết Thắng` — `22-127_1.pdf` (`104/UBND -> 106/CV-UBND`), `22-130_2.pdf` (`175/QĐ-XPVPHC -> 176/QĐ-TTTV -> 177/QĐ-XPVPHC`), `22-131_2.pdf` (tr.3 in khuyết loại `187/-UBND` trước `188/BC-UBND`); `Phường Long Bình` — `3-16.pdf`, `3-17.pdf` (`BC.UBND` và `BC-UBND` xen kẽ trong 1 dãy số: báo nhầm `87 -> 91`, bỏ sót trùng `87/BC.UBND` ↔ `87/BC-UBND`)
- **Tình huống thực tế:** Nhiều tập hồ sơ dùng chung 1 dãy số đi cho các ký hiệu `/UBND` và `/CV-UBND` (hoặc `/QĐ-XPVPHC` và `/QĐ-TTTV`), hoặc bản gốc gõ thiếu phần loại văn bản sau dấu `/` (`187/-UBND`). Hiện `tools/build_excel_from_json.py` tách chuỗi kiểm tra theo từng hậu tố nên báo nhảy số nhầm cho các dòng hợp lệ kế tiếp và chưa tự tô đỏ lỗi khuyết loại `187/-UBND`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Gắn cờ đỏ oan ở cột `B` cho các văn bản đánh số liên tiếp hợp lệ khác hậu tố, hoặc bỏ sót lỗi khuyết loại ở `187/-UBND`.
- **Đề xuất cập nhật `tools/build_excel_from_json.py` / `guide.md`:**
  > Bổ sung nhận diện khuyết loại giữa `/` và `-` (`187/-UBND`) vào `_is_incomplete_so_ky_hieu`, và cân nhắc tùy chọn hoặc rule kiểm tra liên thông giữa `/UBND` ↔ `/CV-UBND` khi chúng xen kẽ trong cùng 1 dãy số.

### [ ] GP-023 | Đảo thứ tự scan 2 tờ liền kề (`106 -> 105`) làm `expand_default_to_so_ranges` kéo khoảng sai
- **Nguồn phát hiện:** `Phường Quyết Thắng` — `22-130_2.pdf` (tr.5–6: `117/QĐ-XPVPHC` tờ `106` đứng trước `116/QĐ-XPVPHC` tờ `105`)
- **Tình huống thực tế:** Khi 2 văn bản 1 tờ bị đảo thứ tự đóng/scan (`104 -> 106 -> 105 -> 107`), tờ `105` đứng ngay trước tờ `107` nên logic tự động `A-(B-1)` dễ kéo nhầm `105` thành `105-106`, làm mất dấu đảo trang thực tế và báo đỏ oan ở dòng tiếp theo (`107`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Sai `Tờ số` của trang bị đảo (`105` thành `105-106`) và gắn đỏ sai dòng ở tờ `107`.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 5):**
  > Khi phát hiện 2 tờ đơn liên tiếp bị đảo thứ tự scan (`N -> N+2 -> N+1 -> N+3`), giữ nguyên tờ đơn `N+1` (không kéo thành `(N+1)-(N+2)`), chỉ tô đỏ cặp tờ đảo (`N+2`, `N+1`) và giữ hợp lệ tờ `N+3`.

### [ ] GP-024 | Tờ số bổ sung có hậu tố chữ cái (`166a`, `241a`) chèn giữa hai tờ số nguyên liên tiếp
- **Nguồn phát hiện:** `Phường Quyết Thắng` — `24-138.pdf` (tr.54 tờ `166a`), `24-140_3.pdf` (tr.19 tờ `241a`)
- **Tình huống thực tế:** Khi văn thư chèn bổ sung 1 tờ bị sót giữa hai tờ đã đánh số nguyên (ví dụ giữa `166` và `167`, hoặc `241` và `242`), trên góc phải trang ghi tay hậu tố chữ cái (`166a`, `241a`). Hiện `build_excel_from_json.py` chưa có quy tắc riêng nên đánh dấu đỏ sai định dạng và có thể làm lệch mạch kiểm tra tờ trước/sau.
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu sửa ép về số nguyên hoặc kéo sai khoảng sẽ sai lệch so với mặt giấy gốc.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 5):**
  > Khi trang văn bản ghi tay tờ số kèm hậu tố chữ cái (`166a`, `241a`, `198a-200`), giữ nguyên đúng ký hiệu ghi trên giấy, tô đỏ ô `F` kèm ghi chú `Tờ số chèn hậu tố ...` và không kéo khoảng vượt qua tờ chèn đó.

### [ ] GP-025 | Đối chiếu liên thông số văn bản & tờ số giữa các tập tách (`_1`, `_2`, `_3`) để chống nhận nhầm chữ số viết tay
- **Nguồn phát hiện:** `Phường Quyết Thắng` — `24-140_1.pdf` → `24-140_2.pdf` → `24-140_3.pdf`
- **Tình huống thực tế:** Trong cùng một bộ hồ sơ tách nhiều tập (`24-140_1` kết thúc ở `264/QĐ-UBND` tờ `122`, `24-140_2` nối tiếp từ `265` tờ `123` đến `362` tờ `223`, `24-140_3` nối từ `363` tờ `224`), nét chữ số `2` viết cong mảnh ở tập 2 rất dễ bị đọc nhầm thành `1` (`166..180` thay vì `266..280`, hoặc `312..317` thay vì `322..327`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu không đối chiếu điểm nối giữa tập trước và tập sau khi rà soát, hàng loạt số văn bản sẽ bị đọc lệch hàng trăm/chục và gây trùng số giả.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 2):**
  > Với các hồ sơ tách nhiều phần (`_1`, `_2`, `_3`), luôn kiểm tra số văn bản cuối và tờ số cuối của tập trước để neo dải số đầu của tập sau, đồng thời kiểm tra chéo mẫu chữ số viết tay đặc trưng của văn thư (`2` cong, `8` hẹp, `7` có móc).

### [ ] GP-026 | `Số: XX.2008` dùng dấu chấm `.` trên phôi `BTP/HT-2006-KS.1` & chữ số tháng in đè sát chữ `tháng` (`tháng1`..`tháng6`)
- **Nguồn phát hiện:** `Phường Quyết Thắng` — `41-214.pdf`, `41-215.pdf`, `41-216.pdf`, `41-217.pdf`
- **Tình huống thực tế:**
  1. Phôi `Mẫu BTP/HT-2006-KS.1` ghi `Số: 01.2008`, `38.2008`... dùng dấu chấm `.` thay vì `/`; hiện `DOC_NUM_PARTS_RE` trong `tools/build_excel_from_json.py` chỉ tách theo `/` nên chưa tự phát hiện bước nhảy tiến (`36.2008 -> 38.2008`) hoặc trùng số có dấu chấm.
  2. Nhiều tờ khai sinh in `Đăng ký ngày 2... tháng 1... năm 2008` có chữ số tháng in đè ngay lên chữ `g` của `tháng` (`tháng1`, `tháng2`, `tháng3`, `tháng4`, `tháng5`, `tháng6`), trên ảnh montage nhỏ rất dễ nhìn nhầm là khuyết tháng.
- **Vấn đề / Rủi ro nếu chưa có rule:** Bỏ sót tô đỏ nhảy số cột `B` khi số có dạng `N.YYYY` và ghi nhầm thành khuyết tháng đăng ký nếu không zoom vùng `bottom` kiểm tra kỹ chữ `tháng`.
- **Đề xuất cập nhật `tools/build_excel_from_json.py` & `guide.md`:**
  > Mở rộng `DOC_NUM_PARTS_RE` hỗ trợ hậu tố `.YYYY` (VD `38.2008`), và bổ sung lưu ý zoom vùng `bottom` khi thấy dòng `Đăng ký ngày ... tháng ...` có vẻ trống phần tháng trên phôi in kim `BTP/HT-2006-KS.1`.

### [ ] GP-027 | Sổ hộ tịch kết hôn xen kẽ số nguyên thuần với hậu tố `/YYYY`, `.YYYY`, `/KH` cùng dãy liên tiếp
- **Nguồn phát hiện:** `Phường Quyết Thắng` — `74-356.pdf`, `74-357.pdf`, `74-358.pdf`
- **Tình huống thực tế:** Trong cùng một tập sổ đăng ký kết hôn, cán bộ lúc ghi số nguyên thuần (`36`, `59`, `77`), lúc ghi thêm năm hoặc ký hiệu loại sổ (`37/2007`, `46/2007`, `60/KH..65/KH`, `78.2007`, `79.2007`, `89.2007..99.2007`) trên cùng một mạch số thứ tự tăng dần `n, n+1`.
- **Vấn đề / Rủi ro nếu chưa có rule:** `DOC_NUM_PARTS_RE` trong `tools/build_excel_from_json.py` mới chỉ bỏ hậu tố 2 chữ số năm `/(\d{1,2})`, nên tách `/2007`, `.2007`, `/KH` sang nhóm suffix riêng và tự tô đỏ giả là nhảy số (`36 -> 38` hoặc `77 -> 81`) dù thực tế số liền trước là `37/2007` hoặc `79.2007`.
- **Đề xuất cập nhật `tools/build_excel_from_json.py` & `guide.md` (Phần 1 – Mục 1):**
  > Mở rộng `_parse_doc_num_parts` cho nhóm hồ sơ hộ tịch để nhận diện hậu tố năm 4 chữ số (`/YYYY`, `.YYYY`) và hậu tố loại sổ hộ tịch (`/KH`, `/KS`, `/KT`) nằm trên cùng dãy số liên tiếp với số nguyên thuần, tránh tách nhóm gây tô đỏ giả cột `B`.

### [ ] GP-028 | `Tờ khai` viết tay ghi tắt 2 chữ số năm (`186/12`) & phôi gõ nhầm 2 dấu gạch chéo (`205//2012`)
- **Nguồn phát hiện:** `Phường Thống Nhất` — `33-170.pdf` (tr.6 `186/12`, tr.25–40 `205//2012`..`221//2012`)
- **Tình huống thực tế:**
  1. Khi thiếu bản chính `Giấy khai sinh` (`186/2012`), cán bộ chèn `Tờ khai đăng ký khai sinh` viết tay và ghi tắt số hiệu góc phải theo 2 chữ số năm (`186/12`) thay vì `186/2012`.
  2. Một số phôi `Giấy khai sinh` gõ nhầm 2 dấu gạch chéo `//` (`205//2012`, `221//2012`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu `build_excel_from_json.py` tách nhóm hậu tố `/12` riêng với `/2012` hoặc không chuẩn hóa `//` về `/`, dòng kế tiếp (`187/2012`) hoặc các dòng `//2012` sẽ bị đánh dấu nhảy số giả ở cột `B`.
- **Đề xuất cập nhật `tools/build_excel_from_json.py` & `guide.md` (Phần 1 – Mục 1):**
  > Chuẩn hóa các ký tự gạch chéo lặp (`//` → `/`) trong `Số, ký hiệu` và xem hậu tố năm 2 chữ số `/YY` (như `/12`) cùng mạch liên tục với `/YYYY` (`/2012`) trong cùng tập hồ sơ năm `20YY`.

### [ ] GP-029 | Tập `Tờ khai cấp bản sao trích lục hộ tịch` viết tay (quy ước `Số, ký hiệu`, `Ngày tháng`)
- **Nguồn phát hiện:** `Xã Hố Nai 3` — `132-608.pdf` (`2016`), `132-609.pdf` (`2016`), `132-610.pdf` (`2017`), `132-611.pdf` (`2018`), `133-612.pdf` (`2019`), `133-613.pdf`, `133-614.pdf` (`2020`)
- **Tình huống thực tế:** Các tập `Tờ khai cấp bản sao trích lục hộ tịch` của công dân có số thụ lý viết tay góc trên phải ngay phía trên `Tờ số` (xen lẫn `/2016`, `/16`, số nguyên thuần), có ngày `Làm tại ... ngày ...` ở cuối tờ khai (đôi khi kèm ngày nhận khác ở góc trên phải), và gửi/nộp tại cơ quan đăng ký hộ tịch (`UBND xã/phường ...`).
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu worker không thống nhất sẽ lấy nhầm ngày nhận góc trên phải, để trống `Số, ký hiệu`, hoặc điền nhầm tên cá nhân `Người yêu cầu` vào cột `Tác giả`.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 1, 2, 3):**
  > Với tập `Tờ khai cấp bản sao trích lục hộ tịch`: lấy số thụ lý viết tay góc trên phải vào `Số, ký hiệu`; ưu tiên ngày `Làm tại ...` cuối tờ khai làm `Ngày tháng` (ghi chú ngày khác ở góc phải nếu lệch); cột `Trích yếu` dùng `Tờ khai cấp bản sao trích lục hộ tịch [hoặc khai sinh/kết hôn] cho <Họ và tên người được cấp>`; cột `Tác giả` theo quy tắc chung ở Mục 4 (**không** ghi tên người — lấy cơ quan tiếp nhận/đăng ký/xác nhận trên giấy như `UBND xã ...`, `UBND phường ...`; nếu không ghi tên cơ quan thì để trống + ghi chú).
  > Bổ sung từ `133-612`–`133-614`: cột `Trích yếu` theo `guide.md` hiện hành (`Về việc cấp bản sao trích lục hộ tịch cho <Họ và tên>`); trống `Kính gửi` nhưng có mục `Đã đăng ký tại` → lấy cơ quan ở mục đó + ghi chú; `Kính gửi` ghi `Công an xã ...` → ghi đúng `Công an xã ...` + ghi chú; chỉ ghi tháng/năm, trống ngày → để trống `Ngày tháng` + ghi chú.

### [ ] GP-030 | Tập `Tờ khai đăng ký kết hôn` (`Mẫu TP/HT-1999-B.1`) chỉ scan mặt trước
- **Nguồn phát hiện:** `Xã Hố Nai 3` — `140-639.pdf` (`1999`), `140-642.pdf` (`2000`), `140-643.pdf` (`2000`)
- **Tình huống thực tế:** Các tập `Tờ khai đăng ký kết hôn` theo `Mẫu TP/HT-1999-B.1` phần lớn chỉ được scan mặt trước (thông tin Bên nam / Bên nữ), phần xác nhận và ngày tháng nằm ở mặt sau không có trong PDF (chỉ một số rất ít trang có dòng xác nhận ở cuối mặt trước).
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ suy đoán ngày theo dòng bên cạnh hoặc điền nhầm tên cá nhân (`<Họ tên chồng> và <Họ tên vợ>`) vào cột `Tác giả`.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 2, 4):**
  > Với `Tờ khai đăng ký kết hôn` chỉ scan mặt trước (khuyết phần xác nhận mặt sau): để trống cột `Ngày tháng` (tô đỏ ô `C` + ghi chú chỉ scan mặt trước); cột `Tác giả` **không** ghi tên cá nhân — lấy cơ quan/đơn vị xác nhận hoặc `Kính gửi` trên giấy (VD `UBND xã ...`), nếu mặt trước hoàn toàn không có tên cơ quan/đơn vị thì để trống + ghi chú chỉ scan mặt trước; cột `Trích yếu` (`D`) chuẩn hóa `Tờ khai đăng ký kết hôn ...` → `Về việc đăng ký kết hôn giữa <Họ và tên chồng> và <Họ và tên vợ>` (*đã cập nhật vào `guide.md`, `AGENTS.md` & `SKILL.md`*).

### [ ] GP-031 | Tập `Tờ khai đăng ký khai sinh` / `Tờ khai đăng ký lại khai sinh` viết tay (`Số, ký hiệu` cuối tờ, `Ngày tháng` ở `Làm tại...`)
- **Nguồn phát hiện:** `Phường An Bình` — `112-429.pdf`, `113-431.pdf`, `113-432.pdf`, `113-433.pdf`, `114-434.pdf`, `114-435.pdf`, `114-436.pdf`, `114-437.pdf` (2017)
- **Tình huống thực tế:** Các tập lưu chủ yếu gồm `Tờ khai đăng ký khai sinh` / `Tờ khai đăng ký lại khai sinh` viết tay của công dân (đôi khi xen lẫn `Giấy khai sinh` in máy của UBND phường). Trên mẫu `Tờ khai`, số thụ lý/đăng ký được cán bộ viết tay (thường khoanh tròn) ở khoảng trống cuối trang gần ô `ĐÃ ĐỐI CHIẾU HỒ SƠ BẢN CHÍNH` hoặc bên lề dưới (có thể xen `/2017`, `/02`); dòng ngày đăng ký là `Làm tại ... ngày ... tháng ... năm ...` ở cuối tờ khai (khác với ngày sinh của trẻ ở giữa tờ và ngày giờ hẹn trả kết quả viết tay ở góc trên trái như `9g ngày 13/7/2017`); cơ quan thụ lý/tiếp nhận ghi ở dòng `Kính gửi: UBND phường/xã ...` hoặc con dấu.
- **Vấn đề / Rủi ro nếu chưa có rule:** Nếu không có quy ước riêng cho tập `Tờ khai đăng ký khai sinh`, worker dễ bỏ trống `Số, ký hiệu`, điền nhầm tên cá nhân `Người yêu cầu` làm `Tác giả`, giữ nguyên tiền tố `Tờ khai đăng ký khai sinh...` thay vì chuẩn hóa về `Về việc đăng ký khai sinh...`, hoặc lấy nhầm ngày hẹn góc trên trái / ngày sinh của trẻ làm `Ngày tháng văn bản`.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 1, 2, 3, 4):**
  > Với `Tờ khai đăng ký [lại] khai sinh`:
  > - **`Số, ký hiệu văn bản` (`B`):** Lấy số đăng ký viết tay ở cuối/lề tờ khai (giữ nguyên hậu tố như `/2017`, `/02` nếu có; để trống nếu không ghi).
  > - **`Ngày tháng văn bản` (`C`):** Lấy ngày ở dòng `Làm tại ..., ngày ... tháng ... năm ...` cuối tờ khai (không lấy ngày sinh của trẻ và không lấy giờ/ngày hẹn ở góc trên trái).
  > - **`Tên loại và trích yếu` (`D`):** Chuẩn hóa theo 3 mẫu (Title Case — *đã cập nhật vào `guide.md`, `AGENTS.md` & `SKILL.md`*): thường → `Về việc đăng ký khai sinh cho <Họ và tên trẻ>`; đăng ký lại → `Về việc đăng ký lại khai sinh cho <Họ và tên trẻ>`; quá hạn → `Về việc đăng ký quá hạn khai sinh cho <Họ và tên trẻ>` (không thêm chữ `giấy`).
  > - **`Tác giả văn bản` (`E`):** **Không** ghi tên cá nhân `Người yêu cầu`; luôn ghi cơ quan/đơn vị thụ lý, `Kính gửi`, đăng ký hoặc đóng dấu trên văn bản (VD `UBND phường ...`, `UBND xã ...`; để trống + ghi chú nếu không thấy tên cơ quan nào trên giấy).


### [ ] GP-032 | PDF chỉ chứa 1 trang bìa hồ sơ `Sổ đăng ký văn bản đi` (chưa scan nội dung sổ) & bản scan lặp cùng Quyết định
- **Nguồn phát hiện:** `Phường Long Bình` — `24-91.pdf` (tr.1), `24-92.pdf` (tr.1), `17-65-1.pdf` (tr.48–49); `Hố Nai 3` — `79-390.pdf` (tr.26–27), `91-433.pdf` (tr.17–18)
- **Tình huống thực tế:**
  1. `24-91.pdf` và `24-92.pdf` chỉ có đúng 1 trang bìa hồ sơ `HỒ SƠ — Sổ đăng ký văn bản đi ...` (ghi khoảng ngày `Từ ngày ... đến ngày ...` và số tờ viết tay mờ), chưa scan nội dung sổ bên trong và không có số hiệu/tờ số viết tay góc trên phải.
  2. `17-65-1.pdf` tr.49 là bản scan lặp nguyên văn tr.48 (`740/QĐ-UBND` ngày `17/10/2012`), bị xoay 90°.
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ ghi nhầm tổng số tờ viết tay trên bìa thành khoảng `Tờ số` (`1-13`) dù PDF không có ruột sổ, hoặc bỏ sót ghi chú bản scan lặp gây hiểu nhầm lỗi trùng số văn bản.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 1, 5, 6):**
  > Với PDF chỉ có 1 trang bìa hồ sơ (không có ruột sổ), để trống `Số, ký hiệu` và `Tờ số` (không suy diễn `1-N` từ bìa nếu chưa scan ruột), ghi năm ở cột `C`, trích yếu giữ tên sổ + khoảng ngày trên bìa, và ghi rõ `File PDF chỉ có 1 trang bìa hồ sơ (không có nội dung sổ)` trong `Ghi chú` + báo cáo `BAO-CAO-RA-SOAT.md` mức `Cao`. Với bản scan lặp của cùng 1 văn bản trong cùng tập PDF, vẫn giữ dòng hoặc đối chiếu rõ và ghi chú `Bản scan lặp của trang <X> (cùng số hiệu/ngày)` ở cột `Ghi chú`.

### [x] GP-033 | Phân biệt chữ số `7` viết tay kiểu chữ `γ` (đỉnh mở, bụng dưới kín) dễ nhầm thành số `8` *(Đã thêm vào `guide.md`, `AGENTS.md` & `SKILL.md`)*
- **Nguồn phát hiện:** `Phường Long Bình` — `13-51-2.pdf` (tr.8, 87, 95), `13-51-3.pdf` (tr.21–22), `25-97-1.pdf` (tr.16, 26, 46, 56, 86, 118), `17-65-3.pdf` (tr.30–32) và 12 file khác trong `Long Bình/output/` (tổng `27` cặp trùng `...8 → ...8` giả).
- **Tình huống thực tế:** Văn thư đánh `Tờ số` góc trên phải viết chữ số **`7`** theo dạng móc cong ngược lên giống chữ **`γ`** (alpha/gamma viết tay):
  - **Số `7`:** **đỉnh trên MỞ** (hai nhánh tách chữ V/U nhỏ, không khép kín), **phần dưới khép thành 1 vòng/bụng nhỏ hình giọt nước**. Vì bụng dưới kín nên nhìn lướt trên montage rất dễ đọc nhầm thành `8` (`57→58`, `127→128`, `147→148`, `167→168`, `227→228`, `237→238`, `287→288`, `271→281`).
  - **Số `8`:** có **hai vòng kín rõ ràng** giao cắt ở giữa thân (cả đầu trên lẫn bụng dưới đều khép vòng).
- **Vấn đề / Rủi ro nếu chưa có rule:** Hầu hết các đợt trích xuất (cả worker lẫn soi nhanh) đều đọc nhầm `...7` thành `...8`, gây ra hàng loạt lỗi trùng tờ số giả `...8 → ...8` và tô đỏ oan cột `F`.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 5) & `SKILL.md` (`fast-extract`):**
  > Khi đọc `Tờ số` viết tay (nhất là chuỗi có chữ số `7` ở hàng đơn vị hoặc hàng chục như `...7`, `...71–...73`), bắt buộc kiểm tra **đỉnh trên**: nếu đỉnh trên mở hình chữ `γ` và chỉ khép 1 bụng nhỏ phía dưới thì đó là **số `7`**, KHÔNG phải `8`. Bất cứ khi nào gặp cặp `...8 → ...8` liên tiếp (hoặc `...6 → ...8`), ưu tiên nghi ngờ `...7` bị đọc nhầm thành `...8` và zoom trực tiếp đỉnh chữ số để xác nhận.

### [ ] GP-034 | `Tờ khai đăng ký [lại] khai sinh` có 2 ngày (dưới `Số` và ở `Làm tại`) & bỏ trống tên người được khai sinh
- **Nguồn phát hiện:** `Long Hưng PB/input-new` — `202.pdf` (hầu hết các trang), `201.pdf` tr.26, 37, `204.pdf` tr.1, 3, `210.pdf` tr.12, 17–19, 21, 28, 29, 32, 36, 37. `Hố Nai 3/input-new` — `79-387.pdf` (đa số trang), `76-373.pdf`, `76-375.pdf`, `76-376.pdf`, `79-388.pdf`–`79-390.pdf`, `91-432.pdf`, `91-433.pdf`.
- **Tình huống thực tế:** Cán bộ ghi thêm ngày đăng ký ngay dưới `Số` ở góc trên, lệch với ngày công dân ký ở dòng `Làm tại` (có tờ lệch cả năm: ký `21/10/2020`, dưới Số `15/4/2021`). Một số tờ bỏ trống dòng họ tên người được khai sinh nhưng ghi `tự khai`.
- **Vấn đề / Rủi ro nếu chưa có rule:** `GP-031` chỉ nêu ngày `Làm tại`, nên cùng một tập có thể bị ghi theo 2 cách; lấy ngày ký sẽ làm ngày lệch năm hồ sơ và đi lùi so với số.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 2, 3):**
  > Nếu dưới `Số` có ghi ngày thì cột `C` lấy ngày này và ghi chú `Ngày ký tờ khai ...; ngày dưới Số ... là ...`; không có thì lấy ngày `Làm tại`. Nếu trống tên người được khai sinh mà quan hệ ghi `tự khai`/chính mình thì lấy tên người yêu cầu và ghi chú rõ.

### [ ] GP-035 | `Tờ khai đăng ký lại kết hôn` chưa có mẫu trích yếu
- **Nguồn phát hiện:** `Long Hưng PB/input-new` — `299.pdf` tr.52, `300.pdf` tr.33.
- **Tình huống thực tế:** Tập kết hôn có xen tờ khai `Đăng ký lại kết hôn`; `guide.md` mới có mẫu `Về việc đăng ký kết hôn giữa ...`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ ghi mất chữ `lại`, sai bản chất thủ tục.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – trích yếu kết hôn):**
  > Tờ khai đăng ký lại kết hôn → `Về việc đăng ký lại kết hôn giữa <Họ và tên chồng> và <Họ và tên vợ>` (VD `Về việc đăng ký lại kết hôn giữa Trần Đức Hạnh và Đỗ Thị Đảm`).

### [ ] GP-036 | `Giấy làm chứng về việc tử` chưa có mẫu trích yếu và tác giả
- **Nguồn phát hiện:** `Long Hưng PB/input-new` — `257.pdf` tr.3–19, 23, 24; `259.pdf`.
- **Tình huống thực tế:** Tập khai tử lưu `Giấy làm chứng về việc tử` thay cho tờ khai; giấy do người làm chứng viết, UBND xã xác nhận ở cuối, có giấy chưa xác nhận.
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ bị ghi nhầm thành `Về việc đăng ký khai tử ...` hoặc lấy tên người làm chứng làm tác giả.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – trích yếu khai tử):**
  > `Giấy làm chứng về việc tử của <ông/bà Họ và tên người chết>` (VD `Giấy làm chứng về việc tử của bà Nguyễn Thị Bích`). Tác giả ghi UBND xã xác nhận; phần xác nhận để trống thì để trống cột `E` và ghi chú.

### [ ] GP-037 | Ghi lẫn `13` và `13/2015` (hoặc `64/01` và `65`) trong cùng một tập làm báo nhảy số oan
- **Nguồn phát hiện:** `Long Hưng PB/input-new` — `273.pdf`, `274.pdf`, `283.pdf`, `284.pdf`, `285.pdf`, `287.pdf`, `288.pdf`; các file đã xuất trước `201`, `257`, `259`, `271`, `272`, `278`, `280`, `281` cũng có ô bị ảnh hưởng. `Hố Nai 3/input-new` — `76-373`, `76-374`, `76-375`, `76-376`, `79-387`–`79-390`, `91-432`, `91-433` (lẫn `/16` và `/2016`, `/17` và `/2017`; vừa báo oan `258 -> 260`, vừa sót `692 -> 695`).
- **Tình huống thực tế:** Cùng một sổ nhưng tờ ghi `12`, tờ sau ghi `13/2015`. `tools/build_excel_from_json.py` tách thành hai dãy theo phần đuôi nên ghi `nhảy số (7 -> 13)` dù số liền trước là `12`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Tô đỏ và ghi chú sai ở cột `B`; đồng thời bỏ sót chỗ nhảy số thật giữa hai kiểu ghi.
- **Đề xuất nội dung thêm vào `guide.md` & công cụ:**
  > Với hồ sơ hộ tịch, đuôi `/01` hoặc `/<năm>` không tạo dãy số riêng: `12` → `13/2015` là liên tục, `12` → `15/2015` là nhảy số.

### [ ] GP-038 | Tờ khai kết hôn mẫu 2016 trở đi ghi `Bên nữ` trước `Bên nam`
- **Nguồn phát hiện:** `Long Hưng PB/input-new` — `285.pdf`–`289.pdf`.
- **Tình huống thực tế:** Mẫu cũ ghi cột `Bên nam` trước, mẫu mới ghi `Bên nữ` trước.
- **Vấn đề / Rủi ro nếu chưa có rule:** Đọc theo thứ tự cột sẽ đảo chồng và vợ trong trích yếu.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – trích yếu kết hôn):**
  > Luôn đọc tiêu đề cột rồi mới ghép tên: chồng (`Bên nam`) trước, vợ (`Bên nữ`) sau, bất kể thứ tự cột trên giấy.

### [ ] GP-039 | `Tờ khai đăng ký việc thay đổi, cải chính, bổ sung hộ tịch` chưa có quy tắc `Số` và trích yếu
- **Nguồn phát hiện:** `Long Hưng PB/input-new` — `237.pdf`–`243.pdf`.
- **Tình huống thực tế:** Tờ khai không có ô `Số`; một số tờ có số thứ tự ghi tay ở góc trên phải (VD `06`, `05`), số còn lại để trống.
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ nhầm số thứ tự với `Tờ số`, hoặc mỗi file ghi trích yếu một kiểu.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 2 và trích yếu):**
  > Lấy số thứ tự ghi tay (nếu có) làm `Số, ký hiệu`, không có thì để trống và ghi chú. Trích yếu: `<Tên tờ khai in trên giấy> cho <Họ và tên người được cải chính>`.

### [ ] GP-040 | `Giấy khai đăng ký kết hôn` (`Mẫu TP/HT 5`, 1983–1992) có số viết tay ở góc, trống một bên hoặc trống `Kính gửi`
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `137-626`–`137-630`.
- **Tình huống thực tế:** Phần lớn tờ khai không có số; một số tờ ghi tay ở góc `248/08 03/01/91` hoặc `72/11-92`. Có tờ chỉ khai bên nam hoặc bên nữ, có tờ trống `Kính gửi`, có tờ gửi UBND nơi khác.
- **Vấn đề / Rủi ro nếu chưa có rule:** Bỏ sót số ở góc, đoán tên bên còn thiếu, hoặc tự điền UBND xã Hố Nai 3 cho mọi dòng.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – trích yếu kết hôn):**
  > Số ở góc (`248/08`, `72/11-92`) → `Số, ký hiệu`; nếu kèm ngày thì lấy ngày đó và ghi chú ngày ký tờ khai. Trống một bên → `Về việc đăng ký kết hôn cho <Họ và tên người có khai>` + ghi chú bên bỏ trống. Tác giả theo đúng cơ quan ở `Kính gửi`; trống thì để trống cột `E` + ghi chú.

### [ ] GP-041 | `Bản tường trình về việc đăng ký kết hôn` đứng thay tờ khai trong tập `Tờ khai đăng ký kết hôn`
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `147-671.pdf` trang 28.
- **Tình huống thực tế:** Một hồ sơ trong tập không có tờ khai ở đầu mà là bản tường trình đánh máy của hai vợ chồng, vẫn có số ở góc (`87/2004`) và `Tờ số` riêng.
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ ghi nhầm thành tờ khai hoặc bỏ sót dòng.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – trích yếu kết hôn):**
  > Giữ tên loại trên giấy: `Bản tường trình về việc đăng ký kết hôn giữa <Họ và tên chồng> và <Họ và tên vợ>`; `Số`, `Tờ số`, tác giả lấy như tờ khai.

### [ ] GP-042 | `Giấy xác nhận tình trạng hôn nhân` / `Tờ khai cấp giấy xác nhận...` đứng thay tờ khai trong tập `Tờ khai đăng ký kết hôn`
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `158-717.pdf` trang 11, `164-741.pdf` trang 9, `164-743.pdf` trang 17.
- **Tình huống thực tế:** Tờ đầu của một số hồ sơ là giấy xác nhận do UBND cấp (có số riêng như `199/UBND-XN`, đôi khi kèm số ghi tay ở góc phải) hoặc tờ khai xin cấp giấy đó, không phải tờ khai kết hôn.
- **Vấn đề / Rủi ro nếu chưa có rule:** Các file cũ đang ghi mỗi nơi một kiểu (`cho` / `của`; lấy số in hoặc số ghi tay).
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – trích yếu kết hôn):**
  > Trích yếu: `Giấy xác nhận tình trạng hôn nhân cho <Họ và tên>` hoặc `Tờ khai cấp giấy xác nhận tình trạng hôn nhân cho <Họ và tên>`. `Số, ký hiệu` lấy số in trên giấy; số ghi tay ở góc phải đưa vào `Ghi chú`. Tác giả là UBND cấp giấy.

### [ ] GP-043 | Một tập ghi lẫn đuôi năm `/13` và `/2013`, hoặc số thiếu chữ số đầu
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `168-760.pdf` trang 12, 20, 29; `168-763.pdf` trang 26; `168-761.pdf` trang 27–30.
- **Tình huống thực tế:** Cùng một dãy số nhưng có tờ ghi `62/2013`, có tờ ghi `63/13`; bốn tờ liền nhau ghi `28/2013`–`31/2013` giữa `127/2013` và `132/2013`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Công cụ tách dãy theo đuôi năm nên tô đỏ nhầm là nhảy số; người làm có thể tự thêm số `1` đầu thành `128/2013`.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 2):**
  > Ghi đúng số trên giấy, không tự thêm chữ số đầu; nghi thiếu thì ghi chú `có thể thiếu số 1 đầu (128)`. Khi kiểm tra thứ tự, coi `/13` và `/2013` là cùng một dãy.

### [ ] GP-044 | Tờ khai kết hôn trống `Kính gửi` nhưng mục `Đề nghị ... đăng ký` có ghi tên UBND
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `168-764.pdf` trang 17, 19, 25, 51; `169-765.pdf` trang 10; `169-766.pdf` trang 20, 37.
- **Tình huống thực tế:** `Kính gửi` bỏ trống hoặc chỉ ghi `UBND xã`, nhưng dòng `Đề nghị` ở dưới ghi rõ `UBND xã Hố Nai 3`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Người để trống tác giả, người lấy theo `Đề nghị`, các file không thống nhất.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – tác giả văn bản):**
  > Trống `Kính gửi` thì lấy cơ quan ở mục `Đề nghị ... đăng ký` và ghi chú `Kính gửi để trống, tác giả lấy theo mục Đề nghị`; cả hai mục đều trống hoặc không có địa danh thì để trống cột `E` + ghi chú.

### [x] GP-045 | `Giấy chứng nhận kết hôn (Bản sao)` trống `Ngày, tháng, năm đăng ký` hoặc ngày đăng ký khác ngày ký bản sao *(Đã cập nhật vào `guide.md`)*
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `171-773.pdf` trang 1, 4, 6; `171-774.pdf` trang 2, 6.
- **Tình huống thực tế:** Bản sao có hai ngày: `Ngày, tháng, năm đăng ký` và ngày ký `Sao từ Sổ đăng ký kết hôn`. Có tờ trống ngày đăng ký, có tờ trống ngày sao, có tờ hai ngày lệch nhau (07/09/2015 và 10/09/2015).
- **Vấn đề / Rủi ro nếu chưa có rule:** Người lấy ngày đăng ký, người lấy ngày sao, hoặc để trống dù trên giấy vẫn có ngày.
- **Đã cập nhật vào `guide.md` (Phần 1 – Mục 2):**
  > Ưu tiên `Ngày, tháng, năm đăng ký`; nếu trống thì lấy ngày ký bản sao và ghi chú `Ngày đăng ký để trống, lấy ngày ký bản sao`; nếu hai ngày khác nhau thì lấy ngày đăng ký và ghi chú ngày ký bản sao.

### [x] GP-046 | Tập `Trích lục khai tử` lẫn đuôi `/TLKT`, `/TLKT-BS`, `/2022/TLKT` làm báo nhảy số oan *(Đã cập nhật vào `guide.md`)*
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `195-905.pdf` trang 4-6, 10-19, 30-32.
- **Tình huống thực tế:** Số chạy liên tục 01-36 nhưng bản sao ghi `05/TLKT-BS`, bản chính ghi `06/TLKT`, vài tờ ghi `31/2022/TLKT`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Công cụ tách dãy theo đuôi nên tô đỏ nhầm 9 ô `Số, ký hiệu` (VD `4 -> 6`) dù không thiếu số nào (cùng loại lỗi với GP-027, GP-037, GP-043).
- **Đã cập nhật vào `guide.md` (Phần 1 – Mục 1):**
  > Trong tập trích lục khai tử, các đuôi `/TLKT`, `/TLKT-BS`, `/<năm>/TLKT` thuộc cùng một dãy số; giữ nguyên ký hiệu như trên giấy và chỉ báo nhảy số khi phần số thực sự bị ngắt.

### [ ] GP-047 | Một cụm văn bản bị scan chen sai chỗ làm đỏ hàng loạt ô `Tờ số`
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `196-910.pdf` trang 22-24.
- **Tình huống thực tế:** Ba văn bản số 35, 33, 34 (tờ 182-197) nằm chen giữa số 22 (tờ 107) và số 23 (tờ 111); các trang sau vẫn chạy đúng thứ tự.
- **Vấn đề / Rủi ro nếu chưa có rule:** Công cụ so với tờ lớn nhất đã gặp nên tô đỏ cả 10 dòng phía sau dù tờ số ở đó liên tục; khoảng tờ ngay trước cụm chen cũng dễ bị kéo sai (`107-191`).
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – tờ số):**
  > Khi một cụm văn bản bị scan chen sai chỗ, giữ dòng theo thứ tự trang PDF, tính khoảng tờ theo chuỗi số thật (VD `107-110`, không phải `107-191`), ghi chú vị trí trang bị chen và chỉ tô đỏ cụm chen cùng dòng ngay sau cụm.

### [ ] GP-048 | Bản sao `Trích lục khai tử` dùng số cấp bản sao riêng, khác số đăng ký khai tử
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `196-913.pdf` trang 21-38; `197-914.pdf` trang 4, 24, 38.
- **Tình huống thực tế:** Tờ bản sao in số `36/TLKT-BS` ở đầu trang nhưng trong thân ghi `Số: 04 ngày 10 tháng 01 năm 2024` là số đăng ký khai tử.
- **Vấn đề / Rủi ro nếu chưa có rule:** Số bản sao nhảy cách quãng (124, 157, 162 ... 559) nên bị tô đỏ hàng loạt; người lấy số đầu trang, người lấy số đăng ký trong thân. Khác GP-046 (ở đó các đuôi chung một dãy số).
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – số, ký hiệu hộ tịch):**
  > Lấy số in ở đầu trang bản sao (VD `36/TLKT-BS`), ghi chú `Bản sao trích lục dùng số cấp bản sao riêng, không theo số đăng ký khai tử`, và không báo nhảy số giữa các bản sao này.

### [x] GP-049 | Cùng một dãy số nhưng ký hiệu gõ lẫn dấu chấm và dấu gạch (`BC.UBX` / `BC-UBX`) làm báo nhảy số sai *(Đã cập nhật vào `guide.md`)*
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `2-15.pdf`, `2-17.pdf`, `2-18.pdf`, `2-19.pdf`.
- **Tình huống thực tế:** Văn bản năm 2002 ghi lẫn `01/BC.UBX`, `02/BC-UBX`, `03/BC.UBX`, `66/TT.2002` nhưng số chạy chung một dãy.
- **Vấn đề / Rủi ro nếu chưa có rule:** `build_excel_from_json.py` tách dãy theo đuôi nên tô đỏ nhầm (VD `1 -> 3`, `2 -> 16`) và bỏ sót chỗ nhảy thật (VD `2 -> 7`, `44 -> 52`). Cùng nhóm lỗi với GP-046.
- **Đã cập nhật vào `guide.md` (Phần 1 – Mục 1):**
  > Giữ nguyên dấu chấm/gạch như trên giấy, nhưng khi xét liên tục và trùng số thì coi `BC.UBX`, `BC-UBX`, `BC/UBX` là cùng một dãy.

### [ ] GP-050 | Văn bản của cơ quan khác xen trong tập, có số trùng với dãy số của xã
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `3-39.pdf` trang 9, 11, 13, 15.
- **Tình huống thực tế:** Tập Quyết định năm 2006 của UBND xã có 4 quyết định của UBND huyện Trảng Bom số `09`-`12/QĐ-UBND`, trùng số và ký hiệu với `09`-`12/QĐ-UBND` của xã.
- **Vấn đề / Rủi ro nếu chưa có rule:** `build_excel_from_json.py` không xét tác giả nên báo trùng số và đi lùi ở 8 dòng dù đây là hai dãy số của hai cơ quan.
- **Đề xuất nội dung thêm vào `guide.md` (Phần 1 – Mục 1):**
  > Chỉ xét trùng số và thứ tự số giữa các văn bản cùng tác giả. Văn bản của cơ quan khác xen trong tập giữ nguyên số, không tô đỏ, ghi chú `Văn bản của <cơ quan> xen trong tập, đánh số theo dãy riêng`.

### [ ] GP-051 | File PDF bị cụt dữ liệu ảnh ở các trang cuối
- **Nguồn phát hiện:** `Hố Nai 3/input-new` — `5-54.pdf` trang 87-101.
- **Tình huống thực tế:** PDF vẫn đủ 101 trang nhưng 15 trang cuối chỉ còn ảnh khoảng 3 KB, hiện vùng xám; `fast_pdf_prep.py` dừng với lỗi `image file is truncated`.
- **Vấn đề / Rủi ro nếu chưa có rule:** Dễ tưởng là trang trắng rồi bỏ qua, làm hụt mục lục mà không ai biết.
- **Đề xuất nội dung thêm vào `guide.md`:**
  > Trang mất dữ liệu ảnh không phải trang trắng: vẫn xuất phần đọc được, ghi khoảng trang hỏng vào `Ghi chú` dòng cuối và `BAO-CAO-RA-SOAT.md` (mức `Cao`), yêu cầu scan hoặc chép lại PDF rồi bổ sung; không tạo dòng đoán.
