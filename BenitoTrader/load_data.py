import numpy as np
import os
from tqdm import tqdm
import pandas as pd


def load_EOD_data(data_path, tickers, steps=1):
    eod_data = []
    masks = []
    ground_truth = []
    base_price = []
    
    print(tickers)
    
    for index, ticker in enumerate(tqdm(tickers)):
        # Carrega o CSV em um DataFrame do pandas
        single_EOD = pd.read_csv(os.path.join(data_path, f'{ticker}.csv'))
        
        # Inicializa as matrizes na primeira iteração
        if index == 0:
            print('single EOD data shape:', single_EOD.shape)
            eod_data = np.zeros([len(tickers), len(single_EOD), len(single_EOD.columns) - 1], dtype=np.float32)
            masks = np.ones([len(tickers), len(single_EOD)], dtype=np.float32)
            ground_truth = np.zeros([len(tickers), len(single_EOD)], dtype=np.float32)
            base_price = np.zeros([len(tickers), len(single_EOD)], dtype=np.float32)

        # Itera pelas linhas do DataFrame
        for row in range(len(single_EOD)):
            # Verifica valores ausentes (-1234)
            if abs(single_EOD.iloc[row, -1] + 1234) < 1e-8:
                masks[index][row] = 0.0
            elif row > steps - 1 and abs(single_EOD.iloc[row - steps, -1] + 1234) > 1e-8:
                # Calcula o ground truth com a variação percentual
                ground_truth[index][row] = (single_EOD.iloc[row, -1] - single_EOD.iloc[row - steps, -1]) / single_EOD.iloc[row - steps, -1]
            
            # Substitui valores -1234 por 1.1
            for col in range(len(single_EOD.columns)):
                if abs(single_EOD.iloc[row, col] + 1234) < 1e-8:
                    single_EOD.iloc[row, col] = 1.1
        
        # Armazena os dados no array
        eod_data[index, :, :] = single_EOD.iloc[:, 1:].values  # Exclui a primeira coluna (pq ele exclui essa coluna?)
        base_price[index, :] = single_EOD.iloc[:, -1].values  # Última coluna (fechamento)

    return eod_data, masks, ground_truth, base_price

def load_relation_data(relation_file):
    relation_encoding = np.load(relation_file)
    print('relation encoding shape:', relation_encoding.shape)
    rel_shape = [relation_encoding.shape[0], relation_encoding.shape[1]]
    mask_flags = np.equal(np.zeros(rel_shape, dtype=int),
                          np.sum(relation_encoding, axis=2))
    mask = np.where(mask_flags, np.ones(rel_shape) * -1e9, np.zeros(rel_shape))
    return relation_encoding, mask
