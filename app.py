<<<<<<< HEAD
from flask import Flask, render_template, jsonify, redirect, url_for, request
from flask_sqlalchemy import SQLAlchemy
import numpy as np
from datetime import datetime

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = \
    'mysql+pymysql://root:@localhost/investrank'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Emiten(db.Model):
    __tablename__ = "tb_emiten"

    id_emiten = db.Column(db.Integer, primary_key=True)
    kode_saham = db.Column(db.String(20))
    nama_perusahaan = db.Column(db.String(100))
    sektor = db.Column(db.String(100))
    dividend_yield = db.Column(db.Float)


class HargaSaham(db.Model):
    __tablename__ = "tb_harga_saham"

    id_harga = db.Column(db.Integer, primary_key=True)
    id_emiten = db.Column(db.Integer)
    tanggal = db.Column(db.Date)
    harga_close = db.Column(db.Float)
    return_bulanan = db.Column(db.Float)
    keterangan = db.Column(db.String(50))


class Perbandingan(db.Model):
    __tablename__ = "tb_perbandingan"

    id_perbandingan = db.Column(db.Integer, primary_key=True)
    id_sesi = db.Column(db.Integer)
    id_kriteria_1 = db.Column(db.Integer)
    id_kriteria_2 = db.Column(db.Integer)
    nilai_perbandingan = db.Column(db.Float)

class Sesi(db.Model):
    __tablename__ = "tb_sesi"

    id_sesi = db.Column(db.Integer, primary_key=True)
    tanggal_analisis = db.Column(db.DateTime)
    nilai_ci = db.Column(db.Float)
    nilai_cr = db.Column(db.Float)
    status_konsistensi = db.Column(db.String(50))
    catatan = db.Column(db.Text)

class Hasil(db.Model):
    __tablename__ = "tb_hasil"

    id_hasil = db.Column(db.Integer, primary_key=True)

    id_sesi = db.Column(db.Integer)

    id_emiten = db.Column(db.Integer)

    skor_ahp = db.Column(db.Float)

    peringkat = db.Column(db.Integer)

    rekomendasi = db.Column(db.String(100))

def ambil_data_saham_terbaru():
    stocks = []

    emiten_list = Emiten.query.all()

    for emiten in emiten_list:
        harga = HargaSaham.query.filter_by(
            id_emiten=emiten.id_emiten
        ).order_by(
            HargaSaham.tanggal.desc()
        ).first()

        if harga:
            stocks.append({
                "kode": emiten.kode_saham,
                "harga": harga.harga_close,
                "return_pct": harga.return_bulanan,
                "keterangan": harga.keterangan,
                "dividend": emiten.dividend_yield
            })

    return stocks


def compute_ranking(stocks):

    if not stocks:
        return []

    # =========================
    # AMBIL BOBOT AHP
    # =========================
    ahp = hitung_bobot_ahp()

    bobot = ahp["bobot"]

    # =========================
    # NORMALISASI DATA
    # =========================
    returns = [
        x["return_pct"]
        for x in stocks
    ]

    dividends = [
        x["dividend"]
        for x in stocks
    ]

    hargas = [
        x["harga"]
        for x in stocks
    ]

    min_return = min(returns)
    max_return = max(returns)

    min_div = min(dividends)
    max_div = max(dividends)

    min_harga = min(hargas)
    max_harga = max(hargas)

    ranked = []

    for item in stocks:

        # =========================
        # RETURN (benefit)
        # =========================
        return_score = (
            item["return_pct"]
            - min_return
        ) / (
            max_return
            - min_return
            or 1
        )

        # =========================
        # DIVIDEND (benefit)
        # =========================
        dividend_score = (
            item["dividend"]
            - min_div
        ) / (
            max_div
            - min_div
            or 1
        )

        # =========================
        # RISIKO (cost)
        # pakai harga sbg simulasi
        # =========================
        risiko_score = 1 - (
            (
                item["harga"]
                - min_harga
            ) / (
                max_harga
                - min_harga
                or 1
            )
        )

        # =========================
        # STABILITAS
        # =========================
        stabilitas_score = (
            1 - abs(
                item["return_pct"]
            ) / 100
        )

        # =========================
        # TOTAL SKOR AHP
        # =========================
        skor = (

            return_score
            * bobot["return"]

            +

            risiko_score
            * bobot["risiko"]

            +

            dividend_score
            * bobot["dividend"]

            +

            stabilitas_score
            * bobot["stabilitas"]

        )

        ranked.append({

            **item,

            "skor":
            round(skor, 4)

        })

    return sorted(

        ranked,

        key=lambda x:
        x["skor"],

        reverse=True
    )

