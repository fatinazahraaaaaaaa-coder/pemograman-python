
import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
import math

# ==================================================
# SISTEM PENDUKUNG KEPUTUSAN PENERIMA BANTUAN SOSIAL
# METODE TOPSIS
# ==================================================

# DATABASE
conn = sqlite3.connect("bansos.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS penerima (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nama TEXT NOT NULL,
    umur INTEGER,
    pekerjaan TEXT,
    pendapatan INTEGER,
    status TEXT,
    rumah TEXT,
    pendidikan TEXT,
    disabilitas TEXT,
    aset TEXT,
    tanggungan INTEGER
)
""")

conn.commit()

# ==================================================
# BOBOT KRITERIA
# ==================================================

bobot = {
    "Umur": 0.10,
    "Pekerjaan": 0.15,
    "Pendapatan": 0.20,
    "Status": 0.05,
    "Rumah": 0.15,
    "Pendidikan": 0.05,
    "Disabilitas": 0.10,
    "Aset": 0.10,
    "Tanggungan": 0.10
}

# ==================================================
# KONVERSI NILAI KRITERIA
# ==================================================

def penilaian(d):

    return {
        "Umur": (
            5 if d[2] >= 60
            else 4 if d[2] >= 18
            else 3
        ),

        "Pekerjaan": {
            "Tidak Bekerja": 5,
            "Buruh Harian": 5,
            "Petani": 4,
            "Pedagang Kecil": 4,
            "Pekerja Swasta": 3,
            "PNS": 1
        }[d[3]],

        "Pendapatan": (
            5 if d[4] < 1000000
            else 4 if d[4] < 2000000
            else 3 if d[4] < 3000000
            else 2 if d[4] < 5000000
            else 1
        ),

        "Status": {
            "Belum Menikah": 2,
            "Menikah": 3,
            "Cerai Hidup": 4,
            "Cerai Mati": 5
        }[d[5]],

        "Rumah": {
            "Tidak Layak": 5,
            "Kurang Layak": 4,
            "Cukup Layak": 3,
            "Layak": 2,
            "Sangat Layak": 1
        }[d[6]],

        "Pendidikan": {
            "Tidak Sekolah": 5,
            "SD": 4,
            "SMP": 3,
            "SMA": 2,
            "Perguruan Tinggi": 1
        }[d[7]],

        "Disabilitas": (
            5 if d[8] == "Ya" else 1
        ),

        "Aset": {
            "Tidak Ada": 5,
            "Sedikit": 4,
            "Sedang": 3,
            "Banyak": 2,
            "Sangat Banyak": 1
        }[d[9]],

        "Tanggungan": (
            5 if d[10] >= 5
            else 4 if d[10] == 4
            else 3 if d[10] == 3
            else 2 if d[10] == 2
            else 1
        )
    }


# ==================================================
# PERHITUNGAN METODE TOPSIS
# ==================================================

def hitung_topsis():

    cursor.execute("SELECT * FROM penerima")
    data = cursor.fetchall()

    if not data:
        return []

    # 1. MATRIKS KEPUTUSAN

    matriks = []

    for d in data:

        nilai = penilaian(d)

        baris = [
            nilai["Umur"],
            nilai["Pekerjaan"],
            nilai["Pendapatan"],
            nilai["Status"],
            nilai["Rumah"],
            nilai["Pendidikan"],
            nilai["Disabilitas"],
            nilai["Aset"],
            nilai["Tanggungan"]
        ]

        matriks.append(baris)

    jumlah_kriteria = len(bobot)
    jumlah_alternatif = len(data)

    # 2. NORMALISASI MATRIKS

    normalisasi = []

    for i in range(jumlah_alternatif):

        baris = []

        for j in range(jumlah_kriteria):

            pembagi = math.sqrt(
                sum(
                    matriks[k][j] ** 2
                    for k in range(jumlah_alternatif)
                )
            )

            if pembagi == 0:
                nilai = 0
            else:
                nilai = matriks[i][j] / pembagi

            baris.append(nilai)

        normalisasi.append(baris)

    # 3. MATRIKS NORMALISASI TERBOBOT

    bobot_list = list(bobot.values())

    terbobot = []

    for i in range(jumlah_alternatif):

        baris = []

        for j in range(jumlah_kriteria):

            nilai = normalisasi[i][j] * bobot_list[j]

            baris.append(nilai)

        terbobot.append(baris)

    # 4. SOLUSI IDEAL POSITIF DAN NEGATIF

    ideal_positif = [
        max(terbobot[i][j] for i in range(jumlah_alternatif))
        for j in range(jumlah_kriteria)
    ]

    ideal_negatif = [
        min(terbobot[i][j] for i in range(jumlah_alternatif))
        for j in range(jumlah_kriteria)
    ]

    # 5. JARAK SOLUSI IDEAL

    hasil = []

    for i in range(jumlah_alternatif):

        d_positif = math.sqrt(
            sum(
                (terbobot[i][j] - ideal_positif[j]) ** 2
                for j in range(jumlah_kriteria)
            )
        )

        d_negatif = math.sqrt(
            sum(
                (terbobot[i][j] - ideal_negatif[j]) ** 2
                for j in range(jumlah_kriteria)
            )
        )

        # 6. NILAI PREFERENSI

        penyebut = d_positif + d_negatif

        if penyebut == 0:
            preferensi = 0.5
        else:
            preferensi = d_negatif / penyebut

        # STATUS PRIORITAS

        if preferensi >= 0.75:
            status = "Prioritas Tinggi"
        elif preferensi >= 0.55:
            status = "Prioritas Sedang"
        else:
            status = "Prioritas Rendah"

        hasil.append({
            "nama": data[i][1],
            "nilai": preferensi,
            "status": status
        })

    # 7. PERANGKINGAN

    hasil.sort(
        key=lambda x: x["nilai"],
        reverse=True
    )

    return hasil


# ==================================================
# JENDELA UTAMA
# ==================================================

root = tk.Tk()

root.title("SPK PENERIMA BANTUAN SOSIAL")
root.geometry("1200x720")
root.minsize(950, 600)
root.configure(bg="#edf2f7")

# STYLE TABEL

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background="white",
    foreground="#263445",
    rowheight=32,
    fieldbackground="white",
    font=("Arial", 10)
)

style.configure(
    "Treeview.Heading",
    background="#174a7e",
    foreground="white",
    font=("Arial", 10, "bold"),
    padding=8
)

style.map(
    "Treeview",
    background=[("selected", "#2563a6")],
    foreground=[("selected", "white")]
)

# ==================================================
# HEADER
# ==================================================

header = tk.Frame(
    root,
    bg="#123c69",
    height=85
)

header.pack(fill="x")
header.pack_propagate(False)

tk.Label(
    header,
    text="SISTEM PENDUKUNG KEPUTUSAN",
    font=("Arial", 21, "bold"),
    fg="white",
    bg="#123c69"
).pack(pady=(12, 2))

tk.Label(
    header,
    text="PENERIMA BANTUAN SOSIAL | METODE TOPSIS",
    font=("Arial", 11),
    fg="white",
    bg="#123c69"
).pack()

# ==================================================
# SIDEBAR
# ==================================================

sidebar = tk.Frame(
    root,
    bg="#174a7e",
    width=225
)

sidebar.pack(side="left", fill="y")
sidebar.pack_propagate(False)

tk.Label(
    sidebar,
    text="MENU UTAMA",
    bg="#174a7e",
    fg="white",
    font=("Arial", 14, "bold")
).pack(pady=25)

# ==================================================
# AREA KONTEN
# ==================================================

content = tk.Frame(
    root,
    bg="#edf2f7"
)

content.pack(
    side="right",
    fill="both",
    expand=True
)


def bersihkan():

    for widget in content.winfo_children():
        widget.destroy()


def judul(teks):

    tk.Label(
        content,
        text=teks,
        font=("Arial", 21, "bold"),
        bg="#edf2f7",
        fg="#123c69"
    ).pack(anchor="w", padx=25, pady=20)


# ==================================================
# DASHBOARD
# ==================================================

def dashboard():

    bersihkan()

    judul("Dashboard SPK BANSOS")

    cursor.execute("SELECT COUNT(*) FROM penerima")
    total = cursor.fetchone()[0]

    hasil = hitung_topsis()

    tinggi = sum(
        1 for x in hasil
        if x["status"] == "Prioritas Tinggi"
    )

    sedang = sum(
        1 for x in hasil
        if x["status"] == "Prioritas Sedang"
    )

    area = tk.Frame(
        content,
        bg="#edf2f7"
    )

    area.pack(fill="x", padx=20)

    statistik = [
        ("TOTAL PENDAFTAR", total, "#2563a6"),
        ("PRIORITAS TINGGI", tinggi, "#15966a"),
        ("PRIORITAS SEDANG", sedang, "#e39a25")
    ]

    for nama, angka, warna in statistik:

        kotak = tk.Frame(
            area,
            bg=warna,
            width=210,
            height=125
        )

        kotak.pack(
            side="left",
            padx=10,
            pady=15
        )

        kotak.pack_propagate(False)

        tk.Label(
            kotak,
            text=nama,
            bg=warna,
            fg="white",
            font=("Arial", 11, "bold")
        ).pack(pady=(22, 5))

        tk.Label(
            kotak,
            text=str(angka),
            bg=warna,
            fg="white",
            font=("Arial", 25, "bold")
        ).pack()

    tk.Label(
        content,
        text="Selamat Datang di Sistem SPK Bantuan Sosial",
        font=("Arial", 16, "bold"),
        bg="#edf2f7",
        fg="#123c69"
    ).pack(anchor="w", padx=30, pady=30)

    tk.Label(
        content,
        text=(
            "Aplikasi ini digunakan untuk membantu proses "
            "penilaian calon penerima bantuan sosial.\n\n"
            "Sistem menggunakan metode TOPSIS dengan "
            "sembilan kriteria penilaian."
        ),
        font=("Arial", 12),
        bg="#edf2f7",
        justify="left"
    ).pack(anchor="w", padx=30)


# ==================================================
# TAMBAH DATA PENDAFTAR
# ==================================================

def tambah_data():

    bersihkan()

    judul("Tambah Data Penerima")

    form = tk.Frame(
        content,
        bg="white",
        padx=25,
        pady=20
    )

    form.pack(
        fill="both",
        padx=25,
        pady=5
    )

    fields = [
        ("Nama Lengkap", "entry"),
        ("Umur", "entry"),

        ("Pekerjaan", [
            "Tidak Bekerja",
            "Buruh Harian",
            "Petani",
            "Pedagang Kecil",
            "Pekerja Swasta",
            "PNS"
        ]),

        ("Pendapatan", "entry"),

        ("Status Perkawinan", [
            "Belum Menikah",
            "Menikah",
            "Cerai Hidup",
            "Cerai Mati"
        ]),

        ("Kondisi Rumah", [
            "Tidak Layak",
            "Kurang Layak",
            "Cukup Layak",
            "Layak",
            "Sangat Layak"
        ]),

        ("Pendidikan", [
            "Tidak Sekolah",
            "SD",
            "SMP",
            "SMA",
            "Perguruan Tinggi"
        ]),

        ("Disabilitas", ["Ya", "Tidak"]),

        ("Aset", [
            "Tidak Ada",
            "Sedikit",
            "Sedang",
            "Banyak",
            "Sangat Banyak"
        ]),

        ("Jumlah Tanggungan", "entry")
    ]

    widgets = {}

    for i, (nama, tipe) in enumerate(fields):

        baris = i // 2
        kolom = (i % 2) * 2

        tk.Label(
            form,
            text=nama,
            bg="white",
            font=("Arial", 10, "bold")
        ).grid(
            row=baris,
            column=kolom,
            sticky="w",
            padx=10,
            pady=12
        )

        if tipe == "entry":

            widget = tk.Entry(
                form,
                width=25,
                font=("Arial", 11)
            )

        else:

            widget = ttk.Combobox(
                form,
                values=tipe,
                width=23,
                state="readonly"
            )

            widget.current(0)

        widget.grid(
            row=baris,
            column=kolom + 1,
            padx=10,
            pady=12
        )

        widgets[nama] = widget

    def simpan():

        try:

            nama = widgets["Nama Lengkap"].get().strip()

            if not nama:
                messagebox.showerror(
                    "Error",
                    "Nama harus diisi!"
                )
                return

            umur = int(widgets["Umur"].get())
            pendapatan = int(widgets["Pendapatan"].get())
            tanggungan = int(
                widgets["Jumlah Tanggungan"].get()
            )

            if not 0 <= umur <= 120:
                messagebox.showerror(
                    "Error",
                    "Umur harus antara 0 sampai 120 tahun!"
                )
                return

            if pendapatan < 0 or tanggungan < 0:
                messagebox.showerror(
                    "Error",
                    "Pendapatan dan tanggungan tidak boleh negatif!"
                )
                return

            cursor.execute("""
                INSERT INTO penerima (
                    nama, umur, pekerjaan, pendapatan,
                    status, rumah, pendidikan,
                    disabilitas, aset, tanggungan
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                nama,
                umur,
                widgets["Pekerjaan"].get(),
                pendapatan,
                widgets["Status Perkawinan"].get(),
                widgets["Kondisi Rumah"].get(),
                widgets["Pendidikan"].get(),
                widgets["Disabilitas"].get(),
                widgets["Aset"].get(),
                tanggungan
            ))

            conn.commit()

            messagebox.showinfo(
                "Berhasil",
                "Data penerima berhasil disimpan!"
            )

            dashboard()

        except ValueError:

            messagebox.showerror(
                "Error",
                "Umur, pendapatan, dan tanggungan harus diisi angka!"
            )

        except sqlite3.Error as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    tk.Button(
        form,
        text="SIMPAN DATA",
        bg="#15966a",
        fg="white",
        font=("Arial", 11, "bold"),
        width=20,
        relief="flat",
        command=simpan
    ).grid(
        row=5,
        column=1,
        pady=20
    )


