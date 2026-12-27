# Final Project Struktur Data dan Analisis Algoritma

Aplikasi navigasi dengan satu titik awal dan beberapa titik tujuan, seperti fitur multi tujuan di Grab/Gojek. Peta memakai gambar peta Fortnite dengan 13 POI dan 16 jalan yang tetap.

Dibuat dengan Python: backend untuk algoritma, Tkinter untuk tampilan.

## Fitur

- Pilih 1 titik awal dan beberapa tujuan langsung di peta.
- Dua mode rute:
  - **Sesuai Urutan**: tujuan dikunjungi sesuai urutan klik.
  - **Otomatis (Greedy)**: selalu menuju tujuan terdekat yang belum dikunjungi.
- Menampilkan garis rute, urutan kunjungan, jarak tiap ruas, dan jarak total.
- Animasi titik yang berjalan mengikuti rute.

## Cara menjalankan

```
python3 -m pip install pillow
python3 app.py
```

Pastikan `map.png`, `app.py`, dan `backend.py` ada di folder yang sama.

## Cara pakai

1. Klik POI pertama sebagai titik awal (hijau, "S").
2. Klik beberapa POI lain sebagai tujuan. Klik lagi untuk membatalkan.
3. Pilih mode rute, lalu klik **Hitung Rute**.
4. **Reset Pilihan** untuk mengulang.

## Struktur file

| File | Isi |
|---|---|
| `app.py` | tampilan Tkinter dan data POI + jalan (`POIS_PX`, `ROADS`) |
| `backend.py` | graf, Dijkstra, dan dua mode rute |
| `map.png` | gambar peta |

## Algoritma

- **Graf**: POI sebagai node, jalan sebagai edge berbobot jarak (meter).
- **Dijkstra**: mencari jarak dan jalur terpendek antar dua titik.
- **Sesuai Urutan**: Dijkstra berantai mengikuti urutan klik.
- **Greedy (nearest neighbor)**: di tiap langkah, pilih tujuan dengan jarak Dijkstra terkecil.

## Mengubah peta

- Tambah atau pindahkan POI di `POIS_PX` (posisi dalam piksel gambar 1080 x 1080).
- Tambah jalan di `ROADS` dengan pasangan nama POI, misalnya `("Loot Lake", "Dusty Depot")`.
