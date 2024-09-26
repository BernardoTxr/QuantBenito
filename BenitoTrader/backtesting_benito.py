from backtesting import Strategy, Backtest
import pandas as pd
import numpy as np
import torch

class Benito(Strategy):
    def init(self):
        self.model = torch.load('BenitoModel.pth')
        self.model.eval() # coloca em modo de avaliação
    def next(self):
        prediction = self.model(self.data) # como passar o batch pra cá?
        # implementar decisão do comportamento a partir de prediction

bt = Backtest(data, Benito, commission=0, margin=.05)
bt.run()