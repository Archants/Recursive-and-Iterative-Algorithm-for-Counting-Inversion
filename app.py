"""
Counting Inversions -- program utama (tampilan NiceGUI).

Logika algoritma dan pengukuran ada di logika.py.
Jalankan:  python app.py
Lalu buka http://localhost:8080
"""

import csv
import os
import socket
import threading

from nicegui import ui

import logika

# =====================================================================
# WARNA DAN UKURAN  (ubah di sini saja)
# =====================================================================
GROUND = "#F2F7F9"
SURFACE = "#FFFFFF"
BAND = "#123A4A"
BAND_TEKS = "#A8C2CC"
TINTA = "#16242F"
SEKUNDER = "#5C666D"
GRID = "#C6D4DB"
GARIS_TIPIS = "#D7E2E7"
MATI = "#8A9BA4"

ITERATIF = "#9E1B4E"
REKURSIF = "#0E7C86"

COCOK = "#15702F"
AWAS_ISI = "#FCF4E2"
AWAS_GARIS = "#C6A245"
GALAT_ISI = "#FDEFF3"
GALAT_GARIS = "#D08FA6"
GALAT_TEKS = "#8A1038"
GAGAL = "#8E1B40"

TINGGI_PLOT = 360          # piksel
TINGGI_KONTROL = 40        # tinggi semua tombol dan isian di baris kontrol
AMBANG_PERINGATAN = 20.0   # detik; di atas ini munculkan konfirmasi

HOST = "127.0.0.1"   # hanya dari komputer ini. Ganti "0.0.0.0" kalau mau dibuka dari HP.
PORT = 8080          # port pertama yang dicoba
PORT_CADANGAN = 20   # kalau port terpakai atau diblokir Windows, coba PORT+1, PORT+2, ...

ui.colors(primary=BAND)

# =====================================================================
# KEADAAN PROGRAM
# =====================================================================
S = {
    "status": "idle",        # idle | jalan | selesai
    "baris": [],             # hasil sweep terakhir
    "galat": "",
    "progres": "",
    "n_maks": 0,
    "skenario": "acak",
    "algoritma": "keduanya",
    "log": False,
    "batal": False,
    "revisi": 0,             # dinaikkan tiap ada perubahan dari thread
    "tergambar": -1,
}


def pakai_iteratif():
    return S["algoritma"] in ("keduanya", "iteratif")


def pakai_rekursif():
    return S["algoritma"] in ("keduanya", "rekursif")


def angka(x, desimal=2):
    """Format gaya Indonesia: 14000.23 -> 14.000,23"""
    if x is None:
        return "-"
    s = "{:,.{}f}".format(x, desimal)
    return s.replace(",", "#").replace(".", ",").replace("#", ".")


def baris_gagal():
    """Titik n yang jumlah inversinya tidak sama, kalau ada."""
    for b in S["baris"]:
        if not b["cocok"]:
            return b
    return None


# =====================================================================
# MENJALANKAN SWEEP
# =====================================================================
def kerja():
    """Dijalankan di thread terpisah."""
    ke = 0
    for b in logika.sweep(S["n_maks"], S["skenario"],
                          pakai_iteratif(), pakai_rekursif()):
        if S["batal"]:
            break
        ke += 1
        S["baris"].append(b)
        S["progres"] = "Titik {} dari {} selesai, n = {}".format(
            ke, logika.JUMLAH_TITIK, b["n"])
        # Tampilan hanya diperbarui di antara dua titik n, bukan saat
        # algoritma sedang diukur.
        S["revisi"] += 1

    S["status"] = "idle" if S["batal"] else "selesai"
    S["revisi"] += 1


def jalankan(n_maks):
    S["status"] = "jalan"
    S["baris"] = []
    S["galat"] = ""
    S["n_maks"] = n_maks
    S["progres"] = "Menyiapkan data..."
    S["batal"] = False
    S["revisi"] += 1
    gambar_ulang()
    threading.Thread(target=kerja, daemon=True).start()


