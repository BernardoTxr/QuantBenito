import argparse
from datetime import datetime
import json
import numpy as np
import operator
import os
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

# parâmetros
initial_date = "2015-01-01"
final_date = "2024-01-01"
eod_data_path = "data/eod_data/ibovespa_data/"
output_eod_data_path = (
    "data/eod_data/ibovespa_normalized_data/5_feature/"  # ou 1_feature
)
tickers_path = "data/tickers.csv"
open_days_path = "data/open_days.csv"
date_format = "%Y-%m-%d %H:%M:%S"


# calcula as médias móveis
def calculate_moving_averages(eod, windows=[5, 10, 20, 30]):
    for window in windows:
        eod[f"MA_{window}"] = eod["Close"].rolling(window=window).mean()
    return eod


# lê os arquivos de tickers com pandas
tickers = pd.read_csv(tickers_path, header=None)

# carrega os dias de bolsa abertas
open_days = pd.read_csv(open_days_path, header=None)
open_days = open_days[(open_days[0] >= initial_date) & (open_days[0] <= final_date)]

tickers_faltando = []
normalization_dict = {}
# lê os arquivos de eod_data
for ticker in tickers[0]:
    # print(ticker)
    # lê eod de ticker
    eod = pd.read_csv(eod_data_path + ticker + ".csv")

    # filtra por data
    eod = eod[(eod["Date"] >= initial_date) & (eod["Date"] <= final_date)]

    # coloca o valor '-1234' em todos os dias que estão em open_days, estão entre initial_date e final_date e não estão em eod
    new_rows = []
    for date in open_days[0]:
        if date not in eod["Date"].values:
            if date >= initial_date and date <= final_date:
                new_rows.append(
                    {
                        "Date": date,
                        "Close": -1234,
                        "MA_5": -1234,
                        "MA_10": -1234,
                        "MA_20": -1234,
                        "MA_30": -1234,
                    }
                )

    # Criar um DataFrame para as novas linhas
    new_df = pd.DataFrame(new_rows)

    # para cada ticker, verifica-se se há data em open_days entre initial e final date que não está em eod
    # se houver, pule o ticker e imprima o ticker

    """
        for date in open_days[0]:
            if date not in eod["Date"].values:
                if date >= initial_date and date <= final_date:
                    print(f"{ticker} não tem a data {date}")
                    tickers_faltando.append(ticker)
                    break
    """
    # calcula as médias móveis
    eod_ma = calculate_moving_averages(eod)
    eod_ma = eod_ma[["Date", "Close", "MA_5", "MA_10", "MA_20", "MA_30"]]

    # mapeie o valor x.max() para close para cada ticker e coloque no dict
    normalization_dict[ticker] = eod_ma["Close"].max()

    # normaliza as colunas de eod_ma exceto a coluna 'Date' usando x / max(x)
    eod_ma.iloc[:, 1:] = eod_ma.iloc[:, 1:].apply(lambda x: x / x.max())

    # reconstruir o DataFrame com os nomes das colunas
    eod_ma = pd.DataFrame(
        eod_ma, columns=["Date", "Close", "MA_5", "MA_10", "MA_20", "MA_30"]
    )

    # Concatenar os DataFrames
    eod_ma = pd.concat([eod_ma, new_df], ignore_index=True)

    # ordena por data
    eod_ma = eod_ma.sort_values(by="Date")

    # preencher os valores NaN com -1234
    eod_ma = eod_ma.fillna(-1234)

    # printa se eod_ma tem menos que 2236 linhas
    # if len(eod_ma) < 2236:
    # print(f"{ticker} tem menos que 2236 linhas")

    # descarta as primeiras 30 linhas
    eod_ma = eod_ma[30:]

    # dropando a data - e OPTIONAL - dropando as médias móveis
    # eod_ma = eod_ma.drop(columns=["Date", "MA_5", "MA_10", "MA_20", "MA_30"])
    eod_ma = eod_ma.drop(columns=["Date"])

    # salva o arquivo normalizado
    eod_ma.to_csv(output_eod_data_path + ticker + ".csv", index=True, header=False)

# tamanho do dict
print(len(normalization_dict))

print(len(tickers_faltando))

tickers_completos = []
# salva os tickers que estão em tickers e não estão em tickers faltando
for ticker in tickers[0]:
    if ticker not in tickers_faltando:
        tickers_completos.append(ticker)

# save normalization_dict
# with open("data/eod_data/normalization_dict.json", "w") as f:
# json.dump(normalization_dict, f)
