# Phố Tiếng Anh: tổng hợp cấu trúc game

Tài liệu này mô tả toàn bộ cấu trúc game để mang sang một phiên Claude khác (ví dụ tài khoản công ty) và làm tiếp mà không phải đọc lại từ đầu.
Cập nhật: 09/12/2026 (bản sửa lỗi góc nhìn V + Studio làm phim, `sw.js` cache `pho-tieng-anh-v8`).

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

- `MODE`: 0 = isometric, 1 = sau lưng lệch vai, 2 = góc nhìn thứ nhất. Canvas `#gl3` (WebGL) và `#ov3` (lớp chữ 2D).
- **Tỉ lệ thật (mới):** `ZS = 1.35` kéo cao nhà, tầng, cửa và tường trong nhà. `PS = 0.62` thu nhỏ người (sprite chibi vẽ to). `RZ` là độ cao yên xe máy. Kết quả: người khoảng 1m7, cửa khoảng 2m3, tầng khoảng 3m, xe con thấp hơn người một chút, xe máy nhỏ hơn ô tô.
- **Nhà:** tường dán texture mặt tiền (`World.facadeTex`), mái bằng dán texture, mái dốc dựng hình. Nhà chắn giữa camera và người chơi thì ẩn (`HID`).
- **Xe (mới):** dựng 3D xếp lớp (voxel stacking). `stackBuild(spec)` cắt slab spec của `Vox.SMODELS` thành các lát ngang, ghép thành atlas texture, mỗi lát là một tấm phẳng đặt đúng độ cao (4 bản sao mỗi lát để không hở). Kết quả cache theo `v.key` trong `STK`. Xe không còn là tấm ảnh xoay theo camera, không còn chìm xuống đường.
- **Đồ vật (mới):** mọi prop có `vk` / `tl` (đèn giao thông) dựng lưới 3D thật từ `Vox.PROPS` (`prims` → `meshOf`) theo đúng `vyaw`, nên không xoay theo camera và không lơ lửng. Cây, bụi vẫn là sprite quay về camera.
- **Nội thất:** mọi đồ nội thất là lưới 3D. Vách (`pwall`), cửa phòng (`rdoor`), thang máy, cầu thang được kéo cao theo `ZK`. Ở trên lầu thì chỉ vẽ toà nhà đang đứng, có tường trong + trần (`shellMesh`), không nhìn thấy thế giới bên dưới.
- **Cửa (mới):** `doorsGL`: kính tự động trượt 2 cánh sang 2 bên. Cửa 1 cánh / 2 cánh lật vào trong (khối thật).
- **Đèn (mới):** `headlights`: chùm đèn pha hình quạt trên mặt đường, bóng đèn pha / hậu đúng vị trí, đèn phanh, vũng sáng đèn đường, cộng sáng (blend ONE, ONE). Phím G bật / tắt / tự động áp dụng cả trong 3D.
- **Mưa / tuyết (mới):** hạt trong không gian thế giới quanh camera, rơi thẳng từ trên xuống (`Weather.drawSky3D`).
- **Hiệu năng (mới):** bỏ vẽ vật ngoài khung hình (`vis`), giảm tầm xa (1700 / 1100 khi máy yếu), mỗi khung chỉ dựng tối đa 1 ô nền mới và 2 xe xếp lớp mới. Xoay camera mượt bằng `cam.yawT` (đích) + nội suy.
- **API cho Studio:** `View3D.camOverride({e:[x,y,z], t:[x,y,z]})`, `camState()`, `hideMe(bool)`, `proj(x,y,z)`.

---

## 5. Studio làm phim (phím K / nút 🎬)

Module `Studio` nằm ngay trước `Game.init()`. Ý tưởng giống FrameForge nhưng dùng chính thế giới game.

- **Dự án:** `{name, shots[], actors[], aid}`, tự lưu `localStorage['pta_studio']`, Lưu / Mở file `.json`.
- **Diễn viên:** `{id, name, cfg, x, y}`. Có thể lấy avatar người chơi, NPC gần nhất, hoặc người ngẫu nhiên (`People.randCfg`). Khi mở Studio, mỗi diễn viên được sinh thành một NPC `mode='studio'` (AI thường không điều khiển). Nút 📌 đặt diễn viên tại chỗ người chơi đứng.
- **Cảnh (shot):** `{name, dur, title, cam0, cam1, pos:{actorId:[x,y,face]}, ev:[...]}`. Camera đầu / cuối lấy từ góc nhìn 3D hiện tại. Khi phát, camera nội suy mượt giữa 2 điểm.
- **Hành động (ev):** `{a: actorId, act, at, dur, to:[x,y], say}`. `act` gồm idle, walk, run, say, wave, cheer, call, sip, photo, sit, punch, down, work, turn. Đích của walk / run / turn lấy từ "📍 Đánh dấu điểm". `say` hiện bong bóng + phụ đề và đọc bằng giọng trình duyệt (tự nhận tiếng Việt / Anh).
- **Phát / xuất:** viền phim 16:9, ẩn HUD (`body.stplay`), ẩn người chơi. Xuất video bằng `MediaRecorder` từ một canvas 1280×720 ghép WebGL + lớp chữ, tải về file `.webm`. Giọng đọc TTS không ghi được vào video (giới hạn trình duyệt). Esc để dừng.
- **Hướng phát triển nếu cần nặng hơn:** tách thành tool local (Electron / Python), đọc file `.json` của Studio, render lại cảnh bằng chính `index.html` trong trình duyệt headless rồi ghép tiếng bằng FFmpeg (giọng VieNeu / TTS local).

