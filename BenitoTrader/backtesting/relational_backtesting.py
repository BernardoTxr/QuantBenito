from abc import ABC, abstractmethod
import numpy as np
import pandas as pd

'''
Temos dois tipos de Dataframes:
1. closing_data:
    - Cada linha é um dia
    - Cada coluna é o preço de fechamento de um ativo
2. model_input_data:
acho que isso nem é um dataframe, pode ser só um np.array que a gente itera por ele e dá ele brutão
pro modelo
'''

class RelationalBacktesting:
    def init(self, initial_investment: float, model_input_df: pd.DataFrame, historical_df: pd.DataFrame, stock_list: pd.Series):
        self.historical_df = historical_df
        self.model_input_df = model_input_df
        self.free_cash = initial_investment
        self.model_history = pd.DataFrame()
        self.stock_list = stock_list
        # Começamos com caixa igual a todo nosso investimento inicial
        # E todas as ações não estão compradas
        # TODO adicionar benchmark
        self.model_history.append(dict([('caixa', self.free_cash), ('return_ratio', 1.0), ('variation', 0)] + [(ticker, 0) for ticker in stock_list]))

    @abstractmethod
    def decision(self, closing_price_data: np.ndarray) -> np.ndarray:
        pass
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

        