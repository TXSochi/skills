---
name: video-how-cars-work
description: Membuat video Shorts/Reels 3D vertikal (9:16) "How Cars Work" yang menjelaskan mekanisme mobil (mesin, rem, turbo, transmisi, EV) dengan narasi ElevenLabs dan animasi cutaway yang dikunci ke tiap kata. Default bahasa Inggris untuk audiens AS.
---

# Video: How Cars Work (Car Mechanics Explainer 3D)

Skill ini memproduksi video edukasi 1080×1920, 30 fps, 45–80 detik, tentang cara kerja bagian mobil. Gayanya **minimalist stylized 3D + cutaway**: bagian dalam mesin terlihat, warna dipakai sebagai kode fungsi, dan setiap gerakan dimulai pada kata yang memicunya di narasi.

Kalau pengguna hanya menyebut topiknya (misalnya "how brakes work"), jalankan seluruh alur di bawah dengan default yang ada. Jangan tanya ulang soal gaya, suara, atau format. Tanyakan hanya kalau topiknya di luar daftar episode dan mekanismenya ambigu.

## 1. Default (jangan ditanyakan ulang)
| Hal | Default |
| :--- | :--- |
| Bahasa narasi | **English (American)**. Pakai bahasa Indonesia hanya kalau diminta. |
| Suara EN | **Christian - Friendly American Instructor**, `x5jKBpAQmZ4pPWHh3xl6`. Alternatif dokumenter: **Magellan**, `CJlEMfhTiz6ruIfdcWB8` |
| Suara ID | **Yusuf - Knowledgeable and Calm**, `bvoKdSoBkSjtJDcw8Bk8` |
| Model TTS | `eleven_v4`, `generations_count = 1` |
| Durasi | 45–75 detik. EN ±2,6 kata/detik, jadi ±130–190 kata. |
| Render | Blender Workbench via `pip install bpy` (CPU, `LIBGL_ALWAYS_SOFTWARE=1`), FXAA, ±2 detik/frame |
| Output | `<Judul> final (audio).mp4`, `<Judul> clean master (audio).mp4`, `storyboard.md`, zip sumber |

## 2. Daftar episode (high-audience, evergreen)
Urutan prioritas. Kolom ketiga berisi aset yang bisa dipakai ulang.

| # | Judul hook (EN) | Mekanisme inti | Aset |
| :--- | :--- | :--- | :--- |
| 1 | How a car engine actually works | 4-stroke: intake, compression, power, exhaust; crank 2 putaran per siklus, cam ½ kecepatan | `engine_4stroke.py` (siap) |
| 2 | Why diesel engines have no spark plugs | Kompresi lebih tinggi memanaskan udara, bahan bakar disemprot dan menyala sendiri | modifikasi engine: busi diganti injektor |
| 3 | How your brakes stop 2 tons of metal | Hidrolik (hukum Pascal): pedal, master cylinder, caliper, pad menjepit rotor; energi gerak jadi panas | baru: rotor + caliper |
| 4 | What ABS really does | Sensor roda mendeteksi ban akan terkunci, tekanan rem dipulsasi, roda tetap berputar, mobil tetap bisa dibelokkan | episode 3 + sensor |
| 5 | How a turbo gives free power | Gas buang memutar turbin, satu poros dengan kompresor, udara dipadatkan, intercooler mendinginkan | baru: turbo cutaway |
| 6 | How a manual transmission works | Kopling memutus/menyambung, gear ratio, synchro | baru: gearbox |
| 7 | Why your wheels need a differential | Roda luar menempuh jarak lebih jauh saat belok; gigi planet membagi putaran | baru: diferensial |
| 8 | How an electric car motor works | Medan magnet berputar menarik rotor; regenerative braking memutar motor jadi generator | baru: stator/rotor |
| 9 | How a car's suspension works | Pegas menyimpan energi, shock absorber meredam osilasi | baru: coilover |
| 10 | How a car battery starts the engine | Starter motor, flywheel, ring gear | engine + starter |

Setiap episode memakai struktur beat yang sama: **Hook (pertanyaan) → komponen diperkenalkan → mekanisme langkah demi langkah → "aha" (kenapa penting) → penutup/loop.**

## 3. Aturan naskah & fakta
1. **Hook di 2 detik pertama** berupa pertanyaan atau klaim mengejutkan, misalnya "Your engine explodes fuel about 30 times every second." Pakai angka hanya kalau sudah diverifikasi lewat web search. Kalau belum, ganti dengan kalimat kualitatif.
2. Tulis angka sebagai kata di naskah TTS ("two thousand rpm", bukan "2,000 rpm"). Di layar (chip atau readout) angka boleh ditulis sebagai digit.
3. **Mitos yang dilarang** (jangan dinyatakan sebagai fakta):
   * "Premium/higher-octane fuel gives every car more power." Bensin oktan tinggi hanya bermanfaat untuk mesin yang memang dirancang untuk itu.
   * "ABS always makes you stop shorter." Manfaat utamanya kendali setir. Di kerikil atau salju, jarak henti bisa lebih panjang.
   * "You must idle a modern car for minutes to warm it up." Mesin injeksi modern cukup dijalankan pelan sebentar.
   * "Engines suck in fuel." Yang masuk lewat langkah isap adalah udara (pada mesin injeksi langsung, bahan bakar disemprot terpisah). Sebut "air and fuel mixture" hanya untuk port injection.
