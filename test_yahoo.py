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
    print(data.tail())