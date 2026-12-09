# Phố Tiếng Anh: tổng hợp cấu trúc game

Tài liệu này mô tả toàn bộ cấu trúc game để mang sang một phiên Claude khác (ví dụ tài khoản công ty) và làm tiếp mà không phải đọc lại từ đầu.
Cập nhật: 09/12/2026, lần 2: góc nhìn V cùng style pixel với góc trên cao, Studio v2 làm phim theo kịch bản, `studio_tool`. `sw.js` cache `pho-tieng-anh-v9`.

---

## 1. Tổng quan

- **Thể loại:** game thành phố trên một hòn đảo tròn, góc nhìn isometric 2D kiểu GTA retro, nhân vật pixel art. Người chơi học tiếng Anh qua hội thoại, việc làm, kinh doanh, nhiệm vụ.
- **Chạy ở đâu:** trình duyệt (PC và điện thoại), đưa lên GitHub Pages. Không có server, không có thư viện ngoài. Có AI (trò chuyện tự do, dịch) chỉ khi chạy trong Claude. Bản GitHub dùng câu trả lời có sẵn.
- **Ngôn ngữ giao diện:** VI / EN (`G.set.lang`). Nội dung học luôn là tiếng Anh kèm nghĩa tiếng Việt, trình độ A2–B1, bộ từ CEFR.
- **Lưu game:** `localStorage`, 3 ô lưu (`Game.SLOT`), lưu theo từng trình duyệt. Dự án Studio lưu riêng ở khoá `pta_studio`.

### File trong repo

| File | Vai trò |
|---|---|
| `index.html` | Toàn bộ game (~930 KB, ~6.900 dòng): CSS, HTML giao diện, ~31 khối `<script>`, mỗi khối là một module IIFE `var X=(function(){...})()` |
| `sw.js` | Service worker: lưu cache để chơi offline. **Mỗi lần cập nhật phải tăng `CACHE`** (hiện `v8`) |
| `manifest.webmanifest`, `icon-192.png`, `icon-512.png` | Cài như ứng dụng (PWA) |
| `vocab/` | Kho từ CEFR mở rộng (tuỳ chọn) |
| `studio_tool/` | Tool Python chạy trên máy (Windows): tạo giọng đọc cho từng câu thoại theo `*_timeline.json`, ghép vào video Studio, xuất MP4 (`Tao_phim_MP4.bat`, `studio_mux.py`) |
| `README.md` | Hướng dẫn đưa lên GitHub Pages + điều khiển |
| `GAME_STRUCTURE.md` | Tài liệu này |

---

## 2. Thứ tự module trong `index.html`

Các số dòng dưới đây chỉ là mốc tương đối và sẽ lệch dần sau mỗi lần sửa. Hãy tìm theo tên module.