def mulai():
    nilai, galat = logika.periksa_n_maks(input_n.value)
    S["galat"] = galat
    if nilai is None:
        gambar_ulang()
        return

    detik = logika.perkiraan_detik(nilai, pakai_iteratif(), pakai_rekursif())
    if detik > AMBANG_PERINGATAN:
        tanya_lanjut(nilai, detik)
    else:
        jalankan(nilai)


def tanya_lanjut(n_maks, detik):
    with ui.dialog() as kotak, ui.card().classes("p-0 gap-0").style(
            "background: " + SURFACE + "; border-radius: 4px"):
        with ui.column().classes("gap-0 p-5").style(
                "background: " + AWAS_ISI + "; border-bottom: 1px solid " + AWAS_GARIS):
            ui.label("Pengukuran akan lama").classes("text-base font-semibold")
            ui.label("Perkiraan sekitar {:.0f} detik. Bagian terberatnya iteratif "
                     "di n = {}.".format(detik, n_maks)).classes("text-sm mt-2").style(
                "color: " + TINTA)
        with ui.row().classes("gap-2 p-4 justify-end"):
            ui.button("Turunkan n", on_click=kotak.close).props("outline")
            ui.button("Teruskan", on_click=lambda: (kotak.close(), jalankan(n_maks)))
    kotak.open()


def hentikan():
    S["batal"] = True
    S["progres"] = "Menghentikan setelah titik ini selesai..."
    gambar_ulang()


def ganti_log(nilai):
    S["log"] = nilai
    gambar_ulang()


def simpan_csv():
    if not S["baris"]:
        ui.notify("Belum ada hasil untuk disimpan.")
        return

    nama = "hasil_{}_{}.csv".format(S["skenario"], S["n_maks"])
    jalur = os.path.join(os.path.dirname(os.path.abspath(__file__)), nama)

    # jangan pernah menimpa file yang sudah ada
    dasar, ext = os.path.splitext(jalur)
    ke = 2
    while os.path.exists(jalur):
        jalur = "{} ({}){}".format(dasar, ke, ext)
        ke += 1

    with open(jalur, "w", newline="", encoding="utf-8") as f:
        tulis = csv.writer(f)
        tulis.writerow(["n", "ms_iteratif", "ms_rekursif", "rasio", "inversi",
                        "ulangan_iteratif", "ulangan_rekursif", "skenario"])
        for b in S["baris"]:
            tulis.writerow([b["n"], b["ms_iteratif"], b["ms_rekursif"], b["rasio"],
                            b["inversi"], b["ulangan_iteratif"],
                            b["ulangan_rekursif"], S["skenario"]])

    ui.notify("Tersimpan: " + os.path.basename(jalur))


# =====================================================================
# GRAFIK
# =====================================================================
def opsi_grafik():
    baris = S["baris"]
    xs = [str(b["n"]) for b in baris]
    seri = []

    if pakai_iteratif():
        seri.append({
            "name": "Iteratif",
            "type": "line",
            "symbolSize": 7,
            "lineStyle": {"width": 2.8, "color": ITERATIF},
            "itemStyle": {"color": ITERATIF},
            "data": [b["ms_iteratif"] for b in baris],
        })
    if pakai_rekursif():
        seri.append({
            "name": "Rekursif",
            "type": "line",
            "symbolSize": 7,
            "lineStyle": {"width": 2.8, "color": REKURSIF},
            "itemStyle": {"color": REKURSIF},
            "data": [b["ms_rekursif"] for b in baris],
        })

    return {
        "animation": False,
        "grid": {"left": 78, "right": 30, "top": 46, "bottom": 58},
        "legend": {"top": 10, "right": 10, "textStyle": {"color": SEKUNDER}},
        "tooltip": {"trigger": "axis"},
        "xAxis": {
            "type": "category",
            "data": xs,
            "name": "n",
            "nameLocation": "middle",
            "nameGap": 34,
            "nameTextStyle": {"color": SEKUNDER},
            "axisLine": {"lineStyle": {"color": TINTA}},
            "axisTick": {"lineStyle": {"color": GRID}},
            "axisLabel": {"color": SEKUNDER},
        },
        "yAxis": {
            "type": "log" if S["log"] else "value",
            "name": "ms",
            "nameTextStyle": {"color": SEKUNDER},
            "axisLine": {"show": True, "lineStyle": {"color": TINTA}},
            "splitLine": {"lineStyle": {"color": GRID}},
            "axisLabel": {"color": SEKUNDER},
        },
        "series": seri,
    }