def hitung_bobot_ahp():

    data = Perbandingan.query.filter_by(
        id_sesi=1
    ).all()

    # =========================
    # MATRIX 4x4
    # =========================
    matrix = np.ones((4, 4))

    for item in data:

        i = item.id_kriteria_1 - 1
        j = item.id_kriteria_2 - 1

        value = item.nilai_perbandingan

        matrix[i][j] = value
        matrix[j][i] = 1 / value

    # =========================
    # NORMALISASI MATRIX
    # =========================
    col_sum = matrix.sum(axis=0)

    normalized = matrix / col_sum

    # =========================
    # EIGEN VECTOR
    # =========================
    bobot = normalized.mean(axis=1)

    # =========================
    # LAMBDA MAX
    # =========================
    lambda_max = np.sum(col_sum * bobot)

    # =========================
    # CONSISTENCY INDEX
    # =========================
    n = 4

    ci = (lambda_max - n) / (n - 1)

    # RANDOM INDEX
    ri = 0.90

    # CONSISTENCY RATIO
    cr = ci / ri

    return {

        "matrix": matrix,

        "bobot": {
            "return":
            round(bobot[0], 4),

            "risiko":
            round(bobot[1], 4),

            "dividend":
            round(bobot[2], 4),

            "stabilitas":
            round(bobot[3], 4)
        },

        "ci": round(ci, 4),

        "cr": round(cr, 4)
    }
def simpan_status_sesi(ci, cr):

    sesi = Sesi.query.filter_by(
        id_sesi=1
    ).first()

    status = "Konsisten" if cr <= 0.1 else "Tidak Konsisten"

    if sesi:
        sesi.tanggal_analisis = datetime.now()
        sesi.nilai_ci = ci
        sesi.nilai_cr = cr
        sesi.status_konsistensi = status
        sesi.catatan = (
            "Perbandingan AHP konsisten"
            if cr <= 0.1
            else "Perbandingan AHP tidak konsisten, silakan ulangi penilaian"
        )
    else:
        sesi = Sesi(
            id_sesi=1,
            tanggal_analisis=datetime.now(),
            nilai_ci=ci,
            nilai_cr=cr,
            status_konsistensi=status,
            catatan=(
                "Perbandingan AHP konsisten"
                if cr <= 0.1
                else "Perbandingan AHP tidak konsisten, silakan ulangi penilaian"
            )
        )

        db.session.add(sesi)

    db.session.commit()

    return status

def simpan_hasil_ranking(ranking):

    # =========================
    # HAPUS HASIL LAMA
    # =========================
    Hasil.query.filter_by(
        id_sesi=1
    ).delete()

    db.session.commit()

    # =========================
    # SIMPAN HASIL BARU
    # =========================
    for index, item in enumerate(ranking):

        emiten = Emiten.query.filter_by(
            kode_saham=item["kode"]
        ).first()

        if item["skor"] >= 0.80:
            rekomendasi = "Sangat Direkomendasikan"

        elif item["skor"] >= 0.65:
            rekomendasi = "Layak Dipertimbangkan"

        else:
            rekomendasi = "Stabil"

        hasil = Hasil(

            id_sesi=1,

            id_emiten=emiten.id_emiten,

            skor_ahp=item["skor"],

            peringkat=index + 1,

            rekomendasi=rekomendasi
        )

        db.session.add(hasil)

    db.session.commit()

