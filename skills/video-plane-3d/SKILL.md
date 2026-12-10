---
name: video-plane-3d
description: "Membuat video animasi 3D edukasi vertikal (9:16) yang menjelaskan aerodinamika dan mekanisme pesawat terbang dari takeoff, cruise, hingga landing dengan narasi dan teks sinkron."
---

# Video: Plane 3D (Aviation Flight Explainer)

Skill ini memandu AI untuk memproduksi video edukasi 3D (format 1080x1920, 30/60 fps) tentang cara pesawat terbang bekerja—mulai dari fase lepas landas (*takeoff*), terbang jelajah (*cruise*), manuver (*pitch, roll, yaw*), hingga pendaratan (*landing*). 

Setiap gerakan komponen pesawat (sayap, *flaps*, *slats*, roda pendarat, *spoiler*, dan aliran udara) harus dibangun secara prosedural/terprogram dan disinkronkan secara presisi dengan ketukan kata pada narasi.

## 0. Pemilihan Gaya Visual & Alur Kerja (Fleksibel)

Sebelum memulai produksi, tanyakan atau tentukan **Gaya Visual** dan **Stack Render** yang diinginkan pengguna:

| Pilihan Gaya Visual | Karakteristik Visual | Rekomendasi Engine / Stack |
| :--- | :--- | :--- |
| **1. Technical Cutaway / CAD** | Latar gelap/netral, garis *wireframe* halus, panah vektor gaya (Lift, Drag, Thrust, Weight), bagian dalam mesin/sayap transparan. | Blender Python (`bpy`) + Cycles/Eevee |
| **2. Minimalist Stylized 3D** | Bentuk pesawat bersih (low-to-mid poly), pencahayaan lembut (*soft studio light*), warna kontras tinggi (mirip gaya Vox / Kurzgesagt 3D). | Blender (`bpy`) atau Three.js / R3F (WebGL capture) |
| **3. Realistic / Cinematic** | Tekstur logam PBR, efek awan/langit realistis, *motion blur*, *camera shake* saat *takeoff* dan *touchdown*. | Blender Cycles + Volumetric Clouds |
| **4. Interactive Web / Motion** | Animasi berbasis vektor 2.5D/3D yang ringan dengan UI telemetri (ketinggian, kecepatan, sudut *pitch*) di layar. | React Three Fiber + GSAP / Remotion |

## 1. Struktur Babak & Penjelasan Teknis (Flight Phases)

Naskah dan adegan wajib dibagi menjadi segmen-segmen berurutan (*beats*). Setiap baris naskah (`S01|teks`) mewakili satu perubahan visual atau fokus kamera di layar:

1. **Hook & 4 Gaya Aerodinamika:** Pengenalan singkat + visualisasi 4 gaya utama (*Thrust* vs *Drag*, *Lift* vs *Weight*).
2. **Fase Takeoff (Lepas Landas):**
   * *Flaps* dan *slats* turun/memanjang untuk memperluas permukaan sayap dan menambah daya angkat di kecepatan rendah.
   * Percepatan mesin (*thrust*) -> aliran udara melewati profil melengkung sayap (*airfoil* / Hukum Bernoulli & Newton III) -> *rotation* (hidung pesawat terangkat via *elevator*).
   * **Adegan Angle of Attack (wajib):** Saat *rotation*, tampilkan close-up penampang sayap yang miring terhadap arah aliran udara datang, dengan label sudut (*angle of attack*). Perlihatkan *streamlines* yang makin dibelokkan ke bawah dan panah *Lift* yang membesar seiring sudut naik.
3. **Fase Climb & Cruise (Menanjak & Jelajah):**
   * Roda pendarat (*landing gear*) masuk ke dalam badan pesawat untuk mengurangi hambatan udara (*drag*).
   * *Flaps* ditarik kembali ke posisi bersih (*clean configuration*). Penjelasan singkat kontrol arah (*Aileron* untuk *roll*, *Elevator* untuk *pitch*, *Rudder* untuk *yaw*).
