#!/usr/bin/env python
# coding: utf-8

import numpy as np
import random
import os
import torch
import pandas as pd
import matplotlib.pyplot as plt
import yfinance as yf
import yaml
from tqdm import tqdm
from datetime import datetime
import sys


# Função para carregar configurações de um arquivo YAML
def load_config(config_path):
    with open(config_path, "r") as file:
        return yaml.safe_load(file)


# Carregar as configurações
config = load_config("conf/backtesting_config.yml")

# Parâmetros extraídos do arquivo de configuração
data_path = config["data"]["eod_data_path"]
tickers_path = config["data"]["tickers_path"]
model_path = config["data"]["model_path"]
open_days_path = config["data"]["open_days_path"]
backtesting_output_path = config["data"]["backtesting_output_path"]
steps = config["data"]["steps"]

parameters = config["parameters"]
initial_portfolio = config["portfolio"]["initial_value"]
initial_index = config["portfolio"]["initial_index"]
final_index = config["portfolio"]["final_index"]

# Verifica se existe backtesting_i na folder backtesting_output_path e cria uma pasta com o menor i inexistente
i = 1
while os.path.exists(backtesting_output_path + "backtesting_" + str(i)):
    i += 1
backtesting_output_path = backtesting_output_path + "backtesting_" + str(i) + "/"
os.makedirs(backtesting_output_path)

sys.stdout = open(backtesting_output_path + "backtesting_output.txt", "w")


# Função para carregar dados EOD
def load_EOD_data(data_path, tickers, steps=1):
    eod_data = []
    masks = []
    ground_truth = []
    base_price = []
    print(tickers)
    for index, ticker in enumerate(tqdm(tickers)):
        single_EOD = np.genfromtxt(
            os.path.join(data_path + ticker + ".csv"),
            dtype=np.float32,
            delimiter=",",
            skip_header=False,
        )

        if index == 0:
            print("single EOD data shape:", single_EOD.shape)
            eod_data = np.zeros(
                [len(tickers), single_EOD.shape[0], single_EOD.shape[1] - 1],
                dtype=np.float32,
            )
            masks = np.ones([len(tickers), single_EOD.shape[0]], dtype=np.float32)
            ground_truth = np.zeros(
                [len(tickers), single_EOD.shape[0]], dtype=np.float32
            )
            base_price = np.zeros([len(tickers), single_EOD.shape[0]], dtype=np.float32)
        for row in range(single_EOD.shape[0]):
            if abs(single_EOD[row][-1] + 1234) < 1e-8:
                masks[index][row] = 0.0
            elif row > steps - 1 and abs(single_EOD[row - steps][-1] + 1234) > 1e-8:
                ground_truth[index][row] = (
                    single_EOD[row][-1] - single_EOD[row - steps][-1]
                ) / single_EOD[row - steps][-1]
            for col in range(single_EOD.shape[1]):
                if abs(single_EOD[row][col] + 1234) < 1e-8:
                    single_EOD[row][col] = 1.1
        eod_data[index, :, :] = single_EOD[:, 1:]
        base_price[index, :] = single_EOD[:, -1]
    return eod_data, masks, ground_truth, base_price


# Carregar tickers
tickers = np.genfromtxt(
    os.path.join(tickers_path), dtype=str, delimiter="\t", skip_header=False
)

# Carregar dados EOD
eod_data, mask_data, gt_data, price_data = load_EOD_data(data_path, tickers)


# Função para obter um lote de dados
def get_batch(offset=None):
    if offset is None:
        offset = random.randrange(0, initial_index)
    seq_len = parameters["seq"]
    mask_batch = mask_data[:, offset : offset + seq_len + steps]
    mask_batch = np.min(mask_batch, axis=1)
    return (
        eod_data[:, offset : offset + seq_len, :],
        np.expand_dims(mask_batch, axis=1),
        np.expand_dims(price_data[:, offset + seq_len - 1], axis=1),
        np.expand_dims(gt_data[:, offset + seq_len + steps - 1], axis=1),
    )


# Carregar modelo
# Backtesting constructs CPU tensors; also support checkpoints trained on CUDA.
model = torch.load(model_path, map_location="cpu", weights_only=False)
model.eval()

# Carregar dados adicionais
tickers = pd.read_csv(tickers_path, header=None)
open_days = pd.read_csv(open_days_path, header=None)

# Inicialização do portfólio
portfolio_value = []
# Implementação da estratégia de compra e venda
for i in range(initial_index, final_index):
    if i != initial_index:
        portfolio_value.append(
            n_acoes_comprada * price_data[best_stock, i + parameters["seq"] - 1]
        )
    else:
        portfolio_value.append(initial_portfolio)
    data, _, _, _ = map(lambda x: torch.Tensor(x), get_batch(i))
    with torch.no_grad():
        rank = model(data).detach().numpy()
    best_stock = np.argmax(rank)
    print("best stock indice: ", best_stock)
    best_stock_price = price_data[best_stock, i + parameters["seq"] - 1]
    print("best stock price: ", best_stock_price)
    n_acoes_comprada = portfolio_value[-1] / best_stock_price

print(rank[:10])

