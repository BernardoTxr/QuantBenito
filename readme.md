# QuantBenito

**Hackathon Quant Itaú 2024 · Top 10 among 500+ teams**

Our team explored a simple question: can information about the relationships between companies improve a stock-ranking model beyond what it learns from each price series alone?

BenitoTrader combines an LSTM with a graph layer to model Brazilian equities. This repository preserves the team's hackathon experiments: data preparation, training, comparisons with an LSTM baseline, and simulated portfolio strategies.

## Approach

1. Prepare end-of-day price data and moving-average features for stocks in the IBOVESPA universe.
2. Encode each stock's recent history with an LSTM.
3. Pass information between stocks through a graph of company relationships.
4. Train with a combination of return-prediction error and a pairwise ranking loss.
5. Explore portfolios formed from the highest-ranked stocks and compare their historical trajectories with simple alternatives.

The main implementation is in [model.py](BenitoTrader/model.py). The repository also includes relation-generation experiments and saved comparisons of different configurations.

## Explore the work

| Location | Contents |
| --- | --- |
| [BenitoTrader/model.py](BenitoTrader/model.py) | LSTM, graph layer, baseline model, and training loss |
| [BenitoTrader/train.py](BenitoTrader/train.py) | Training loop and validation/test evaluation |
| [BenitoTrader/backtesting.py](BenitoTrader/backtesting.py) | Historical portfolio simulations |
| [BenitoTrader/conf/](BenitoTrader/conf/) | YAML configurations for training and backtesting |
| [BenitoTrader/analises_relatorio/](BenitoTrader/analises_relatorio/) | Analysis notebooks and report figures |
| [BenitoTrader/backtesting_output/](BenitoTrader/backtesting_output/) | Archived simulation plots and logs |
| [BenitoTrader/data/](BenitoTrader/data/) | Market-data snapshots, normalized features, and relation tensors |
| [codigos_antigos/](codigos_antigos/) | Earlier notebooks and exploratory approaches |

## Running the experiments

Run the scripts from `BenitoTrader`, since their configuration and data paths are relative to that directory.

```bash
git clone https://github.com/BernardoTxr/QuantBenito.git
cd QuantBenito
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cd BenitoTrader
```

Review [conf/train_config.yml](BenitoTrader/conf/train_config.yml), then start training:

```bash
python train.py
```

The [requirements file](requirements.txt) lists the dependencies used by the main scripts and data preparation. It is a dependency list rather than a tested environment lock; the exploratory notebooks may require additional packages.

The configuration selects the ticker list, price features, relation tensor, split indices, and model parameters. Training writes a numbered directory under `models/` containing the model, configuration, losses, and reported metrics. PyTorch selects CUDA when available and otherwise uses the CPU.

To explore the historical simulations, review [conf/backtesting_config.yml](BenitoTrader/conf/backtesting_config.yml) and point it to a compatible model and ticker list before running:

```bash
python backtesting.py
```

The backtest loads its checkpoint on the CPU. Its IBOVESPA comparison still uses the original fixed benchmark dates and a 200-day plot; changing the simulation range also requires adapting that comparison. The benchmark download needs an internet connection.

The market-data download and normalization scripts are under [data/eod_data/](BenitoTrader/data/eod_data/). Existing snapshots are included; downloading again may produce different data as provider formats and adjusted histories change.

## Reading the results

This is the hackathon snapshot, with archived experiments rather than a fully reproduced benchmark. The original environment was not pinned, and a fresh end-to-end training run has not been verified for this presentation update.

The historical evaluation also has limits that matter when interpreting the plots: preprocessing uses full-period normalization, the stock universe is a fixed historical list, and the simple portfolio simulations do not model realistic trading costs or execution. The training and evaluation code would need a stricter time-based review before drawing conclusions about predictive performance.

The competition placing describes our team's hackathon result; it is not a claim of investment returns.

## Team

Built by **Team Benito** for Hackathon Quant Itaú 2024. The original team contributions and development history are preserved in the [commit history](https://github.com/BernardoTxr/QuantBenito/commits/master/).
