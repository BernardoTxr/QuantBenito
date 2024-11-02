import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt

# lê composição do ibovespa presente no arquivo csv
df = pd.read_csv(
    "data/composicao_ibovespa.csv", delimiter=";", names=["TICKER"], index_col=False
)
df["TICKER"]

# Yahoo guarda todos os tickers da B3 com '.SA' no final
tickers = [i + ".SA" for i in df["TICKER"].to_list()]
print(tickers)

for ticker in tickers:
    df = yf.download(ticker)
    df.to_csv(f"data/eod_data/ibovespa_data/{ticker[:-3]}.csv")