# ==================================================
# DATA PENDAFTAR
# ==================================================

def data_pendaftar():

    bersihkan()

    judul("Data Pendaftar Bantuan Sosial")

    tabel = ttk.Treeview(
        content,
        columns=(
            "ID",
            "Nama",
            "Umur",
            "Pekerjaan",
            "Pendapatan",
            "Tanggungan"
        ),
        show="headings"
    )

    for col in (
        "ID",
        "Nama",
        "Umur",
        "Pekerjaan",
        "Pendapatan",
        "Tanggungan"
    ):

        tabel.heading(col, text=col)
        tabel.column(col, width=125, anchor="center")

    tabel.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=10
    )

    cursor.execute("SELECT * FROM penerima")

    for d in cursor.fetchall():

        tabel.insert(
            "",
            "end",
            values=(
                d[0],
                d[1],
                d[2],
                d[3],
                "Rp {:,}".format(d[4]),
                d[10]
            )
        )

    def hapus():

        pilihan = tabel.selection()

        if not pilihan:

            messagebox.showwarning(
                "Peringatan",
                "Pilih data yang ingin dihapus!"
            )

            return

        identitas = tabel.item(
            pilihan[0]
        )["values"][0]

        konfirmasi = messagebox.askyesno(
            "Konfirmasi",
            "Apakah kamu yakin ingin menghapus data?"
        )

        if konfirmasi:

            cursor.execute(
                "DELETE FROM penerima WHERE id=?",
                (identitas,)
            )

            conn.commit()

            messagebox.showinfo(
                "Berhasil",
                "Data berhasil dihapus!"
            )

            data_pendaftar()

    tk.Button(
        content,
        text="HAPUS DATA",
        bg="#d93636",
        fg="white",
        font=("Arial", 10, "bold"),
        width=18,
        command=hapus
    ).pack(pady=10)


