# Phố Tiếng Anh: tổng hợp cấu trúc game

Tài liệu này mô tả toàn bộ cấu trúc game để mang sang một phiên Claude khác (ví dụ tài khoản công ty) và làm tiếp mà không phải đọc lại từ đầu.
Cập nhật: 09/12/2026, lần 3: tối ưu hiệu năng (đo bằng `?perf=1`, raytrace chuyển sang Web Worker), sửa góc nhìn V (xe, đồ vật, gara, cột đèn, góc tường), cửa, đèn cửa sổ đêm, biểu cảm + khẩu hình khi nói, Studio xuất phim từng khung 1080p. `sw.js` cache `pho-tieng-anh-v10`.

---

## 1. Tổng quan

- **Thể loại:** game thành phố trên một hòn đảo tròn, góc nhìn isometric 2D kiểu GTA retro, nhân vật pixel art. Người chơi học tiếng Anh qua hội thoại, việc làm, kinh doanh, nhiệm vụ.
- **Chạy ở đâu:** trình duyệt (PC và điện thoại), đưa lên GitHub Pages. Không có server, không có thư viện ngoài. Có AI (trò chuyện tự do, dịch) chỉ khi chạy trong Claude. Bản GitHub dùng câu trả lời có sẵn.
- **Ngôn ngữ giao diện:** VI / EN (`G.set.lang`). Nội dung học luôn là tiếng Anh kèm nghĩa tiếng Việt, trình độ A2–B1, bộ từ CEFR. **Riêng Studio làm phim là nội dung giải trí độc lập, không gắn với việc học** (form viết kịch bản không còn yêu cầu A2–B1).
- **Lưu game:** `localStorage`, 3 ô lưu (`Game.SLOT`), lưu theo từng trình duyệt. Dự án Studio lưu riêng ở khoá `pta_studio`.

### File trong repo

| File | Vai trò |
|---|---|
| `index.html` | Toàn bộ game (~1 MB, ~7.350 dòng): CSS, HTML giao diện, 32 khối `<script>`, mỗi khối là một module IIFE `var X=(function(){...})()` |
| `sw.js` | Service worker: lưu cache để chơi offline. **Mỗi lần cập nhật phải tăng `CACHE`** (hiện `v10`) |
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
| **Pix** | Avatar pixel art 360°: rối 3D (đầu, thân, tay 2 khớp, chân 2 khớp, quần áo theo lớp) được "chụp" thành sprite cho mọi góc xoay. `Pix.render(cfg, anim, frame, yaw, pitch, res)`: `res` 1/2/3 = độ phân giải (cận cảnh trong phim dùng 3, khung 56×64 thành 168×192). `anim` có thể là `"walk@happy@3"` = anim @ biểu cảm (happy, sad, angry, surprised, scared, shout...) @ khẩu hình (0 khép, 1 hé, 2 mở, 3 đang nói). Có lông mày + mắt + miệng theo biểu cảm. `Pix.CYCLE`, `Pix.FPS`. Các anim: idle, walk, run, jump, ride, sit, wave, cheer, call, callwalk, sip, smoke, photo, punch, walkpunch, work, down, swim, umbwalk, umbidle. **Mới:** hậu tố `_c` (walk_c, run_c, idle_c, jump_c) là tư thế cầm đồ: tay phải co trước ngực, không vung theo bước. |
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
| **SpriteWorker** | (Mới, đặt ngay trước View3D) 1–4 Web Worker tạo từ Blob chứa mã Pix + Vox (có shim OffscreenCanvas). `SpriteWorker.ask({k:'pix'|'vr'|'sr', ...}, cb)` trả về `ImageBitmap`. Tối đa 24 việc đang chờ. Không có Worker / OffscreenCanvas thì tự quay về vẽ trên luồng chính. |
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
- **Ngân sách vẽ:** sprite raytrace rất tốn (Pix, Vox). Mỗi khung chỉ vẽ mới vài hình (`cbud`, `World.vbudget`, `Traffic.setBudget`), còn lại mượn góc gần nhất. Trong góc nhìn V việc raytrace đi qua `SpriteWorker` (không chặn luồng chính).
- **Đo hiệu năng:** mở `index.html?perf=1` (hoặc F4). Ô FPS hiện ms/giây của từng phần: `sim` (Game.step logic), `draw` (vẽ isometric), `v3d` (View3D), `vox` / `svox` / `pix` (raytrace luồng chính), `wk#` (số việc gửi worker), số draw call + số hình trong cache. Đối tượng `PERF.add(key, ms)` dùng chung.
- **Admin:** `G.set.admin` để hack tiền / cấp khi test.

