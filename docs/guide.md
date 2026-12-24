# HƯỚNG DẪN ĐỌC PDF SCAN, ĐỐI CHIẾU OCR & TRÍCH XUẤT MỤC LỤC HỒ SƠ

Đọc file PDF scan và trích xuất chính xác các trường thông tin sau (kết hợp chỉ mục OCR tiếng Việt và kiểm tra trực quan trên ảnh gốc để đạt độ chính xác cao nhất):

---

### PHẦN 1. QUY TẮC TRÍCH XUẤT TỪNG TRƯỜNG NGHIỆP VỤ

#### 1. Số, ký hiệu văn bản (Cột `B`)
+ Thường nằm ở góc trên bên trái của trang đầu văn bản, ví dụ: `37840/QĐ-BCĐ` hoặc chỉ có số: `37840`.
+ **Trường hợp văn bản không có hoặc bị khuyết số, ký hiệu** (ví dụ: Sổ đăng ký văn bản, tờ khai, danh sách, biểu, bảng thống kê, biên bản, giấy chứng sinh, văn bản để trống mục số hoặc chỉ ghi khuyết `Số:   /QĐ-UBND`...):
  - **Ngoại lệ bắt buộc cho Danh sách / Bảng kê / Thống kê / Phụ lục đính kèm có ghi rõ văn bản mẹ:** Nếu đầu bảng/danh sách ghi rõ `(Kèm theo <Loại VB> số: <Số/Ký hiệu> ngày <...>)` (ví dụ: `(Kèm theo Kế hoạch số: 18/KH-UBND ngày 23 tháng 02 năm 2023)` hoặc `(Bảng kê số 01 kèm theo Kế hoạch số 61/KH-UBND ngày 1/8/2023)`), **lấy đúng `Số, ký hiệu` và `Ngày tháng` của văn bản chính ghi trong cụm `Kèm theo...`** điền vào cột `B` và cột `C` của dòng danh sách/bảng kê đó (không để trống; đây là kế thừa hợp lệ của phụ lục kèm theo nên **không** tính là lỗi trùng số và **không** tô đỏ).
  - Nếu là văn bản/danh sách/sổ/biểu độc lập **không** dẫn chiếu kèm theo số, ký hiệu văn bản chính: **bắt buộc để trống** ô `Số, ký hiệu văn bản` (`None` / `""`), tuyệt đối **không** điền dấu gạch ngang (`-`), số giả định hay chữ `"Không số"`; nếu khuyết một phần (ví dụ chỉ in sẵn `/QĐ-UBND` mà trống số) thì giữ phần có trên giấy hoặc để trống đúng thực tế — đồng thời **tô nền màu ĐỎ (`#FF0000`) trực tiếp vào đúng ô cột `B` đó** và **ghi rõ lý do vào cột `Ghi chú` (`G`)**.
+ **Kiểm tra chống sai sót OCR & Quy tắc tô màu trực tiếp tại ô cột `B` (`Số, ký hiệu văn bản`):**
  - Số văn bản thường là **chữ viết tay điền vào chỗ trống** trên phôi in sẵn (ví dụ `Số: 12 /QĐ-UBND`), OCR rất dễ bỏ sót số viết tay hoặc đọc nhầm dấu `/` thành `1`, `7`, `I` hoặc nhầm các cặp số `0 ↔ 6 ↔ 8 ↔ 9`, `1 ↔ 4 ↔ 7`, `3 ↔ 5 ↔ 8`. Bắt buộc nhìn trực tiếp ảnh `montage-*.jpg` (và ảnh zoom khi cần) để xác nhận từng chữ số và dấu gạch chéo `/`, gạch nối `-`.
  - **Hậu tố chữ cái viết tay kiểu số mũ & số sửa đè:** Khi số hiệu có chữ cái viết tay nhỏ/số mũ ở phía trên bên phải (ví dụ `222^A/QĐ-UBND`, `184^A/BC-UBND`), bắt buộc soi ảnh zoom và giữ nguyên thành chuỗi liền không dấu mũ (`222A/QĐ-UBND`, `184A/BC-UBND`), không bỏ qua và không đánh dấu nhầm là trùng số. Nếu số có vết sửa đè rõ ràng (ví dụ `206` viết đè rõ lên `205`), lấy số sau khi sửa và **không cần ghi vào `Ghi chú`** (chỉ để trống và ghi chú khi viết đè/tẩy xóa mờ không đọc chắc chắn 100%).
  - **Ký hiệu gõ lẫn dấu chấm, dấu gạch ngang, dấu gạch chéo trong cùng một dãy số:** Giữ nguyên dấu chấm/gạch như trên mặt giấy (ví dụ `01/BC.UBX`, `02/BC-UBX`, `03/BC.UBX`), nhưng khi xét liên tục và trùng số thì coi các ký hiệu chỉ khác dấu phân cách `.`, `-`, `/` (như `BC.UBX`, `BC-UBX`, `BC/UBX`) là **cùng một dãy số** để không báo nhảy số sai và không bỏ sót trùng/nhảy số thật.
  - **Tập `Trích lục khai tử` lẫn đuôi ký hiệu (`/TLKT`, `/TLKT-BS`, `/<năm>/TLKT`):** Giữ nguyên đúng ký hiệu ghi trên mặt giấy (ví dụ `05/TLKT-BS`, `06/TLKT`, `31/2022/TLKT`), nhưng khi xét liên tục và trùng số thì coi các đuôi `/TLKT`, `/TLKT-BS`, `/<năm>/TLKT` thuộc **cùng một dãy số**, chỉ báo nhảy số/tô đỏ khi phần số thực sự bị ngắt.
  - **Thể hiện trạng thái lỗi/nghi vấn bằng màu nền trực tiếp tại đúng ô `B<dòng>`:**
    - **Tô nền màu ĐỎ (`#FF0000` / `FFFF0000`) tại ô `B<dòng>` kèm ghi rõ lý do vào cột `Ghi chú` (`G`)** (nối bằng `; ` nếu có nhiều ý) khi:
      1. **Trùng `Số, ký hiệu`:** Có từ 2 văn bản độc lập trở lên trong hồ sơ mang cùng phần số + hậu tố phụ (`01` và `1`, `26` và `26`, `5a` và `5a`; không tính trùng giữa số chính và số phụ như `5` với `5a` hay `38` với `38/1`) → tô đỏ tất cả các ô `B` bị trùng và ghi note `Trùng Số, ký hiệu (...)` vào cột `G` (trừ dòng Bảng kê/Danh sách/Phụ lục có cụm `Kèm theo...` văn bản mẹ).
      2. **`Số, ký hiệu` không liên tục / đi lùi / sai:** Số văn bản đứng sau không liên tiếp với số ngay trước (`n != prev + 1`, bao gồm cả đi lùi `n <= prev` do xếp nhầm và nhảy số tiến như `381` → `385`; ngoại trừ số phụ liền kề ngay sau số gốc như `5` → `5a`, `38` → `38/1`, `438a` → `438b`), hoặc sai quy cách trên bản gốc → giữ đúng chuỗi đọc được trên mặt giấy, **tô đỏ trực tiếp ô `B` đứng sau chỗ đứt quãng/nhảy số** (ví dụ `381` giữ trắng, tô đỏ `385`) và **ghi note rõ vào cột `Ghi chú` (`G`)** (ví dụ `Số, ký hiệu không liên tục/nhảy số (381 -> 385)` hoặc `Số, ký hiệu đi lùi/không theo thứ tự (...)`).
      3. **`Số, ký hiệu` bị khuyết:** Văn bản không có số, ký hiệu (ô `B` để trống, kể cả `Sổ đăng ký văn bản đi`) hoặc bị bỏ trống/rách mất phần chữ số hay phần ký hiệu → tô đỏ ô `B` và ghi note vào cột `G` (`Khuyết Số, ký hiệu` hoặc `Số, ký hiệu bị khuyết/sai quy cách (...)`).
    - **Trường hợp `Số, ký hiệu` mờ / không rõ (tuyệt đối không đoán, không tô màu vàng):**
      - Nếu số, ký hiệu quá mờ, nhòe mực, viết tay không rõ nét, bị cắt mép, bị con dấu đỏ/vết bẩn đè lên hoặc có vết tẩy xóa/viết đè không thể đọc chắc chắn 100% sau khi đã phóng to → **tuyệt đối không được đoán**, **để trống ô `B`** (hoặc để trống đúng phần không đọc được) và **bắt buộc ghi chú rõ vào cột `Ghi chú` (`G`)** (ví dụ: `Số, ký hiệu không rõ/mờ cần tự rà soát lại PDF`) để người dùng tự rà soát và điền lại *(ô `B` để trống/khuyết vẫn tô ĐỎ theo quy tắc khuyết số ký hiệu ở trên)*.

#### 2. Ngày tháng văn bản (Cột `C`)
+ Thường nằm ngay sau phần Quốc hiệu – Tiêu ngữ phía trên bên phải, hoặc nằm ở **dưới cùng bên phải ngay trước phần chữ ký / con dấu** (Định dạng chuỗi Text `@`: **`dd/mm/yyyy`**, hoặc `mm/yyyy`, `yyyy` khi khuyết).
+ **Quy tắc riêng cho Giấy khai sinh và các giấy đăng ký hộ tịch:**
  - Bắt buộc lấy **ngày đăng ký** ghi gần phần chữ ký của người ký / cán bộ hộ tịch (thường nằm ở cuối trang), **tuyệt đối không nhầm** với ngày tháng năm sinh trong phần nội dung hoặc năm in sẵn ở số quyển.
  - Phải kiểm tra đủ cả **ngày, tháng và năm** trên chính tờ văn bản đó (xuất ảnh trang đầy đủ `--pages` nếu ảnh crop đầu trang không thấy phần ngày đăng ký ở cuối trang).
  - **Với `Giấy chứng nhận kết hôn (Bản sao)` (có cả `Ngày, tháng, năm đăng ký` và ngày ký bản sao):** Ưu tiên lấy `Ngày, tháng, năm đăng ký`; nếu để trống ngày đăng ký thì lấy ngày ký bản sao và ghi chú `Ngày đăng ký để trống, lấy ngày ký bản sao`; nếu hai ngày khác nhau thì lấy ngày đăng ký và ghi chú thêm ngày ký bản sao.