| Module | Việc chính |
|---|---|
| **Pix** | Avatar pixel art 360°: rối 3D (đầu, thân, tay 2 khớp, chân 2 khớp, quần áo theo lớp) được "chụp" thành sprite cho mọi góc xoay. `Pix.render(cfg, anim, frame, yaw)`, `Pix.CYCLE`, `Pix.FPS`. Các anim: idle, walk, run, jump, ride, sit, wave, cheer, call, callwalk, sip, smoke, photo, punch, walkpunch, work, down, swim, umbwalk, umbidle. **Mới:** hậu tố `_c` (walk_c, run_c, idle_c, jump_c) là tư thế cầm đồ: tay phải co trước ngực, không vung theo bước. |
| **Vox** | Xe, đồ vật, nội thất dựng bằng khối 3D (hộp `B`, elip `E`, bánh `W`) rồi raytrace thành pixel isometric. `Vox.MODELS` / `Vox.PROPS` / `Vox.FURN` trả về danh sách khối. `Vox.SMODELS` (xe đời mới) trả về *slab spec* `{ext, zmax, slabs:[{z0,z1,top,draw(g,z,isTop)}]}` vẽ theo từng lát ngang bằng canvas. Toạ độ mô hình: x = phía trước, y = bên phải, z = lên, đơn vị px, vẽ với tỉ lệ `s:1.25`. |
| **Sfx** | Âm thanh tổng hợp bằng WebAudio (tone/noise). **Mới:** `Sfx.slide` (cửa kính trượt), `Sfx.ding(1/2)` (chuông thang máy), `Sfx.liftDoor`. |
| `WORDS_RAW` | Kho từ dạng `word|IPA|loại|nghĩa|ví dụ|CEFR|...` |
| Nội dung học | `CAFE` và các kịch bản hội thoại theo tình huống |
| **World** | Bản đồ đảo: mạng đường cong (NODES/EDGES), nhà (BUILDS), đồ vật (PROPS), vật cản (SOLIDS + lưới GRIDS), khu vực (AREAS), bãi biển, cầu tàu, đảo nhỏ. Nền vẽ theo ô (`tileCv`), sprite nhà (`buildSprite`), sprite đồ vật theo góc (`vspr`, lượng tử 10°). Hàm hay dùng: `blocked(x,y,r)`, `inside(x,y)`, `isRoad`, `nearRoad`, `addSolid`, `setView`, `dk(x,y)` (khoá chiều sâu). |
| **Weather** | Nắng / mưa (vũng nước) / tuyết (đọng trên đất, mái), sấm chớp. **Mới:** `drawSky3D` cho mưa / tuyết trong góc nhìn 3D. |
| **Traffic** | Xe chạy đúng làn bên phải, đèn giao thông, giữ khoảng cách, chuyển làn, xe buýt, taxi / Grab. `Traffic.V` (xe đang chạy), `Traffic.PARKED` (xe đỗ), `TYPES` (kích thước L/Wd, tốc độ, model), `sprite(v,yaw)` (32 hướng). **Mới:** xe máy mất người lái thì tự đỗ lại (`abandoned`), `resume()` không cho xe máy không người chạy tiếp. |
| **People** | Người đi bộ trên vỉa hè, sang đường, ngồi ghế, vào quán, gọi Grab, trẻ con, người già, dắt chó. Mode: walk, corner, toCross, waitCross, crossing, idle, sit, chat, shop, goto, toRing, waitRide, beach, stay, **studio** (do Studio điều khiển). **Mới:** `stuckWatch` + `unstick` (kẹt thì đi xuyên tạm thời), `spdK` (người nhanh người chậm), `p.doorB` (đang đi vào toà nhà nào). |
| **Game** | Vòng lặp `step(dt)`, vẽ isometric (`drawWorld`), điều khiển, camera, vào nhà liền mạch, HUD, minimap, bản đồ lớn, cài đặt, admin, cửa ra vào (`doorsUpdate`, `doorGap`), đèn xe (`lamps`, `beamMask`), tương tác (`findNear`, `addInteract`, `act`). |
| **Chat** | Trò chuyện tự do (gõ / nói). Có AI thì trả lời theo tính cách, sửa lỗi. Không có AI thì dùng kịch bản dự phòng. |
| **Panel / Quiz / Learn / WORDS / SRS** | Bảng dưới màn hình, câu hỏi nhanh có giờ (dùng cho đánh nhau, bị bắt, cạy khoá, thách đấu), hoạt động học trong từng toà nhà, ôn từ theo SRS |
| **Interior** | Nội thất từng toà nhà (không chuyển cảnh), bố trí tự động, nhiều tầng (`b.fl[n]`, `b.cur`, `FH=44`), cầu thang, thang máy, phòng khách sạn / chung cư, chó giữ nhà, người phụ trách cửa hàng. **Mới:** thang máy có cửa trượt + chuông (`liftTick`, `travel`). |
| **Items** | Túi đồ, độ hiếm, tên tiếng Anh, lục thùng rác, chợ đen |
| **Crime** | Cạy khoá, nhân chứng, vòng truy nã, cảnh sát tuần tra, bị bắt thì trả lời câu hỏi |
| **Combat** | Đấm (F), đánh nhau bằng câu hỏi nhanh, bất tỉnh → bệnh viện |
| **Jobs** | Bánh mì xe đẩy, vé số, shipper, thợ ảnh, cảnh sát tuần tra |
| **Biz** | Thuê mặt bằng, mở quán (bánh mì, phở, trà sữa, tạp hoá), nhân viên, lương, đánh giá |
| **Stocks** | Chứng khoán giả lập trong điện thoại |
| **Quests** | Nhiệm vụ ngày, nhiệm vụ phụ, người thách đấu từ vựng |
| **Phone** | Điện thoại (H): Grab, ngân hàng, Phố Gram, cứu hộ xe, chứng khoán, bảng xếp hạng |
| **Events** | Sự kiện đường phố: tông đổ đồ vật, tông xe, xe cứu hộ kéo xe, ẩu đả. **Mới:** người đi xe máy bị tông ngã xong thì lên lại xe rồi mới chạy (`remount`) |
| **Extra** | Chợ đêm, lễ hội đèn lồng, đố vui, gara (cạy khoá lấy xe), phà ra đảo, tài xế Grab cho người chơi. **Mới:** gara rỗng đi vào được (`garageWalls`, `garageView`) |
| **Litter** | NPC xả rác, nhắc nhở / nhặt rác |
| **Bots** | Người chơi ảo (tên, cấp, nghề, tiền), bảng xếp hạng |
| **View3D** | Góc nhìn 3D bằng WebGL (phím V). Xem mục 4. |
| **Title** | Màn hình chính, ô lưu, credits, cutscene mở đầu |
| **Studio** | Xưởng làm phim trong game (phím K). Xem mục 5. |
| `Game.init()` | Khởi động. Khối cuối cùng đăng ký service worker khi chạy trên https |

