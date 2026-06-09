<<<<<<< HEAD
import yfinance as yf

kode_saham = [
    "UNVR.JK",
    "ICBP.JK",
    "INDF.JK",
    "MYOR.JK",
    "SIDO.JK"
]

for kode in kode_saham:
    data = yf.download(
        kode,
        period="1mo",
        interval="1d",
        auto_adjust=False
    )

    print("\n======================")
    print(kode)
=======
import yfinance as yf

kode_saham = [
    "UNVR.JK",
    "ICBP.JK",
    "INDF.JK",
    "MYOR.JK",
    "SIDO.JK"
]

for kode in kode_saham:
    data = yf.download(
        kode,
        period="1mo",
        interval="1d",
        auto_adjust=False
    )

    print("\n======================")
    print(kode)
>>>>>>> 0c5f50586eb9232c2827a47d290b9af75f69f1c6
    print(data.tail())