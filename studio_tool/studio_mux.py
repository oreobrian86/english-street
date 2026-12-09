# -*- coding: utf-8 -*-
"""
Studio Tool - ghép giọng đọc vào video phim xuất từ Studio trong game Phố Tiếng Anh.

Đầu vào : video (.mp4 / .webm, không tiếng) + file *_timeline.json (Studio tải về cùng lúc)
Đầu ra  : <tên phim>_final.mp4 (H.264 + AAC, mở được ở mọi nơi, đăng YouTube / TikTok được)

Giọng đọc:
  - Mặc định: edge-tts (miễn phí, cần mạng). Giọng tiếng Việt nữ HoaiMy / nam NamMinh,
    tiếng Anh nữ Jenny / nam Guy. Tự chọn theo giới tính nhân vật và ngôn ngữ câu thoại.
  - Không có mạng: tự chuyển sang pyttsx3 (giọng có sẵn của Windows).
  - Cảm xúc trong kịch bản ([vui], [buồn], [giận]...) chỉnh tốc độ / cao độ giọng.

Cách chạy: bấm đúp Tao_phim_MP4.bat (tự cài thư viện, tự hỏi chọn file),
hoặc: python studio_mux.py video.webm phim_timeline.json
"""
import json, os, re, subprocess, sys, shutil, tempfile, asyncio

VOICES = {('vi', 'f'): 'vi-VN-HoaiMyNeural', ('vi', 'm'): 'vi-VN-NamMinhNeural',
          ('en', 'f'): 'en-US-JennyNeural', ('en', 'm'): 'en-US-GuyNeural'}
EMO = {  # (tốc độ %, cao độ Hz) theo cảm xúc ghi trong kịch bản
    'vui': (8, 12), 'happy': (8, 12), 'buồn': (-12, -10), 'sad': (-12, -10),
    'giận': (10, -6), 'angry': (10, -6), 'ngạc nhiên': (6, 18), 'surprise': (6, 18),
    'sợ': (14, 10), 'scared': (14, 10)}
VI_CHARS = re.compile('[ăâđêôơưạảấầẩẫậắằẳẵặẹẻẽếềểễệỉịọỏốồổỗộớờởỡợụủứừửữựỳỵỷỹáàãéèíìóòõúùýđ]', re.I)


def need(cmd):
    if shutil.which(cmd) is None:
        print('\n[LỖI] Không tìm thấy "%s". Cài FFmpeg: mở PowerShell gõ  winget install Gyan.FFmpeg  rồi chạy lại.' % cmd)
        input('Nhấn Enter để thoát...')
        sys.exit(1)


def lang_of(text):
    return 'vi' if VI_CHARS.search(text or '') else 'en'


def duration(path):
    out = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'default=nw=1:nk=1', path],
                         capture_output=True, text=True).stdout.strip()
    try:
        return float(out)
    except ValueError:
        return 0.0


async def tts_edge(text, voice, rate, pitch, out):
    import edge_tts
    c = edge_tts.Communicate(text, voice, rate='%+d%%' % rate, pitch='%+dHz' % pitch)
    await c.save(out)


def tts_offline(text, gender, out):
    import pyttsx3
    e = pyttsx3.init()
    vs = e.getProperty('voices')
    pick = None
    for v in vs:
        name = (v.name or '').lower()
        if ('vi' in (v.id or '').lower() or 'vietnam' in name) and lang_of(text) == 'vi':
            pick = v.id
    if pick:
        e.setProperty('voice', pick)
    e.save_to_file(text, out)
    e.runAndWait()


def make_voice(line, gender, tmp, i):
    text = line['text']
    lang = lang_of(text)
    emo = (line.get('emo') or '').lower()
    rate, pitch = 0, 0
    for k, v in EMO.items():
        if k in emo:
            rate, pitch = v
    voice = VOICES[(lang, 'f' if gender == 'f' else 'm')]
    out = os.path.join(tmp, 'l%03d.mp3' % i)
    try:
        asyncio.run(tts_edge(text, voice, rate, pitch, out))
        if os.path.getsize(out) > 0:
            return out
    except Exception as e:  # không có mạng / chưa cài edge-tts
        print('   edge-tts lỗi (%s) -> dùng giọng offline của Windows' % e.__class__.__name__)
    out = os.path.join(tmp, 'l%03d.wav' % i)
    tts_offline(text, gender, out)
    return out


