# CHANGELOG — ngân hàng câu hỏi AI4Industry 2026

File này là điểm vào duy nhất cho mỗi phiên làm việc mới.
Đọc mục "Quy tắc" và "Trạng thái hiện tại" là đủ để tiếp tục, không cần đọc lại cả README hay sách.

## Quy tắc viết và đọc changelog

### Cách đọc
1. Đọc "Trạng thái hiện tại" trước: đó là sự thật mới nhất, thay thế mọi mục lịch sử bên dưới nếu mâu thuẫn.
2. "Việc còn mở" là danh sách việc chưa xong; việc nào không có ở đó thì coi như chưa được yêu cầu.
3. "Quyết định đã chốt" là ý của user, không tự đổi; muốn đổi thì hỏi user trước.
4. Lịch sử chỉ đọc khi cần biết vì sao một thứ đang như vậy.

### Cách viết
1. Mỗi câu một dòng, tiếng Việt có dấu, thuật ngữ và tên file giữ nguyên.
2. Cập nhật "Trạng thái hiện tại" và "Việc còn mở" ngay sau mỗi đợt việc, không đợi cuối phiên.
3. Việc xong thì xóa khỏi "Việc còn mở" và ghi một mục lịch sử; không để dòng "đã xong" trong danh sách mở.
4. Mỗi mục lịch sử: tiêu đề `### YYYY-MM-DD — tóm tắt`, rồi các gạch đầu dòng nêu kết quả cuối (con số, file bị đổi); không kể diễn biến, không so sánh trước/sau trừ khi con số đó là kết quả (ví dụ tỉ lệ lỗi trước và sau khi sửa).
5. Mục lịch sử mới nhất nằm trên cùng.
6. Ghi rõ cái gì đã kiểm (bằng lệnh gì) và cái gì chưa kiểm.
7. Quyết định của user ghi vào "Quyết định đã chốt" kèm ngày, dùng đúng ý user nói, không suy diễn thêm.
8. Không chép nội dung README hay câu hỏi vào đây; chỉ trỏ tới file.

## Trạng thái hiện tại (cập nhật 2026-12-05)

- Vai trò của user: chỉ sinh câu hỏi theo `README.md`, không làm người chấm.
  Hệ thống RAG do một thành viên khác (Tùng) làm; phía sinh câu hỏi không cần và không nên xem code hệ thống.
- Nguồn: `Data-AI4I-Hackathon.pdf`, bản scan không có lớp chữ, 271 trang.
  Trang PDF = trang in + 15.
  Ảnh từng trang ở `work/pages/pNNN.png` (100 dpi, đọc bằng mắt/LLM thị giác).
- Đã đọc toàn bộ nội dung chương 1–5 (trang PDF 16–268) và soạn 428 câu.
- 78 câu `000351`…`000428` có `status = verified`: solver độc lập (không thấy gold) giải khớp đáp án 78/78; 350 câu cũ vẫn `pending_review`.
  Người duyệt là Claude thay user, không phải người; README dòng 291 yêu cầu người duyệt độc lập nên trường `reviewer` ghi rõ điều này.
- Phân bố: L1 78, L2 155, L3 90, L4 63, L5 42; single_choice 304, multiple_choice 90, true_false 34; chương 1: 14, 2: 154, 3: 40, 4: 194, 5: 26.
- So với mục 14 README: L4 14,7% (mục tiêu 15%), L5 9,8% (10%), multiple_choice 21% (25%), true_false 7,9% (10%).
- 78 câu L4/L5 bổ sung nằm ở `work/authoring/ext1.jsonl` (L4) và `ext2.jsonl` (L5), xếp cuối nên ID `KHANH-Q-000001`…`000350` của câu cũ không đổi; câu mới là `000351`…`000428`.
- Tỉ lệ câu một đáp án có đáp án đúng là phương án dài nhất: 30% (`sc_correct_is_longest_pct` trong `benchmark/manifest.json`).

### File và cách chạy
| Đường dẫn | Vai trò |
|---|---|
| `work/authoring/*.jsonl` | Nguồn duy nhất để sửa câu hỏi (định dạng gọn, mô tả bên dưới) |
| `work/build.py` | Kiểm tra và sinh `benchmark/`; xáo phương án theo seed cố định |
| `work/verify/*.jsonl` | Kết quả solver độc lập theo khóa `k` (lưu nội dung phương án đã chọn); câu khớp gold được build đánh `verified` |
| `work/render_pages.py` | Render lại ảnh trang từ PDF |
| `benchmark/questions/input.jsonl` | Đề đưa cho hệ thống RAG (không chứa đáp án); thư mục duy nhất phía RAG được tải |
| `benchmark/answers/gold.jsonl` | Đáp án, bằng chứng, lý do sai, theo schema mục 13 README |
| `benchmark/answers/review.md` | Bảng rà soát cho người, mỗi câu có trích dẫn và ô tick |
| `benchmark/manifest.json` | SHA256 PDF, seed, thống kê |

