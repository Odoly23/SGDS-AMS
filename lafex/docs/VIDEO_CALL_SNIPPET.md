# Halaman Video Call LIMOTALK (`ai/templates/ai/video_call.html`)

## Alur (satu klik)
1. Di halaman Siswa, siswa memilih Bahasa, Topik, dan Mode **di sana**, lalu menekan **satu** tombol:
```html
<a href="/video-call/?mode=preman&bahasa=tetun&topik=bebas">Bicara dengan LIMOTALK</a>
```
   `mode`: `preman` | `pintar` | `professional` (atau `pro`); `bahasa`: `tetun` | `portugues` | `inggris` | `indonesia`; `topik`: teks pendek. Tanpa parameter: preman, tetun, bebas.
2. Video Call langsung terbuka: LIMOTALK besar. **1 detik** kemudian LIMOTALK menyapa dengan **nama user yang login** (sekali saja, di awal), mikrofon menyala sendiri setelah sapaan. Siswa tinggal bicara. Teks sapaan per mode (hanya nama yang berganti, huruf besar):
   - PREMAN: `BOMDIA PRESIJA, MAUN LIMOTALK PREMAN BONITU AJUDA! {NAMA}! Oinsa? Mai ko'alia!`
   - PINTAR (Matenek): `BOMDIA PRESIJA, MAUN LIMOTALK AJUDA! {NAMA}! Mai aprende hamutuk!`
   - PROFESSIONAL: `BOMDIA, MAUN LIMOTALK PREMAN BONITU AJUDA Sr./a {NAMA}! Diak ka lae? Mai ko'alia ho profesional.`
   Gambar: `diam` -> `ngomong`/`diam` tiap 180 ms saat bicara -> `jempol` 2 detik setelah sapaan. Suara: pitch 1.0, rate 1.0; teks tampil di subtitle persis, sedangkan untuk suara "Sr./a" dibacakan "senhor ou senhora".
3. LIMOTALK mendengarkan sampai siswa diam **2 detik** (omongan tidak dipotong walau mesin pengenalan suara berhenti sendiri di tengah), baru menjawab.
4. Jawaban benar -> gambar jempol 2 detik. Ada koreksi tata bahasa -> tampil di bawah jawaban.
5. 📞 Tutup -> konfirmasi **"Hakarak hapara? / Mau berhenti?" [Ya] [Belum]** -> kembali ke halaman Siswa.

Mengganti mode/bahasa/topik hanya bisa di halaman Siswa, bukan di layar ini (supaya anak tidak salah pencet).

## Nama untuk sapaan
Nama ada di kolom **Naran**: di form daftar (opsional) dan di halaman **Akun** (bisa diubah kapan saja, juga oleh akun tamu). Disimpan di `first_name` dan `last_name` **terpisah** (kata pertama = `first_name`, sisanya = `last_name`; "maria da costa" -> Maria / da Costa). Aturan:
- Daftar **dengan email dan Naran dikosongkan**: dibuat otomatis dari email (`vicente.sousa@x.com` -> Vicente / Sousa; `ana_maria99@x.com` -> Ana / Maria). Alamat layanan (`info@`, `admin@`), angka, atau kata terlalu pendek tidak dianggap nama. **Ini tebakan**; pengguna bisa memperbaikinya di Akun.
- Daftar dengan **HP**: tanpa nama otomatis (nomor HP tidak memuat nama); mengisi Naran tetap bisa.
- Validasi: huruf (boleh beraksen), spasi, apostrof, titik, tanda hubung; 2-60 karakter; tanpa angka/simbol.
- Akun lama yang belum punya nama: sapaan memakai tebakan dari email, tanpa menyimpan apa pun.
Nama dibaca **di server** (`config/user_utils.nama_tampil`) dan tertulis di halaman (`data-nama`), jadi tanpa penantian. Urutan sapaan: `first_name` -> tebakan email -> localStorage `user_nama`/`nama`/`username` (bila ada) -> `Maun / Mana`. Nama disimpan di `namaUser` dan dipakai lagi untuk pujian "Diak tebes, NAMA!" pada jawaban benar ke-1, ke-4, ke-7, ... **Nama tidak pernah dikirim ke backend/AI.**

## Isi layar (tidak ada yang lain)
- Atas: `[☰] [Timer] [Poin]` dan teks kecil tidak bisa diklik: `Tetun • Bebas • PREMAN`. Timer menghitung maju (tidak ada durasi/batas waktu; pelindung biaya adalah jatah harian di server).
- Tengah: gambar LIMOTALK besar + SATU status: **Lagi Ngomong** (biru) / **Lagi Dengerin... Ko'alia took!** (merah berkedip) / **Lagi Mikir** (kuning) / **Siap** (hijau).
- Bawah video: subtitle 2 baris (apa kata siswa; apa kata LIMOTALK + koreksi).
- Paling bawah: `[🔊 Ulangi] [🎤 Mute/Unmute] [📞 Tutup]`.
- Tidak ada: pilihan bahasa/topik/durasi/mode, tombol Mulai, kolom ketik. Lencana "demo" hanya tulisan kecil di pojok.
- ☰ membuka menu (Beranda Siswa, Belajar, Akun, Keluar); setiap pindah halaman juga meminta konfirmasi.