# =====================================================================
# TAMPILAN
# =====================================================================
ui.query("body").style("background: " + GROUND)
ui.query(".nicegui-content").classes("p-0 gap-0")

# Semua kontrol dibuat setinggi TINGGI_KONTROL, dan tiap kelompok pilihan
# diberi kotak bergaris dengan sekat di antara pilihannya, seperti di mockup.
ui.add_head_html("""
<style>
  .baris-kontrol .q-btn {{ height: {t}px; }}
  .baris-kontrol .q-field--outlined .q-field__control {{
      height: {t}px; min-height: {t}px;
  }}
  .kotak-pilihan {{
      border: 1px solid {tinta};
      border-radius: 4px;
      overflow: hidden;
      height: {t}px;
  }}
  .kotak-pilihan .q-btn {{
      border-radius: 0;
      padding-left: 15px;
      padding-right: 15px;
  }}
  .kotak-pilihan .q-btn + .q-btn {{ border-left: 1px solid {tinta}; }}
</style>
""".format(t=TINGGI_KONTROL, tinta=TINTA))

# ----- band kepala -----
with ui.row().classes("w-full items-baseline gap-5 px-10 py-4").style("background: " + BAND):
    ui.label("Counting inversions").classes("text-xl font-bold grow").style("color: #FFFFFF")
    ui.label("Mengukur waktu jalan dua algoritma pada data yang sama") \
        .classes("text-sm").style("color: " + BAND_TEKS)

# ----- baris kontrol -----
PROPS_PILIHAN = "no-caps unelevated dense color=white text-color=dark toggle-color=primary"


def label_kecil(teks_label):
    ui.label(teks_label).classes("text-xs").style("color: " + SEKUNDER)


with ui.row().classes("baris-kontrol w-full items-end gap-10 px-10 py-5").style(
        "background: " + SURFACE + "; border-bottom: 1px solid " + GRID):

    with ui.column().classes("gap-2"):
        label_kecil("Algoritma")
        pilih_algoritma = ui.toggle(
            {"keduanya": "Keduanya", "iteratif": "Iteratif", "rekursif": "Rekursif"},
            value="keduanya",
        ).props(PROPS_PILIHAN).classes("kotak-pilihan")

    with ui.column().classes("gap-2"):
        label_kecil("Susunan data")
        pilih_skenario = ui.toggle(
            {"acak": "Acak", "terurut": "Terurut",
             "terbalik": "Terbalik", "selang-seling": "Selang-seling"},
            value="acak",
        ).props(PROPS_PILIHAN).classes("kotak-pilihan")

    with ui.column().classes("gap-2"):
        label_kecil("n terbesar")
        input_n = ui.input(value=str(logika.N_MAKS_BATAS)) \
            .props("outlined dense") \
            .classes("w-32").style("font-family: monospace")

    area_tombol = ui.row().classes("items-end gap-4")


@ui.refreshable
def isi_tombol():
    if S["status"] == "jalan":
        ui.button("Hentikan", on_click=hentikan).props("outline no-caps")
    else:
        ui.button("Mulai ukur", on_click=mulai).props("unelevated no-caps")
        if S["status"] == "selesai":
            ui.button("Simpan CSV", on_click=simpan_csv).props("outline no-caps")

    nilai, _ = logika.periksa_n_maks(input_n.value)
    if nilai is not None:
        detik = logika.perkiraan_detik(nilai, pakai_iteratif(), pakai_rekursif())
        langkah = nilai // logika.JUMLAH_TITIK
        ui.label("{} titik, jarak {}. Perkiraan {:.0f} detik.".format(
            logika.JUMLAH_TITIK, angka(langkah, 0), detik)) \
            .classes("text-xs self-center").style(
                "color: " + SEKUNDER + "; max-width: 210px; line-height: 1.5")