4. **Fase Descent & Approach (Menurun & Pendekatan):**
   * Pengurangan daya mesin, penurunan ketinggian, serta *flaps* dan *landing gear* kembali diturunkan untuk menambah *drag* terkontrol dan menjaga daya angkat di kecepatan rendah.
5. **Fase Landing & Braking (Pendaratan & Pengereman):**
   * *Flare* (mengangkat hidung sesaat sebelum roda menyentuh landasan). Gunakan kembali visual *angle of attack* dari fase takeoff: sudut naik sesaat untuk menambah *lift* dan memperlambat laju turun agar *touchdown* lembut.
   * *Touchdown* -> *Spoilers / Speedbrakes* terbuka di atas sayap (membuang daya angkat agar ban menekan aspal) + *Thrust Reverser* pada mesin membalikkan arah dorongan ke depan.

## 2. Aturan Naskah & Validasi Fakta

1. **Format Naskah:** Tulis dengan bahasa yang lugas dan mudah dipahami orang awam tanpa mengorbankan akurasi istilah penerbangan (sebutkan istilah asli seperti *flaps*, *spoiler*, *angle of attack* lalu jelaskan fungsinya secara visual).
2. **Penulisan Angka & Singkatan:** Tulis angka dan singkatan dalam bentuk ejaan bacaan di file naskah audio agar mesin TTS (*Text-to-Speech*) dan penyelarasan *caption* tidak meleset (contoh: tulis `"tiga ratus kilometer per jam"` bukan `"300 km/jam"`, tulis `"empat gaya"` bukan `"4 gaya"`).
3. **Cek Fakta Penerbangan:** Pastikan parameter fisika yang ditampilkan di layar akurat (misalnya: kecepatan *takeoff* pesawat komersial rata-rata 250–290 km/jam, sudut *pitch* saat *takeoff* sekitar 10–15 derajat). Jangan tampilkan angka di layar jika belum diverifikasi.
4. **Larangan Mitos "Equal Transit Time":** Jangan pernah menjelaskan bahwa udara di atas dan di bawah sayap "harus bertemu kembali di ujung sayap pada waktu yang sama". Itu keliru (udara di atas justru tiba lebih dulu). Jelaskan *lift* sebagai gabungan dua sudut pandang yang saling melengkapi: (a) tekanan di atas sayap lebih rendah daripada di bawah (Bernoulli), dan (b) sayap membelokkan massa udara ke bawah sehingga sayap terdorong ke atas (Newton III). Visual aliran udara harus konsisten dengan ini: partikel di atas sayap bergerak lebih cepat dan tidak disinkronkan dengan partikel di bawahnya, dan aliran di belakang sayap tampak mengarah ke bawah (*downwash*).

## 3. Pipeline Produksi

### Tahap A: Naskah & Estimasi Durasi
* Hitung durasi target (ideal: **60–90 detik** untuk mencakup *takeoff* hingga *landing* secara padat).
* Rumus estimasi: `Jumlah suku kata (Indonesia) / 6.3` atau `Jumlah kata (Inggris) / 2.7` + jeda antar-babak 2 detik.

### Tahap B: Audio & Word Timings (Audio-First)
* Generate narasi terlebih dahulu. **Default: connector ElevenLabs** bila tersedia (`creative_list_voices` untuk memilih suara yang cocok untuk bahasa Indonesia, lalu `creative_generate_speech`). Alternatif: OpenAI TTS / Edge-TTS.
* Jalankan ekstraksi *timestamp* per kata untuk menghasilkan `words.json`. **Default:** `creative_transcribe_audio` dari ElevenLabs bila hasilnya memuat timing per kata; jika tidak, gunakan Whisper / WhisperX / forced alignment di workspace.
* Kunci semua *keyframe* animasi pada stempel waktu kata kunci di `words.json` (contoh: saat kata *"flaps"* diucapkan pada detik `14.2`, animasi *flaps* turun harus dimulai pada frame `14.2 * fps`).

