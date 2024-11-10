import pandas as pd
from tqdm import tqdm
import yfinance as yf
import matplotlib.pyplot as plt

# lê composição do ibovespa presente no arquivo csv
df = pd.read_csv("data/tickers_completo.csv", delimiter=";", names=["TICKER"], index_col=False)
df["TICKER"]

# Yahoo guarda todos os tickers da B3 com '.SA' no final
tickers = [i + ".SA" for i in df["TICKER"].to_list()]
print(tickers)

for idx, ticker in tqdm(enumerate(tickers)):
    df = yf.download(ticker)
    df.to_csv(f"data/eod_data/ibovespa_data/{ticker[:-3]}.csv")