## Gambar LIMOTALK (hanya 12 PNG milik Anda, tidak ada gambar lain)
`/static/img/lafex/{preman,pintar,pro}_{diam,ngomong,jempol,mikir}.png`
Diam = `diam` | Dengerin = `mikir` | Mikir = `mikir` | Ngomong = `ngomong`<->`diam` tiap 180 ms | Benar = `jempol` 2 detik lalu `diam`.
**Status aset:** ketiga mode lengkap di `ai/static/img/lafex/`: `preman_*`, `pintar_*` (Matenek), `pro_*` (diam, ngomong, jempol, mikir + `lambai` sebagai tambahan yang belum dipakai halaman).
Menyiapkan gambar baru dengan `tools/siapkan_gambar.py` (latar dibuang, semua pose dipotong dengan kotak yang sama agar tidak melompat). Tiga metode latar:
```bash
pip install pillow numpy scipy
# 1) latar PUTIH polos (Preman):
python tools/siapkan_gambar.py --mode preman --out ai/static/img/lafex --diam a.jpg --ngomong b.jpg --jempol c.jpg --mikir d.jpg
# 2) latar bergambar PUCAT, maskot lebih jenuh (Pintar/Matenek):  --latar warna
# 3) latar RUMIT, mis. kantor + jas hitam (Professional): butuh  pip install rembg onnxruntime  dan model isnet-general-use.onnx di ~/.u2net/
python tools/siapkan_gambar.py --mode pro --latar model --atas 0.15 --bawah 0.865 --pulih 150,800,520,1144 --out ai/static/img/lafex ...
```
`--atas/--bawah` membuang judul dan tulisan di gambar; `--pulih x0,y0,x1,y1` memulihkan bagian hijau yang gagal dilihat model (mis. ekor yang menumpuk di lantai krem). **Selalu periksa hasilnya dengan mata** (tempelkan di atas warna latar layar): potongan otomatis bisa meninggalkan sisa atau memakan bagian.
Bila sebuah file tidak ada, dipakai `diam.png` mode itu; bila `diam.png` juga tidak ada, gambar dikosongkan (tanpa emoji/gambar pengganti/internet).

## Suara & pengenalan
- `webkitSpeechRecognition`: `continuous=false`, `interimResults=true`. Hasil sementara dan akhir **digabung**; kirim ke `/api/lafex-chat/` setelah 2 detik tanpa suara baru. Terlalu pendek/tidak jelas (< 3 huruf): LIMOTALK bilang "Hau la rona ho diak, bele ko'alia fali?" lalu mendengarkan lagi.
- Suara LIMOTALK: pitch **1.0**, rate 0.95 (suara browser) atau XTTS bila `TTS_URL` diisi. Mikrofon dimatikan selama LIMOTALK bicara supaya tidak mendengar suaranya sendiri.
- Mikrofon belum diizinkan: pesan besar "Tekan Izinkan Mikrofon di atas" + satu tombol "Coba Lagi".
- `POST /api/lafex-chat/` `{pesan, mode, bahasa, topik}` -> `{jawaban, koreksi, benar, ...}` memakai `ai/llm.py` dengan jatah harian dan batas 8/menit yang sama dengan chat biasa.

## Pemetaan mode ke karakter AI
| Mode | Karakter | Tambahan perintah (ditulis di server) |
|---|---|---|
| PREMAN | AI Bandidu (`preman`) | gaul dan santai, tetap sopan |
| PINTAR | AI Respeitozu (`sopan`) | guru sabar: koreksi SATU per SATU, minta mengulang |
| PROFESSIONAL | AI Matenek (`profesional`) | formal, seperti latihan wawancara kerja |

`benar` = jawaban tanpa koreksi. Topik dibersihkan sebelum masuk ke prompt.

## Beranda
`HOME_LANGSUNG_BICARA` bawaan **0**: siswa melewati halaman Siswa dulu. Nilai 1 mengalihkan pelajar langsung ke `/video-call/` (tanpa memilih materi).

## Catatan jujur
- **"Satu klik" ada batasnya karena aturan browser.** Chrome/Android memperbolehkan mikrofon yang sudah pernah diizinkan menyala sendiri, tetapi suara LIMOTALK bisa diblokir bila halaman belum disentuh. Bila itu terjadi (terutama iPhone/Safari), muncul ajakan satu kali **"Tekan layar untuk mulai ko'alia"**, lalu semuanya otomatis. Itu satu-satunya cara agar suara tetap dibolehkan browser.
- **Ini bukan video**, melainkan pergantian gambar + animasi mulut.
- **Suara Tetun**: browser tidak punya suara dan pengenalan Tetun; dipakai pt-PT (hasil sering salah dengar). Solusi nyata: Whisper + TTS Tetun di server (lihat `MELATIH_SUARA.md`).
- **Pakai headset** agar mikrofon tidak menangkap suara speaker. iPhone Safari sering menghentikan pengenalan suara; Chrome/Edge Android paling baik. Butuh HTTPS.
- Poin hanya tampilan di browser (localStorage), bisa diubah pengguna.
- Diuji di Chromium dengan mikrofon/suara palsu dan PNG uji; belum diuji di HP sungguhan atau dengan gambar Anda.