---

## 4. Góc nhìn 3D (View3D), phím V

- `MODE`: 0 = isometric, 1 = sau lưng lệch vai, 2 = góc nhìn thứ nhất. Canvas `#gl3` (WebGL1) và `#ov3` (lớp chữ 2D).
- **Cùng style với góc trên cao (impostor):** (lần 3 viết lại khối này) xe, đồ vật, nội thất, người **không** dựng lưới 3D. Chúng là hình pixel vẽ bằng đúng thuật raytrace + viền mực + bảng màu của bản isometric, nhưng theo hướng và độ cao thật của camera tới từng vật:
  - `Vox.render(prims, yaw, {s:1.25, el:độ})` và `Vox.srender(spec, yaw, 1.25, el, clip)` có thêm chế độ góc cao `el` (độ, lượng tử 10/20/30/42/56). `clip` cắt theo trục x mô hình, dùng để tách xe máy phần trước / sau.
  - `Pix.render(cfg, anim, frame, yaw, pitch)` và `Game.cspr(..., pitch)`. Người đứng dùng pitch 30 (giống isometric). Người nằm / ngồi vẽ theo độ cao camera để nằm đúng trên ghế.
  - `place()`: tấm hình đặt nghiêng vuông góc tia nhìn, dời về phía camera một đoạn R (nửa bề dày vật), thu nhỏ đúng phối cảnh `(D−R)/D`. Nhờ vậy hình đúng vị trí, đúng cỡ, không lún xuống đường, che khuất đúng.
  - Cache `IMPC` (khoá: mẫu | góc | độ cao | trạng thái bánh), dọn theo LRU (`impGC`). `impGet(key, make, msg)` gửi việc cho worker, trong lúc chờ thì `impNear` mượn hình cùng mẫu lệch tối đa 2 nấc góc. Độ cao lượng tử `EQ=[8,16,24,32,42,54]`, người `EQP=[10,20,30]`. Xe gần (<260) dùng bước 5,625° (64 hướng), xa dùng 11,25°.
  - `place(cv, ox, oy, x, y, z, eq, R, sc, ea)`: tấm hình nghiêng theo độ cao thật `ea`, kéo dãn dọc `cos(ea)/cos(eq)` để bù sai lệch lượng tử → **chiều cao cột đèn / cột điện / gara không đổi khi xoay camera**. Mảng đỉnh dùng lại (`IARR`), không cấp phát mỗi khung.
  - **Đồ vật đứng yên (ghế công viên, thùng rác, trụ cứu hoả, hàng rào, gara):** dùng hướng thế giới thật của vật (`vsrc/vname/varg` lưu khi tạo prop) nên **không còn xoay theo camera**. Gara: chỉ đặt nếu không có gara khác trong 130px; tầm hiển thị gara / vật lớn 140.
  - **Xe:** cỡ xe trong V nhân `VSC=0.8` (không còn to bằng người). Bánh trước bẻ lái theo độ cong quãng đường (`Traffic.wheel(v)` → [góc bẻ, pha lăn]; người chơi bấm A/D cũng bẻ), bánh lăn theo quãng đường (khoá cache có `|sb rb`). Xe máy: phần xa camera → người lái (đặt ở `z0 + RZ·VSC`, không lơ lửng) → phần gần camera.
  - Người: `personImg(cfg, ck, anim, fr, yaw, pitch, res)` (cache `PIMC`, qua worker). Khi Studio đang phát / xuất thì dùng `res` 3/2/1 theo khoảng cách → cận cảnh không vỡ.
  - Xe máy có người: vẽ phần xe xa camera → người lái / người ngồi sau → phần xe gần camera (cùng cách ở isometric: `Traffic.spritePart`).