with area_tombol:
    isi_tombol()

pilih_algoritma.on_value_change(lambda e: (S.update(algoritma=e.value), gambar_ulang()))
pilih_skenario.on_value_change(lambda e: (S.update(skenario=e.value), gambar_ulang()))
input_n.on_value_change(lambda e: isi_tombol.refresh())


# ----- bagian yang berubah-ubah -----
@ui.refreshable
def bagian_bawah():
    baris = S["baris"]

    # pesan input tidak sah
    if S["galat"]:
        with ui.row().classes("mx-10 mt-4 items-start gap-2 px-4 py-3").style(
                "background: " + GALAT_ISI + "; border: 1px solid " + GALAT_GARIS):
            ui.label(S["galat"]).classes("text-sm").style("color: " + GALAT_TEKS)

    # jumlah inversi tidak sama -> ada bug, angkanya jangan dipakai
    gagal = baris_gagal()
    if gagal is not None:
        with ui.column().classes("mx-10 mt-4 gap-2 px-4 py-4").style(
                "background: " + GAGAL + "; color: #FFFFFF"):
            ui.label("Kedua algoritma memberi angka berbeda di n = {}.".format(gagal["n"])) \
                .classes("text-base font-semibold")
            ui.label("iteratif {}  |  rekursif {}".format(
                angka(gagal["inv_iteratif"], 0), angka(gagal["inv_rekursif"], 0))) \
                .classes("text-sm").style("font-family: monospace")
            ui.label("Ada bug di implementasi. Jangan pakai angka pengukuran ini "
                     "untuk laporan.").classes("text-sm").style("color: #F2CFDB")

    # strip progres
    if S["status"] == "jalan":
        with ui.row().classes("w-full items-center gap-7 px-10 py-4 mt-0").style(
                "background: #E4EFF2; border-bottom: 1px solid " + GRID):
            with ui.row().classes("gap-1"):
                for ke in range(logika.JUMLAH_TITIK):
                    if ke < len(baris):
                        isi = BAND
                    elif ke == len(baris):
                        isi = ITERATIF
                    else:
                        isi = SURFACE
                    ui.element("div").style(
                        "width: 26px; height: 12px; background: {}; border: 1px solid {}"
                        .format(isi, GRID))
            ui.label(S["progres"]).classes("text-sm")

    # grafik
    with ui.column().classes("w-full gap-3 px-10 pt-6 pb-2"):
        with ui.row().classes("w-full items-center gap-5"):
            ui.label("Waktu jalan terhadap n").classes("text-lg font-semibold grow")
            ui.switch("Skala log", value=S["log"],
                      on_change=lambda e: ganti_log(e.value)).props("dense")

        if baris:
            ui.echart(opsi_grafik()).classes("w-full").style(
                "height: {}px; background: {}; border: 1px solid {}".format(
                    TINGGI_PLOT, SURFACE, GRID))
        else:
            with ui.column().classes("w-full items-center justify-center").style(
                    "height: {}px; background: {}; border: 1px solid {}".format(
                        TINGGI_PLOT, SURFACE, GRID)):
                ui.label("Belum ada pengukuran. Atur parameter di atas, "
                         "lalu tekan Mulai ukur.").classes("text-sm").style(
                    "color: " + SEKUNDER)

    # baris readout
    akhir = baris[-1] if baris else None
    with ui.row().classes("w-full items-start gap-12 mx-10 mt-4 px-6 py-5").style(
            "width: calc(100% - 80px); background: " + SURFACE
            + "; border: 1px solid " + GRID + "; border-top: 3px solid " + BAND):
        for judul, nilai, warna in [
            ("Iteratif pada n terbesar",
             (angka(akhir["ms_iteratif"]) + " ms") if akhir and akhir["ms_iteratif"] else "-",
             ITERATIF),
            ("Rekursif pada n terbesar",
             (angka(akhir["ms_rekursif"]) + " ms") if akhir and akhir["ms_rekursif"] else "-",
             REKURSIF),
            ("Iteratif berbanding rekursif",
             (angka(akhir["rasio"], 1) + " kali") if akhir and akhir["rasio"] else "-",
             TINTA),
        ]:
            with ui.column().classes("gap-1"):
                ui.label(judul).classes("text-xs").style("color: " + SEKUNDER)
                ui.label(nilai).classes("text-3xl font-bold").style(
                    "color: " + (warna if nilai != "-" else MATI))

    # status kecocokan
    if S["status"] == "selesai" and gagal is None and pakai_iteratif() and pakai_rekursif():
        ui.label("Jumlah inversi kedua algoritma sama di {} titik.".format(len(baris))) \
            .classes("text-sm mx-10 mt-3 font-medium").style("color: " + COCOK)

    # tabel
    with ui.column().classes("w-full gap-3 px-10 pt-6 pb-10"):
        ui.label("Sepuluh titik ukur").classes("text-lg font-semibold")

        kolom = [
            {"name": "n", "label": "n", "field": "n", "align": "left"},
            {"name": "it", "label": "Iteratif (ms)", "field": "it", "align": "right"},
            {"name": "rk", "label": "Rekursif (ms)", "field": "rk", "align": "right"},
            {"name": "rs", "label": "Rasio", "field": "rs", "align": "right"},
            {"name": "iv", "label": "Inversi", "field": "iv", "align": "right"},
            {"name": "ul", "label": "Ulangan it / rek", "field": "ul", "align": "right"},
        ]
        isi = []
        for b in baris:
            isi.append({
                "n": angka(b["n"], 0),
                "it": angka(b["ms_iteratif"]),
                "rk": angka(b["ms_rekursif"]),
                "rs": angka(b["rasio"], 1),
                "iv": angka(b["inversi"], 0),
                "ul": "{} / {}".format(b["ulangan_iteratif"], b["ulangan_rekursif"]),
            })

        tabel = ui.table(columns=kolom, rows=isi, row_key="n").classes("w-full")
        tabel.props("flat bordered dense")
        if not isi:
            ui.label("Tabel akan terisi satu baris setiap satu titik n selesai diukur.") \
                .classes("text-sm").style("color: " + SEKUNDER)