@app.route('/test-db')
def test_db():
    jumlah_emiten = Emiten.query.count()
    jumlah_harga = HargaSaham.query.count()
    jumlah_perbandingan = Perbandingan.query.count()

    return jsonify({
        "status": "berhasil",
        "jumlah_emiten": jumlah_emiten,
        "jumlah_harga_saham": jumlah_harga,
        "jumlah_perbandingan": jumlah_perbandingan
    })

@app.route('/api/grafik')
def grafik_data():

    from datetime import datetime, timedelta

    data = {}

    batas_tanggal = datetime.now().date() - timedelta(days=30)

    emitens = Emiten.query.all()

    for emiten in emitens:

        harga_list = HargaSaham.query.filter(
            HargaSaham.id_emiten == emiten.id_emiten,
            HargaSaham.tanggal >= batas_tanggal
        ).order_by(
            HargaSaham.tanggal.asc()
        ).all()

        data[emiten.kode_saham] = {
            "label": [],
            "harga": []
        }

        for item in harga_list:

            label_tanggal = item.tanggal.strftime("%d %b")

            data[emiten.kode_saham]["label"].append(
                label_tanggal
            )

            data[emiten.kode_saham]["harga"].append(
                item.harga_close
            )

    return jsonify(data)

@app.route('/test-ahp')
def test_ahp():

    hasil = hitung_bobot_ahp()

    status = simpan_status_sesi(
        hasil["ci"],
        hasil["cr"]
    )

    return jsonify({
        "bobot": hasil["bobot"],
        "ci": hasil["ci"],
        "cr": hasil["cr"],
        "status_konsistensi": status
    })

@app.route('/simpan-hasil')
def simpan_hasil():

    stocks = ambil_data_saham_terbaru()

    ranking = compute_ranking(
        stocks
    )

    # =========================
    # SIMPAN KE DATABASE
    # =========================
    simpan_hasil_ranking(
        ranking
    )

    return jsonify({

        "status":
        "berhasil",

        "jumlah_ranking":
        len(ranking),

        "message":
        "Ranking berhasil disimpan ke tb_hasil"

    })

@app.route('/api/perbandingan', methods=['POST'])
def simpan_perbandingan():
    data = request.json

    id_kriteria_1 = data.get('id_kriteria_1')
    id_kriteria_2 = data.get('id_kriteria_2')
    nilai = data.get('nilai')

    if not id_kriteria_1 or not id_kriteria_2 or not nilai:
        return jsonify({
            "status": "gagal",
            "message": "Data perbandingan belum lengkap"
        }), 400

    perbandingan_lama = Perbandingan.query.filter_by(
        id_sesi=1,
        id_kriteria_1=id_kriteria_1,
        id_kriteria_2=id_kriteria_2
    ).first()

    if perbandingan_lama:
        perbandingan_lama.nilai_perbandingan = float(nilai)
    else:
        perbandingan_baru = Perbandingan(
            id_sesi=1,
            id_kriteria_1=id_kriteria_1,
            id_kriteria_2=id_kriteria_2,
            nilai_perbandingan=float(nilai)
        )

        db.session.add(perbandingan_baru)

    db.session.commit()

    return jsonify({
        "status": "berhasil",
        "message": "Perbandingan berhasil disimpan"
    })


@app.route('/')
def dashboard():

    stocks = ambil_data_saham_terbaru()

    ranking = compute_ranking(stocks)

    ahp = hitung_bobot_ahp()

    status = simpan_status_sesi(
        ahp["ci"],
        ahp["cr"]
    )

    total_record = HargaSaham.query.count()

    return render_template(
        'dashboard.html',
        stocks=stocks,
        ranking=ranking,
        ahp=ahp,
        status=status,
        total_record=total_record
    )

