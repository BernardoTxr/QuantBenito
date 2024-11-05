import torch
import torch.nn as nn
import torch.nn.functional as F

"""
GraphLayer class is a layer in the model that is used to calculate the weights of the nodes in the graph.

The class has the following attributes:
- input_dim: The dimension of the input tensor.
- relation: The relation tensor.
- rel_mask: The relation mask tensor.
- rel_weight: The linear layer that calculates the relation weights.
"""


class GraphLayer(nn.Module):
    def __init__(self, batch_size, input_dim, rel_encoding, rel_mask):
        super().__init__()
        self.input_dim = input_dim
        self.batch_size = batch_size
        self.relation = nn.Parameter(
            torch.tensor(rel_encoding, dtype=torch.float32), requires_grad=False
        )  # fixo
        self.rel_mask = nn.Parameter(
            torch.tensor(rel_mask, dtype=torch.float32), requires_grad=False
        )  # fixo
        self.all_one = nn.Parameter(
            torch.ones(self.batch_size, 1, dtype=torch.float32), requires_grad=False
        )
        self.rel_weight = nn.Linear(
            rel_encoding.shape[-1], 1
        )  # pega as features do vetor de relação e passa por uma camada linear
        self.head_weight = nn.Linear(input_dim, 1)
        self.tail_weight = nn.Linear(input_dim, 1)

    def forward(self, inputs):
        rel_weight = self.rel_weight(
            self.relation
        )  # calcula os pesos das relações (transforma o vetor multi-hot em um escalar)
        """
        inner_weight = (
            inputs @ inputs.t()
        )  # calcula o produto interno dos inputs (matriz(n x n) de similaridade entre os inputs)
        weight = (
            inner_weight @ rel_weight[:, :, -1]
        )  # calcula o peso das relações ponderando a similaridade dos inputs com os pesos das relações
        """
        all_one = self.all_one
        head_weight = self.head_weight(inputs)
        tail_weight = self.tail_weight(inputs)
        weight = (head_weight @ all_one.t() + all_one @ tail_weight.t()) + rel_weight[
            :, :, -1
        ]
        weight_masked = F.softmax(
            self.rel_mask + weight, dim=0
        )  # soma a máscara de relação com os pesos das relações e aplica a função softmax
        outputs = (
            weight_masked @ inputs
        )  # multiplica os pesos das relações com os inputs
        return outputs


"""
BenitoModel class is the main model class that is used to predict the stock prices.

The class has the following attributes:
- batch_size: The batch size of the input data.
- lstm: The LSTM layer that is used to create the embedding of the input data.
- graph_layer: The GraphLayer layer that is used to calculate the weights of the nodes in the graph.
- fc: The linear layer that is used to transform the embedding into a scalar value.
"""


class BenitoModel(nn.Module):
    def __init__(self, batch_size, rel_encoding, rel_mask, fea_dim, hidden_dim):
        super().__init__()
        self.batch_size = batch_size
        self.lstm = nn.LSTM(
            fea_dim, hidden_dim, batch_first=True
        )  # lstm de pré-processamento dos inputs que cria o embedding de tamanho 64 a partir de 5 features
        self.graph_layer = GraphLayer(
            batch_size, hidden_dim, rel_encoding, rel_mask
        )  # camada de grafo de message passing
        self.fc = nn.Linear(
            hidden_dim * 2, 1
        )  # camada linear que transforma um embedding de tamanho 64 para um escalar

    def forward(
        self,
        inputs,
    ):
        x, _ = self.lstm(inputs)  # inputs é (batch_size, sequence_length, 5)
        x = x[
            :, -1, :
        ]  # seleciona apenas o último embedding do output do lstm, isto é, terá forma (batch_size, 64)
        outputs_graph = self.graph_layer(
            x
        )  # aplica a camada de grafo em x e gera um outputs_graph de forma, igualmente, (batch_size, 64)
        outputs_cat = torch.cat([x, outputs_graph], dim=1)
        prediction = F.leaky_relu(
            self.fc(outputs_cat)
        )  # aplica a camada linear e a função de ativação leaky_relu para gerar a predição de tamanho (batch_size, 1)
        return prediction


class BenchmarkLSTM(nn.Module):
    def __init__(self, batch_size, fea_dim, hidden_dim):
        super().__init__()
        self.batch_size = batch_size
        self.lstm = nn.LSTM(
            fea_dim, hidden_dim, batch_first=True
        )  # LSTM com as mesmas características
        self.fc = nn.Linear(
            hidden_dim, 1
        )  # Camada linear para transformar a saída da LSTM em um escalar

    def forward(self, inputs):
        # Passa os inputs pela LSTM
        x, _ = self.lstm(inputs)  # inputs é (batch_size, sequence_length, fea_dim)
        x = x[:, -1, :]  # Pega apenas o último embedding
        prediction = F.leaky_relu(
            self.fc(x)
        )  # Aplica a camada linear e a função de ativação
        return prediction


def get_loss(prediction, ground_truth, base_price, mask, batch_size, alpha):
    device = prediction.device
    all_one = torch.ones(batch_size, 1, dtype=torch.float32).to(device)
    return_ratio = torch.div(torch.sub(prediction, base_price), base_price)
    # return ratio's mse loss
    reg_loss = F.mse_loss(return_ratio * mask, ground_truth * mask)
    # formula (4-6)
    pre_pw_dif = torch.sub(return_ratio @ all_one.t(), all_one @ return_ratio.t())
    gt_pw_dif = torch.sub(all_one @ ground_truth.t(), ground_truth @ all_one.t())
    mask_pw = mask @ mask.t()
    rank_loss = torch.mean(F.relu(pre_pw_dif * gt_pw_dif * mask_pw))
    loss = reg_loss + alpha * rank_loss
    return loss, reg_loss, rank_loss, return_ratio