bagian_bawah()


def gambar_ulang():
    isi_tombol.refresh()
    bagian_bawah.refresh()


def pantau():
    """Thread kerja hanya menaikkan S['revisi']; penggambaran tetap di thread utama."""
    if S["revisi"] != S["tergambar"]:
        S["tergambar"] = S["revisi"]
        gambar_ulang()


ui.timer(0.3, pantau)


# =====================================================================
# PORT
# Windows sering mencadangkan sebagian port untuk Hyper-V / WSL / Docker.
# Kalau port itu dipakai, bind-nya gagal dengan WinError 10013 walaupun
# tidak ada program lain yang memakainya. Jadi dicari yang bisa dipakai.
# =====================================================================
def cari_port(host, port_awal, percobaan):
    for port in range(port_awal, port_awal + percobaan):
        uji = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            uji.bind((host, port))
            return port
        except OSError:
            continue
        finally:
            uji.close()
    raise RuntimeError(
        "Tidak ada port yang bisa dipakai dari {} sampai {}. "
        "Ubah PORT di bagian atas app.py.".format(
            port_awal, port_awal + percobaan - 1))


port_dipakai = cari_port(HOST, PORT, PORT_CADANGAN)
if port_dipakai != PORT:
    print("Port {} tidak bisa dipakai, memakai port {}.".format(PORT, port_dipakai))
print("Buka http://{}:{}".format(HOST, port_dipakai))

ui.run(title="Counting Inversions", host=HOST, port=port_dipakai,
       reload=False, show=True, favicon="📈")