@app.route('/saham')
def saham():
    stocks = ambil_data_saham_terbaru()

    ranking = compute_ranking(stocks)

    total_record = HargaSaham.query.count()

    print("TOTAL RECORD:", total_record)

    return render_template(
        'saham.html',
        stocks=stocks,
        ranking=ranking,
        total_record=total_record
    )

@app.route('/kriteria')
def kriteria():

    stocks = ambil_data_saham_terbaru()

    ranking = compute_ranking(
        stocks
    )

    return render_template(
        'dashboard.html',
        stocks=stocks,
        ranking=ranking
    )


@app.route('/ahp')
def ahp():

    return render_template(
        'ahp.html'
    )


@app.route('/hasil')
def hasil():

    stocks = ambil_data_saham_terbaru()
    ranking = compute_ranking(stocks)

    ahp = hitung_bobot_ahp()

    status = simpan_status_sesi(
        ahp["ci"],
        ahp["cr"]
    )

    simpan_hasil_ranking(ranking)

    return render_template(
        'hasil.html',
        stocks=stocks,
        ranking=ranking,
        ahp=ahp,
        status=status
    )

@app.route('/reset-ahp')
def reset_ahp():

    # =========================
    # HAPUS PERBANDINGAN
    # =========================
    Perbandingan.query.filter_by(
        id_sesi=1
    ).delete()

    # =========================
    # HAPUS HASIL
    # =========================
    Hasil.query.filter_by(
        id_sesi=1
    ).delete()

    sesi = Sesi.query.filter_by(
        id_sesi=1
    ).first()

    # =========================
    # RESET STATUS SESI
    # =========================
    if sesi:

        sesi.nilai_ci = 0
        sesi.nilai_cr = 0

        sesi.status_konsistensi = (
            "Belum dihitung"
        )

        sesi.catatan = (
            "Sesi AHP telah direset"
        )

    db.session.commit()

    return redirect(
        url_for('ahp')
    )

if __name__ == '__main__':
=======
from flask import Flask, render_template, jsonify, redirect, url_for, request
from flask_sqlalchemy import SQLAlchemy
import numpy as np
from datetime import datetime

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = \
    'mysql+pymysql://root:@localhost/investrank'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Emiten(db.Model):
    __tablename__ = "tb_emiten"

    id_emiten = db.Column(db.Integer, primary_key=True)
    kode_saham = db.Column(db.String(20))
    nama_perusahaan = db.Column(db.String(100))
    sektor = db.Column(db.String(100))
    dividend_yield = db.Column(db.Float)


class HargaSaham(db.Model):
    __tablename__ = "tb_harga_saham"

    id_harga = db.Column(db.Integer, primary_key=True)
    id_emiten = db.Column(db.Integer)
    tanggal = db.Column(db.Date)
    harga_close = db.Column(db.Float)
    return_bulanan = db.Column(db.Float)
    keterangan = db.Column(db.String(50))


class Perbandingan(db.Model):
    __tablename__ = "tb_perbandingan"

    id_perbandingan = db.Column(db.Integer, primary_key=True)
    id_sesi = db.Column(db.Integer)
    id_kriteria_1 = db.Column(db.Integer)
    id_kriteria_2 = db.Column(db.Integer)
    nilai_perbandingan = db.Column(db.Float)

class Sesi(db.Model):
    __tablename__ = "tb_sesi"

    id_sesi = db.Column(db.Integer, primary_key=True)
    tanggal_analisis = db.Column(db.DateTime)
    nilai_ci = db.Column(db.Float)
    nilai_cr = db.Column(db.Float)
    status_konsistensi = db.Column(db.String(50))
    catatan = db.Column(db.Text)

class Hasil(db.Model):
    __tablename__ = "tb_hasil"

    id_hasil = db.Column(db.Integer, primary_key=True)

    id_sesi = db.Column(db.Integer)

    id_emiten = db.Column(db.Integer)

    skor_ahp = db.Column(db.Float)

    peringkat = db.Column(db.Integer)

    rekomendasi = db.Column(db.String(100))