- Repo: `nddKhanh/ai4industry-question-bank` (private), nhánh `main`.
  PDF giáo trình và `work/pages/` không đưa lên repo (bản quyền sách, dung lượng); sau khi clone, chép PDF vào thư mục gốc rồi chạy `work/render_pages.py`.
- Môi trường: `python -m venv .venv`, cài `requirements.txt` vào `.venv`; không cài gì vào Python hệ thống.
- Build: `.venv/Scripts/python.exe work/build.py` (lỗi định dạng thì in ra và dừng, không ghi file).
- Không sửa tay `benchmark/*`; sửa trong `work/authoring/` rồi build lại.

### Định dạng gọn trong `work/authoring/*.jsonl`
- Mỗi dòng một câu: `k` (khóa ổn định, ví dụ `ch4-can-09`), `t` (`sc`/`mc`/`tf`), `lv` (1–5), `rules`, `sec`, `q`, `opt`, `ans`, `expl`, `ev` (danh sách `{p: trang PDF, quote, type?}`), `why` (lý do sai cho từng phương án sai), `mod`, tùy chọn `calc`, `steps`, `keep_order`.
- Câu `mc` phải có cụm "Chọn tất cả phương án đúng" và 2–3 đáp án; câu `tf` có đúng `{"A":"Đúng","B":"Sai"}`.
- Không dùng phương án kiểu "Cả A và B" vì build xáo thứ tự phương án.
- Viết phương án sai dài tương đương đáp án đúng; sau mỗi lần build xem `sc_correct_is_longest_pct`, giữ quanh 25–30%.
- ID xuất ra (`KHANH-Q-000001`…) được đánh theo thứ tự file và dòng, nên thêm hoặc xóa câu sẽ đổi ID; khóa `k` mới là định danh ổn định (lưu ở `source_key` trong gold).

## Việc còn mở

1. Chạy solver độc lập cho 350 câu cũ (`000001`…`000350`), cùng cách đã làm với 78 câu mới.
2. multiple_choice còn 21%, thấp hơn mức 25% của mục 14 README; cần thêm khoảng 20 câu nhiều đáp án nếu muốn đạt; user chưa chốt.
3. Chưa có: stress test (mục 10), họ câu biến thể/cache challenge (mục 9), chia split (mục 14), `knowledge_units.jsonl`, `coverage.csv`.
4. Chưa ra câu cho phụ lục thuật ngữ và các mục "Ghi chú và tài liệu tham khảo".

## Quyết định đã chốt

- 2026-12-05: User chỉ sinh câu hỏi, không làm người chấm.
- 2026-12-05: Mỗi câu phải có đáp án kèm tham chiếu cụ thể (trang, trích dẫn) để rà soát.
- 2026-12-05: Không cài gì vào Python hệ thống; dùng `.venv` và `requirements.txt`.
- 2026-12-05: Sửa lỗi "đáp án đúng là phương án dài nhất".
- 2026-12-05: Tiền tố ID tạm thời là `KHANH`; có thể đổi sau.
- 2026-12-05: Câu hỏi và đáp án tách thư mục; phía RAG (Tùng) chỉ tải `benchmark/questions/`, không đọc `benchmark/answers/`.
- 2026-12-05: Bổ sung câu L4/L5 và câu nhiều đáp án; câu mới ghi vào file riêng xếp cuối để giữ ID câu cũ.
- 2026-12-05: User không tự đọc câu hỏi; Claude thay user rà soát (solver độc lập + xử lý ghi chú của solver).

## Ghi chú về nguồn

- Trang PDF 75 (trang in 60): sách ghi Token Ring là IEEE 802.4 và Token Bus là IEEE 802.5, ngược với chuẩn thực tế; chưa ra câu về điểm này.
- Trang PDF 51 (trang in 36): sách ghi địa chỉ HDLC "4 hoặc 8 bit (tương ứng 32 hoặc 256 địa chỉ)", có vẻ in nhầm; chưa ra câu về điểm này.
- Trang PDF 65 và 197: sách viết MAP là "Manufacturing Automation Protocol" (trang 65) nhưng là "Manufacturing Message Protocol" (trang 197); chưa ra câu về điểm này.
- Trang PDF 232 (Hình 4.36): tổng độ dài các ô bức điện Foundation Fieldbus không khớp nhau giữa các lớp; chưa ra câu tính toán về điểm này.