### Tahap C: Pembuatan Adegan & Rigging Animasi
* **Engine Default:** Bila Blender MCP di komputer pengguna tersedia (`execute_blender_code`, `get_scene_info`, `look`), bangun dan animasikan adegan langsung di Blender pengguna lewat skrip `bpy`, cek hasilnya dengan `look` atau render pratinjau, dan simpan skrip sumbernya sebagai file. Jika tidak tersedia, jalankan Blender headless di workspace atau pakai stack web (R3F / Remotion) sesuai gaya visual terpilih.
* **Satu Set Utama / Transisi Mulus:** Gunakan kamera yang mengikuti pesawat (*tracking shot*) atau berputar mulus mengelilingi pesawat (*orbit shot*) dari landasan pacu (*runway*), naik ke lapisan awan, lalu turun kembali ke landasan tujuan—hindari *jump cut* yang membingungkan orientasi arah terbang penonton.
* **Visualisasi Aliran Udara:** Gunakan garis partikel (*streamlines*) atau pita warna (biru untuk tekanan tinggi di bawah sayap, merah/oranye untuk tekanan rendah/kecepatan tinggi di atas sayap) agar konsep tak kasat mata bisa langsung dipahami. Patuhi aturan Bagian 2 poin 4 (tanpa equal transit, tampilkan *downwash*).
* **Pengecekan Fisika & Tabrakan:** Pastikan komponen bergerak sesuai batas mekanisnya (roda masuk ke ruang roda tanpa menembus badan pesawat, *spoilers* hanya terbuka setelah roda menyentuh landasan).

### Tahap D: Preview, Render & Kualitas Akhir
1. Render *contact sheet* atau pratinjau resolusi rendah (*wireframe* / *workbench*) pada setiap titik pergantian fase (*takeoff*, *angle of attack*, *retract gear*, *flare*, *spoilers deploy*) untuk memverifikasi sudut kamera dan keterbacaan label teks.
2. Tambahkan *caption* kata-per-kata (*word-by-word*) di area aman vertikal (hindari area tertutup UI TikTok/Reels di bagian bawah dan kanan).
3. Render hasil akhir beserta satu versi *clean master* (tanpa *caption* dan efek suara tambahan) untuk kebutuhan *editing* lanjutan.

## 4. Output yang Diserahkan ke Pengguna
1. **File Video Final (`.mp4`)** + **Clean Master (`.mp4`)**.
2. **Naskah Adegan (`storyboard.md`)** berisi tabel: Kode Adegan | Narasi | Aksi Komponen Pesawat | Label/Teks di Layar.
3. **File Kode Sumber** (skrip Python Blender / proyek WebGL) beserta file *timing* audio (`words.json`).
## 5. Default Produksi (Sudah Teruji)

Bagian ini merangkum pengaturan yang sudah terbukti berhasil. Pakai sebagai default kecuali pengguna minta lain, jadi pengguna tidak perlu menjelaskan ulang.

### Suara (ElevenLabs via connector)
* **Suara default:** "Yusuf - Knowledgeable and Calm", `voice_id = bvoKdSoBkSjtJDcw8Bk8`, pria, bahasa Indonesia standar, cocok untuk explainer. Model `eleven_v4`, `generations_count = 1`.
* **Urutan panggilan:**
  1. `account_get_usage`: cek sisa kredit. Biayanya ±1 kredit per karakter, contoh ±1.200 karakter (±80 detik) = 1.222 kredit. Paket free dapat 10.000 kredit per bulan.
  2. `creative_create_flow`, lalu `creative_generate_speech` dengan `flow_id` tersebut.
  3. `creative_transcribe_audio` (`eleven_scribe_v1`) dengan `connect_from = [node TTS]`.
  4. `creative_get_flow_run_status`: field `words` berisi start/end per kata. Simpan sebagai `words.json` berformat `[{text,start,end}]`. Transkripsi tidak memakai kredit.
