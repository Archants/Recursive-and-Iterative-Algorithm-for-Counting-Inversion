"""
Counting Inversions -- logika program.

Isi file ini: dua algoritma, pembuatan data, dan pengukuran waktu.
Tidak ada kode tampilan di sini, supaya bisa diuji sendiri lewat terminal.
"""

import random
import time

# =====================================================================
# PENGATURAN  (ubah di sini saja)
# =====================================================================
N_MIN = 10              # n maksimum terkecil yang boleh dimasukkan
N_MAKS_BATAS = 30000    # batas atas n maksimum
KELIPATAN = 10          # n maksimum harus kelipatan ini
JUMLAH_TITIK = 10       # satu sweep = berapa titik n
MIN_DURASI = 0.2        # detik; ulangi pengukuran sampai totalnya minimal ini
SEED = 42               # supaya data acak bisa diulang persis

SKENARIO = ["acak", "terurut", "terbalik", "selang-seling"]

# Perkiraan waktu iteratif di n = 30000 pada Python, dipakai untuk
# menghitung perkiraan lama sweep sebelum tombol ditekan.
DETIK_ITERATIF_30K = 14.0


# =====================================================================
# ALGORITMA 1 -- ITERATIF (brute force), Theta(n^2)
# Jumlah perbandingan selalu n(n-1)/2, apa pun isi datanya.
# =====================================================================
def hitung_iteratif(a):
    hitung = 0
    n = len(a)
    for i in range(n - 1):
        ai = a[i]
        for j in range(i + 1, n):
            if ai > a[j]:
                hitung += 1
    return hitung


# =====================================================================
# ALGORITMA 2 -- REKURSIF (divide and conquer), Theta(n log n)
# Mengembalikan (array_terurut, jumlah_inversi).
# Array terurut wajib ikut dikembalikan karena dipakai level di atasnya.
# =====================================================================
def hitung_rekursif(a):
    if len(a) <= 1:
        return a, 0

    tengah = len(a) // 2
    kiri, inv_kiri = hitung_rekursif(a[:tengah])
    kanan, inv_kanan = hitung_rekursif(a[tengah:])

    hasil = []
    i = 0
    j = 0
    inv_silang = 0
    n_kiri = len(kiri)
    n_kanan = len(kanan)

    # Pakai penunjuk indeks i dan j. JANGAN pop(0) karena itu O(n)
    # dan membuat merge jadi O(n^2), sehingga hasil ukur rekursif salah.
    while i < n_kiri and j < n_kanan:
        if kanan[j] < kiri[i]:
            hasil.append(kanan[j])
            j += 1
            inv_silang += n_kiri - i   # semua sisa kiri lebih besar dari kanan[j]
        else:
            hasil.append(kiri[i])      # kiri[i] <= kanan[j]; yang sama tidak dihitung
            i += 1

    # salin sisa salah satu sisi
    hasil.extend(kiri[i:])
    hasil.extend(kanan[j:])

    return hasil, inv_kiri + inv_kanan + inv_silang


# Pembungkus supaya kedua algoritma sama-sama "array masuk, angka keluar".
def jalan_iteratif(a):
    return hitung_iteratif(a)


def jalan_rekursif(a):
    return hitung_rekursif(a)[1]


# =====================================================================
# PEMBUATAN DATA
# =====================================================================
def susun_selang_seling(a):
    """Susunan terburuk untuk algoritma rekursif.

    Elemen kiri diambil dari indeks ganjil supaya ukurannya n//2, sama
    dengan cara hitung_rekursif membagi array. Hasilnya membuat merge
    selalu bergantian kiri-kanan, yaitu n-1 perbandingan per merge.
    Contoh n = 8 -> [7, 3, 5, 1, 6, 2, 4, 0].
    """
    if len(a) <= 1:
        return a
    kiri = a[1::2]
    kanan = a[0::2]
    return susun_selang_seling(kiri) + susun_selang_seling(kanan)


def buat_data(n, skenario):
    if skenario == "acak":
        a = list(range(n))
        random.Random(SEED).shuffle(a)
        return a
    if skenario == "terurut":
        return list(range(n))
    if skenario == "terbalik":
        return list(range(n - 1, -1, -1))
    if skenario == "selang-seling":
        return susun_selang_seling(list(range(n)))
    raise ValueError("skenario tidak dikenal: " + str(skenario))