## Lịch sử

### 2026-12-05 — Kiểm chứng 78 câu L4/L5 bằng solver độc lập
- 3 agent giải 78 câu chỉ từ đề và ảnh trang (được cho số trang bằng chứng, không thấy đáp án, giải thích, trích dẫn): khớp gold 78/78, 77 câu tin cậy cao, 1 câu trung bình.
- Kết quả lưu ở `work/verify/solver-ext.jsonl`; `work/build.py` đánh `verified` cho câu khớp, `manifest.json` thêm `stats.verified`.
- Sửa `ext-l5-09` (`000405`): phương án nêu rõ tham số cấu hình "auto-clear" (trang PDF 168), đáp án không đổi.
- Các ghi chú khác của solver không đổi đáp án và giữ nguyên câu: sách ghi k = 0,66 và 0,67 (trang 79), cáp FF loại C "một hoặc nhiều lõi" ở chữ nhưng "nhiều lõi" ở Bảng 4.9 (câu bám bảng), FF H1 251 byte sát ngưỡng 250.
- Đã kiểm: build qua validator; `git diff` cho thấy trong `input.jsonl` chỉ câu `000405` đổi.

### 2026-12-05 — Bổ sung 78 câu L4/L5
- Thêm `work/authoring/ext1.jsonl` (46 câu L4) và `ext2.jsonl` (31 câu L5, 1 câu L4): 51 câu nhiều đáp án, 18 một đáp án, 9 đúng/sai; 10 câu tính toán.
- Câu L4 nối bằng chứng liên mục, liên chương (cầu nối qua thực thể trung gian, so sánh, tổng hợp ràng buộc, tính nhiều bước); câu L5 dùng ngoại lệ, giá trị biên, thực thể dễ nhầm, tiền đề sai, thông tin thừa.
- Bằng chứng lấy lại từ trích dẫn đã đọc ở 350 câu cũ; đã đối chiếu lại ảnh trang 22.
- Đã kiểm: `work/build.py` qua validator; các phép tính (hiệu suất UART, MTBF, CSMA/CD, Shannon/Nyquist, thời gian khung Ethernet, token PROFIBUS, FF H1, hồi phục CAN) chạy lại bằng Python; `git diff` cho thấy 350 câu cũ trong `benchmark/` không đổi.

### 2026-12-05 — Tách câu hỏi và đáp án
- `work/build.py` ghi đề vào `benchmark/questions/`, gold và bảng rà soát vào `benchmark/answers/`; `manifest.json` giữ ở `benchmark/`.
- Đã kiểm: build lại, nội dung 350 câu không đổi.

### 2026-12-05 — Tạo repo
- Tạo repo private `nddKhanh/ai4industry-question-bank`, commit đầu tiên gồm README, CHANGELOG, `work/` (trừ ảnh trang) và `benchmark/`.
- `.gitignore` loại `.venv/`, `*.pdf`, `work/pages/`.

### 2026-12-05 — Cân bằng độ dài phương án
- Viết lại phương án của 148 câu một đáp án trong `work/authoring/`, nội dung đúng/sai giữ nguyên.
- Tỉ lệ đáp án đúng là phương án dài nhất: 60% trước khi sửa, 28% sau khi sửa.
- `work/build.py` thêm chỉ số `sc_correct_is_longest_pct`.
- Đã kiểm: build qua validator; chưa có người đọc lại các phương án đã viết lại.

### 2026-12-05 — Soạn 350 câu từ toàn bộ sách
- Render 271 trang thành ảnh, đọc chương 1–5, soạn câu vào `work/authoring/` (ch1, ch2a–e, ch3, ch4a–i, ch5).
- Tạo `work/build.py`, sinh `benchmark/input.jsonl`, `gold.jsonl`, `review.md`, `manifest.json`.
- Tạo `.venv`, `requirements.txt` (pymupdf), `work/render_pages.py`.
- Đã kiểm: validator của build (định dạng, số đáp án, lý do sai cho mọi phương án, trang hợp lệ); các phép tính CRC, LRC, nhồi bit, hiệu suất, MTBF chạy lại bằng Python.