def ambil_data_saham_terbaru():
    stocks = []

    emiten_list = Emiten.query.all()

    for emiten in emiten_list:
        harga = HargaSaham.query.filter_by(
            id_emiten=emiten.id_emiten
        ).order_by(
            HargaSaham.tanggal.desc()
        ).first()

        if harga:
            stocks.append({
                "kode": emiten.kode_saham,
                "harga": harga.harga_close,
                "return_pct": harga.return_bulanan,
                "keterangan": harga.keterangan,
                "dividend": emiten.dividend_yield
            })

    return stocks


def compute_ranking(stocks):

    if not stocks:
        return []

    # =========================
    # AMBIL BOBOT AHP
    # =========================
    ahp = hitung_bobot_ahp()

    bobot = ahp["bobot"]

    # =========================
    # NORMALISASI DATA
    # =========================
    returns = [
        x["return_pct"]
        for x in stocks
    ]

    dividends = [
        x["dividend"]
        for x in stocks
    ]

    hargas = [
        x["harga"]
        for x in stocks
    ]

    min_return = min(returns)
    max_return = max(returns)

    min_div = min(dividends)
    max_div = max(dividends)

    min_harga = min(hargas)
    max_harga = max(hargas)

    ranked = []

    for item in stocks:

        # =========================
        # RETURN (benefit)
        # =========================
        return_score = (
            item["return_pct"]
            - min_return
        ) / (
            max_return
            - min_return
            or 1
        )

        # =========================
        # DIVIDEND (benefit)
        # =========================
        dividend_score = (
            item["dividend"]
            - min_div
        ) / (
            max_div
            - min_div
            or 1
        )

        # =========================
        # RISIKO (cost)
        # pakai harga sbg simulasi
        # =========================
        risiko_score = 1 - (
            (
                item["harga"]
                - min_harga
            ) / (
                max_harga
                - min_harga
                or 1
            )
        )

        # =========================
        # STABILITAS
        # =========================
        stabilitas_score = (
            1 - abs(
                item["return_pct"]
            ) / 100
        )

        # =========================
        # TOTAL SKOR AHP
        # =========================
        skor = (

            return_score
            * bobot["return"]

            +

            risiko_score
            * bobot["risiko"]

            +

            dividend_score
            * bobot["dividend"]

            +

            stabilitas_score
            * bobot["stabilitas"]

        )

        ranked.append({

            **item,

            "skor":
            round(skor, 4)

        })

    return sorted(

        ranked,

        key=lambda x:
        x["skor"],

        reverse=True
    )

def hitung_bobot_ahp():

    data = Perbandingan.query.filter_by(
        id_sesi=1
    ).all()

    # =========================
    # MATRIX 4x4
    # =========================
    matrix = np.ones((4, 4))

    for item in data:

        i = item.id_kriteria_1 - 1
        j = item.id_kriteria_2 - 1

        value = item.nilai_perbandingan

        matrix[i][j] = value
        matrix[j][i] = 1 / value

    # =========================
    # NORMALISASI MATRIX
    # =========================
    col_sum = matrix.sum(axis=0)

    normalized = matrix / col_sum

    # =========================
    # EIGEN VECTOR
    # =========================
    bobot = normalized.mean(axis=1)

    # =========================
    # LAMBDA MAX
    # =========================
    lambda_max = np.sum(col_sum * bobot)

    # =========================
    # CONSISTENCY INDEX
    # =========================
    n = 4

    ci = (lambda_max - n) / (n - 1)

    # RANDOM INDEX
    ri = 0.90

    # CONSISTENCY RATIO
    cr = ci / ri

    return {

        "matrix": matrix,

        "bobot": {
            "return":
            round(bobot[0], 4),

            "risiko":
            round(bobot[1], 4),

            "dividend":
            round(bobot[2], 4),

            "stabilitas":
            round(bobot[3], 4)
        },

        "ci": round(ci, 4),

        "cr": round(cr, 4)
    }
