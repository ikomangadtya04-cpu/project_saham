<<<<<<< HEAD
import pandas as pd
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# =========================
# FLASK CONFIG
# =========================
app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = \
    'mysql+pymysql://root:@localhost/investrank'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =========================
# MODEL EMITEN
# =========================
class Emiten(db.Model):

    __tablename__ = 'tb_emiten'

    id_emiten = db.Column(
        db.Integer,
        primary_key=True
    )

    kode_saham = db.Column(
        db.String(20)
    )

    nama_perusahaan = db.Column(
        db.String(100)
    )

    sektor = db.Column(
        db.String(100)
    )

    dividend_yield = db.Column(
        db.Float
    )


# =========================
# MODEL HARGA SAHAM
# =========================
class HargaSaham(db.Model):

    __tablename__ = 'tb_harga_saham'

    id_harga = db.Column(
        db.Integer,
        primary_key=True
    )

    id_emiten = db.Column(
        db.Integer
    )

    tanggal = db.Column(
        db.Date
    )

    harga_close = db.Column(
        db.Float
    )

    return_bulanan = db.Column(
        db.Float
    )

    keterangan = db.Column(
        db.String(50)
    )


# =========================
# BACA EXCEL
# =========================
df = pd.read_excel(
    'dataset_final_consumer_goods.xlsx'
)

with app.app_context():

    # =========================
    # HAPUS DATA LAMA
    # =========================
    HargaSaham.query.delete()
    Emiten.query.delete()

    db.session.commit()

    # =========================
    # INSERT EMITEN
    # =========================
    unique_emiten = df[
        ['Saham', 'Dividend Yield (%)']
    ].drop_duplicates()

    nama_map = {
        'UNVR.JK': 'Unilever Indonesia',
        'ICBP.JK': 'Indofood CBP',
        'INDF.JK': 'Indofood Sukses Makmur',
        'MYOR.JK': 'Mayora Indah',
        'SIDO.JK': 'Sido Muncul'
    }

    emiten_dict = {}

    for _, row in unique_emiten.iterrows():

        emiten = Emiten(
            kode_saham=row['Saham'],
            nama_perusahaan=nama_map.get(
                row['Saham'],
                row['Saham']
            ),
            sektor='Consumer Goods',
            dividend_yield=row['Dividend Yield (%)']
        )

        db.session.add(emiten)
        db.session.commit()

        emiten_dict[
            row['Saham']
        ] = emiten.id_emiten

    # =========================
    # INSERT HARGA SAHAM
    # =========================
    for _, row in df.iterrows():

        data = HargaSaham(

            id_emiten=emiten_dict[
                row['Saham']
            ],

            tanggal=row['Date'],

            harga_close=row['Close'],

            return_bulanan=row[
                'Return Bulanan (%)'
            ],

            keterangan=row['Keterangan']
        )

        db.session.add(data)

    db.session.commit()

=======
import pandas as pd
from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# =========================
# FLASK CONFIG
# =========================
app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = \
    'mysql+pymysql://root:@localhost/investrank'

app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# =========================
# MODEL EMITEN
# =========================
class Emiten(db.Model):

    __tablename__ = 'tb_emiten'

    id_emiten = db.Column(
        db.Integer,
        primary_key=True
    )

    kode_saham = db.Column(
        db.String(20)
    )

    nama_perusahaan = db.Column(
        db.String(100)
    )

    sektor = db.Column(
        db.String(100)
    )

    dividend_yield = db.Column(
        db.Float
    )


# =========================
# MODEL HARGA SAHAM
# =========================
class HargaSaham(db.Model):

    __tablename__ = 'tb_harga_saham'

    id_harga = db.Column(
        db.Integer,
        primary_key=True
    )

    id_emiten = db.Column(
        db.Integer
    )

    tanggal = db.Column(
        db.Date
    )

    harga_close = db.Column(
        db.Float
    )

    return_bulanan = db.Column(
        db.Float
    )

    keterangan = db.Column(
        db.String(50)
    )


# =========================
# BACA EXCEL
# =========================
df = pd.read_excel(
    'dataset_final_consumer_goods.xlsx'
)

with app.app_context():

    # =========================
    # HAPUS DATA LAMA
    # =========================
    HargaSaham.query.delete()
    Emiten.query.delete()

    db.session.commit()

    # =========================
    # INSERT EMITEN
    # =========================
    unique_emiten = df[
        ['Saham', 'Dividend Yield (%)']
    ].drop_duplicates()

    nama_map = {
        'UNVR.JK': 'Unilever Indonesia',
        'ICBP.JK': 'Indofood CBP',
        'INDF.JK': 'Indofood Sukses Makmur',
        'MYOR.JK': 'Mayora Indah',
        'SIDO.JK': 'Sido Muncul'
    }

    emiten_dict = {}

    for _, row in unique_emiten.iterrows():

        emiten = Emiten(
            kode_saham=row['Saham'],
            nama_perusahaan=nama_map.get(
                row['Saham'],
                row['Saham']
            ),
            sektor='Consumer Goods',
            dividend_yield=row['Dividend Yield (%)']
        )

        db.session.add(emiten)
        db.session.commit()

        emiten_dict[
            row['Saham']
        ] = emiten.id_emiten

    # =========================
    # INSERT HARGA SAHAM
    # =========================
    for _, row in df.iterrows():

        data = HargaSaham(

            id_emiten=emiten_dict[
                row['Saham']
            ],

            tanggal=row['Date'],

            harga_close=row['Close'],

            return_bulanan=row[
                'Return Bulanan (%)'
            ],

            keterangan=row['Keterangan']
        )

        db.session.add(data)

    db.session.commit()

>>>>>>> 0c5f50586eb9232c2827a47d290b9af75f69f1c6
    print('IMPORT BERHASIL')