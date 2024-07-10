import yfinance as yf
import pandas as pd
import numpy as np

def get_stock_data(ticker, start, end):
    """
    Obtém dados históricos de preço de uma ação usando a biblioteca yfinance.
    """
    stock_data = yf.download(ticker, start=start, end=end)
    return stock_data

def compute_sma(data, window):
    """
    Calcula a Média Móvel Simples (SMA) com base no preço de fechamento.
    """
    return data['Close'].rolling(window=window).mean()

def trading_strategy(data, short_window, long_window):
    """
    Implementa uma estratégia de trading baseada em cruzamentos de médias móveis.
    """
    # Cálculo da média móvel simples para as duas janelas
    data['SMA_Short'] = compute_sma(data, short_window)
    data['SMA_Long'] = compute_sma(data, long_window)
    
    # Sinal de compra (1) e venda (-1)
    # Se a média móvel curta for maior que a média móvel longa, o sinal é de compra
    # Se a média móvel curta for menor que a média móvel longa, o sinal é de venda
    data['Signal'] = 0.0
    data['Signal'][short_window:] = np.where(data['SMA_Short'][short_window:] > data['SMA_Long'][short_window:], 1.0, 0.0)
    # Diferença entre os sinais determina a posição
    data['Position'] = data['Signal'].diff()
    
    return data

def backtest_strategy(data):
    """
    Executa o backtest da estratégia de trading.
    """
    initial_balance = 10000
    balance = initial_balance
    positions = 0
    for i in range(len(data)):
        if data['Position'][i] == 1.0:  # Compra
            positions = balance / data['Close'][i]
            balance = 0
        elif data['Position'][i] == -1.0:  # Venda
            balance = positions * data['Close'][i]
            positions = 0
    final_balance = balance + positions * data['Close'][-1]
    return final_balance

# Configurações
ticker = 'AAPL' # ações da apple
start_date = '2020-01-01'
end_date = '2022-01-01'
short_window = 40
long_window = 100

# Obter dados
data = get_stock_data(ticker, start=start_date, end=end_date)

# Aplicar a estratégia
data = trading_strategy(data, short_window, long_window)

# Backtest
final_balance = backtest_strategy(data)
print(f"Saldo final: ${final_balance:.2f}")

# Visualizar o resultado
import matplotlib.pyplot as plt

plt.figure(figsize=(12,8))
plt.plot(data['Close'], label='Close Price')
plt.plot(data['SMA_Short'], label=f'SMA {short_window} dias')
plt.plot(data['SMA_Long'], label=f'SMA {long_window} dias')
plt.plot(data[data['Position'] == 1].index, data['SMA_Short'][data['Position'] == 1], '^', markersize=10, color='g', label='Compra')
plt.plot(data[data['Position'] == -1].index, data['SMA_Short'][data['Position'] == -1], 'v', markersize=10, color='r', label='Venda')
plt.legend()
plt.show()