- **Tỉ lệ:** `ZS = 1.35` kéo cao nhà / tầng / cửa / tường trong nhà. `PS = 0.62` thu nhỏ người. `RZ` là độ cao yên xe máy.
- **Nhà:** tường kéo dài 1,5 đơn vị qua góc nên **không còn lỗ ở góc 90°**. Ban đêm tường dùng `World.facadeNight(cv, b, wi)`: ô cửa sổ sáng có alpha 0,75 → shader `FS2` coi alpha < 0,9 là phát sáng (không bị tối theo đêm, sương mù chỉ 40%). Nền / biển vẽ với `depthMask(false)` để hình không lún. Tường dán texture mặt tiền, mái bằng dán texture, mái dốc dựng hình. Nhà chắn camera thì ẩn (`HID`). Tuyết trên mái (`snowRoof`), mặt đất phủ tuyết bằng uniform `WS` trong shader nền, vệt bánh xe (`snow3D`).
- **Trên lầu:** chỉ vẽ toà nhà đang đứng + tường trong / trần (`shellMesh`).
- **Cửa (cả 2 góc nhìn, viết lại lần 3):** `doorKind`: tầng trệt kính → `auto` (2 tấm kính trượt sang 2 bên, nằm trong khung cửa, **không cắt vào tường**); còn lại `double` (2 cánh gỗ / kính lật vào trong, cắt theo đúng lỗ cửa, khung `#4a3a2a`, cánh gỗ `#8a5a3a` cho nhà ở, kính `#9cc4d8` cho cửa hàng). Chiều cao lỗ cửa lấy từ texture mặt tiền (`b.doorH`). Isometric: `doorGap`; 3D: `doorsGL`.
- **Đèn:** `headlights` (blend cộng, giữ kênh alpha).
- **Mưa / tuyết:** `Weather.drawSky3D` (hạt trong không gian thế giới).
- **DoF (độ sâu trường ảnh):** khi `camOverride({..., dof:{fd, fr, mr}})`, cảnh vẽ vào framebuffer có depth texture (`WEBGL_depth_texture`), rồi `dofPass` làm mờ theo khoảng cách tới điểm lấy nét.
- **Chữ trên đầu NPC trong V:** `label()` / `bubble()` cỡ ≥15px monospace, viền mực giống style pixel (không còn chữ nhỏ).
- **API cho Studio:** `View3D.camOverride({e, t, fov, dof})`, `camState()`, `hideMe(bool)`, `proj(x,y,z)`, `forceSize(w,h)` (ép khung vẽ 1920×1080 khi xuất phim; `forceSize(null)` để trả lại), `stats()`.

## 5. Studio v2: làm phim (phím K / nút 🎬)

Quy trình 5 tab, giống FrameForge / Faux:
1. **Ý tưởng:** nhập ý tưởng + số nhân vật, thời lượng, ngôn ngữ thoại, giọng điệu → **Copy form viết kịch bản** (`scriptPrompt()`). Form ghi rõ danh sách địa điểm có trong game (`LOCS`), hành động được phép và mẫu trả lời.
2. **Kịch bản:** dán kịch bản theo mẫu (`TIÊU ĐỀ:` / `NHÂN VẬT: - Tên | nam/nữ | ngoại hình` / `CẢNH n: mã địa điểm | thời gian | thời tiết` / `(hành động)` / `Tên: thoại [cảm xúc]`). `parse()` gán mã cho mỗi câu thoại (`C1-L0`...).
3. **Đạo diễn:**
   - **Tự đạo diễn** (`autoDirect`), luật quay dựng có sẵn: mở cảnh bằng EWS/WS góc cao; câu thoại đầu dùng 2S; sau đó shot / ngược shot qua vai (OTS) giữ trục 180°; câu cảm xúc dùng CU + push; chèn shot phản ứng; hành động di chuyển dùng FS + tracking; kết cảnh kéo ra WS. Mỗi shot có `note` giải thích lý do.
   - **Copy form đạo diễn** (`directorPrompt`): kịch bản có mã thoại + kiến thức cỡ cảnh / góc / chuyển động / DoF + JSON mẫu. Claude chỉ được trả **mã thoại**, không được viết lại lời. `importDirector()` kiểm tra: bỏ mã lạ, báo đảo thứ tự, tự thêm shot cho câu bị bỏ sót.