* **Unduh MP3:** workspace cloud memblokir `elevenlabsusercontent.com` kecuali domain itu ditambahkan di Settings > Capabilities. Coba `curl` sekali. Kalau diblokir, jangan coba cara lain. Minta pengguna mengunduh MP3-nya (Flows > flow proyek > node TTS > download, atau beri `full_res_url` baru dari `creative_get_generations` karena link lama kedaluwarsa dalam beberapa jam) lalu melampirkannya ke chat. Sambil menunggu, lanjutkan render. Timing sudah benar karena diambil dari transkripsi.

### Render (tanpa GPU)
* Pakai Blender sebagai modul Python: `pip install bpy --break-system-packages`, jalankan dengan `LIBGL_ALWAYS_SOFTWARE=1`.
* Engine **Workbench**: `studio_light = "outdoor.sl"`, `exposure = 0.15`, cavity WORLD, outline navy, shadow 0.22, `render_aa = "FXAA"`. Kecepatannya ±2–2,5 detik per frame di 1080×1920 dengan 2 CPU, jadi video 80 detik butuh ±90 menit. Eevee software ±55 detik per frame, hindari kalau tidak ada GPU.
* Render ke JPEG per frame (q93) dengan nama sementara `.tmp.jpg`, lalu rename. Encode dengan ffmpeg `libx264 -preset veryfast -crf 18 -pix_fmt yuv420p`. Jalankan render di background, lalu cek progres berkala.
* Sebelum render penuh: buat pratinjau 50% (`python3 scene.py preview t1 t2 ...`) dan contact sheet di setiap titik pergantian fase.

### Skrip siap pakai (`scripts/`)
* `timeline.py`: semua event dikunci ke kata lewat `W("kata", n)`. Berisi profil kecepatan, ketinggian, pitch/roll/yaw, kontrol permukaan, highlight oranye, daftar `SHOTS` kamera, dan `CHIPS` topik. Untuk naskah baru: ganti `words.json`, sesuaikan `E` (kata pemicu) dan `CHIPS`.
* `scene.py`: membangun pesawat prosedural (flaps/slats Fowler, aileron, elevator, rudder, spoiler, gear, sleeve reverser), runway, awan, pohon, dan terowongan angin. Pemakaian: `preview`, `render START END OUTDIR`, `save`.
* `flow.py`: aliran potensial Joukowski dengan kondisi Kutta. Udara atas otomatis lebih cepat dan tiba lebih dulu, sesuai aturan anti-mitos di Bagian 2.
* `make_ass.py`: caption kata per kata (highlight kuning, maks 4 kata), chip topik di atas, readout angka. Caption pindah ke atas (style `CapTop`) selama adegan terowongan.
* `mux.sh narasi.mp3`: menggabungkan audio ke video final dan clean master.

### Pelajaran komposisi 9:16
* Tampak samping penuh memotong pesawat di frame vertikal. Pakai 3/4 depan/belakang, atau jarak ≥ 30 unit dengan lens 33–35.
* Pita caption ada di y ±1.420 px (MarginV 500). Jangan taruh label 3D di area itu, dan hindari 20% bawah layar.
* Teks 3D di Blender menghadap +Z. Putar X 90° supaya menghadap kamera di −Y. Label gaya di pesawat dibuat billboard tiap frame.
* Di terowongan angin, layar di-mirror (hidung di kanan, udara mengalir ke kiri), jadi pivot airfoil diputar `-alpha`.
* Awan intro harus berada di belakang pesawat (y > 70) atau jauh di bawah, supaya tidak menutupi kamera.

### Siap upload
* Output 1080×1920, H.264 + AAC, durasi < 3 menit. YouTube otomatis menganggapnya Shorts (vertikal ≤ 3 menit). Bisa juga diunggah ke Reels dan TikTok.
* Serahkan: `… final (audio).mp4`, `… clean master (audio).mp4`, `storyboard.md`, zip sumber (skrip + `words.json` + `overlay.ass`).