# =====================================================================
# PENGUKURAN WAKTU
# =====================================================================
def ukur(fungsi, data):
    """Kembalikan (waktu_ms_rata_rata, jumlah_ulangan, hasil_hitung).

    Yang masuk timer hanya pemanggilan fungsi. Penyalinan array
    dilakukan di luar timer. Timer-nya perf_counter (monotonic,
    resolusi tinggi), bukan time.time.
    """
    salinan = list(data)
    t0 = time.perf_counter()
    hasil = fungsi(salinan)
    total = time.perf_counter() - t0
    ulangan = 1

    # Untuk n kecil satu kali jalan terlalu singkat untuk terbaca,
    # jadi diulang sampai total waktunya minimal MIN_DURASI.
    while total < MIN_DURASI:
        salinan = list(data)
        t0 = time.perf_counter()
        fungsi(salinan)
        total += time.perf_counter() - t0
        ulangan += 1

    return (total / ulangan) * 1000.0, ulangan, hasil


# =====================================================================
# SWEEP
# =====================================================================
def titik_n(n_maks):
    langkah = n_maks // JUMLAH_TITIK
    return [langkah * i for i in range(1, JUMLAH_TITIK + 1)]


def perkiraan_detik(n_maks, pakai_iteratif=True, pakai_rekursif=True):
    """Perkiraan kasar lama sweep, untuk ditampilkan sebelum dijalankan."""
    total = 0.0
    for n in titik_n(n_maks):
        if pakai_iteratif:
            satu = DETIK_ITERATIF_30K * (n / 30000.0) ** 2
            total += max(satu, MIN_DURASI)
        if pakai_rekursif:
            total += MIN_DURASI
    return total


def sweep(n_maks, skenario, pakai_iteratif=True, pakai_rekursif=True):
    """Generator. Satu titik n selesai diukur -> satu dict di-yield.

    Dibuat generator supaya tampilan bisa memperbarui diri di ANTARA
    dua titik n, bukan saat algoritma sedang diukur.
    """
    for n in titik_n(n_maks):
        data = buat_data(n, skenario)

        ms_iteratif = None
        ulangan_iteratif = 0
        inv_iteratif = None
        if pakai_iteratif:
            ms_iteratif, ulangan_iteratif, inv_iteratif = ukur(jalan_iteratif, data)

        ms_rekursif = None
        ulangan_rekursif = 0
        inv_rekursif = None
        if pakai_rekursif:
            ms_rekursif, ulangan_rekursif, inv_rekursif = ukur(jalan_rekursif, data)

        # Syarat kebenaran: untuk data yang sama, kedua algoritma
        # harus memberi jumlah inversi yang sama.
        cocok = True
        if inv_iteratif is not None and inv_rekursif is not None:
            cocok = (inv_iteratif == inv_rekursif)

        inversi = inv_iteratif if inv_iteratif is not None else inv_rekursif

        rasio = None
        if ms_iteratif is not None and ms_rekursif not in (None, 0):
            rasio = ms_iteratif / ms_rekursif

        yield {
            "n": n,
            "ms_iteratif": ms_iteratif,
            "ms_rekursif": ms_rekursif,
            "rasio": rasio,
            "inversi": inversi,
            "inv_iteratif": inv_iteratif,
            "inv_rekursif": inv_rekursif,
            "ulangan_iteratif": ulangan_iteratif,
            "ulangan_rekursif": ulangan_rekursif,
            "cocok": cocok,
        }


# =====================================================================
# PEMERIKSAAN INPUT
# =====================================================================
def periksa_n_maks(teks):
    """Kembalikan (nilai, pesan_galat). nilai None berarti tidak sah."""
    teks = str(teks).strip().replace(".", "").replace(" ", "")
    if teks == "":
        return None, "n maksimum belum diisi."
    if not teks.isdigit():
        return None, "n maksimum harus bilangan bulat positif."

    n = int(teks)
    if n < N_MIN:
        return None, "n maksimum minimal {}.".format(N_MIN)
    if n > N_MAKS_BATAS:
        return None, "n maksimum paling besar {}.".format(N_MAKS_BATAS)
    if n % KELIPATAN != 0:
        bawah = (n // KELIPATAN) * KELIPATAN
        atas = bawah + KELIPATAN
        return None, "Harus kelipatan {} supaya {} titiknya bulat. Coba {} atau {}.".format(
            KELIPATAN, JUMLAH_TITIK, bawah, atas)
    return n, ""


# =====================================================================
# UJI CEPAT: python logika.py
# =====================================================================
if __name__ == "__main__":
    contoh = [2, 4, 1, 3, 5]
    print("contoh", contoh)
    print("  iteratif :", hitung_iteratif(contoh), "(harus 3)")
    print("  rekursif :", hitung_rekursif(contoh)[1], "(harus 3)")

    print("selang-seling n=8 :", buat_data(8, "selang-seling"),
          "(harus [7, 3, 5, 1, 6, 2, 4, 0])")

    print()
    for skenario in SKENARIO:
        a = buat_data(2000, skenario)
        x = hitung_iteratif(a)
        y = hitung_rekursif(a)[1]
        print("{:<14} inversi {:>10}  cocok: {}".format(skenario, x, x == y))