+ **Quy tắc đọc ngày viết tay nhỏ, mờ hoặc bị che khuất:**
  - Khi ngày tháng viết tay nhỏ, nét mảnh hoặc bị nét in sẵn, dấu chấm dòng (`...`), chữ ký hay **con dấu đỏ** đè lên, OCR gần như chắc chắn đọc sai hoặc bỏ sót → **phải phóng to vùng ngày trên ảnh gốc trang đầy đủ**, soi riêng từng chữ số.
  - So sánh nét chữ số của người ghi với các ngày đã đọc rõ trong cùng tập hồ sơ (và các bản do người dùng đã hiệu đính nếu có); chú ý các nét móc/nét ngang mảnh dễ bị sót (như nét ngang chữ `7`, bụng chữ `5`, vòng khép chữ `6`/`0`/`8`, số `1` đứng sát chữ *ngày*/*tháng*).
  - **Tuyệt đối không tự suy đoán ngày** chỉ dựa vào thứ tự hồ sơ, số văn bản liền kề hay ngày của văn bản ở trang bên cạnh.
+ **Quy tắc đồng nhất 1 năm / 1 hồ sơ & tô màu ĐỎ tại cột `C`:**
  - Trong cùng 1 hồ sơ (1 file PDF / 1 tab Google Sheet), toàn bộ văn bản chỉ thuộc **1 năm duy nhất** (khớp với `Năm: <yyyy>` ở đầu bảng / năm chủ đạo của hồ sơ).
  - **Tô nền màu ĐỎ (`#FF0000` / `FFFF0000`) trực tiếp tại ô `C<dòng>` kèm ghi rõ lý do vào cột `Ghi chú` (`G`)** khi:
    1. **Lệch năm:** Năm của văn bản khác với năm của hồ sơ/tab sheet (ví dụ hồ sơ năm `2017` nhưng văn bản ghi `08/02/2016`) → ghi note `Ngày tháng lệch năm hồ sơ (...)`.
    2. **Trống / Khuyết năm / Sai định dạng:** Ô `C` để trống hoàn toàn hoặc thiếu/sai định dạng 4 chữ số năm (ví dụ `13/11/201`) hoặc ngày không hợp lệ → ghi note vào cột `G`. *(Nếu ô chỉ khuyết phần ngày dạng `mm/yyyy` hoặc mờ ngày nhưng đúng năm của hồ sơ thì không tô màu, chỉ ghi rõ lý do vào cột `Ghi chú` để đối chiếu lại PDF).*
+ **Quy tắc ghi nhận khi thiếu/khó đọc phần ngày/tháng (cùng năm):**
  - Ưu tiên điền đầy đủ **`dd/mm/yyyy`** (có số `0` ở đầu cho ngày/tháng `< 10`, ví dụ `05/03/2020`) khi đã xác định được.
  - Chỉ dùng `mm/yyyy`, `yyyy` hoặc để trống `""` khi thực sự không thể xác định được phần còn lại trên ảnh gốc, **không tô màu vàng**, và **BẮT BUỘC ghi rõ lý do trong cột `Ghi chú`** để đối chiếu lại PDF (các trường hợp lệch năm/trống năm/sai định dạng vừa tô ĐỎ trực tiếp ở ô `C` vừa ghi rõ lý do ở cột `G`).
  - Sau khi người dùng sửa lại ngày, phải đối chiếu lại ảnh gốc và sửa/bỏ riêng phần ghi chú "khó đọc" không còn phù hợp, đồng thời giữ nguyên các ghi chú nghiệp vụ khác có căn cứ.

#### 3. Tên loại và trích yếu nội dung văn bản (Cột `D`)
Tiêu đề/trích yếu thường nằm chính giữa ngay dưới Quốc hiệu – Tiêu ngữ hoặc nằm phía trên bên trái ngay dưới `Số, ký hiệu văn bản`. Chia làm **2 nhóm quy tắc chuẩn hóa**:

+ **Quy tắc chung chuẩn hóa tên người (Áp dụng cho TOÀN BỘ giấy tờ — cả Hộ tịch lẫn Hành chính):**
  - Mọi **Họ và tên cá nhân** trong trích yếu (cột `D`) bắt buộc chuẩn hóa sang dạng **viết hoa chữ cái đầu mỗi tiếng (Title Case)**, **KHÔNG** giữ nguyên chữ IN HOA toàn bộ theo phôi hoặc văn bản gốc.
  - *Ví dụ:* `BÙI NGUYỄN MINH HUY` → **`Bùi Nguyễn Minh Huy`** *(ví dụ: `Về việc đăng ký khai sinh cho Bùi Nguyễn Minh Huy`, `Quyết định về việc khen thưởng cho ông Nguyễn Văn A`; không ghi `Về việc đăng ký khai sinh cho BÙI NGUYỄN MINH HUY`)*.

+ **Nhóm A – Hồ sơ TƯ PHÁP – HỘ TỊCH & GIẤY CHỨNG SINH:**
  - **Tuyệt đối KHÔNG thêm tiền tố tên loại giấy tờ kèm dấu hai chấm (`:`) ở đầu trích yếu** đối với hồ sơ hộ tịch (không ghi `Giấy khai sinh:`, `Giấy khai tử:`, `Giấy chứng nhận kết hôn:`, `Trích lục bổ sung hộ tịch:`, `Tờ khai cấp bản sao trích lục hộ tịch:`...).
    - *Ví dụ:* Không ghi `Giấy khai sinh: Về việc đăng ký khai sinh cho Nguyễn Đức Hoàng Ân` → **Chỉ ghi:** **`Về việc đăng ký khai sinh cho Nguyễn Đức Hoàng Ân`** *(không dùng tiền tố `Giấy khai sinh:` và không thêm chữ `giấy` cho mọi trường hợp khai sinh)*.
  - **Riêng các văn bản là `Quyết định` hoặc `Tờ khai` khác trong hồ sơ hộ tịch** (như `Quyết định thay đổi, cải chính hộ tịch...`, `Quyết định về việc công nhận...`, `Tờ khai đăng ký việc cải chính...`): **vẫn giữ nguyên tên loại văn bản đầy đủ** (`Quyết định ...`, `Tờ khai ...`), **không** rút gọn bỏ tiền tố thành `Về việc ...` — **ngoại trừ `Tờ khai đăng ký khai sinh` / `Tờ khai đăng ký lại khai sinh` / `Tờ khai đăng ký quá hạn khai sinh` và `Tờ khai đăng ký kết hôn` bắt buộc chuẩn hóa thành `Về việc đăng ký ...`** theo mục Khai sinh & Kết hôn bên dưới.
  - **Áp dụng đúng mẫu câu chuẩn theo từng loại hồ sơ hộ tịch:**
    - **Khai sinh:**
      - Đăng ký khai sinh thường *(áp dụng cho cả `Giấy khai sinh` lẫn `Tờ khai đăng ký khai sinh`)*: `Về việc đăng ký khai sinh cho <Họ và tên>` *(không giữ tiền tố `Tờ khai` và không thêm chữ `giấy`)*
      - Đăng ký lại *(khi có `Đăng ký lại`, kể cả `Giấy khai sinh` lẫn `Tờ khai đăng ký lại khai sinh`)*: `Về việc đăng ký lại khai sinh cho <Họ và tên>` *(không thêm chữ `giấy`)*
      - Quá hạn *(khi có `Quá hạn` / `Trễ hạn`, kể cả `Giấy khai sinh` lẫn `Tờ khai đăng ký [quá hạn] khai sinh`)*: `Về việc đăng ký quá hạn khai sinh cho <Họ và tên>` *(không thêm chữ `giấy`)*
      - Trích lục: `Về việc trích lục khai sinh cho <Họ và tên>`
    - **Khai tử (Báo tử):**
      - `Về việc đăng ký khai tử cho <Họ và tên>`
      - `Về việc trích lục khai tử cho <Họ và tên>`
      - Với **`Giấy chứng tử`** *(kể cả `Giấy chứng tử (Bản chính)` / `(Bản sao)` hoặc `Giấy chứng tử của <Họ và tên>`)*: chuẩn hóa thành **`Về việc trích lục khai tử cho <Họ và tên>`**, **không quan tâm tới bản chính hay bản sao** *(không thêm `(Bản chính)`/`(Bản sao)` hay tiền tố `Giấy chứng tử` vào trích yếu; ví dụ: `Giấy chứng tử của Lê Văn Chánh` → **`Về việc trích lục khai tử cho Lê Văn Chánh`**)*.
    - **Kết hôn:**
      - `Về việc đăng ký kết hôn giữa <Họ và tên chồng> và <Họ và tên vợ>` *(áp dụng cho cả `Giấy chứng nhận kết hôn` lẫn `Tờ khai đăng ký kết hôn`: luôn chuyển `Tờ khai đăng ký kết hôn ...` → `Về việc đăng ký kết hôn ...`, không giữ tiền tố `Tờ khai`)*
      - `Về việc trích lục kết hôn giữa <Họ và tên chồng> và <Họ và tên vợ>`
    - **Thay đổi, cải chính, bổ sung hộ tịch:**
      - Giữ nguyên tên loại văn bản đầy đủ: `Quyết định về việc thay đổi, cải chính, bổ sung hộ tịch cho <Họ và tên>` *(hoặc ghi đúng tiêu đề đầy đủ trên văn bản gốc như `Quyết định thay đổi, cải chính hộ tịch cho <Họ và tên>`, `Tờ khai đăng ký việc cải chính...`)*
    - **Nhận cha, mẹ, con:** *(Bắt buộc đọc `Xét đề nghị...` và `Điều 1` để ghi rõ ai nhận ai làm con, hoặc ai nhận ai làm cha/mẹ — tránh chỉ ghi tên một người gây thiếu nghĩa)*
      - **Cha/mẹ nhận con:** `Về việc đăng ký nhận cha, mẹ, con cho <ông/bà Họ và tên cha/mẹ> nhận <Họ và tên con> làm con` *(ví dụ: `Về việc đăng ký nhận cha, mẹ, con cho ông Nguyễn Văn Dũng nhận Nguyễn Trần Minh Sang làm con`)*
      - **Con nhận cha/mẹ:** `Về việc đăng ký nhận cha, mẹ, con cho <ông/bà Họ và tên con> nhận <ông/bà Họ và tên cha/mẹ> làm cha/mẹ` *(ví dụ: `Về việc đăng ký nhận cha, mẹ, con cho bà Nguyễn Thị Loan nhận ông Nguyễn Văn Tính làm cha`)*
    - **Giám hộ:** *(Bắt buộc đọc `Điều 1` để ghi rõ ai giám hộ cho ai — người giám hộ trong bảng `ÔNG`/`BÀ` và người được giám hộ bên dưới, tránh chỉ ghi tên một người)*
      - **1 người giám hộ:** `Về việc đăng ký giám hộ cho <ông/bà Họ và tên người giám hộ> giám hộ cho <Họ và tên người được giám hộ>` *(ví dụ: `Về việc đăng ký giám hộ cho bà Hoàng Thị Mong giám hộ cho Lê Hoàng`)*
      - **2 người giám hộ:** `Về việc đăng ký giám hộ cho <ông Họ và tên> và <bà Họ và tên> giám hộ cho <Họ và tên người được giám hộ>` *(ví dụ: `Về việc đăng ký giám hộ cho ông Trần Quốc Bảo và bà Võ Thị Nga giám hộ cho Trần Quốc Oai`)*
    - **Hộ tịch khác (Cấp bản sao trích lục hộ tịch / Tờ khai đăng ký khác):**
      - `Về việc cấp bản sao trích lục hộ tịch cho <Họ và tên>`
      - Các hồ sơ tờ khai, đăng ký khác: `Về việc đăng ký ... cho <Họ và tên>`
  - **Quy tắc riêng đối với Giấy chứng sinh:**
    - Giấy chứng sinh thường chưa có tên chính thức của con, vì vậy đưa tên phụ huynh vào trích yếu theo đúng mẫu: **`Giấy chứng sinh cho con ông/bà <Họ và tên>`** (ghi `bà` hoặc `ông` đúng theo thông tin cha/mẹ ghi trên giấy).
    - Trường hợp trên giấy chứng sinh **có ghi tên dự định đặt của con** thì ghi: **`Giấy chứng sinh của <Họ và tên con>`**.

+ **Nhóm B – Văn bản HÀNH CHÍNH, ĐẢNG, ĐOÀN THỂ:**
  - **Bắt buộc có Tên loại văn bản đứng đầu trích yếu** (ví dụ: `Quyết định về việc...`, `Công văn về việc...`, `Thông báo về việc...`, `Kế hoạch về việc...`, `Báo cáo về việc...`, `Tờ trình về việc...`, `Giấy mời về việc...`), viết hoa chữ cái đầu câu.
  - **Đối chiếu cột `Số, ký hiệu văn bản` kết hợp tiêu đề in hoa trên văn bản để xác định đúng Tên loại văn bản:**
    - `QĐ` → **Quyết định** *(hoặc **Quy định** nếu tiêu đề văn bản ghi `QUY ĐỊNH`)* | `QyĐ` → **Quy định**
    - `KH` → **Kế hoạch** | `BC` → **Báo cáo** | `TB` → **Thông báo**
    - `TTr` → **Tờ trình** | `TT` → **Thông tư** *(hoặc **Tờ trình** — đối chiếu tiêu đề in hoa trên văn bản)*
    - `NQ` → **Nghị quyết** | `CT` → **Chỉ thị** | `CTr` → **Chương trình**
    - `PA` → **Phương án** | `ĐA` → **Đề án** | `DA` → **Dự án**
    - `HD` → **Hướng dẫn** | `BB` → **Biên bản** | `KL` → **Kết luận**
    - `GM` → **Giấy mời** | `GT` / `GGT` → **Giấy giới thiệu** | `GP` → **Giấy phép**
    - `QC` / `QCh` → **Quy chế** | `HĐ` → **Hợp đồng**
    - `CN` → **Giấy chứng nhận** | `GXN` → **Giấy xác nhận** | `GUQ` → **Giấy ủy quyền**
    - `CV` → **Công văn** *(khi ký hiệu ghi rõ `/CV-`)*.
    - **Văn bản UBND / hành chính không có thông tin tiêu đề loại văn bản (chỉ có chữ `Về việc ...` / `V/v ...`, như `Số: .../UBND`, `.../UBND-VX`, `.../BCĐ-UBND`...):** Bất kỳ văn bản UBND/hành chính nào không có dòng tiêu đề tên loại in hoa (Quyết định, Báo cáo, Kế hoạch, Thông báo, Tờ trình...) mà chỉ ghi thẳng trích yếu bắt đầu bằng `Về việc ...` hoặc `V/v ...`, **bắt buộc thêm `"Công văn"` vào đầu cột `D`**: chuyển thành **`Công văn về việc ...`** (tuyệt đối không viết tắt `V/v` và không để trơ `Về việc ...`).
      - *Ví dụ:* `Số: 358/UBND` kèm nội dung `Về việc giải quyết hồ sơ cấp đổi giấy CNQSD đất của ông Bùi Văn Tâm sử dụng đất tại xã An Hòa.` → Trích yếu chuẩn ghi: **`Công văn về việc giải quyết hồ sơ cấp đổi giấy CNQSD đất của ông Bùi Văn Tâm sử dụng đất tại xã An Hòa`**.
  - **Tránh lặp lại tên loại văn bản ở đầu trích yếu (Bỏ bớt từ trùng):**
    - Nếu ký hiệu đã có mã loại văn bản (`05/KH-UBND`) mà dòng trích yếu gốc cũng đã ghi sẵn tên loại (`"Kế hoạch tổ chức..."`) thì chỉ giữ **duy nhất 1 lần** tên loại ở đầu câu: **`Kế hoạch tổ chức...`** (tuyệt đối không ghi `"Kế hoạch Kế hoạch tổ chức..."`).
  - **Bôi đỏ cả 2 cột `B` & `D` khi bị lẫn loại văn bản hoặc lệch `Số, ký hiệu` ↔ `Trích yếu`:**
    - Trong một tập hồ sơ thường chung 1 loại văn bản chiếm **số đông** (ví dụ đa số là `Quyết định`, `Công văn`, `Báo cáo`, `Giấy khai sinh`...). Nếu có dòng thuộc loại khác ít hơn bị lẫn vào (như `Quyết định` có lẫn `Thông báo`/`Công văn`, hoặc `Công văn` có trích yếu là `Thông báo về việc...`), **tô nền màu ĐỎ (`#FF0000` / `FFFF0000`) trực tiếp cả 2 ô: cột `B` (`Số, ký hiệu văn bản`) và cột `D` (`Tên loại và trích yếu nội dung văn bản`)** *(trừ các dòng `Danh sách / Bảng kê / Thống kê / Phụ lục` có cụm `Kèm theo...` văn bản mẹ)*.
    - **Trường hợp tỷ lệ ngang nhau 50% – 50%** (ví dụ trong tập hồ sơ có 5 Kế hoạch và 5 Tờ trình, không phân định được số đông): **không tô đỏ** cột `B` và `D`, chỉ **ghi chú ở cột `Ghi chú` (`G`)** (ví dụ: `Hồ sơ có 2 loại văn bản tỷ lệ ngang nhau: 5 Kế hoạch, 5 Tờ trình`).
  - **Tuyệt đối KHÔNG viết tắt `"V/v"` hay `"Vv"`:**
    - Mọi chữ `V/v`, `Vv`, `v/v` trên văn bản gốc bắt buộc chuyển thành **`"về việc"`** đứng sau tên loại văn bản (ví dụ: `01/KH-UBND` + `KẾ HOẠCH` + `Vv Khai trương...` → **`Kế hoạch về việc Khai trương...`**; `10/UBND` + `V/v phúc đáp...` → **`Công văn về việc phúc đáp...`**).
    - Nếu tiêu đề gốc không có `V/v` / `Về việc` (ví dụ `Kiện toàn Hội đồng...`, `Tuyên truyền, vận động...`), ghép tự nhiên đúng văn phong hành chính: `Quyết định kiện toàn Hội đồng...` (hoặc `Quyết định về việc kiện toàn Hội đồng...`), `Kế hoạch Tuyên truyền, vận động...`.
  - **Văn bản đi dạng `"Kính gửi: ..."` (không có dòng trích yếu riêng):** chuyển thành **`Gửi ...`**.
  - **Quy tắc liệt kê thành phần tham gia (1 đến 4 người/tổ chức):**
    - Với Công văn, Tờ trình, Báo cáo, Quyết định, Giấy mời có thành phần tham gia/đối tượng **chịu tác động trực tiếp** từ **1 đến 4 người (hoặc tổ chức)** thì **đưa đầy đủ tất cả vào trích yếu** (kiểm tra trong nội dung trang đầu hoặc mục `Điều 1`; không gom người chỉ được nhắc làm nguyên nhân, bối cảnh hoặc người liên quan).
    - Nếu **nhiều hơn 4 người/tổ chức** thì không cần liệt kê hết toàn bộ danh sách dài (giữ gọn trích yếu khái quát hoặc chỉ nêu đại diện kèm `"..."` khi cần phân biệt).
  - **Nguyên tắc giữ nguyên tiêu đề gốc (Áp dụng cho mọi loại văn bản):**
    - **Không tự ý rút gọn, tóm tắt hoặc tự diễn đạt lại phần tiêu đề gốc.** Trích yếu phải giữ nguyên phần tiêu đề gốc sau đó mới thêm đối tượng ở cuối, **tuyệt đối không chen đối tượng vào giữa tiêu đề**.
  - **Quy tắc bắt buộc với Quyết định (Chống thiếu đối tượng – BẮT BUỘC đọc `Điều 1`, giữ nguyên tiêu đề gốc):**
    - Ngay cả khi dòng tiêu đề dưới chữ `QUYẾT ĐỊNH` chỉ ghi chung chung hoặc chỉ nêu tên gói thầu/công trình/chức danh bổ nhiệm mà chưa nêu đối tượng thực hiện (như *Về việc trao tặng nhà tình thương*, *Về việc trợ cấp khó khăn*, *Về việc khen thưởng*, *Về việc công nhận hộ nghèo*, *Về việc điều động cán bộ*, *Bổ nhiệm Tổ trưởng Tổ nhân dân...*, *Về việc phê duyệt kết quả chỉ định thầu / đấu thầu rộng rãi / lựa chọn nhà thầu*...), **bắt buộc phải đọc tiếp `Điều 1`** (và `Điều 2` nếu cần; nếu ảnh crop đầu trang bị cắt mất `Điều 1` thì phải xuất trang đầy đủ `--pages` để đọc) nhằm bổ sung cụ thể **đối tượng được tác động** (họ tên cá nhân, hộ ông/bà, hoặc **tên công ty / nhà thầu / đơn vị / tổ chức**, kèm thôn/ấp/địa bàn nếu giúp phân biệt các quyết định cùng ngày) **vào cuối tiêu đề gốc** bằng từ nối phù hợp: dùng **`cho`** (hoặc `đối với`) cho cá nhân/hộ gia đình và bắt buộc dùng **`đối với <Tên công ty/tổ chức>`** khi đối tượng là công ty, doanh nghiệp, nhà thầu hoặc tổ chức.
    - **Nguyên tắc giữ nguyên cấu trúc tiêu đề gốc:** Tuyệt đối **không tự ý viết lại/đảo câu theo lời văn của `Điều 1`** (ví dụ *không* đổi thành `"Quyết định bổ nhiệm ông Ngô Thanh Bình giữ chức vụ Tổ trưởng tổ 4..."`); luôn **giữ nguyên nguyên văn phần tiêu đề in dưới chữ `QUYẾT ĐỊNH`** (chỉ đổi đầu thành `Quyết định ...`) rồi **ghép thêm `cho ông (bà) ...`** vào cuối.
    - *Ví dụ 1 (Cá nhân / Hộ gia đình):* Trên giấy ghi `QUYẾT ĐỊNH / Về việc trao tặng nhà tình thương`, trong `Điều 1` ghi `Trao tặng nhà tình thương cho hộ Ông Danh Phol. Thường trú: Thôn Hiếu Phong...` → Trích yếu chuẩn ghi: **`Quyết định về việc trao tặng nhà tình thương cho hộ ông Danh Phol (thôn Hiếu Phong)`** (hoặc gọn: **`Quyết định về việc trao tặng nhà tình thương cho hộ ông Danh Phol`**).
    - *Ví dụ 2 (Công ty / Nhà thầu / Tổ chức):* Trên giấy ghi `QUYẾT ĐỊNH / Về việc phê duyệt kết quả đấu thầu rộng rãi / Gói thầu: Số 1 (Xây lắp). / Công trình: Xây dựng mới trụ sở làm việc UBND xã An Hòa.`, trong `Điều 1` ghi `...Nhà thầu được đề nghị trúng thầu: Công ty CP Đầu tư Kiến trúc và Xây dựng D.T.C.` → Trích yếu chuẩn ghi: **`Quyết định về việc phê duyệt kết quả đấu thầu rộng rãi gói thầu số 1 (Xây lắp) thuộc dự án xây dựng mới trụ sở làm việc UBND xã An Hòa đối với Công ty CP Đầu tư Kiến trúc và Xây dựng D.T.C`**.
    - *Ví dụ 3 (Quyết định bổ nhiệm / miễn nhiệm chức danh ở khu phố, ấp, tổ nhân dân):* Trên giấy ghi `QUYẾT ĐỊNH / Bổ nhiệm Tổ trưởng Tổ nhân dân thuộc khu phố Thái Hòa Phường Long Bình Tân`, trong `Điều 1` ghi `Bổ nhiệm ông Ngô Thanh Bình giữ chức vụ Tổ trưởng tổ 4 Khu phố Thái Hòa...` → **KHÔNG** viết thành *`"Quyết định bổ nhiệm ông Ngô Thanh Bình giữ chức vụ..."`*, mà giữ nguyên tiêu đề gốc + nối đối tượng ở cuối: **`Quyết định bổ nhiệm Tổ trưởng Tổ nhân dân thuộc khu phố Thái Hòa phường Long Bình Tân cho ông Ngô Thanh Bình`**.
  - **Quy tắc bắt buộc với Giấy mời (`.../GM-UBND`, `.../GM-...`):**
    - Giấy mời thường **không có dòng trích yếu `V/v ...` dưới số hiệu**, mà trình bày tiêu đề `GIẤY MỜI`, tiếp theo là `Kính gửi:` / `Trân trọng kính mời:`, phần **`Nội dung:`** (hoặc nội dung buổi họp/làm việc/kiểm tra/khảo sát trong thân văn bản), `Thời gian:` và `Địa điểm:`.
    - **Cấu trúc trích yếu chuẩn:** Bắt buộc mở đầu bằng **`Giấy mời về việc <nội dung chính của buổi họp/làm việc/kiểm tra/khảo sát...>`** (lấy trọn nội dung mục đích mời trong phần `Nội dung:` hoặc thân giấy; không ghi chung chung `Giấy mời họp` khi thân giấy có nêu rõ nội dung, và không lặp chữ `Giấy mời`).
    - **Bổ sung đối tượng liên quan trực tiếp (1–4 cá nhân/hộ gia đình/tổ chức):** Nếu buổi họp/làm việc/kiểm tra/khảo sát gắn với đối tượng cụ thể (cá nhân, hộ gia đình, tổ chức) trong thân văn bản, nối đối tượng đó ở cuối bằng **`đối với ...`** (hoặc `cho ...` / `của ...` phù hợp ngữ cảnh; chuẩn hóa họ tên sang Title Case). **Không** đưa `Thời gian`, `Địa điểm` hay danh sách thành phần `Kính gửi:` vào trích yếu.
    - *Ví dụ chuẩn:* `xx/GM-UBND` → **`Giấy mời về việc phối hợp kiểm tra, khảo sát nội dung báo cáo đoàn thanh tra liên ngành đối với bà Phạm Thị Hạnh`**.
  - **Quy tắc giới hạn bổ sung (Chống thừa đối tượng & diễn biến):**
    - **Không bổ sung tên người chỉ được nhắc đến như nguyên nhân, bối cảnh hoặc người liên quan**, khi họ không phải là đối tượng chịu tác động trực tiếp của văn bản (ví dụ: cá nhân được nêu làm bối cảnh vụ việc, căn cứ phát sinh, người đề xuất/chuyển tiếp hoặc người liên quan gián tiếp).
    - **Không đưa thêm diễn biến trong thân văn bản khi tiêu đề đã đủ nội dung**; chỉ đọc và bổ sung từ thân văn bản/`Điều 1` khi tiêu đề gốc còn chung chung hoặc thiếu đối tượng chịu tác động trực tiếp.
  - **Quy tắc bắt buộc tách dòng riêng cho Danh sách / Bảng kê / Thống kê / Biểu / Phụ lục kèm theo có đánh `Tờ số` riêng (Chống hụt mục lục so với PDF):**
    - Khi trong tập hồ sơ có trang `Danh sách...`, `Thống kê chi tiết...`, `Bảng kê số...`, `Biểu...` hoặc `Phụ lục...` (kể cả trang **khổ ngang đã xoay đứng**) được đánh **số tờ viết tay riêng ở góc trên bên phải** ngay sau văn bản chính: **tuyệt đối KHÔNG bỏ qua và KHÔNG gộp tờ số của danh sách/bảng kê đó vào văn bản chính** (tránh làm hụt dòng mục lục và sai khoảng tờ số so với PDF).
    - **Văn bản chính đứng trước** chỉ tính `Tờ số` đến `(tờ đầu của Danh sách/Bảng kê - 1)`.
    - **Danh sách / Bảng kê / Thống kê kèm theo** lập thành **1 dòng mục lục riêng** ngay sau văn bản chính (nếu cùng văn bản chính có nhiều bảng kê tách riêng như `Bảng kê số 01`, `Bảng kê số 02` với tờ số riêng thì tách mỗi bảng kê 1 dòng riêng):
      - **Cột `B` (`Số, ký hiệu văn bản`):** nếu bảng/danh sách ghi rõ `(Kèm theo <Loại VB> số: ...)` thì lấy đúng `Số, ký hiệu` của văn bản chính ghi trong cụm đó (không tô đỏ trùng số); nếu không ghi số văn bản mẹ thì để trống ô `B`, **tô nền màu ĐỎ (`#FF0000`) trực tiếp ô `B` đó** và ghi rõ lý do vào cột `Ghi chú` (`Khuyết Số, ký hiệu`).
      - **Cột `C` (`Ngày tháng văn bản`):** lấy đúng `Ngày tháng` của văn bản chính ghi trong cụm `(Kèm theo ... ngày ...)` theo định dạng `dd/mm/yyyy`.
      - **Cột `D` (`Tên loại và trích yếu nội dung văn bản`):** ghi đầy đủ tiêu đề bảng/danh sách kèm nguyên cụm `(Kèm theo ...)` (viết hoa chữ cái đầu tiêu đề, giữ tự nhiên đúng chữ trên văn bản).
      - **Cột `E` (`Tác giả văn bản`):** ghi đúng cơ quan ban hành trên đầu bảng (ví dụ `UBND xã An Viễn`).
      - **Cột `F` (`Tờ số/ Trang số`):** từ số tờ viết tay góc trên phải của bảng/danh sách đến `(tờ đầu văn bản/bảng kê kế tiếp - 1)`.
      - **Cột `G` (`Ghi chú`):** để trống nếu khớp văn bản mẹ; chỉ ghi chú khi có sai lệch thực tế (ví dụ số/ngày viết tay trên bảng kê lệch với văn bản mẹ đứng ngay trước).
    - *Ví dụ chuẩn (`61-231.pdf` tr.12–13):*
      - Dòng 1 (`STT 12`, tr.12): `18/KH-UBND` | `23/02/2023` | `Kế hoạch về việc khắc phục hậu quả các Kết luận Thanh tra về việc thanh tra công tác quản lý Nhà nước trong lĩnh vực đất đai, xây dựng tại xã An Viễn` | `UBND xã An Viễn` | `43-44`
      - Dòng 2 (`STT 13`, tr.13): `18/KH-UBND` | `23/02/2023` | `Danh sách các trường hợp chưa xử lý dứt điểm theo các kết luận thanh tra (Kèm theo Kế hoạch số: 18/KH-UBND ngày 23 tháng 02 năm 2023)` | `UBND xã An Viễn` | `45-54`

#### 4. Tác giả văn bản (Cột `E`)
+ **TUYỆT ĐỐI KHÔNG ghi tên cá nhân / tên người** vào cột `Tác giả văn bản` (không ghi tên người ký như Chủ tịch/Phó Chủ tịch, và **không** ghi họ tên công dân / người yêu cầu / người khai / vợ chồng trong các `Tờ khai`, đơn từ...).
+ `Tác giả văn bản` **bắt buộc phải là tên cơ quan, đơn vị, tổ chức** ban hành, thụ lý hoặc xác nhận văn bản — thể hiện ở góc trên cùng bên trái, phần `Kính gửi`/nơi đăng ký/xác nhận, hoặc con dấu ở cuối văn bản, ghi kèm rõ địa danh xã/phường/thị trấn tương ứng:
  - *Ví dụ chuẩn:* **`UBND xã ...`**, **`UBND phường ...`**, **`Ban Chỉ đạo ... xã ...`**, **`Ban ... xã/phường ...`**, **`Hội đồng ... xã/phường ...`**, **`Công an xã/phường ...`**, **`Đảng ủy xã/phường ...`**, **`HĐND xã/phường ...`**, **`UBMTTQ xã/phường ...`**, **`Trạm Y tế xã/phường ...`**...
  - **Ủy ban nhân dân bắt buộc viết tắt thành `UBND`.**
+ **Đối với `Tờ khai` / đơn từ của công dân** (như `Tờ khai đăng ký khai sinh`, `Tờ khai đăng ký kết hôn`, `Tờ khai cấp bản sao trích lục hộ tịch`...): không lấy họ tên người khai / người yêu cầu làm `Tác giả văn bản`; phải ghi tên cơ quan/đơn vị tiếp nhận, đăng ký, xác nhận hoặc đóng dấu trên văn bản đó (ví dụ `UBND xã ...`, `UBND phường ...`).
+ **Phân biệt đúng cơ quan thực tế trên từng văn bản:** Không điền cứng một tên `UBND xã/phường ...` cho cả file PDF nếu trong tập có xen lẫn văn bản của Ban, Hội đồng, Công an hoặc đơn vị/phường/xã khác; đối chiếu trực tiếp góc trên bên trái, nơi đăng ký và con dấu của từng văn bản *(lưu ý: nếu số hiệu có hậu tố `-BCĐ` nhưng góc trên bên trái và phần ký/con dấu vẫn ghi trực tiếp `ỦY BAN NHÂN DÂN xã/phường ...` thì vẫn ghi `UBND xã/phường ...`)*.
+ **Nếu không phát hiện được cơ quan/đơn vị ban hành hay xác nhận** trên trang giấy (bị mờ/rách/khuyết, không có tên cơ quan và không có con dấu) thì **bỏ trống ô `E` và ghi chú lại** vào cột `Ghi chú` (không ghi tên cá nhân thay thế và không tự suy đoán theo tên thư mục khi không có căn cứ trên văn bản).

#### 5. Tờ số / Trang số (Cột `F`)
+ Là số tờ của tập hồ sơ được **ghi viết tay bằng số ở góc trên cùng bên phải** của trang đầu văn bản.
+ **Cách tính khoảng tờ số (Quy tắc mặc định bắt buộc):**
  - Quy tắc này áp dụng **tuyệt đối, không quan tâm tính chất hay loại văn bản nào** (dù là Quyết định, Công văn, Báo cáo hay Hồ sơ hộ tịch, kể cả hồ sơ scan đủ trang lẫn hồ sơ chỉ scan tờ đầu có chữ ký/con dấu mà các trang danh sách, phụ lục, tài liệu đính kèm phía sau không scan lên PDF).
  - Gọi `A` là số tờ viết tay góc trên bên phải của văn bản hiện tại, `B` là số tờ bắt đầu của văn bản (hoặc Danh sách/Bảng kê/Phụ lục tách dòng) ngay kế tiếp:
    - Nếu **`B == A + 1`** (ví dụ trang 1 đánh `1`, trang 2 đánh `2`): văn bản có 1 tờ → ghi số đơn **`A`** (ví dụ: `1`).
    - Nếu **`B > A + 1`** (ví dụ tờ 1 đánh `1` và tờ 2 đánh `5`): **bắt buộc phải điền số đuôi `A-(B-1)`** (ví dụ: **`1-4`**, hay tờ 1 đánh `1` và tờ 2 đánh `4` → **`1-3`**). Nếu ngay sau văn bản chính có **Danh sách / Bảng kê / Thống kê / Phụ lục** được tách thành dòng riêng có `Tờ số` riêng, văn bản chính cũng tính đến `(tờ đầu của Danh sách/Bảng kê - 1)` (ví dụ `43-44`, còn Danh sách tính `45-54`). **Đây là quy luật mặc định hoàn toàn hợp lệ, TUYỆT ĐỐI KHÔNG ghi số đơn `1` rồi báo lỗi nhảy cóc hay tô ĐỎ ô `F`!**
    - Ngoại lệ không kéo khoảng `A-(B-1)` chỉ khi: (a) dòng kế tiếp bị khuyết/trống `Tờ số`, (b) `B <= A` (trùng hoặc đi lùi), hoặc (c) `B` là số đánh nhầm vọt cao vượt quá cả dòng hợp lệ ngay sau nó (`A < tờ_sau_nữa < B`, ví dụ `32 → 46 → 39` thì giữ `32` và tô đỏ tại tờ đánh nhầm `46`).
  - Nếu trên góc trên bên phải của cùng 1 trang đã ghi sẵn **2 số viết tay (số trên `A` – số dưới `E`)**:
    - **Số ở trên** (ví dụ `1`) là số trang đầu của văn bản đó.
    - **Số ở dưới** (ví dụ `3`) là số trang kết thúc của văn bản đó (do các trang phụ được lược bỏ khi scan).
    - Cột `Tờ số/ Trang số` **bắt buộc ghi đúng khoảng cố định trên mặt giấy `<Số ở trên>-<Số ở dưới>`** (ví dụ: trên `1`, dưới `3` → ghi **`1-3`**).
  - Đối với **văn bản cuối cùng của file PDF**: nếu góc phải có 2 số trên–dưới thì ghi `trên-dưới`; nếu chỉ có 1 số `A` và PDF còn `k` trang ruột nối tiếp của văn bản cuối thì ghi `A-(A+k)`, còn nếu chỉ có 1 trang scan tờ đầu ở cuối PDF thì ghi số đơn `A`.
+ **Cảnh báo chống lỗi OCR & Quy tắc tô màu trực tiếp tại ô cột `F` (`Tờ số/ Trang số`):**
  - Tuyệt đối không lấy `Tờ số` từ text OCR tự động (OCR thường bỏ sót chữ viết tay sát mép phải hoặc đọc nhầm số). Bắt buộc đọc bằng mắt trên ảnh `montage-*.jpg` (và ảnh zoom khi cần).
  - **Quy tắc phân biệt chữ số `7` viết tay kiểu chữ `γ` với số `8` (chống lỗi trùng `...8 → ...8` giả):**
    - Nhiều văn thư đánh `Tờ số` viết tay chữ số **`7`** có nét móc cong ngược lên giống chữ **`γ`** (**đỉnh trên MỞ** như chữ `V`/`r`, không khép vòng; **bụng dưới khép kín hình giọt nước**), rất dễ bị đọc nhầm thành **`8`** (ví dụ `57→58`, `127→128`, `147→148`, `167→168`, `227→228`, `237→238`, `287→288`, `271→281`).
    - Ngược lại, **số `8` thật** luôn có **hai vòng khép kín rõ ràng** giao cắt ở giữa thân (cả đầu trên lẫn bụng dưới đều khép vòng).
    - **Bắt buộc đối chiếu đỉnh trên** và tiến độ trang trước/sau mỗi khi gặp cặp `...8 → ...8` liên tiếp hoặc nhảy `...6 → ...8` trước khi kết luận trùng tờ số trên bản gốc.
  - **Thể hiện trạng thái lỗi/nghi vấn bằng màu nền trực tiếp tại đúng ô `F<dòng>`:**
    - **Tô nền màu ĐỎ (`#FF0000` / `FFFF0000`) tại ô `F<dòng>` kèm ghi rõ lý do vào cột `Ghi chú` (`G`)** chỉ khi thực sự sai/khuyết:
      1. **Dòng đầu tiên (`F5` / `STT 1`) không bắt đầu từ tờ số `1`** (ví dụ bắt đầu từ `2`, `4`, `67`...).
      2. **`Tờ số` bị trùng, chồng lấn, đánh lùi hoặc đánh nhầm vọt cao mất thứ tự:** Số tờ bắt đầu của dòng sau `<=` số tờ kết thúc của dòng hợp lệ đứng trước (ví dụ `43 → 43`, `19 → 11`, `109 → 109-112`), hoặc một tờ đánh vọt cao vượt quá chuỗi phía sau (`32 → 46 → 39` → tô đỏ tờ `46`; vẫn giữ đúng tờ số ghi trên mặt giấy, tô đỏ ô `F` và ghi note vào cột `Ghi chú`).
      3. **Khoảng tờ số không hợp lệ / bị nghịch hoặc sai định dạng:** Số đầu `>=` số cuối (ví dụ `139-134`, `5-5`) hoặc không đúng định dạng số/khoảng số.
      4. **`Tờ số/ Trang số` bị khuyết:** Trang đầu văn bản quên đánh số tờ viết tay hoặc bị cắt mép mất hẳn số tờ (để trống ô `F` hoặc khuyết số).
      5. **Thiếu tờ đứt quãng thật sự CHỈ KHI dòng ngay trước đã ghi cố định 2 số trên–dưới `A-E` trên mặt giấy mà dòng kế tiếp đánh `B > E + 1`** (ví dụ trên giấy ghi rõ 2 số trên–dưới `1` và `2` → `1-2`, nhưng trang kế tiếp đánh `4`, tức thiếu tờ `3`). **Tuyệt đối không báo đỏ "nhảy cóc" khi dòng trước chỉ có 1 số tờ đầu `A` (vì mặc định đã phải ghi thành `A-(B-1)`).**
    - **Trường hợp `Tờ số/ Trang số` mờ / khó đọc (không tô nền màu VÀNG, không đoán):**
      - Số tờ viết tay quá mờ (bút chì nhạt, nét đứt), sát mép scan bị bóng đen/rách nhẹ hoặc tẩy xóa sửa đè không thể đọc chắc chắn sau khi đã phóng to → **để trống ô `F`, tuyệt đối không đoán mò**, **không tô màu vàng**, và **ghi chú ngắn rõ vào cột `Ghi chú` (`G`)** (ví dụ: `Tờ số – số viết tay mờ/bị cắt mép, cần đối chiếu PDF`) để người dùng đối chiếu lại với PDF gốc *(ô `F` trống vẫn tô ĐỎ theo quy tắc khuyết tờ số ở trên)*.

#### 6. Ghi chú (Cột `G`) & Điều kiện tạo cột `MSHSKT` (Cột `H` – Mã số hồ sơ kèm theo)
Các thông tin đánh dấu viết tay thường nằm ở vùng đầu trang văn bản (`top 30%`, bắt buộc kiểm tra trực quan trên ảnh crop trong `temp/<tên_hồ_sơ>/`, tuyệt đối không phó mặc cho OCR vì OCR rất dễ bỏ sót số đơn `2`, `9` hoặc đọc nhầm `1,6,3,4` thành `16/3,4`):
+ Vị trí thường gặp:
  - Góc trên bên trái ngay dưới `Số, ký hiệu` (`y = 0.00 → 0.15`).
  - Với biểu mẫu hộ tịch in sẵn (Giấy khai sinh, Kết hôn...): nằm ở **khoảng trắng bên dưới dòng `Tỉnh/Thành phố`** (`y = 0.13 → 0.28, x = 0.03 → 0.45`, ngang tầm Quốc huy/tiêu đề), và đôi khi có thêm ghi chú bên phải cạnh dấu mộc (`x = 0.70 → 0.99`).
+ **Điều kiện tạo thêm cột `Hồ sơ kèm theo` / `MSHSKT` (Cột `H`):**
  - Bổ sung 1 cột nằm ngay bên cạnh bảng (cột `H`, sau cột `Ghi chú`) để ghi lại các đánh dấu hồ sơ kèm theo viết tay trên đầu trang — gồm cả dãy số lẫn tên giấy tờ đính kèm đi cùng nếu có (định dạng Text `@`, ví dụ: `1,2,3,4, giấy ủy quyền`, `1, 4, 8`, `2, 3, 8, 4`); dòng nào không có thì để trống `""`. **Riêng với hồ sơ Tư pháp - Hộ tịch:** nếu trên đầu trang có ghi kèm `BHYT` thì viết đầy đủ thành `Bảo Hiểm Y Tế` và ghép vào cột `H` (ví dụ: `2, 4, 5, Bảo Hiểm Y Tế` hoặc `Bảo Hiểm Y Tế`), **không** đưa `BHYT` sang cột `Ghi chú` (`G`).
  - **Tiêu đề cột `H` (`H4`):** bắt buộc dùng **`Hồ sơ kèm theo`** cho **hồ sơ Tư pháp - Hộ tịch**; với hồ sơ hành chính có mã số hồ sơ kèm theo thì dùng **`MSHSKT`** (nếu toàn bộ hồ sơ hành chính không có đánh dấu hồ sơ kèm theo thì giữ đúng **7 cột chuẩn `A` → `G`**). Không tạo cột `TSHSKT` tại bước này.
+ **Nội dung cột `Ghi chú` (Cột `G`):**
  - **Mọi trường hợp mờ, khó đọc, bị dấu che, cắt mép, tẩy xóa/viết đè không đọc chắc chắn 100% hoặc khuyết một phần cần đối chiếu lại với PDF** (ở bất kỳ cột nào: `B`, `C`, `D`, `E`, `F`...) **KHÔNG tô màu vàng — BẮT BUỘC ghi chú rõ vào cột `Ghi chú`** (ví dụ: `Số, ký hiệu – chữ số cuối viết tay khó đọc`, `Ngày tháng văn bản – ngày viết tay mờ chưa đọc rõ`, `Tờ số – mờ/cắt mép cần đối chiếu PDF`, `Tên cá nhân viết tay khó đọc cần đối chiếu PDF`...) để người dùng đối chiếu trực tiếp với file PDF gốc.
  - **Lược bỏ các ghi chú không cần thiết / không quan trọng:** Chỉ giữ ghi chú thực sự quan trọng (lý do ô tô ĐỎ ở cột `B`/`C`/`F`, vị trí mờ/khuyết không đọc chắc chắn cần đối chiếu PDF, hoặc ghi chú nghiệp vụ quan trọng trên mặt giấy); **không** ghi các ghi chú thừa về hình thức hay chi tiết đã đọc rõ chắc chắn (như số có vết sửa đè nhưng đọc rõ, chữ viết tay bình thường, hay thông tin đã thể hiện đủ ở các cột khác).
  - **Mọi ô bị tô ĐỎ ở cột `B`, `C` hoặc `F` đều bắt buộc ghi rõ lý do ngắn gọn vào cột `Ghi chú` (`G`)** (ví dụ: `Số, ký hiệu không liên tục/nhảy số (381 -> 385)`, `Số, ký hiệu đi lùi/không theo thứ tự (...)`, `Trùng Số, ký hiệu (...)`, `Khuyết Số, ký hiệu`, `Ngày tháng lệch năm hồ sơ (...)`, `Tờ số bị trùng/chồng hoặc đi lùi (...)` — `build_excel_from_json.py` tự động bổ sung và nối bằng `; `).
  - Cột `Ghi chú` cũng dùng để ghi các câu chữ viết tay thực tế trên mặt giấy ở góc trên bên trái không thuộc danh sách hồ sơ kèm theo (như `Không kèm hs đính kèm`, `Sinh đôi cấp 1 giấy sinh...`, `Đơn xin xác nhận`...) và các lưu ý nghiệp vụ khác (riêng khai sinh `Đăng ký lại` / `Quá hạn` ghi trực tiếp vào cột Trích yếu `D` theo mẫu `Về việc đăng ký lại khai sinh cho ...` / `Về việc đăng ký quá hạn khai sinh cho ...`).
  - Nếu cùng 1 văn bản có nhiều ý ghi chú hợp lệ thì nối bằng dấu `; ` (ví dụ: `Đơn xin xác nhận; Bản sao`); nếu không có ghi chú thì để trống `""`.

#### 7. Không rõ thì để trống, không đoán — Áp dụng cho TẤT CẢ các cột (Nguyên tắc bắt buộc)
+ Nếu đã zoom kỹ ảnh gốc mà vẫn **không đọc chắc chắn 100%** bất kỳ thông tin nào ở **bất kỳ cột nào** (`Số, ký hiệu`, `Ngày tháng`, `Tên loại và trích yếu / Họ tên`, `Tác giả`, `Tờ số`, `Hồ sơ kèm theo`...) — do viết tay nguệch ngoạc, scan mờ/nhòe, bị dấu đè, mất nét hoặc cắt mép — thì **TUYỆT ĐỐI KHÔNG ĐƯỢC ĐOÁN**: **để trống ô đó** (hoặc chỉ để trống đúng phần không rõ) và **bắt buộc ghi chú rõ vào cột `Ghi chú` (`G`)** (nêu rõ cột/vị trí không rõ để người dùng tự rà soát lại PDF gốc).
+ **Lý do:** Ô trống kèm ghi chú giúp người kiểm tra phát hiện và tự rà soát lại nhanh, chính xác hơn rất nhiều so với phải dò tìm ô bị AI đoán sai.

---

### PHẦN 2. QUY TRÌNH PHỐI HỢP OCR & KIỂM TRA TRỰC QUAN ĐỂ ĐẠT ĐỘ CHÍNH XÁC CAO NHẤT

Do đặc thù bộ file PDF scan gồm nhiều hồ sơ (đôi khi chỉ scan tờ đầu có ghi tay tờ số, mã hồ sơ kèm theo, ngày ký và tên riêng), bắt buộc thực hiện quy trình **3 tầng kiểm chứng** sau:

1. **Tầng 1 – Tách ảnh gốc không suy hao & Lập chỉ mục OCR (`tools/fast_pdf_prep.py`):**
   - Chạy `python tools/fast_pdf_prep.py <input.pdf> temp/<tên_hồ_sơ>` để tách trực tiếp luồng ảnh gốc nhúng trong PDF (giữ nguyên độ nét nét bút mảnh, không render mờ), ghép bảng `montage-*.jpg` (`2×4`, 8 trang/ảnh) và chạy OCR tiếng Việt (`tesseract -l vie`) song song ra `ocr_index.txt`.
   - **Vai trò đúng của `ocr_index.txt`:** Dùng để định vị nhanh trang bắt đầu văn bản mới (`[MOI]`) và trang đính kèm nối tiếp (`[---]`), đồng thời lấy khung văn bản in máy (tiêu đề in hoa, trích yếu in rõ).
2. **Tầng 2 – Đối chiếu trực quan bắt buộc trên `montage-*.jpg`:**
   - Mọi trường dễ sai OCR (**`Số, ký hiệu` điền tay, `Tờ số` góc phải, `MSHSKT` góc trái, `Họ và tên` viết tay, dấu thanh tiếng Việt**) đều phải đọc và xác nhận lại bằng mắt trên ảnh `montage-*.jpg`.
   - Kiểm tra kỹ các trang được đánh dấu `[---]` xem có thực sự là trang nối tiếp hay là một văn bản mới không có Quốc hiệu (như Danh sách, Biểu thống kê, Biên bản viết tay, Giấy chứng sinh, Tờ khai) bị OCR bỏ sót.
3. **Tầng 3 – Xuất trang đầy đủ độ phân giải gốc (`--pages`) cho các vùng nằm ngoài `top 30%` hoặc chữ khó đọc:**
   - Bắt buộc chạy thêm `python tools/fast_pdf_prep.py <input.pdf> temp/<tên_hồ_sơ> --pages <danh_sách_trang>` để mở ảnh nguyên trang (`temp/<tên_hồ_sơ>/pages/page-XXX.jpg`) trong 4 trường hợp sau:
     1. Văn bản ghi **ngày tháng năm ở cuối trang** trước chữ ký (như Giấy khai sinh, Trích lục hộ tịch, Biên bản, Tờ khai, Hợp đồng...).
     2. **Quyết định** có tiêu đề chung chung cần đọc **`Điều 1` / `Điều 2`** để lấy tên cá nhân/hộ gia đình/tổ chức.
     3. Công văn gửi đi / Giấy mời cần đọc phần **`Nội dung:`**, **`Kính gửi:`** hoặc danh sách 1–4 đơn vị/cá nhân liên quan nằm ở thân trang.
     4. Chữ số ngày tháng, số hiệu hoặc họ tên bị **con dấu đỏ đè lên, nét bút mờ/nhỏ hoặc tẩy xóa** cần phóng to kiểm tra từng nét.
4. **Quy tắc xử lý trang/file scan nằm ngang hoặc bị ngược chiều (Bắt buộc):**
   - Trong tập hồ sơ thường có các trang **nằm ngang (xoay `90°`/`270°`) hoặc lộn ngược `180°`** (thường là bảng kê, danh sách, báo cáo tổng hợp bảng ngang hoặc văn bản scan sai chiều).
   - **Tuyệt đối không bỏ qua các trang nằm ngang/xoay chiều**: bắt buộc lật đúng chiều đọc (tự động qua `tools/fast_pdf_prep.py` với `--auto-orient sideways`/`all` hoặc thủ công với `--rotate-pages <trang>:<90|180|270>`). Nếu đó là **Danh sách / Bảng kê / Thống kê / Phụ lục** có đánh `Tờ số` riêng ở góc trên phải, bắt buộc tách thành dòng mục lục riêng theo quy tắc ở Mục 3 Nhóm B (lấy `Số, ký hiệu` và `Ngày tháng` từ cụm `Kèm theo ...` nếu có; nếu không dẫn chiếu văn bản mẹ thì để trống cột `B`, **tô đỏ ô `B` đó** và ghi note `Khuyết Số, ký hiệu` vào `Ghi chú`), không gộp vào văn bản chính. Chỉ bỏ qua khi đó thực sự là trang bảng tiếp theo không có tiêu đề mới hoặc trang ruột nối tiếp của cùng bảng đang lập.

---

### PHẦN 3. QUY TẮC NHẬN DIỆN CHỮ VIẾT TAY & CÁC TÊN HAY BỊ NHẬN DIỆN SAI (ĐỐI SOÁT TỪ THỰC TẾ)

Khi đọc tên viết tay tiếng Việt trên văn bản số hóa, chữ viết tay có độ bay bướm hoặc viết vội, rất dễ bị OCR và AI "đoán mò" sang các từ thông dụng trong từ điển. Bắt buộc zoom kỹ ảnh gốc và lưu ý các nhóm dễ nhầm sau:

#### 1. Nhóm Họ và Chữ lót cực kỳ hay nhầm
+ **Trần ↔ Thân:** Đây là lỗi phổ biến nhất (chữ `"Tr"` viết hoa uốn nét cong rất dễ nhầm thành `"Th"`).
  - Ví dụ thực tế bị nhầm: *Trần Thị Tuyền* (nhầm thành Thân Thị Tuyền), *Trần Văn Hoàng* (nhầm Thân Văn Tráng), *Trần Thị Vân* (nhầm Thân Thị Yến), *Trần Thị Kiều* (nhầm Thân Thị Kiều), *Trần Minh Thái* (nhầm Thân Minh Thuận), *Lê Trần Duy Khánh* (nhầm Lê Thân Duy Khánh).
  - **Lưu ý:** Luôn soi kỹ nét khởi đầu chữ `T` xem có nét vòng/móc của chữ `'r'` hay nét sổ cao của chữ `'h'`.
+ **Trương ↔ Thượng:** Ví dụ *Trương Phúc Hưng* dễ bị nhìn thành *Thượng Phúc Thịnh*.
+ **Lê ↔ Cù:** Nét chữ `L` hoa uốn cong đuôi dễ bị nhầm thành `C` (ví dụ *Lê Văn Hùng* nhầm thành *Cù Văn Hùng*).
+ **Họ hiếm / Dân tộc thiểu số:**
  - Họ **Lim** hay bị AI tự sửa thành họ phổ thông *Lưu* (ví dụ *Lim Hoàng Phúc*).
  - Họ **Hừa** hay bị sửa thành *Hứa* (ví dụ *Hừa Đức Kiên*).
  - Họ **Danh**, **Thạch**, **Kiên**, **Lâm**, **Châu**, **Điểu**, **thôn/ấp đồng bào Khmer – S'tiêng**: giữ nguyên chính xác từng chữ cái trên mặt giấy (ví dụ *Danh Phol*).
+ **Chữ lót viết tắt & dễ nhầm:**
  - `Ng.` luôn là viết tắt của họ **Nguyễn** (tránh nhầm thành *Ngô*).
  - `Ngọc ↔ Nam`: ví dụ *Ng. Ngọc Thanh Trúc* viết vội dễ nhầm thành *Ng. Nam Thanh Trúc*.
  - `Mạnh ↔ Nguyễn`: ví dụ *Trần Mạnh Trường* nhầm thành *Trần Nguyễn Trường*.
  - `Hồng ↔ Đặng`: ví dụ *Lê Hồng Thiên Bảo* nhầm thành *Lê Đặng Thiên Bảo*.
  - `Vũ ↔ Hải`: ví dụ *Nguyễn Vũ Hoàng* nhầm thành *Nguyễn Hải Hoàng*.
  - `Hữu ↔ Tuấn`: ví dụ *Lý Hữu Nghĩa* nhầm thành *Lý Tuấn Nghĩa*.
  - `Phước ↔ Quốc`: ví dụ *Lê Phước Khánh* nhầm thành *Lê Quốc Khánh*.
  - Chữ cái viết tắt `Y` hoa nét nhọn dễ nhầm thành `V.` (ví dụ *Nguyễn Y Trường Sơn*).

#### 2. Nhóm Tên có hình dáng nét tương đồng (Nét nối, vòng móc)
+ **Khánh ↔ Nhanh:** Chữ `"Kh"` viết liền nét trông giống `"Nh"` (*Mai Thị Khánh* nhầm *Mai Thị Nhanh*).
+ **Hảo ↔ Thảo:** Nét chữ `"H"` hoa viết cách điệu dễ nhầm thành `"Th"` (*Phạm Thị Hảo* nhầm *Thảo*).
+ **Thống ↔ Thắng:** Vần `"ông"` viết dính nét nhầm thành `"ăng"` (*Lê Thanh Thống* nhầm *Thắng*).
+ **Trúc ↔ Thuỳ:** (*Đặng Trúc My* nhầm *Đặng Thuỳ My*).
+ **Thời ↔ Thiết:** (*Hà Thị Thời* nhầm *Hà Thị Thiết*).
+ **Hải / Hà ↔ Thảo / Thi:** (*Phạm Thị Thanh Hải* nhầm *Thanh Thảo*, *Nguyễn Thị Tú Hà* nhầm *Tú Thi*).
+ **Bảo Liễu ↔ Bích Liễu:** (*Ng. Thị Bảo Liễu* nhầm *Bích Liễu*).
+ **Nhất Nam ↔ Phát Đan:** (*Huỳnh Nhất Nam* nhầm *Phát Đan*).
+ **Hoàng Ân ↔ Trường An:** (*Ngô Hoàng Ân* nhầm *Trường An*).
+ **Bảo Anh ↔ Gia An:** (*Ngô Bảo Anh* nhầm *Gia An*).
+ **Khương ↔ Chương:** (*Ng. Văn Khương* nhầm *Chương*).
+ **Thi ↔ Thư:** (*Ng. Anh Thi* nhầm *Anh Thư*).
+ **Vân ↔ Yến:** (*Trần Thị Vân* nhầm *Yến*).
+ **Long ↔ Hạng:** (*Lâm Văn Long* nhầm *Lâm Văn Hạng*).
+ **Tường Vy ↔ Đăng Vy:** (*Lâm Thị Tường Vy* nhầm *Đăng Vy*).
+ **Thái ↔ Thuận:** (*Trần Minh Thái* nhầm *Thuận*).
+ **Danh ↔ Oanh:** (*Đậu Thị Danh* nhầm *Oanh*).
+ **Công ↔ Sáng:** (*Lê Đình Công* nhầm *Sáng*).
+ **Trường ↔ Cường:** (*Triệu Phú Trường* nhầm *Cường*).
+ **Khánh Huyền ↔ Thanh Huyen:** (*Lê Khánh Huyền* nhầm *Lê Thanh Huyen*).

#### 3. Tên địa phương, tên lạ, tiếng dân tộc (TUYỆT ĐỐI KHÔNG TỰ Ý "SỬA CHUẨN HÓA")
Cán bộ và người dân ở địa phương có nhiều tên rất đặc thù hoặc phương ngữ Nam Bộ, không được dùng tư duy suy đoán chữ phổ thông để thay thế:
+ **Thìa:** *Ng. Văn Thìa* (không tự đoán thành *Thuần*).
+ **Lít:** *Ng. Văn Lít* (không tự đoán thành *Lợi*).
+ **Ngầu:** *Phạm Thị Ngầu* (không tự đoán thành *Ngân*).
+ **Tuynh:** *Đỗ Văn Tuynh* (không tự đoán thành *Huynh*).
+ **Nhá:** *Tô Phà Nhá* (không tự đoán thành *Phú Nhỏ*).
+ **Nhơn:** *Châu Nữ Thành Nhơn* (giữ nguyên `"Nhơn"` theo phương ngữ Nam Bộ, không sửa thành `"Nhân"`).

#### 4. Nhầm lẫn dấu thanh (Sắc, Huyền, Hỏi, Ngã, Nặng và Không Dấu)
Chữ viết tay hay bị nét mực mờ hoặc lướt qua dấu; đồng thời chữ in scan độ tương phản cao cũng dễ mất dấu hỏi/ngã:
+ **Lương** (không dấu) ↔ **Lường** (dấu huyền)
+ **Thuỷ** (dấu hỏi) ↔ **Thuý** (dấu sắc)
+ **Tâm** (không dấu) ↔ **Tấm** (dấu sắc)
+ **Cư** (không dấu) ↔ **Cử** (dấu hỏi)
+ **Thanh** (không dấu) ↔ **Thành** (dấu huyền)
+ **Lê** (không dấu) ↔ **Lệ** (dấu nặng)
+ **Huỳnh** (dấu huyền) ↔ **Huynh** (không dấu)
+ **Kim Sen** ↔ **Cẩm Sen**

---

### PHẦN 4. QUY TẮC ĐIỀU HƯỚNG FILE & QUẢN LÝ THƯ MỤC

1. **Thư mục Input & Output (Khai báo trực tiếp trong Box Chat):**
   + Đường dẫn chứa file scan đầu vào (`input`) và thư mục chứa file Excel kết quả (`output`) được khai báo trực tiếp khi giao việc (ví dụ: `input: an_hoa/input/5-22.pdf, output: an_hoa/output`).
   + **Tuyệt đối không tự suy diễn hoặc tạo folder ngoài chỉ định:** Lấy đúng file từ `input` và lưu kết quả trực tiếp vào đúng `output`.
   + **Quy tắc đặt tên file output:** Tên file `.xlsx` bắt buộc trùng khớp **100%** với tên file PDF scan đầu vào và khớp với `Số, ký hiệu hồ sơ` (ví dụ: `5-22.pdf` → `5-22.xlsx`).

2. **Thư mục File Tạm (`temp/<tên_hồ_sơ>/`):**
   + Mọi file trung gian phát sinh trong quá trình xử lý, đọc OCR và debug (`montage-*.jpg`, `ocr_index.*`, `pages/`, `data.json`, script tạm...) **bắt buộc lưu vào thư mục `temp/<tên_hồ_sơ>/` tại gốc workspace** (ví dụ: `temp/5-32/`, `temp/10-61/`).
   + Mỗi hồ sơ có một subfolder riêng trong `temp/` để khi chạy nhiều bot/subagent song song không ghi đè dữ liệu của nhau, và dễ dàng dọn sạch sau khi hoàn tất.
   + **Tuyệt đối không tạo file tạm, ảnh crop hay script nháp trực tiếp ở thư mục gốc workspace.**

3. **Xuất file `.xlsx` chuẩn mẫu & tính độc lập của Script/Bot:**
   + Ghi dữ liệu chuẩn xác vào file `.xlsx` theo cấu trúc mục lục mẫu (`7 cột A..G` cho hồ sơ hành chính thường, hoặc `8 cột A..H` — **bắt buộc dùng cột `H` tiêu đề `Hồ sơ kèm theo` đối với hồ sơ Tư pháp - Hộ tịch**, và dùng `MSHSKT` khi hồ sơ hành chính có mã số kèm theo; tuân thủ `excel_googlesheet_rules.md`). Không tự tạo cột `TSHSKT`.
   + **Khi định dạng hoặc ghi dữ liệu lên Google Sheets:** Mọi thao tác ghi cột `B`, `C`, `F`, `H` bắt buộc dùng `--value-input RAW` (không dùng `USER_ENTERED` để tránh `1-2` bị đổi thành `01-Feb` hoặc ngày tháng biến thành số serial). Khi format lại các tab đã có trên Google Sheets, luôn chạy `python tools/format_gsheet_safe.py <spreadsheet_id> --apply` (đọc trước → ghi chuỗi `RAW` → mới khóa định dạng `@` Text) theo đúng Mục 4 của `excel_googlesheet_rules.md`.
   + Các script xử lý chạy độc lập (self-contained), sử dụng đường dẫn linh hoạt, không import chéo phụ thuộc lẫn nhau giữa các luồng/bot song song.

4. **Quy tắc Highlight PDF phục vụ rà soát tay (2 Option):**
   + **Phạm vi áp dụng:** Chỉ áp dụng cho văn bản chữ in rõ để hỗ trợ rà soát cột `D` (*Tên loại và trích yếu nội dung văn bản*). **Bỏ qua văn bản viết tay** và **không cố tô** các trang/file scan mờ, khó đọc (giữ nguyên trang không tô, chỉ báo tóm tắt số trang bỏ qua khi trả kết quả, không ghi thêm vào cột `Ghi chú` của Excel).
   + **Phạm vi & màu sắc tô sáng:** Tô **cả 2 vị trí** được đưa vào cột `D` trên bản sao PDF:
     - **Màu vàng:** Phần tiêu đề / trích yếu gốc ở đầu trang.
     - **Màu xanh lá nhạt:** Tên cá nhân, hộ gia đình, công ty hoặc tổ chức chịu tác động trực tiếp được lấy từ `Điều 1` hoặc thân văn bản.
   + **Chế độ chạy mặc định:** Không tự động chạy highlight PDF (chỉ xuất `<tên_file>.xlsx`). Chỉ chạy `tools/highlight_pdf.py` khi người dùng yêu cầu rõ:
     - **Option 2 (Xuất kèm `.xlsx` và `_highlight.pdf`):** Khi người dùng yêu cầu xuất kèm PDF highlight vào thư mục `output` được chỉ định (giữ nguyên file PDF gốc ở `input/`).
     - **Option 1 (Chỉ xuất `_highlight.pdf`):** Khi người dùng yêu cầu rõ (VD: *"chỉ highlight"*, *"option 1"*), chỉ xuất `<tên_file>_highlight.pdf` vào `output`, **không** tạo file `.xlsx` và **không** ghi vào file `*_list.txt`.
   + **Lệnh chạy chuẩn (`tools/highlight_pdf.py`):**
     - Tạo từ JSON spec (khuyến nghị khi đã tách/chuẩn hóa từng trang, hỗ trợ tách rõ `title` và `body`):
       `python tools/highlight_pdf.py <input.pdf> <output/<ten_ho_so>_highlight.pdf> --spec temp/<ten_ho_so>/highlight_spec.json`
     - Tạo trực tiếp từ `.xlsx` đã xuất (Option 2 hậu kiểm):
       `python tools/highlight_pdf.py <input.pdf> <output/<ten_ho_so>_highlight.pdf> --from-xlsx <output/<ten_ho_so>.xlsx>`
     - Quét nhanh tự động tiêu đề in rõ (Option 1 không cần spec):
       `python tools/highlight_pdf.py <input.pdf> <output/<ten_ho_so>_highlight.pdf> --auto`

5. **Báo cáo hồ sơ khó, dễ sai khi tạo mục lục (`<Thư mục phường>\BAO-CAO-RA-SOAT.md`):**
   + **Nguyên tắc:** Khi tạo mục lục cho phường/xã, nếu một file PDF có độ tin cậy thấp thì vẫn làm hết file, nhưng **ghi tên file vào báo cáo rà soát** để người dùng kiểm tra lại bằng mắt.
   + **Khi nào cần báo cáo** (có một hoặc nhiều dấu hiệu sau, agent tự đánh giá mức độ):
     - **Viết tay nhiều:** số văn bản, ngày tháng, họ tên hoặc tờ số viết tay, nét chồng, sửa đè. Nếu là hồ sơ tư pháp – hộ tịch viết tay (họ tên dễ nhầm theo Phần 3) thì ghi mức độ `Cao`; hồ sơ hộ tịch đánh máy rõ thì không cần báo cáo.
     - **Scan kém:** mờ, nhòe, xén mép, lật ngược, trang chụp trùng, thiếu trang.
     - **Nhiều chỗ không chắc:** nhiều ô phải để trống theo Mục 7 Phần 1, tờ số nhảy/lùi/trùng, số văn bản lộn xộn.
   + **Nơi lưu & Định dạng:**
     - Ghi nối tiếp vào `<Thư mục phường>\BAO-CAO-RA-SOAT.md` (tạo mới nếu chưa có; không ghi trùng file đã có, chỉ cập nhật dòng cũ).
     - Mỗi file một dòng trong bảng 5 cột:
       ```markdown
       | Tên file | Loại hồ sơ | Dấu hiệu | Vị trí cần xem lại | Mức độ |
       |---|---|---|---|---|
       | `37-119-1.pdf` | Xử phạt VPHC | Viết tay số/ngày/tờ, tờ số sửa đè | Trang PDF 5, 24–25, 96, 100 | Trung bình |
       ```
     - `Mức độ`: **`Cao`** (nhiều tên người/số liệu phải để trống hoặc hộ tịch viết tay), **`Trung bình`** (một số chỗ nghi ngờ), **`Thấp`** (chỉ vài lỗi scan nhỏ).
     - Cuối phản hồi cho người dùng, nhắc ngắn gọn file nào vừa được thêm vào báo cáo.