4. **Cảnh quay:** danh sách shot theo cảnh. Sửa được cỡ cảnh (EWS, WS, FS, MS, MCU, CU, ECU, 2S, OTS), góc (eye, high, low, bird), hướng (front, q, profile, back), chuyển động máy học từ FrameForge 2D (`MOVES`: still, dolly_in, dolly_out, pan_left, pan_right, tilt_up, tilt_down, orbit_left, orbit_right, crane_up, push_pan, float, shake, track; tên cũ static/push/pull/pan/orbit/crane đổi qua `MOVE_OLD`), **cường độ máy `k`** (0,2–2), có nhịp thở cầm tay nhẹ + ease hình sin, nhân vật, lấy nét, xoá phông, thời lượng, hành động; xem thử từng shot, nhân bản, đổi thứ tự, xoá.
5. **Xuất (lần 3):** nút **Xuất phim 1080p** = `exportOffline()`: dựng **từng khung** 1920×1080, 30 khung/giây, không phụ thuộc tốc độ máy (`window.__OFFLINE=true` dừng vòng lặp rAF; mỗi khung gọi `stepFilm(1/30)` rồi `Game.step(1/30)`, `View3D.forceSize`, `IMPT=Infinity` để mọi hình được vẽ đủ, không mượn góc). Ghép canvas GL + lớp chữ → `VideoFrame` → `VideoEncoder` VP9 (không có thì VP8) 14 Mbps, keyframe mỗi 60 khung → muxer WebM tự viết (`webm()`, EBML). Có lớp tiến độ `#stOff` + nút Huỷ, không cần ngồi xem. Tải về `.webm` + timeline (theo thời gian phim) + `.srt`. Trình duyệt không có WebCodecs thì quay về cách cũ. Nút **Quay trực tiếp** giữ cách cũ: phát toàn bộ phim (thời gian / thời tiết theo cảnh, dàn dựng vị trí tự động `block()`, camera tính theo cỡ cảnh `camFor()`), quay `MediaRecorder` 1280×720 (mp4 nếu Chrome hỗ trợ, không thì webm). Tải về: video + `*_timeline.json` (thời điểm thật của từng câu theo đồng hồ quay) + `.srt`. Sau đó chạy `studio_tool/Tao_phim_MP4.bat`: edge-tts (vi: HoaiMy / NamMinh, en: Jenny / Guy; cảm xúc chỉnh tốc độ / cao độ; không có mạng thì dùng giọng Windows) → FFmpeg ghép → `*_final.mp4`.
- **Hậu kỳ trong khung (`after()`):** chỉnh màu theo giờ (soft-light: sáng / hoàng hôn / đêm), vignette (cache `VIG`), mờ dần khi đổi cảnh (`PLAY.fade`), viền đen điện ảnh.
- **Biểu cảm + khẩu hình:** `exprOf(emo, text)` từ nhãn cảm xúc / dấu câu → `p.ex`; khi đang nói `talkT>0` miệng đổi 0-1-2-3 theo nhịp; mỗi khung `p.anim = anim + '@' + ex + '@' + mo`.
- **Tự đạo diễn (lần 3):** nhóm chuyển động `CAMS` (toàn, thoại, đối đầu, cận, phản ứng, di chuyển, kết) xoay vòng để shot liền nhau không lặp chuyển động; không để 2 shot cùng cỡ liền nhau (tránh nhảy hình); câu cảm xúc mạnh dùng CU/MCU + dolly_in mạnh, góc thấp khi giận, góc cao khi buồn / sợ; shot phản ứng sau câu cảm xúc và mỗi 2 câu; va chạm dùng góc thấp + rung máy. Form đạo diễn yêu cầu nhịp 2–4 giây / shot và có trường `k`.
- `stepFilm(dt)` tách khỏi `tick()` để dùng chung cho xem trực tiếp và xuất từng khung. `Studio.hires` (đang phát / xuất), `Studio.offline` (đang xuất từng khung).
- Dữ liệu lưu ở `localStorage['pta_studio2']`, lưu / mở dự án bằng `.json`.

