import argparse
from datetime import datetime
import json
import numpy as np
import operator
import os
import pandas as pd

# parâmetros
initial_date = '2015-01-01'
final_date = '2024-01-01'
eod_data_path = 'BenitoTrader/data/eod_data/ibovespa_data/'
output_closing_data_path = 'BenitoTrader/data/eod_data/closing_data.csv'
tickers_path = 'BenitoTrader/data/composicao_ibovespa.csv'
date_format = '%Y-%m-%d %H:%M:%S'

# lê os arquivos de tickers com pandas
tickers = pd.read_csv(tickers_path, header=None)

closing_data = pd.DataFrame()

# lê os arquivos de eod_data
for ticker in tickers[0]:
    # lê eod de ticker
    df = pd.read_csv(eod_data_path + ticker + '.csv')

    # filtra por data
    df = df[(df['Date'] >= initial_date) & (df['Date'] <= final_date)]

    # lê open days
    open_days = pd.read_csv('BenitoTrader/data/eod_data/open_days.csv', header=None)

    # para todos os valores que estão em open days e não estão em df, adicione uma linha com NaN
    for open_day in open_days[0]:
        if open_day not in df['Date'].values:
            new_row = {'Date': open_day, 'Open': np.nan, 'High': np.nan, 'Low': np.nan, 'Close': np.nan, 'Adj Close': np.nan, 'Volume': np.nan}
            df = pd.concat([df, new_row], ignore_index=True)

    # ordena pela data
    df = df.sort_values(by='Date')

    # create a column with df['Close'] and name as the ticker
    closing_data[ticker] = df['Close']

# salva o arquivo normalizado
closing_data.to_csv(output_closing_data_path, index=True, header=True)






