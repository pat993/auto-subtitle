# Auto Subtitle for Google Colab

Repo ini berisi workflow Google Colab untuk membuat transcript dan subtitle akurat dari video/audio dengan alur yang lebih simpel untuk user.

Fitur utama:

- otomatis clone atau `git pull` versi terbaru dari GitHub saat cell setup dijalankan
- menu yang lebih user friendly lewat tombol dan dropdown
- bisa upload file langsung dari komputer
- bisa pilih file dari folder Google Drive
- hasil otomatis disimpan sebagai `.txt`, `.srt`, `.vtt`, dan `.json`

Model default yang dipakai adalah `large-v3` lewat `faster-whisper`, karena umumnya memberi hasil paling akurat untuk subtitle otomatis di Colab GPU.

## File utama

- `colab_transcribe.ipynb`: notebook Colab dengan panel kontrol ramah user
- `transcribe.py`: script Python untuk proses transkripsi
- `requirements.txt`: dependency Python

## Cara pakai di Colab

1. Buka `colab_transcribe.ipynb` di Google Colab.
2. Ubah runtime ke GPU.
3. Jalankan cell setup paling atas.
   Cell ini akan:
   - clone repo kalau belum ada
   - `git pull` kalau repo sudah ada
   - install dependency
   - mount Google Drive
4. Jalankan cell panel kontrol.
5. Di panel, user tinggal:
   - pilih `Upload Sekarang` atau `Pilih dari Google Drive`
   - kalau pakai upload, klik `Upload Video`
   - kalau pakai Drive, klik `Refresh File Drive` lalu pilih file
   - atur folder output, bahasa, model, dan mode
   - klik `Mulai Transkrip`

## Kenapa ini enak untuk update script

Kalau Anda ubah script di laptop lalu push ke GitHub, user tidak perlu upload notebook atau script lagi ke Colab.

Cukup buka notebook yang sama dan jalankan cell setup. Notebook akan otomatis menarik versi terbaru dari:

```bash
https://github.com/pat993/auto-subtitle
```

## Contoh command manual

```bash
python transcribe.py \
  --input "/content/drive/MyDrive/Videos/contoh.mp4" \
  --output_dir "/content/drive/MyDrive/Transcripts" \
  --model large-v3 \
  --language id
```

Kalau bahasa ingin dideteksi otomatis, hapus argumen `--language`.

## Catatan penting

- Jika memakai mode upload, file video memang tetap perlu di-upload setiap sesi Colab baru karena storage upload Colab tidak permanen.
- Jika ingin menghindari upload berulang, simpan video di Google Drive lalu pilih mode Drive.
- Untuk subtitle bahasa Indonesia, `language=id` biasanya lebih stabil dibanding auto detect.