## 6. Những gì đã sửa

**Lần 3 (09/12/2026): hiệu năng + lỗi**

Đo bằng Chrome headless (SwiftShader, không GPU thật), đơn vị: mili-giây CPU luồng chính trong mỗi giây chơi (càng thấp càng tốt):

| Tình huống | Trước | Sau | Ghi chú |
|---|---|---|---|
| Isometric giờ cao điểm: vẽ (`draw`) | 52,6 | 54,6 | ngang nhau (thêm đèn cửa sổ / cửa mới) |
| Isometric mưa: vẽ | 66,6 | 55,0 | −17% |
| Isometric xoay camera: vẽ | 140,6 | 99,8 | −29% |
| V đứng yên: View3D | 113,9 | 68,9 | −40%; raytrace xe/đồ vật luồng chính 45,6 → 0 (sang worker) |
| V xoay camera: View3D | 161,8 | 121,2 | −25%; raytrace 78,4 → 0; draw call 74 → 61 |
| V + DoF | GPU-bound | GPU-bound | SwiftShader không đo được, cần máy thật |

Các lỗi đã sửa:
- Tên NPC trên đầu và trong khung chat không khớp (Tuấn / Lộc): mã bạn bè của người lạ gồm cả tên (`'g'+id+'_'+tên`), đổi tên thì làm mới.
- Biểu cảm + cử động miệng khi nói (game và phim). Chữ NPC trong V to, đúng style.
- Đèn cửa sổ ban đêm sáng rõ: isometric đục lỗ + quầng sáng trong lớp đêm (`winMask`, `winLights`), 3D phát sáng.
- Cửa tự động không cắt tường; cửa 1-2 cánh đúng texture khi mở; kính trượt / gỗ lật đúng loại.
- Bot không còn xoay qua xoay lại (chỉ tính lại đường khi đích đổi hoặc kẹt 4 giây, bỏ điểm đường đã đi qua). Bot không lặp câu (cách nhau ≥12 giây, cùng câu ≥120 giây; câu bị phạt / lao động công ích vẫn nói).
- Góc nhìn V: xe đủ góc (64 hướng khi gần) nên không giật; xe không đè hình nhau; xe nhỏ lại; bánh lăn + bẻ lái theo khúc cua; người ngồi xe máy không lơ lửng; ghế / thùng rác / trụ nước / hàng rào / gara không xoay theo camera; 2 gara không chồng nhau, gara không biến mất khi xoay; cột đèn / cột điện không đổi chiều cao; góc nhà không thủng.
- Studio: phim là nội dung riêng; cận cảnh nét (res 3); chuyển động máy kiểu FrameForge; chỉnh màu, vignette, chuyển cảnh mờ; xuất từng khung 1080p không giật, không cần ngồi xem.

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

- Nếu muốn mượt hơn nữa trên máy yếu: chuyển toàn bộ vẽ isometric sang WebGL (hiện vẫn là Canvas2D), hoặc đóng gói thành app (xem đề xuất trong báo cáo lần 3: Tauri/Electron bọc web, hoặc port sang Godot).
- Xuất phim: chưa có tiếng trong file .webm (giọng vẫn ghép bằng `studio_tool`).
- Đồ cầm trên tay NPC trong góc nhìn 3D.
- Studio: xe làm "diễn viên" (lái theo đường), nhạc nền theo cảm xúc cảnh, nhiều kiểu dàn dựng (ngồi bàn, đi song song), chuyển cảnh mờ dần.
- `studio_tool`: thêm lựa chọn giọng VieNeu local.

## 8. Cách test nhanh

- Mở `index.html` bằng trình duyệt (hoặc GitHub Pages). V: đổi góc nhìn, K: Studio, Esc: cài đặt (bật admin để hack tiền / cấp). Thêm `?perf=1` để xem bảng đo hiệu năng (F4 bật / tắt).
- Trong console: `View3D.set(1)` (bật 3D), `Weather.set('rain',60)`, `Game.G.minute=21*60` (ban đêm), `Traffic.V` / `People.P` để xem xe / người, `View3D.stats()`, `Studio.exportOffline()`.
