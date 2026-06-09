<<<<<<< HEAD
import yfinance as yf
import pymysql

# =========================
# KONEKSI DATABASE
# =========================
conn = pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="investrank"
)

cursor = conn.cursor()

# =========================
# LIST SAHAM
# =========================
saham_list = [
    ("UNVR.JK", 1),
    ("ICBP.JK", 2),
    ("INDF.JK", 3),
    ("MYOR.JK", 4),
    ("SIDO.JK", 5)
]

# =========================
# LOOP SAHAM
# =========================
for kode, id_emiten in saham_list:

    print(f"\nMengambil data {kode}")

    data = yf.download(
        kode,
        period="1mo",
        interval="1d",
        auto_adjust=False
    )

    if data.empty:
        print(f"Tidak ada data untuk {kode}")
        continue

    # =========================
    # SIMPAN DATA HARIAN
    # =========================
    for i in range(1, len(data)):

        close_lama = float(
            data["Close"].iloc[i - 1].iloc[0]
        )

        close_baru = float(
            data["Close"].iloc[i].iloc[0]
        )

        tanggal = data.index[i].date()

        return_harian = (
            (close_baru - close_lama) / close_lama
        ) * 100

        if return_harian > 0:
            keterangan = "Naik"
        elif return_harian < 0:
            keterangan = "Turun"
        else:
            keterangan = "Stabil"

        # =========================
        # CEK DATA SUDAH ADA
        # =========================
        cek_sql = """
        SELECT id_harga
        FROM tb_harga_saham
        WHERE id_emiten = %s
        AND tanggal = %s
        """

        cursor.execute(
            cek_sql,
            (
                id_emiten,
                tanggal
            )
        )

        cek = cursor.fetchone()

        if cek:
            print(f"{kode} {tanggal} sudah ada, dilewati")
            continue

        # =========================
        # INSERT DATABASE
        # =========================
        sql = """
        INSERT INTO tb_harga_saham (
            id_emiten,
            tanggal,
            harga_close,
            return_bulanan,
            keterangan
        )
        VALUES (%s,%s,%s,%s,%s)
        """

        values = (
            id_emiten,
            tanggal,
            close_baru,
            return_harian,
            keterangan
        )

        cursor.execute(sql, values)
        conn.commit()

        print(
            f"{kode} {tanggal} berhasil disimpan | "
            f"Harga: {close_baru} | "
            f"Return: {round(return_harian, 2)}%"
        )

# =========================
# CLOSE
# =========================
cursor.close()
conn.close()

=======
import yfinance as yf
import pymysql

# =========================
# KONEKSI DATABASE
# =========================
conn = pymysql.connect(
    host="localhost",
    user="root",
    password="",
    database="investrank"
)

cursor = conn.cursor()

# =========================
# LIST SAHAM
# =========================
saham_list = [
    ("UNVR.JK", 1),
    ("ICBP.JK", 2),
    ("INDF.JK", 3),
    ("MYOR.JK", 4),
    ("SIDO.JK", 5)
]

# =========================
# LOOP SAHAM
# =========================
for kode, id_emiten in saham_list:

    print(f"\nMengambil data {kode}")

    data = yf.download(
        kode,
        period="1mo",
        interval="1d",
        auto_adjust=False
    )

    if data.empty:
        print(f"Tidak ada data untuk {kode}")
        continue

    # =========================
    # SIMPAN DATA HARIAN
    # =========================
    for i in range(1, len(data)):

        close_lama = float(
            data["Close"].iloc[i - 1].iloc[0]
        )

        close_baru = float(
            data["Close"].iloc[i].iloc[0]
        )

        tanggal = data.index[i].date()

        return_harian = (
            (close_baru - close_lama) / close_lama
        ) * 100

        if return_harian > 0:
            keterangan = "Naik"
        elif return_harian < 0:
            keterangan = "Turun"
        else:
            keterangan = "Stabil"

        # =========================
        # CEK DATA SUDAH ADA
        # =========================
        cek_sql = """
        SELECT id_harga
        FROM tb_harga_saham
        WHERE id_emiten = %s
        AND tanggal = %s
        """

        cursor.execute(
            cek_sql,
            (
                id_emiten,
                tanggal
            )
        )

        cek = cursor.fetchone()

        if cek:
            print(f"{kode} {tanggal} sudah ada, dilewati")
            continue

        # =========================
        # INSERT DATABASE
        # =========================
        sql = """
        INSERT INTO tb_harga_saham (
            id_emiten,
            tanggal,
            harga_close,
            return_bulanan,
            keterangan
        )
        VALUES (%s,%s,%s,%s,%s)
        """

        values = (
            id_emiten,
            tanggal,
            close_baru,
            return_harian,
            keterangan
        )

        cursor.execute(sql, values)
        conn.commit()

        print(
            f"{kode} {tanggal} berhasil disimpan | "
            f"Harga: {close_baru} | "
            f"Return: {round(return_harian, 2)}%"
        )

# =========================
# CLOSE
# =========================
cursor.close()
conn.close()

>>>>>>> 0c5f50586eb9232c2827a47d290b9af75f69f1c6
print("\nSELESAI UPDATE YAHOO FINANCE 30 HARI")