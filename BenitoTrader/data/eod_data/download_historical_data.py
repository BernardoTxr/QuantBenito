# Script que baixa todas as informações financeiras das ações e coloca em uma tabela só para facilitar na horao do backtesting 
import pandas as pd
import yfinance as yf
import matplotlib.pyplot as plt

# lê composição do ibovespa presente no arquivo csv
df = pd.read_csv("data/tickers.csv", delimiter=";", names=["TICKER"], index_col=False)
df["TICKER"]

# Yahoo guarda todos os tickers da B3 com '.SA' no final
tickers = [i + ".SA" for i in df["TICKER"].to_list()]
df = yf.download(tickers)
print(df['Open', 'ELET6.SA'], df['Open', 'ELET3.SA'])
df.to_csv(f"data/historical.csv")