def simpan_status_sesi(ci, cr):

    sesi = Sesi.query.filter_by(
        id_sesi=1
    ).first()

    status = "Konsisten" if cr <= 0.1 else "Tidak Konsisten"

    if sesi:
        sesi.tanggal_analisis = datetime.now()
        sesi.nilai_ci = ci
        sesi.nilai_cr = cr
        sesi.status_konsistensi = status
        sesi.catatan = (
            "Perbandingan AHP konsisten"
            if cr <= 0.1
            else "Perbandingan AHP tidak konsisten, silakan ulangi penilaian"
        )
    else:
        sesi = Sesi(
            id_sesi=1,
            tanggal_analisis=datetime.now(),
            nilai_ci=ci,
            nilai_cr=cr,
            status_konsistensi=status,
            catatan=(
                "Perbandingan AHP konsisten"
                if cr <= 0.1
                else "Perbandingan AHP tidak konsisten, silakan ulangi penilaian"
            )
        )

        db.session.add(sesi)

    db.session.commit()

    return status

def simpan_hasil_ranking(ranking):

    # =========================
    # HAPUS HASIL LAMA
    # =========================
    Hasil.query.filter_by(
        id_sesi=1
    ).delete()

    db.session.commit()

    # =========================
    # SIMPAN HASIL BARU
    # =========================
    for index, item in enumerate(ranking):

        emiten = Emiten.query.filter_by(
            kode_saham=item["kode"]
        ).first()

        if item["skor"] >= 0.80:
            rekomendasi = "Sangat Direkomendasikan"

        elif item["skor"] >= 0.65:
            rekomendasi = "Layak Dipertimbangkan"

        else:
            rekomendasi = "Stabil"

        hasil = Hasil(

            id_sesi=1,

            id_emiten=emiten.id_emiten,

            skor_ahp=item["skor"],

            peringkat=index + 1,

            rekomendasi=rekomendasi
        )

        db.session.add(hasil)

    db.session.commit()

@app.route('/test-db')
def test_db():
    jumlah_emiten = Emiten.query.count()
    jumlah_harga = HargaSaham.query.count()
    jumlah_perbandingan = Perbandingan.query.count()

    return jsonify({
        "status": "berhasil",
        "jumlah_emiten": jumlah_emiten,
        "jumlah_harga_saham": jumlah_harga,
        "jumlah_perbandingan": jumlah_perbandingan
    })

@app.route('/api/grafik')
def grafik_data():

    from datetime import datetime, timedelta

    data = {}

    batas_tanggal = datetime.now().date() - timedelta(days=30)

    emitens = Emiten.query.all()

    for emiten in emitens:

        harga_list = HargaSaham.query.filter(
            HargaSaham.id_emiten == emiten.id_emiten,
            HargaSaham.tanggal >= batas_tanggal
        ).order_by(
            HargaSaham.tanggal.asc()
        ).all()

        data[emiten.kode_saham] = {
            "label": [],
            "harga": []
        }

        for item in harga_list:

            label_tanggal = item.tanggal.strftime("%d %b")

            data[emiten.kode_saham]["label"].append(
                label_tanggal
            )

            data[emiten.kode_saham]["harga"].append(
                item.harga_close
            )

    return jsonify(data)

@app.route('/test-ahp')
def test_ahp():

    hasil = hitung_bobot_ahp()

    status = simpan_status_sesi(
        hasil["ci"],
        hasil["cr"]
    )

    return jsonify({
        "bobot": hasil["bobot"],
        "ci": hasil["ci"],
        "cr": hasil["cr"],
        "status_konsistensi": status
    })

@app.route('/simpan-hasil')
def simpan_hasil():

    stocks = ambil_data_saham_terbaru()

    ranking = compute_ranking(
        stocks
    )

    # =========================
    # SIMPAN KE DATABASE
    # =========================
    simpan_hasil_ranking(
        ranking
    )

    return jsonify({

        "status":
        "berhasil",

        "jumlah_ranking":
        len(ranking),

        "message":
        "Ranking berhasil disimpan ke tb_hasil"

    })