---

## 3. Quy ước quan trọng

- **Toạ độ thế giới:** (x, y) trên mặt đất, z lên trên, đơn vị px. Isometric: `sx = x − y`, `sy = (x + y)/2 − z`, có thêm xoay góc nhìn `World.VIEW` (0..4, có thể lẻ khi đang kéo xoay).
- **Hướng:** `v.yaw` của xe tính bằng độ trong toạ độ thế giới (`cos`, `sin`). Mặt người `p.face` / `p.yaw` là góc *isometric* tương đối với góc nhìn (`Game.isoYaw(dx,dy)`, `People.faceDir`).
- **Toà nhà `b`:** `b.toW(u,v)` / `b.toL(x,y)` đổi giữa toạ độ cục bộ (u theo chiều ngang `b.w`, v theo chiều sâu `b.d`, mặt tiền ở `v = b.d`) và thế giới. `b.doorU` là vị trí cửa trên mặt tiền. Các điểm `b.out` / `b.inn` nằm ngay ngoài / trong cửa. `b.h = 60 + (tầng − 1) × 44`.
- **Quy tắc rig nhân vật:** vẽ từ sau ra trước (bóng, đồ sau lưng, chân sau, chân trước, tay sau, thân, đồ trước thân, tay trước cùng vật cầm, đầu). Vật cầm phía trước thuộc lớp tay trước, đáy không thấp hơn hông.
- **Ngân sách vẽ:** sprite raytrace rất tốn (Pix, Vox). Mỗi khung chỉ vẽ mới vài hình (`cbud`, `World.vbudget`, `Traffic.setBudget`), còn lại mượn góc gần nhất.
- **Admin:** `G.set.admin` để hack tiền / cấp khi test.

---

## 4. Góc nhìn 3D (View3D), phím V

- `MODE`: 0 = isometric, 1 = sau lưng lệch vai, 2 = góc nhìn thứ nhất. Canvas `#gl3` (WebGL1) và `#ov3` (lớp chữ 2D).
- **Cùng style với góc trên cao (impostor):** xe, đồ vật, nội thất, người **không** dựng lưới 3D. Chúng là hình pixel vẽ bằng đúng thuật raytrace + viền mực + bảng màu của bản isometric, nhưng theo hướng và độ cao thật của camera tới từng vật:
  - `Vox.render(prims, yaw, {s:1.25, el:độ})` và `Vox.srender(spec, yaw, 1.25, el, clip)` có thêm chế độ góc cao `el` (độ, lượng tử 10/20/30/42/56). `clip` cắt theo trục x mô hình, dùng để tách xe máy phần trước / sau.
  - `Pix.render(cfg, anim, frame, yaw, pitch)` và `Game.cspr(..., pitch)`. Người đứng dùng pitch 30 (giống isometric). Người nằm / ngồi vẽ theo độ cao camera để nằm đúng trên ghế.
  - `place()`: tấm hình đặt nghiêng vuông góc tia nhìn, dời về phía camera một đoạn R (nửa bề dày vật), thu nhỏ đúng phối cảnh `(D−R)/D`. Nhờ vậy hình đúng vị trí, đúng cỡ, không lún xuống đường, che khuất đúng.
  - Cache `IMPC` (khoá: mẫu | góc | độ cao), giới hạn thời gian vẽ mỗi khung (`IMPT`). Chưa kịp vẽ thì mượn góc lệch 1 nấc. Vật quá nặng (tàu phà, đo >30ms) thì dùng lưới 3D (`HEAVY`).
  - Xe máy có người: vẽ phần xe xa camera → người lái / người ngồi sau → phần xe gần camera (cùng cách ở isometric: `Traffic.spritePart`).