# Estratégia de comprar em D e vender em D+1 as 5 ações de maior rank
portfolio_value2 = []
n_acoes_comprada = (
    []
)  # Lista para armazenar o número de ações compradas para cada uma das 5 ações
for i in range(initial_index, final_index):
    if i != initial_index:
        # Atualizando o valor do portfólio com base nos preços das ações compradas
        valor_atual = sum(
            n_acoes * price_data[stock, i + parameters["seq"] - 1]
            for n_acoes, stock in zip(n_acoes_comprada, top_5_stocks)
        )
        portfolio_value2.append(valor_atual)
    else:
        # Valor inicial do portfólio
        portfolio_value2.append(initial_portfolio)

    # Pegando os dados de entrada para o modelo
    data, _, _, _ = map(lambda x: torch.Tensor(x), get_batch(i))
    with torch.no_grad():
        rank = model(data).detach().numpy()

    rank = rank.flatten()  # Transformando o rank em um array 2D

    # Selecionando as 5 ações com os maiores ranks
    top_5_stocks = np.argsort(rank)[-5:]  # Índices das 5 ações com os maiores ranks
    print("Índices das 5 melhores ações: ", top_5_stocks)

    # Calculando os preços das 5 melhores ações
    top_5_prices = [
        price_data[stock, i + parameters["seq"] - 1] for stock in top_5_stocks
    ]
    print("Preços das 5 melhores ações: ", top_5_prices)

    # Calculando o número de ações compradas para cada uma das 5 ações, dividindo o portfólio igualmente
    capital_por_acao = (
        portfolio_value2[-1] / 5
    )  # Dividindo o portfólio igualmente entre as 5 ações
    n_acoes_comprada = [capital_por_acao / price for price in top_5_prices]

# Estratégia de comprar em D e vender em D+1 as 10 ações de maior rank
portfolio_value4 = []
n_acoes_comprada = (
    []
)  # Lista para armazenar o número de ações compradas para cada uma das 10 ações
for i in range(initial_index, final_index):
    if i != initial_index:
        # Atualizando o valor do portfólio com base nos preços das ações compradas
        valor_atual = sum(
            n_acoes * price_data[stock, i + parameters["seq"] - 1]
            for n_acoes, stock in zip(n_acoes_comprada, top_10_stocks)
        )
        portfolio_value4.append(valor_atual)
    else:
        # Valor inicial do portfólio
        portfolio_value4.append(initial_portfolio)

    # Pegando os dados de entrada para o modelo
    data, _, _, _ = map(lambda x: torch.Tensor(x), get_batch(i))
    with torch.no_grad():
        rank = model(data).detach().numpy()

    rank = rank.flatten()  # Transformando o rank em um array 2D

    # Selecionando as 10 ações com os maiores ranks
    top_10_stocks = np.argsort(rank)[-10:]  # Índices das 10 ações com os maiores ranks
    print("Índices das 10 melhores ações: ", top_10_stocks)

    # Calculando os preços das 10 melhores ações
    top_10_prices = [
        price_data[stock, i + parameters["seq"] - 1] for stock in top_10_stocks
    ]
    print("Preços das 10 melhores ações: ", top_10_prices)

    # Calculando o número de ações compradas para cada uma das 10 ações, dividindo o portfólio igualmente
    capital_por_acao = (
        portfolio_value4[-1] / 10
    )  # Dividindo o portfólio igualmente entre as 10 ações
    n_acoes_comprada = [capital_por_acao / price for price in top_10_prices]


# Estratégia de comprar em D e vender em D+1, investindo igualmente em todas as ações
portfolio_value3 = []
n_acoes_comprada = (
    []
)  # Lista para armazenar o número de ações compradas para cada uma das ações
num_acoes_totais = price_data.shape[0]  # Número total de ações disponíveis

for i in range(initial_index, final_index):
    if i != initial_index:
        # Atualizando o valor do portfólio com base nos preços das ações compradas
        valor_atual = sum(
            n_acoes * price_data[stock, i + parameters["seq"] - 1]
            for n_acoes, stock in zip(n_acoes_comprada, range(num_acoes_totais))
        )
        portfolio_value3.append(valor_atual)
    else:
        # Valor inicial do portfólio
        portfolio_value3.append(initial_portfolio)

    # Pegando os preços de todas as ações no dia atual
    current_prices = [
        price_data[stock, i + parameters["seq"] - 1]
        for stock in range(num_acoes_totais)
    ]

    # Calculando o capital para cada ação, dividindo igualmente entre todas as ações
    capital_por_acao = portfolio_value3[-1] / num_acoes_totais

    # Calculando o número de ações compradas para cada ação
    n_acoes_comprada = [capital_por_acao / price for price in current_prices]

    # Mostrando os preços e o número de ações compradas para verificação
    print("Preços das ações: ", current_prices)
    print("Número de ações compradas: ", n_acoes_comprada)


# TODO: IBOVESPA DATAS AINDA MARTELADAS
ibovespa_data = yf.download("^BVSP", start="2022-10-05", end="2023-07-26")
ibovespa_normalized = (
    ibovespa_data["Close"] / ibovespa_data["Close"].iloc[0]
) * initial_portfolio


len(portfolio_value), len(portfolio_value2), len(portfolio_value3), len(
    portfolio_value4
), len(ibovespa_normalized)


# plote os 4 portfólios
plt.plot(portfolio_value, label="Comprar a melhor ação")
plt.plot(portfolio_value2, label="Comprar as 5 melhores ações")
plt.plot(portfolio_value4, label="Comprar as 10 melhores ações")
plt.plot(portfolio_value3, label="Investir igualmente em todas as ações")
plt.plot([i for i in range(200)], ibovespa_normalized, label="Ibovespa")
plt.xlabel("Dia")
plt.ylabel("Valor do Portfólio")
plt.title("Performance dos Diferentes Portfólios")
plt.legend()
plt.tight_layout()

# salve o gráfico
plt.savefig(backtesting_output_path + "portfolio_values.pdf")

# salvar yaml
with open(backtesting_output_path + "backtesting_config.yml", "w") as file:
    yaml.dump(config, file)

sys.stdout.close()
sys.stdout = sys.__stdout__
