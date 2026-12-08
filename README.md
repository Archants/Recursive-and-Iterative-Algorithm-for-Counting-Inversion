# Recursive and Iterative Algorithm for Counting Inversion

Program untuk membandingkan **algoritma iteratif** dan **algoritma rekursif** dalam
menghitung jumlah inversi pada sebuah array, lengkap dengan pengukuran waktu jalan,
tabel, dan grafik.

Dibuat sebagai Tugas Besar mata kuliah Analisis Kompleksitas Algoritma.

---

## Masalah

Inversi adalah pasangan indeks `(i, j)` dengan `i < j` tetapi `A[i] > A[j]`.

Contoh pada `[2, 4, 1, 3, 5]` ada 3 inversi: `(2,1)`, `(4,1)`, `(4,3)`.

Jumlah inversi mengukur seberapa jauh sebuah urutan dari keadaan terurut. Karena itu
ukuran ini dipakai, misalnya, untuk membandingkan dua daftar peringkat.

## Dua algoritma yang dibandingkan

| | Iteratif | Rekursif |
|---|---|---|
| Nama | Brute force | Divide and conquer (berbasis merge sort) |
| Ide | Periksa semua pasangan `(i, j)` | Hitung inversi kiri + kanan + silang saat merge |
| Jumlah perbandingan | Selalu `n(n-1)/2` | Bergantung susunan data |
| Kompleksitas | `Theta(n^2)` | `Theta(n log n)` |

Relasi rekurens algoritma rekursif: `T(n) = 2T(n/2) + n`.

Dua hal yang menentukan kebenaran hasil pengukuran, dan sudah ditangani di kode:

1. **Merge memakai penunjuk indeks, bukan `pop(0)`.** Menghapus elemen terdepan sebuah
   list Python itu `O(n)`, yang membuat merge menjadi `O(n^2)` dan hasil ukur rekursif
   jadi salah.
2. **Array terurut hasil merge ikut dikembalikan**, karena dipakai oleh level di atasnya.

---

## Isi repo

| File | Keterangan |
|---|---|
| `logika.py` | Dua algoritma, pembuatan data, pengukuran waktu, pemeriksaan input. Tanpa kode tampilan. |
| `app.py` | Program utama: tampilan NiceGUI. |
| `hasil_*.csv` | Hasil pengukuran yang disimpan dari program. |

Pemisahan ini disengaja: `logika.py` bisa diuji sendiri lewat terminal tanpa menyalakan
tampilan, dan bisa dipanggil dari skrip lain kalau nanti butuh menjalankan banyak
pengukuran sekaligus.

## Cara menjalankan

```
pip install nicegui
python app.py
```

Browser akan terbuka sendiri di `http://127.0.0.1:8080`.

Untuk uji cepat algoritmanya saja, tanpa tampilan:

```
python logika.py
```

Perintah itu memeriksa contoh `[2, 4, 1, 3, 5]`, memastikan data selang-seling untuk
`n = 8` menghasilkan `[7, 3, 5, 1, 6, 2, 4, 0]`, lalu memastikan kedua algoritma
memberi jumlah inversi yang sama di keempat susunan data.

---

## Fitur program

- Memilih algoritma: keduanya, iteratif saja, atau rekursif saja.
- Memilih susunan data: acak, terurut, terbalik, atau selang-seling.
- Menentukan `n` terbesar. Program otomatis mengukur **10 titik** yang sama rata,
  yaitu `n = i x (n_terbesar / 10)` untuk `i = 1` sampai `10`.
- Tabel perbandingan: waktu iteratif, waktu rekursif, rasio, jumlah inversi, dan
  jumlah pengulangan pengukuran.
- Grafik waktu terhadap `n`, dengan pilihan **skala log**. Pilihan ini perlu karena
  pada skala biasa garis rekursif nyaris menempel sumbu nol ketika selisihnya sudah
  ratusan kali.
- Pemeriksaan kebenaran: jumlah inversi kedua algoritma dibandingkan di setiap titik.
  Kalau berbeda, program menandainya sebagai bug dan memperingatkan agar angkanya
  tidak dipakai.
- Peringatan sebelum pengukuran yang diperkirakan lama.
- Menyimpan hasil ke CSV. File yang sudah ada tidak pernah ditimpa; penyimpanan
  berikutnya diberi akhiran `(2)`, `(3)`, dan seterusnya.

## Susunan data

| Susunan | Isi array | Jumlah inversi | Peran |
|---|---|---|---|
| Acak | permutasi acak dengan seed tetap | sekitar `n(n-1)/4` | kasus rata-rata |
| Terurut | `0, 1, 2, ..., n-1` | 0 | kasus terbaik rekursif |
| Terbalik | `n-1, ..., 1, 0` | `n(n-1)/2`, paling banyak | juga cepat untuk rekursif |
| Selang-seling | susunan khusus | sekitar `n^2/4` | **kasus terburuk rekursif** |