@app.route('/api/perbandingan', methods=['POST'])
def simpan_perbandingan():
    data = request.json

    id_kriteria_1 = data.get('id_kriteria_1')
    id_kriteria_2 = data.get('id_kriteria_2')
    nilai = data.get('nilai')

    if not id_kriteria_1 or not id_kriteria_2 or not nilai:
        return jsonify({
            "status": "gagal",
            "message": "Data perbandingan belum lengkap"
        }), 400

    perbandingan_lama = Perbandingan.query.filter_by(
        id_sesi=1,
        id_kriteria_1=id_kriteria_1,
        id_kriteria_2=id_kriteria_2
    ).first()

    if perbandingan_lama:
        perbandingan_lama.nilai_perbandingan = float(nilai)
    else:
        perbandingan_baru = Perbandingan(
            id_sesi=1,
            id_kriteria_1=id_kriteria_1,
            id_kriteria_2=id_kriteria_2,
            nilai_perbandingan=float(nilai)
        )

        db.session.add(perbandingan_baru)

    db.session.commit()

    return jsonify({
        "status": "berhasil",
        "message": "Perbandingan berhasil disimpan"
    })


@app.route('/')
def dashboard():

    stocks = ambil_data_saham_terbaru()

    ranking = compute_ranking(stocks)

    ahp = hitung_bobot_ahp()

    status = simpan_status_sesi(
        ahp["ci"],
        ahp["cr"]
    )

    total_record = HargaSaham.query.count()

    return render_template(
        'dashboard.html',
        stocks=stocks,
        ranking=ranking,
        ahp=ahp,
        status=status,
        total_record=total_record
    )

@app.route('/saham')
def saham():
    stocks = ambil_data_saham_terbaru()

    ranking = compute_ranking(stocks)

    total_record = HargaSaham.query.count()

    print("TOTAL RECORD:", total_record)

    return render_template(
        'saham.html',
        stocks=stocks,
        ranking=ranking,
        total_record=total_record
    )

@app.route('/kriteria')
def kriteria():

    stocks = ambil_data_saham_terbaru()

    ranking = compute_ranking(
        stocks
    )

    return render_template(
        'dashboard.html',
        stocks=stocks,
        ranking=ranking
    )


@app.route('/ahp')
def ahp():

    return render_template(
        'ahp.html'
    )


@app.route('/hasil')
def hasil():

    stocks = ambil_data_saham_terbaru()
    ranking = compute_ranking(stocks)

    ahp = hitung_bobot_ahp()

    status = simpan_status_sesi(
        ahp["ci"],
        ahp["cr"]
    )

    simpan_hasil_ranking(ranking)

    return render_template(
        'hasil.html',
        stocks=stocks,
        ranking=ranking,
        ahp=ahp,
        status=status
    )

@app.route('/reset-ahp')
def reset_ahp():

    # =========================
    # HAPUS PERBANDINGAN
    # =========================
    Perbandingan.query.filter_by(
        id_sesi=1
    ).delete()

    # =========================
    # HAPUS HASIL
    # =========================
    Hasil.query.filter_by(
        id_sesi=1
    ).delete()

    sesi = Sesi.query.filter_by(
        id_sesi=1
    ).first()

    # =========================
    # RESET STATUS SESI
    # =========================
    if sesi:

        sesi.nilai_ci = 0
        sesi.nilai_cr = 0

        sesi.status_konsistensi = (
            "Belum dihitung"
        )

        sesi.catatan = (
            "Sesi AHP telah direset"
        )

    db.session.commit()

    return redirect(
        url_for('ahp')
    )

if __name__ == '__main__':
>>>>>>> 0c5f50586eb9232c2827a47d290b9af75f69f1c6
    app.run(debug=True)