- **Tỉ lệ:** `ZS = 1.35` kéo cao nhà / tầng / cửa / tường trong nhà. `PS = 0.62` thu nhỏ người. `RZ` là độ cao yên xe máy.
- **Nhà:** tường dán texture mặt tiền, mái bằng dán texture, mái dốc dựng hình. Nhà chắn camera thì ẩn (`HID`). Tuyết trên mái (`snowRoof`), mặt đất phủ tuyết bằng uniform `WS` trong shader nền, vệt bánh xe (`snow3D`).
- **Trên lầu:** chỉ vẽ toà nhà đang đứng + tường trong / trần (`shellMesh`).
- **Cửa:** `doorsGL`: kính tự động mở khe giữa (giữ hình cửa gốc 2 bên). Cửa 1-2 cánh lật vào trong.
- **Đèn:** `headlights` (blend cộng, giữ kênh alpha).
- **Mưa / tuyết:** `Weather.drawSky3D` (hạt trong không gian thế giới).
- **DoF (độ sâu trường ảnh):** khi `camOverride({..., dof:{fd, fr, mr}})`, cảnh vẽ vào framebuffer có depth texture (`WEBGL_depth_texture`), rồi `dofPass` làm mờ theo khoảng cách tới điểm lấy nét.
- **API cho Studio:** `View3D.camOverride({e, t, fov, dof})`, `camState()`, `hideMe(bool)`, `proj(x,y,z)`.

## 5. Studio v2: làm phim (phím K / nút 🎬)

Quy trình 5 tab, giống FrameForge / Faux:
1. **Ý tưởng:** nhập ý tưởng + số nhân vật, thời lượng, ngôn ngữ thoại, giọng điệu → **Copy form viết kịch bản** (`scriptPrompt()`). Form ghi rõ danh sách địa điểm có trong game (`LOCS`), hành động được phép và mẫu trả lời.
2. **Kịch bản:** dán kịch bản theo mẫu (`TIÊU ĐỀ:` / `NHÂN VẬT: - Tên | nam/nữ | ngoại hình` / `CẢNH n: mã địa điểm | thời gian | thời tiết` / `(hành động)` / `Tên: thoại [cảm xúc]`). `parse()` gán mã cho mỗi câu thoại (`C1-L0`...).
3. **Đạo diễn:**
   - **Tự đạo diễn** (`autoDirect`), luật quay dựng có sẵn: mở cảnh bằng EWS/WS góc cao; câu thoại đầu dùng 2S; sau đó shot / ngược shot qua vai (OTS) giữ trục 180°; câu cảm xúc dùng CU + push; chèn shot phản ứng; hành động di chuyển dùng FS + tracking; kết cảnh kéo ra WS. Mỗi shot có `note` giải thích lý do.
   - **Copy form đạo diễn** (`directorPrompt`): kịch bản có mã thoại + kiến thức cỡ cảnh / góc / chuyển động / DoF + JSON mẫu. Claude chỉ được trả **mã thoại**, không được viết lại lời. `importDirector()` kiểm tra: bỏ mã lạ, báo đảo thứ tự, tự thêm shot cho câu bị bỏ sót.