# ==================================================
# HASIL PERHITUNGAN TOPSIS
# ==================================================

def hasil_seleksi():

    bersihkan()

    judul("Hasil Seleksi Penerima Bansos")

    hasil = hitung_topsis()

    tabel = ttk.Treeview(
        content,
        columns=(
            "Ranking",
            "Nama",
            "Nilai Preferensi",
            "Status"
        ),
        show="headings"
    )

    for col in (
        "Ranking",
        "Nama",
        "Nilai Preferensi",
        "Status"
    ):

        tabel.heading(col, text=col)
        tabel.column(col, width=170, anchor="center")

    tabel.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=20
    )

    for i, d in enumerate(hasil, 1):

        tabel.insert(
            "",
            "end",
            values=(
                i,
                d["nama"],
                round(d["nilai"], 4),
                d["status"]
            )
        )

    if not hasil:

        messagebox.showinfo(
            "Informasi",
            "Belum ada data penerima!"
        )

    tk.Label(
        content,
        text="Ranking berdasarkan nilai preferensi TOPSIS tertinggi.",
        bg="#edf2f7",
        fg="#174a7e",
        font=("Arial", 10)
    ).pack(pady=10)


# ==================================================
# BOBOT KRITERIA
# ==================================================

def tampil_bobot():

    bersihkan()

    judul("Bobot Kriteria Penilaian")

    tabel = ttk.Treeview(
        content,
        columns=(
            "Kode",
            "Kriteria",
            "Bobot",
            "Persentase"
        ),
        show="headings"
    )

    for col in (
        "Kode",
        "Kriteria",
        "Bobot",
        "Persentase"
    ):

        tabel.heading(col, text=col)
        tabel.column(col, width=150, anchor="center")

    tabel.pack(
        fill="x",
        padx=25,
        pady=20
    )

    for i, (k, v) in enumerate(bobot.items(), 1):

        tabel.insert(
            "",
            "end",
            values=(
                "C" + str(i),
                k,
                v,
                str(int(v * 100)) + "%"
            )
        )

    tk.Label(
        content,
        text="TOTAL BOBOT: 100%",
        bg="#edf2f7",
        fg="#15966a",
        font=("Arial", 15, "bold")
    ).pack(anchor="w", padx=30)


# ==================================================
# MENU SIDEBAR
# ==================================================

menu = [
    ("🏠  Dashboard", dashboard),
    ("➕  Tambah Pendaftar", tambah_data),
    ("📋  Data Pendaftar", data_pendaftar),
    ("🧮  Hasil Perhitungan", hasil_seleksi),
    ("⚖  Bobot Kriteria", tampil_bobot)
]

for teks, fungsi in menu:

    tk.Button(
        sidebar,
        text=teks,
        bg="#174a7e",
        fg="white",
        activebackground="#2563a6",
        activeforeground="white",
        font=("Arial", 11),
        relief="flat",
        anchor="w",
        padx=15,
        pady=15,
        command=fungsi
    ).pack(
        fill="x",
        padx=5,
        pady=3
    )


# ==================================================
# FOOTER
# ==================================================

tk.Label(
    sidebar,
    text="SPK BANSOS\nMetode TOPSIS",
    bg="#174a7e",
    fg="#dbeafe",
    font=("Arial", 10),
    justify="center"
).pack(side="bottom", pady=20)


# ==================================================
# MENJALANKAN APLIKASI
# ==================================================

dashboard()

root.mainloop()

conn.close()
