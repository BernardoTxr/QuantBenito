from relational_backtesting import RelationalBacktesting
import pandas as pd
import numpy as np
import torch
from abc import ABC, abstractmethod

class Estrategia(ABC):
    '''
    A estrategia é respnosável por receber dados de entrada do modelo, realizar a predição e retornar o sinal.

    Toda estratégia tem que implementar esse método que retorna um vetor contendo
    {1, 0, -1} em cada item do vetor, correpondendo a decisão de comprar, neutro 
    ou vender um ativo. O vetor no índice i diz respeito à decisão para o 
    '''
    @abstractmethod
    def decision() -> np.Array:
        pass

class SempreCompra(Estrategia):
    def __init__(self.stock_list):
        pass

    def decision():
        return [1 for stock in self.stock_list]

class Backtest:
    '''
    Simula um portfolio que executa as instruções da estrategia
    '''
    def init(self, initial_investment: float, model_input_df: pd.DataFrame, historical_df: pd.DataFrame, stock_list: pd.Series, strategy: Estrategia):
        self.historical_df = historical_df
        self.model_input_df = model_input_df
        self.free_cash = initial_investment
        self.model_history = pd.DataFrame()
        self.stock_list = stock_list
        self.strategy = 
        # Começamos com caixa igual a todo nosso investimento inicial
        # E todas as ações não estão compradas
        # TODO adicionar benchmark
        self.model_history.append(dict([('caixa', self.free_cash), ('return_ratio', 1.0), ('variation', 0)] + [(ticker, 0) for ticker in stock_list]))

    def run(self):
        pass 
        # Acho que nosso model_history deve ter as colunas:
        '''
        cada row é um dia de operação do modelo
        - Caixa
        - Posições (as colunas podem seguir o ticker das ações) -> acho que também vale ter a data que a gente entrou naquela posição
        - desempenho acumulado até aquele dia (retorno absoluto + outras benchmarks)
        - ?
        '''

    def update_historical_dataframe(actual_cash, assets_variation):
        cash = actual_cash * 0.9 # atualiza o cash
        new_row = np.append(assets_variation, cash)
        historical_dataframe = pd.concat(historical_dataframe, pd.DataFrame(new_row)) 

        
class SempreCompra(Estrategia):
    def decision(self):
        #prediction = self.model.predict(self.data) # como passar o batch pra cá?
        # implementar decisão do comportamento a partir de prediction
        return [1 for stock in stock_list] 

# parâmetros
initial_cash = 10000
closing_data = pd.DataFrame(np.random.randn(1000, 4), columns=list('ABCD'))
model_input_data = pd.DataFrame(np.random.randn(1000, 4), columns=list('ABCD'))

teste = Benito(initial_cash, closing_data, model_input_data)

backtest = Backtest(dados, SempreCompra)
backtest.simulate()