4. **Cảnh quay:** danh sách shot theo cảnh. Sửa được cỡ cảnh (EWS, WS, FS, MS, MCU, CU, ECU, 2S, OTS), góc (eye, high, low, bird), hướng (front, q, profile, back), chuyển động (static, push, pull, pan, orbit, crane, track), nhân vật, lấy nét, xoá phông, thời lượng, hành động; xem thử từng shot, nhân bản, đổi thứ tự, xoá.
5. **Xuất:** phát toàn bộ phim (thời gian / thời tiết theo cảnh, dàn dựng vị trí tự động `block()`, camera tính theo cỡ cảnh `camFor()`), quay `MediaRecorder` 1280×720 (mp4 nếu Chrome hỗ trợ, không thì webm). Tải về: video + `*_timeline.json` (thời điểm thật của từng câu theo đồng hồ quay) + `.srt`. Sau đó chạy `studio_tool/Tao_phim_MP4.bat`: edge-tts (vi: HoaiMy / NamMinh, en: Jenny / Guy; cảm xúc chỉnh tốc độ / cao độ; không có mạng thì dùng giọng Windows) → FFmpeg ghép → `*_final.mp4`.
- Dữ liệu lưu ở `localStorage['pta_studio2']`, lưu / mở dự án bằng `.json`.

## 6. Những gì đã sửa

**Lần 2 (09/12/2026)**
- Góc nhìn V cùng style pixel với góc trên cao (xem mục 4). Hết xe bị sọc, người nằm ghế đúng, người lái xe máy không bị đè (tách xe trước / sau ở cả 2 góc nhìn).
- Góc trên cao: xe đỗ / đồ vật không còn "xoay theo" khi xoay camera (không mượn hình lệch xa nữa, `Traffic.sprite`, `World.vspr`).
- Cửa kính tự động: không vẽ cánh ra ngoài khung nên không đè lên tường, hình cửa gốc 2 bên vẫn giữ.
- NPC quay mặt theo hướng thực sự đang bước (làm mượt), không còn nhìn vào tường rồi trôi ngang. Đi tới đích theo đường phố (`chaseTo`), không cắt thẳng xuyên nhà.
- Bot người chơi: không xuyên nhà, ban đêm có thể đi cạy nhà (`startBurgle`). Gặp công an thì bị phạt tiền hoặc lao động công ích. Bot nói câu theo tình huống (mưa, tuyết, đêm, sáng, hết tiền, giàu, gặp người chơi, bị lái xe ẩu suýt tông) (`ctxLine`).
- Giao thông: kẹt vòng giữa ngã tư thì xe số thứ tự lớn lùi lại nhường. Chỉ đi xuyên khi ở xa ngoài tầm nhìn hoặc kẹt rất lâu.
- Tuyết: phủ đúng 2 mặt dốc / mặt mái bằng. Vệt bánh xe trên tuyết mờ dần trong 50 giây (bộ đệm 700 đoạn, cập nhật 8 lần/giây).

**Lần 1 (09/12/2026)**
- Tỉ lệ nhà / người / xe trong góc nhìn V, mưa tuyết rơi đúng, đèn xe, trên lầu không thấy bên dưới, Shift không xuyên tường, xe máy không người, NPC kẹt tự thoát, tốc độ NPC khác nhau, tương tác cần không bị tường chắn, tư thế cầm đồ, 3 loại cửa, thang máy có cửa + chuông, gara đi vào được, đèn cửa sổ đêm không lệch.

## 7. Việc còn có thể làm tiếp

- Đèn cửa sổ ban đêm trong góc nhìn 3D.
- Đồ cầm trên tay NPC trong góc nhìn 3D.
- Studio: xe làm "diễn viên" (lái theo đường), nhạc nền theo cảm xúc cảnh, nhiều kiểu dàn dựng (ngồi bàn, đi song song), chuyển cảnh mờ dần.
- `studio_tool`: thêm lựa chọn giọng VieNeu local.

## 8. Cách test nhanh

- Mở `index.html` bằng trình duyệt (hoặc GitHub Pages). V: đổi góc nhìn, K: Studio, Esc: cài đặt (bật admin để hack tiền / cấp).
- Trong console: `View3D.set(1)` (bật 3D), `Weather.set('rain',60)`, `Game.G.minute=21*60` (ban đêm), `Traffic.V` / `People.P` để xem xe / người.
