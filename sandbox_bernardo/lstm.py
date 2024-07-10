import yfinance as yf
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from sklearn.preprocessing import MinMaxScaler
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense, Dropout

def get_stock_data(ticker, start, end):
    """
    Obtém dados históricos de preço de uma ação usando a biblioteca yfinance.
    """
    stock_data = yf.download(ticker, start=start, end=end)
    return stock_data

def prepare_data(data, window_size):
    """
    Prepara os dados para entrada no modelo LSTM.
    """
    scaler = MinMaxScaler(feature_range=(0, 1))
    scaled_data = scaler.fit_transform(data['Close'].values.reshape(-1, 1))

    X, y = [], []
    for i in range(window_size, len(scaled_data)):
        X.append(scaled_data[i-window_size:i, 0])
        y.append(scaled_data[i, 0])
    
    X = np.array(X)
    y = np.array(y)
    
    X = np.reshape(X, (X.shape[0], X.shape[1], 1))
    return X, y, scaler


def build_and_train_model(X_train, y_train, epochs=50, batch_size=32):
    """
    Constrói e treina o modelo LSTM.
    """
    model = Sequential()
    model.add(LSTM(units=50, return_sequences=True, input_shape=(X_train.shape[1], 1)))
    model.add(Dropout(0.2))
    model.add(LSTM(units=50, return_sequences=False))
    model.add(Dropout(0.2))
    model.add(Dense(units=1))

    model.compile(optimizer='adam', loss='mean_squared_error')
    model.fit(X_train, y_train, epochs=epochs, batch_size=batch_size)
    
    return model

def predict_prices(model, data, window_size, scaler):
    """
    Faz previsões de preços usando o modelo LSTM.
    """
    inputs = data['Close'].values[-window_size:]
    inputs = inputs.reshape(-1, 1)
    inputs = scaler.transform(inputs)
    
    X_test = []
    X_test.append(inputs)
    X_test = np.array(X_test)
    X_test = np.reshape(X_test, (X_test.shape[0], X_test.shape[1], 1))
    
    predicted_price = model.predict(X_test)
    predicted_price = scaler.inverse_transform(predicted_price)
    
    return predicted_price[0][0]

def backtest_strategy(data, model, window_size, scaler):
    """
    Executa o backtest da estratégia de trading baseada em previsões do modelo LSTM.
    """
    initial_balance = 10000
    balance = initial_balance
    positions = 0
    for i in range(window_size, len(data) - 1):
        if positions == 0:
            predicted_price = predict_prices(model, data.iloc[i-window_size:i], window_size, scaler)
            if predicted_price > data['Close'].iloc[i]:
                positions = balance / data['Close'].iloc[i]
                balance = 0
        else:
            predicted_price = predict_prices(model, data.iloc[i-window_size:i], window_size, scaler)
            if predicted_price < data['Close'].iloc[i]:
                balance = positions * data['Close'].iloc[i]
                positions = 0
    
    final_balance = balance + positions * data['Close'].iloc[-1]
    return final_balance

# Configurações
ticker = 'AAPL'
start_date = '2021-01-01'
end_date = '2023-01-01'
window_size = 60
epochs = 50
batch_size = 32

# Obter dados
data = get_stock_data(ticker, start=start_date, end=end_date)

# Preparar dados
X, y, scaler = prepare_data(data, window_size)

# Dividir dados em treino e teste
split = int(0.8 * len(X))
X_train, X_test = X[:split], X[split:]
y_train, y_test = y[:split], y[split:]

# Construir e treinar o modelo
model = build_and_train_model(X_train, y_train, epochs, batch_size)

# Backtest
final_balance = backtest_strategy(data, model, window_size, scaler)
print(f"Saldo final: ${final_balance:.2f}")


# Visualizar o resultado
plt.figure(figsize=(12,8))
plt.plot(data['Close'], label='Close Price')
plt.legend()
plt.show()


