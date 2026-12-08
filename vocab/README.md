# Kho từ CEFR mở rộng (không bắt buộc)

Game đã có sẵn khoảng 550 nghĩa từ có tiếng Việt. Hai file CEFR dưới đây **đã được tải sẵn** vào thư mục này (nếu lỡ xoá, tải lại theo link và giữ nguyên tên file):

| File | Nội dung | Tải ở đâu |
|---|---|---|
| `cefrj-vocabulary-profile-1.5.csv` | CEFR-J Wordlist, cấp A1–B2 | https://github.com/openlanguageprofiles/olp-en-cefrj |
| `octanove-vocabulary-profile-c1c2-1.0.csv` | Octanove Vocabulary Profile, cấp C1–C2 | (cùng trang trên) |

Cách tải: mở trang trên → bấm vào tên file → bấm nút **Download raw file** (biểu tượng mũi tên xuống).

Hai file này chỉ có từ + loại từ + cấp độ, **chưa có nghĩa tiếng Việt**, nên game dùng chúng cho kiểu câu "nghe rồi chọn cách viết đúng".

## words_vi.txt — kho từ có nghĩa tiếng Việt (đã có sẵn, ~10.500 mục)
- **Phần 1** – 3.700 từ/cụm từ tách từ bộ PDF từ vựng IELTS của Nguyễn Huyền (ielts-nguyenhuyen.com), IELTS Band 9 Vocab Secrets và Oxford 5000 (B2/C1), có câu ví dụ song ngữ khi tài liệu có.
- **Phần 2** – 6.700 từ của CEFR-J (A1–B2) và Octanove (C1–C2) đã thêm nghĩa tiếng Việt:
  - A1–A2: nghĩa được biên soạn lại theo nghĩa thông dụng nhất.
  - B1–C2: nghĩa lấy từ **Từ điển Anh–Việt của Hồ Ngọc Đức** (Free Vietnamese Dictionary Project, giấy phép GNU GPL), kèm phiên âm và ví dụ của từ điển. Từ điển này khá cũ nên khoảng 1/10 nghĩa có thể chưa phải nghĩa thông dụng nhất — gặp nghĩa lạ thì sửa thẳng trong file.
- Mục trùng giữa các nguồn đã gộp, giữ bản đầy đủ nhất. Từ đã có trong 550 từ gốc của game thì bỏ.

⚠️ Phần 1 lấy từ tài liệu có bản quyền (ebook IELTS Nguyễn Huyền, Oxford University Press). GitHub Pages miễn phí chỉ chạy với repo công khai nên ai có link đều tải được file này — cân nhắc trước khi đưa lên.

Muốn tự thêm từ: mở `words_vi.txt` bằng Notepad, thêm dòng mới, các cột cách nhau bằng dấu `|` (dòng bắt đầu bằng `#` là ghi chú):

```
từ|phiên âm|loại từ|nghĩa tiếng Việt|câu ví dụ|cấp độ|định nghĩa tiếng Anh|dịch câu ví dụ
settle||v|định cư|He settled on the island last year.|B2|to start living somewhere permanently|Anh ấy định cư trên đảo năm ngoái.|Housing
```
Cột cuối (chủ đề) không bắt buộc. Bỏ trống cột nghĩa tiếng Việt thì từ đó chỉ dùng cho câu đánh vần.

## Ghi nguồn (bắt buộc khi dùng 2 file CSV)
- The CEFR-J Wordlist Version 1.5. Compiled by Yukio Tono, Tokyo University of Foreign Studies. Retrieved from http://www.cefr-j.org/download.html
- Octanove Vocabulary Profile C1/C2 (ver 1.0), Octanove Labs — Creative Commons Attribution-ShareAlike 4.0 (CC BY-SA 4.0).
- Từ điển Anh–Việt (anhviet109K) – Hồ Ngọc Đức, The Free Vietnamese Dictionary Project, GNU GPL.
