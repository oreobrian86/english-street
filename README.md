# Phố Tiếng Anh 🏙️

Game thành phố đảo học tiếng Anh, phong cách GTA retro. Chạy trực tiếp trên trình duyệt, cả máy tính lẫn điện thoại.

## Đưa game lên GitHub Pages (miễn phí, không cần biết code)

1. Vào https://github.com, đăng nhập (chưa có tài khoản thì bấm **Sign up**).
2. Bấm dấu **+** góc trên bên phải → **New repository**.
   - *Repository name*: `pho-tieng-anh`
   - Chọn **Public**
   - Bấm **Create repository**.
3. Trong trang repo vừa tạo, bấm dòng **uploading an existing file**.
4. Giải nén file zip, kéo **tất cả file và thư mục bên trong** (`index.html`, `sw.js`, `manifest.webmanifest`, 2 file icon, thư mục `vocab`) vào trang web → bấm **Commit changes**.
   - Lưu ý: kéo các file bên trong, không kéo cả thư mục bên ngoài.
5. Vào **Settings** → menu trái chọn **Pages**.
   - *Source*: **Deploy from a branch**
   - *Branch*: **main**, thư mục **/ (root)** → **Save**.
6. Đợi 1–2 phút, tải lại trang Pages. Địa chỉ game có dạng:
   `https://<tên-tài-khoản-của-bạn>.github.io/pho-tieng-anh/`
   Gửi link này cho bạn bè là chơi được.

## Chơi trên điện thoại
- Mở link bằng Chrome (Android) hoặc Safari (iPhone), xoay ngang máy.
- **Cài như ứng dụng**: Chrome → menu ⋮ → *Thêm vào màn hình chính* (Safari: nút Chia sẻ → *Thêm vào MH chính*). Sau lần mở đầu tiên, game mở được cả khi mất mạng.
- Điều khiển: cần gạt bên trái để đi; các nút bên phải: ⟲ ⟳ xoay camera (giữ để xoay liên tục), 🏃 bật/tắt chạy, ⤒ nhảy (trong xe là còi), ✊ đấm (trong xe là xuống xe). Chụm/mở 2 ngón để zoom. Các hành động (nói chuyện, vào nhà…) hiện thành nút ở giữa dưới màn hình.

## Điều khiển trên máy tính
WASD / mũi tên: đi · Shift: chạy · Space: nhảy · E/R/T/Y: hành động · F: đấm / xuống xe · G: đèn xe · I: túi đồ · M: bản đồ · H: điện thoại · V: đổi góc nhìn (isometric / 3D sau lưng) · K: Studio làm phim · Esc: cài đặt · lăn chuột: zoom · giữ chuột phải kéo ngang: xoay camera.

## Studio làm phim (phím K / nút 🎬)
Dùng chính thành phố trong game để dựng phim hoạt hình 2.5D: thêm diễn viên (avatar của bạn, NPC gần nhất, người ngẫu nhiên), thêm cảnh quay bằng góc camera 3D hiện tại (camera đầu → camera cuối), gán hành động (đi / chạy tới điểm đánh dấu, nói thoại có phụ đề + giọng đọc, vẫy tay, ngồi, đấm...), bấm Phát thử hoặc Xuất video (.webm 1280×720). Dự án tự lưu trong trình duyệt, có thể Lưu file / Mở file .json.

## Lưu ý
- Tiến độ được lưu **trên từng máy/trình duyệt** (3 ô lưu). Mỗi người chơi có tiến độ riêng.
- Tính năng AI (bình luận Phố Gram thông minh, trò chuyện tự do, tự dịch từ mới) chỉ có khi chơi bản trên Claude. Bản GitHub dùng câu trả lời có sẵn, vẫn chơi đầy đủ.
- Giọng đọc tiếng Anh dùng giọng có sẵn của trình duyệt hoặc điện thoại.
- Kho từ CEFR mở rộng: xem `vocab/README.md`.

## Cập nhật game sau này
Thay file `index.html` mới (Add file → Upload files → Commit). Mở `sw.js`, tăng số phiên bản (hiện là `pho-tieng-anh-v8`) để điện thoại tải bản mới thay vì bản đã lưu.
