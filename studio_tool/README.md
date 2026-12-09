# Studio Tool: ghép giọng đọc, xuất phim MP4

Trình duyệt không thu được giọng đọc vào video, nên phần tiếng làm bằng tool nhỏ chạy trên máy Windows.

## Cách dùng

1. Trong game, mở **Studio (phím K)**, đi theo 5 bước, rồi bấm **⏺ Xuất phim 1080p** (có thanh tiến độ, để đó làm việc khác được, đừng đóng tab).
   Trình duyệt sẽ tải về 3 file:
   - video phim `.webm` 1920×1080, 30 khung/giây (nút "Xuất phim 1080p", dựng từng khung, không cần ngồi xem), chưa có tiếng. Nút "Quay trực tiếp" cũ vẫn còn (mp4/webm 1280×720)
   - `<tên>_timeline.json`: thời điểm, người nói, nội dung, cảm xúc của từng câu thoại
   - `<tên>.srt`: phụ đề
2. Bấm đúp **`Tao_phim_MP4.bat`** rồi chọn file video. File timeline cùng tên sẽ được tự tìm.
3. Kết quả là file `<tên>_final.mp4` (H.264 + AAC) nằm cạnh file video.

## Lần đầu chạy
- Cần **Python** (python.org, nhớ tick *Add python.exe to PATH*).
- Tool tự cài `edge-tts` và `pyttsx3`. Nếu máy chưa có **FFmpeg**, tool tự cài bằng `winget`, sau đó bạn chạy lại file `.bat`.

## Giọng đọc
- Tiếng Việt: nữ **HoaiMy**, nam **NamMinh**. Tiếng Anh: nữ **Jenny**, nam **Guy** (edge-tts, miễn phí, cần mạng).
- Tool chọn giọng theo giới tính nhân vật trong kịch bản và ngôn ngữ của câu thoại.
- Cảm xúc ghi trong kịch bản ([vui], [buồn], [giận], [ngạc nhiên], [sợ]) làm giọng nhanh / chậm, cao / thấp hơn.
- Câu đọc dài hơn thời lượng trên hình thì tool đọc nhanh hơn một chút, tối đa 1.35 lần.
- Khi không có mạng, tool dùng giọng có sẵn của Windows.
- Muốn dùng giọng VieNeu hoặc TTS local khác: sửa hàm `make_voice` trong `studio_mux.py`.

## Chạy bằng dòng lệnh
```
python studio_mux.py "Ly_Ca_Phe_Ngay_Mua.webm" "Ly_Ca_Phe_Ngay_Mua_timeline.json"
```
