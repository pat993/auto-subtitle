# Auto Subtitle for Google Colab

Repo ini berisi workflow Google Colab untuk membuat transcript dan subtitle yang akurat dari:

- video yang di-upload langsung ke Colab
- video/audio yang dipilih dari folder di Google Drive

Model default yang dipakai adalah `large-v3` lewat `faster-whisper`, karena umumnya memberi hasil paling akurat untuk subtitle otomatis di Colab GPU.

## File utama

- `colab_transcribe.ipynb`: notebook Colab siap jalan
- `transcribe.py`: script Python untuk proses transkripsi
- `requirements.txt`: dependency Python

## Cara pakai di Colab

1. Buka Google Colab dan pilih runtime GPU.
2. Jalankan cell setup di notebook untuk clone atau pull repo ini.
3. Jalankan cell install dependency.
4. Mount Google Drive.
5. Pilih mode input:
   - upload file langsung ke Colab
   - pilih file dari folder Google Drive
6. Jalankan cell transkripsi.
7. Hasil akan disimpan sebagai:
   - `.txt`
   - `.srt`
   - `.vtt`
   - `.json`

## Contoh command manual

```bash
python transcribe.py \
  --input "/content/drive/MyDrive/Videos/contoh.mp4" \
  --output_dir "/content/drive/MyDrive/Transcripts" \
  --model large-v3 \
  --language id
```

Kalau bahasa ingin dideteksi otomatis, hapus argumen `--language`.

## Update script di Colab

Kalau repo ini sudah pernah di-clone di Colab, cukup jalankan:

```bash
cd /content/auto-subtitle
git pull
```

## Catatan akurasi

- Pakai runtime GPU Colab supaya model `large-v3` bisa jalan cepat.
- Untuk subtitle bahasa Indonesia, isi `--language id` biasanya lebih stabil dibanding auto-detect.
- File panjang tetap bisa diproses, tapi waktu transkripsi akan ikut bertambah.