Perlu dicatat: **data terbalik bukan kasus terburuk** algoritma rekursif. Data terbalik
memang punya inversi terbanyak, tetapi jumlah perbandingan saat merge-nya hampir sama
dengan data terurut, karena seluruh elemen satu sisi lebih kecil daripada sisi lain.
Kasus terburuk adalah data selang-seling, yang membuat merge selalu bergantian
kiri-kanan sehingga mencapai `n-1` perbandingan per merge.

Data selang-seling dibangun dengan mengambil elemen indeks ganjil sebagai bagian kiri
(ukurannya `n//2`, sama dengan cara algoritma rekursif membagi array) lalu menyusun
kedua bagian secara rekursif.

## Cara pengukuran

- Yang masuk timer hanya pemanggilan algoritma. Pembuatan dan penyalinan array
  dilakukan di luar timer.
- Timer memakai `time.perf_counter()`, yang monotonic dan beresolusi tinggi,
  bukan `time.time()`.
- Untuk `n` kecil satu kali jalan terlalu singkat untuk terbaca, jadi pengukuran
  diulang sampai totalnya minimal 0,2 detik lalu dirata-rata. Jumlah pengulangan
  ditampilkan di kolom terakhir tabel.
- Kedua algoritma menerima salinan array yang sama di setiap titik `n`.
- Perhitungan berjalan di thread terpisah. Tampilan hanya diperbarui di antara dua
  titik `n`, tidak pernah saat algoritma sedang diukur.

## Pengaturan

Semua angka yang mungkin ingin diubah ada di blok atas tiap file.

`logika.py`:

```python
N_MIN = 10              # n terbesar yang paling kecil boleh dimasukkan
N_MAKS_BATAS = 30000    # batas atas
KELIPATAN = 10          # n terbesar harus kelipatan ini
JUMLAH_TITIK = 10       # satu kali jalan = berapa titik n
MIN_DURASI = 0.2        # detik, ambang pengulangan pengukuran
SEED = 42               # supaya data acak bisa diulang persis
```

`app.py`:

```python
ITERATIF = "#9E1B4E"    # warna garis iteratif
REKURSIF = "#0E7C86"    # warna garis rekursif
TINGGI_PLOT = 360
TINGGI_KONTROL = 40
HOST = "127.0.0.1"
PORT = 8080
PORT_CADANGAN = 20
```

---

## Contoh hasil

Satu kali jalan pada susunan **selang-seling**, `n` terbesar 20.000:

| n | Iteratif (ms) | Rekursif (ms) | Rasio | Inversi |
|---|---|---|---|---|
| 2.000 | 159,62 | 4,58 | 34,8 | 1.003.564 |
| 4.000 | 542,23 | 9,17 | 59,1 | 4.008.128 |
| 6.000 | 1.183,44 | 14,76 | 80,2 | 9.010.684 |
| 8.000 | 2.043,85 | 19,33 | 105,7 | 16.018.256 |
| 10.000 | 3.205,09 | 25,23 | 127,0 | 25.018.572 |
| 20.000 | 12.881,24 | 54,78 | 235,2 | 100.042.144 |

Yang terbaca dari angka ini:

- Saat `n` digandakan dari 4.000 ke 8.000, waktu iteratif naik sekitar 3,8 kali, mendekati
  4 kali seperti yang diharapkan dari `n^2`.
- Pada penggandaan yang sama, waktu rekursif naik sekitar 2,1 kali, yaitu sedikit di atas
  linear, sesuai `n log n`.
- Rasio antara keduanya membesar terus seiring `n`, dari 34,8 kali menjadi 235,2 kali.

Angka absolutnya bergantung pada mesin dan versi Python, tetapi pola pertumbuhannya
yang jadi bahan analisis, bukan angkanya sendiri.

---

## Catatan

**Port 8080 ditolak di Windows (`WinError 10013`).** Windows mencadangkan sebagian
rentang port untuk Hyper-V, WSL, dan Docker, dan port itu tidak bisa dipakai walaupun
tidak ada program lain yang menggunakannya. Program sudah menguji port sebelum
menyalakan server dan otomatis pindah ke port berikutnya kalau ditolak. Daftar port
yang dicadangkan bisa dilihat dengan:

```
netsh interface ipv4 show excludedportrange protocol=tcp
```

**Batas `n` 30.000.** Di Python, satu kali jalan algoritma iteratif pada `n = 30.000`
memakan belasan detik, dan satu kali pengukuran penuh sekitar satu menit. Batas ini
dipilih supaya program masih nyaman dipakai.

**Rekursi.** Kedalaman rekursi hanya sekitar `log2(n)`, jadi untuk `n = 30.000` cukup
sekitar 15 level dan tidak mendekati batas rekursi bawaan Python.
