import argparse
from datetime import datetime
import json
import numpy as np
import operator
import os
import pandas as pd
from sklearn.preprocessing import MinMaxScaler

# parâmetros
initial_date = '2015-01-01'
final_date = '2024-01-01'
eod_data_path = 'BenitoTrader/data/eod_data/ibovespa_data/'
output_eod_data_path = 'BenitoTrader/data/eod_data/ibovespa_normalized_data/'
tickers_path = 'BenitoTrader/data/composicao_ibovespa.csv'
date_format = '%Y-%m-%d %H:%M:%S'

# calcula as médias móveis
def calculate_moving_averages(eod, windows=[5, 10, 20, 30]):
    for window in windows:
        eod[f'MA_{window}'] = eod['Close'].rolling(window=window).mean()
    return eod

# lê os arquivos de tickers com pandas
tickers = pd.read_csv(tickers_path, header=None)

# lê os arquivos de eod_data
for ticker in tickers[0]:
    print(ticker)
    # lê eod de ticker
    eod = pd.read_csv(eod_data_path + ticker + '.csv')

    # filtra por data
    eod = eod[(eod['Date'] >= initial_date) & (eod['Date'] <= final_date)]

    # calcula as médias móveis
    eod_ma = calculate_moving_averages(eod)
    eod_ma = eod_ma[['Close', 'MA_5', 'MA_10', 'MA_20', 'MA_30']]
    

    # normaliza os valores de eod_ma com sklearn.preprocessing.MinMaxScaler
    scaler = MinMaxScaler()
    eod_ma= scaler.fit_transform(eod_ma)
    eod_ma = pd.DataFrame(eod_ma, columns=['Close', 'MA_5', 'MA_10', 'MA_20', 'MA_30'])

    # salva o arquivo normalizado
    eod_ma.to_csv(output_eod_data_path + ticker + '.csv', index=False)