def main(video, timeline, out=None):
    need('ffmpeg'); need('ffprobe')
    tl = json.load(open(timeline, encoding='utf-8'))
    lines = tl.get('lines', [])
    cast = {c['name']: c for c in tl.get('cast', [])}
    out = out or os.path.splitext(video)[0] + '_final.mp4'
    vdur = duration(video)
    print('Phim: %s | %d câu thoại | video %.1fs' % (tl.get('title', ''), len(lines), vdur))
    tmp = tempfile.mkdtemp(prefix='studio_')
    clips = []
    for i, l in enumerate(lines):
        g = l.get('g') or cast.get(l.get('who'), {}).get('g', 'm')
        print('  [%d/%d] %s: %s' % (i + 1, len(lines), l.get('who'), l['text']))
        p = make_voice(l, g, tmp, i)
        d = duration(p)
        slot = float(l.get('d', 3)) + 0.35
        tempo = 1.0
        if d > slot:  # câu đọc dài hơn thời lượng trên hình -> đọc nhanh hơn một chút (tối đa 1.35x)
            tempo = min(1.35, d / slot)
        clips.append((p, float(l['t']), tempo))
    if not clips:
        print('Không có câu thoại nào, chỉ chuyển video sang mp4.')
        subprocess.run(['ffmpeg', '-y', '-i', video, '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'veryfast', out], check=True)
        return out
    # bước 1: dựng 1 file tiếng chứa mọi câu thoại đặt đúng thời điểm
    voice = os.path.join(tmp, 'voice.wav')
    args = ['ffmpeg', '-v', 'error', '-y']
    for p, _, _ in clips:
        args += ['-i', p]
    fl = []
    for k, (_, t, tempo) in enumerate(clips):
        ms = int(t * 1000)
        fl.append('[%d:a]aresample=48000,aformat=channel_layouts=stereo,atempo=%.3f,adelay=%d:all=1[a%d]' % (k, tempo, ms, k))
    total = max(vdur, max(t for _, t, _ in clips) + 12)
    fl.append(''.join('[a%d]' % k for k in range(len(clips))) + 'amix=inputs=%d:normalize=0:duration=longest,volume=1.3,apad=whole_dur=%.2f[aud]' % (len(clips), total))
    args += ['-filter_complex', ';'.join(fl), '-map', '[aud]', '-t', '%.2f' % total, voice]
    subprocess.run(args, check=True)
    # bước 2: ghép tiếng vào hình, xuất MP4 chuẩn (H.264 + AAC, 30 fps)
    args = ['ffmpeg', '-y', '-i', video, '-i', voice, '-map', '0:v', '-map', '1:a',
            '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'veryfast', '-r', '30',
            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart']
    if vdur > 0:
        args += ['-t', '%.2f' % vdur]
    args.append(out)
    print('Đang ghép tiếng + xuất MP4 ...')
    subprocess.run(args, check=True)
    shutil.rmtree(tmp, ignore_errors=True)
    print('\nXONG: ' + out)
    return out


def ask_files():
    import tkinter as tk
    from tkinter import filedialog
    r = tk.Tk(); r.withdraw()
    v = filedialog.askopenfilename(title='Chọn video phim xuất từ Studio', filetypes=[('Video', '*.mp4 *.webm'), ('Tất cả', '*.*')])
    if not v:
        sys.exit(0)
    guess = os.path.splitext(v)[0] + '_timeline.json'
    t = guess if os.path.exists(guess) else filedialog.askopenfilename(title='Chọn file *_timeline.json', filetypes=[('Timeline', '*.json')])
    if not t:
        sys.exit(0)
    return v, t


if __name__ == '__main__':
    if len(sys.argv) >= 3:
        main(sys.argv[1], sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
    else:
        v, t = ask_files()
        main(v, t)
        input('Nhấn Enter để đóng...')