4. Untuk angka spesifik (rpm, tekanan, suhu, rasio), lakukan web search dan pakai rentang umum ("around", "≈"), bukan nilai pasti satu model mobil.
5. Jangan menyebut merek atau model mobil nyata di visual. Pakai mobil atau mesin generik tanpa logo.

## 4. Bahasa visual
* **Kode warna konsisten di semua episode:** udara segar `#4cc9f0`, udara terkompresi `#3a86ff`, pembakaran `#ff9f1c` → `#e63946`, gas buang `#8d99ae`, oli `#ffd166`, minyak rem/hidrolik `#9b5de5`, listrik `#06d6a0`, komponen yang sedang dijelaskan disorot `#ff6b35`.
* **Cutaway:** hanya separuh belakang casing yang dimodelkan (kamera di −Y), dengan permukaan potong `#e85d4a`.
* **Latar studio terang** (`#dde3ea`, world ±0,8). Garis outline navy, cavity aktif.
* Mesin (atau objek utama) mengisi ±60% lebar frame. Area y 1.380–1.500 px dikosongkan untuk caption, dan 20% bawah dihindari.
* **Kehalusan gerak:** kinematika nyata (slider-crank, rasio gigi), easing `sss`/`overshoot` untuk komponen yang bergerak sekali, dan transisi kamera 1–2 detik tanpa jump cut. Hard cut hanya untuk pindah ke diagram close-up.

## 5. Pipeline
1. **Naskah**: tulis `script.txt` (paragraf per beat) dan cek fakta bagian 3.
2. **Suara** (connector ElevenLabs):
   1. `account_get_usage`: sisa kredit (±1 kredit per karakter).
   2. `creative_create_flow` → `creative_generate_speech(flow_id, voice_id, eleven_v4, generations_count=1)`.
   3. `creative_transcribe_audio(eleven_scribe_v1, connect_from=[node TTS])` → `creative_get_flow_run_status` → simpan `words` sebagai `words.json` (`[{text,start,end}]`).
   4. **MP3**: workspace memblokir `elevenlabsusercontent.com` kecuali sudah diizinkan di Settings > Capabilities. Coba `curl` sekali. Kalau gagal, minta pengguna mengunduh MP3 (Flows > flow > node TTS > download) dan melampirkannya. Sambil menunggu, lanjutkan render.
3. **Adegan**: salin `scripts/` ke folder kerja, lalu buat `episode.py` dari `engine_4stroke.py` atau dari nol dengan `core.py`:
   * `C.load_words`, `C.W("word", n)` untuk mengunci event ke kata.
   * `build()` membuat objek, `apply(t)` mengatur pose per waktu (deterministik, tanpa keyframe).
   * `SHOTS = [(start, offset, target, lens, transisi)]` → `C.camera_at`.
   * `C.run(build, apply, N_FRAMES)` menyediakan CLI `preview`, `render`, `save`.
4. **Pratinjau**: `python3 episode.py preview t1 t2 …` (50%), buat contact sheet di setiap pergantian beat, cek framing, area caption, dan kebenaran gerak.
5. **Render**: jalankan `python3 episode.py render 0 999999 frames` di background (bisa dilanjutkan kalau terputus), cek progres berkala. Lalu:
   `ffmpeg -framerate 30 -i frames/f%05d.jpg -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p clean.mp4`
6. **Overlay**: buat `chips.json` (chip per beat, readout angka terverifikasi, `top_captions` untuk adegan yang bagian bawahnya padat), lalu `python3 make_ass.py words.json chips.json overlay.ass` dan `ffmpeg -i clean.mp4 -vf ass=overlay.ass … final.mp4`.
7. **Audio**: `sh mux.sh final.mp4 narasi.mp3 "<Judul> final (audio).mp4"` (lakukan juga untuk clean master).
8. **Serahkan**: dua MP4, `storyboard.md` (tabel Kode | Waktu | Narasi | Aksi Komponen | Teks di Layar), zip sumber. Sertakan juga judul, deskripsi, dan 3–5 hashtag YouTube dalam bahasa naskah.

## 6. Catatan upload
* Video vertikal ≤ 3 menit otomatis dianggap YouTube Shorts. Format yang sama bisa diunggah ke Reels dan TikTok.
* Musik berhak cipta dari library YouTube membatasi Short maksimal 60 detik. Untuk video lebih panjang, pakai tanpa musik atau musik bebas royalti.
* YouTube tidak memonetisasi konten yang diproduksi massal atau repetitif. Tiap episode harus punya naskah, mekanisme, dan adegan yang berbeda; jangan hanya mengganti teks di template.

## 7. File
* `scripts/core.py`: toolkit umum (timing kata, easing, objek, setup Workbench, kamera, CLI render).
* `scripts/engine_4stroke.py`: episode 1 siap pakai. Mesin 1 silinder cutaway, kinematika slider-crank, katup oleh camshaft ½ kecepatan, warna gas per langkah, percikan busi di TDC. Kunci sudut engkol ke kata lewat `KEYS`.
* `scripts/make_ass.py`: caption kata per kata, chip, readout, mode caption atas.
* `scripts/mux.sh`: menggabungkan narasi ke video.