---

## 6. Những gì đã sửa trong bản này (09/12/2026)

**Góc nhìn V (3D)**
- Tỉ lệ nhà, cửa, tầng, người, xe đúng thực tế (ZS / PS). Tường và cửa chung cư cao đúng tầng.
- Xe là khối 3D thật: không chìm xuống đường, không còn "tờ giấy", xe đỗ không xoay theo camera.
- Thùng rác, trụ nước, ghế, đèn đường... là khối 3D đặt đúng chỗ, không lệch / lơ lửng / xoay theo người.
- Mưa, tuyết rơi từ trên xuống. Đèn xe bật được và có chùm sáng.
- Ở trên lầu không nhìn thấy thế giới bên dưới (cả isometric lẫn 3D). Tên NPC bên ngoài không hiện xuyên tường.
- Nhẹ hơn nhiều: không còn raytrace lại sprite xe / đồ vật mỗi lần xoay camera (nguyên nhân chính gây lag gấp 3 và giật khi kéo chuột phải).
- Người lái + người ngồi sau xe máy ngồi đúng yên, thấy rõ 2 người.

**Lối chơi**
- Bóng đèn xe dính đúng vào đèn trên thân xe (dùng cùng góc 32 hướng với hình xe), đúng độ cao cho xe máy và ô tô, không rung khi đổi hướng.
- Không còn xe máy chạy không người. Người bị tông xong thì lên lại xe. Xe mất người lái thì tự đỗ.
- NPC kẹt (bước tại chỗ / quay đầu liên tục) được đi xuyên tạm thời, thoát ra chỗ trống thì tắt.
- NPC có người nhanh người chậm (`spdK`) khi rượt đuổi / bỏ chạy.
- Chạy (Shift) không xuyên tường nữa: bước đi chia nhỏ ≤ 3px.
- Tương tác (nói chuyện, lên xe, cạy gara...) cần đủ gần và không có tường / hàng rào chắn (`losOK`).
- Xe máy quay về phía camera: vẽ người trước, xe sau, nên yếm và tay lái che chân đúng chiều sâu. Người ngồi sau ngồi cao hơn một chút để thấy rõ.
- NPC cầm ly / túi / kem / điện thoại / bóng bay dùng tư thế cầm đồ (không vung đồ theo tay).

**Cửa, thang máy, gara**
- 3 loại cửa: kính tự động (cửa hàng mặt kính, trượt 2 cánh), cửa 2 cánh (toà nhà lớn), cửa 1 cánh (nhà dân). Cánh cửa lật vào trong và chỉ thấy qua lỗ cửa, không vẽ đè lên tường nhà.
- NPC chỉ làm cửa mở khi thật sự đi vào / ra toà nhà đó. Người chơi đến gần thì cửa luôn mở.
- Đèn cửa sổ / cửa kính ban đêm vẽ trước khe cửa và ghép đúng phép biến đổi (không lệch, không đè).
- Thang máy: bấm tầng → "ting" → cửa đóng → chạy → "ting tong" → cửa mở. Đứng gần thì cửa tự mở.
- Gara: đặt bằng mặt tiền nhà (không nhô ra sát đường). Cạy khoá xong là gara rỗng, đi vào được. Đứng trong thì gara chuyển sang dạng cắt (không mái) để không bị vẽ đè. Muốn lấy xe thì bẻ khoá xe (lockpick) bên trong.

**Mới**
- Studio làm phim (mục 5).

---

## 7. Việc còn có thể làm tiếp

- Đèn cửa sổ ban đêm trong góc nhìn 3D (texture phát sáng theo `W.wins`).
- Đồ cầm trên tay NPC trong góc nhìn 3D (hiện chỉ vẽ ở isometric).
- Studio: thêm xe làm "diễn viên" (lái theo đường), dòng thời gian kéo thả, nhạc nền, ghi tiếng vào video.
- Cửa phòng (`rdoor`) trong chung cư: thêm loại cửa trượt cho văn phòng.
- Kiểm tra lại cảm giác 2.5D của xe xếp lớp khi camera rất thấp (POV): có thể tăng số bản sao mỗi lát lên 6.

## 8. Cách test nhanh

- Mở `index.html` bằng trình duyệt (hoặc GitHub Pages). V: đổi góc nhìn, K: Studio, Esc: cài đặt (bật admin để hack tiền / cấp).
- Trong console: `View3D.set(1)` (bật 3D), `Weather.set('rain',60)`, `Game.G.minute=21*60` (ban đêm), `Traffic.V` / `People.P` để xem xe / người.
