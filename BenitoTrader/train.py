import random
import numpy as np
import pandas as pd
import os
import torch
import torch.optim as optim
import yaml
from load_data import load_relation_data, load_EOD_data
from evaluator import evaluate
from model import get_loss, BenitoModel, BenchmarkLSTM
import warnings

warnings.simplefilter("error")

# Load configuration from YAML
with open(
    "conf/train_config.yml",
    "r",
) as file:
    config = yaml.safe_load(file)

# Set random seeds
np.random.seed(20240307)
torch.random.manual_seed(20240307)
device = torch.device("cuda") if torch.cuda.is_available() else "cpu"

# Load data paths and parameters from config
data_path = config["data"]["data_path"]
tickers_path = config["data"]["tickers_path"]
relation_path = config["data"]["relation_path"]
model_output_path = config["data"]["model_output_path"]
parameters = config["model"]
epochs = config["training"]["epochs"]
valid_index = config["data"]["valid_index"]
test_index = config["data"]["test_index"]
fea_dim = config["data"]["fea_dim"]
steps = config["data"]["steps"]

# Load tickers and EOD data
tickers = np.genfromtxt(
    os.path.join(tickers_path), dtype=str, delimiter="\t", skip_header=False
)
batch_size = len(tickers)  # Automatically set batch size based on tickers
print("#tickers selected:", len(tickers))

eod_data, mask_data, gt_data, price_data = load_EOD_data(data_path, tickers, steps)
trade_dates = mask_data.shape[1]
rel_encoding, rel_mask = load_relation_data(os.path.join(relation_path))

# Save data to CSV
print("relation encoding shape:", rel_encoding.shape)
print("relation mask shape:", rel_mask.shape)


def validate(start_index, end_index):
    """
    Get loss on validate/test set
    """
    with torch.no_grad():
        cur_valid_pred = np.zeros([len(tickers), end_index - start_index], dtype=float)
        cur_valid_gt = np.zeros([len(tickers), end_index - start_index], dtype=float)
        cur_valid_mask = np.zeros([len(tickers), end_index - start_index], dtype=float)
        loss = 0.0
        reg_loss = 0.0
        rank_loss = 0.0
        for cur_offset in range(
            start_index - parameters["seq"] - steps + 1,
            end_index - parameters["seq"] - steps + 1,
        ):
            data_batch, mask_batch, price_batch, gt_batch = map(
                lambda x: torch.Tensor(x).to(device), get_batch(cur_offset)
            )
            prediction = model(data_batch)
            cur_loss, cur_reg_loss, cur_rank_loss, cur_rr = get_loss(
                prediction,
                gt_batch,
                price_batch,
                mask_batch,
                batch_size,
                parameters["alpha"],
            )
            loss += cur_loss.item()
            reg_loss += cur_reg_loss.item()
            rank_loss += cur_rank_loss.item()
            cur_valid_pred[
                :, cur_offset - (start_index - parameters["seq"] - steps + 1)
            ] = cur_rr[:, 0].cpu()
            cur_valid_gt[
                :, cur_offset - (start_index - parameters["seq"] - steps + 1)
            ] = gt_batch[:, 0].cpu()
            cur_valid_mask[
                :, cur_offset - (start_index - parameters["seq"] - steps + 1)
            ] = mask_batch[:, 0].cpu()
        loss = loss / (end_index - start_index)
        reg_loss = reg_loss / (end_index - start_index)
        rank_loss = rank_loss / (end_index - start_index)
        cur_valid_perf = evaluate(cur_valid_pred, cur_valid_gt, cur_valid_mask)
    return loss, reg_loss, rank_loss, cur_valid_perf


def get_batch(offset=None):
    if offset is None:
        offset = random.randrange(0, valid_index)
    seq_len = parameters["seq"]
    mask_batch = mask_data[:, offset : offset + seq_len + steps]
    mask_batch = np.min(mask_batch, axis=1)
    return (
        eod_data[:, offset : offset + seq_len, :],
        np.expand_dims(mask_batch, axis=1),
        np.expand_dims(price_data[:, offset + seq_len - 1], axis=1),
        np.expand_dims(gt_data[:, offset + seq_len + steps - 1], axis=1),
    )


model = BenitoModel(
    batch_size=batch_size,
    rel_encoding=rel_encoding,
    rel_mask=rel_mask,
    fea_dim=fea_dim,
    hidden_dim=parameters["unit"],
).to(device)
optimizer = torch.optim.Adam(
    model.parameters(),
    lr=config["training"]["learning_rate"],
)
best_valid_loss = np.inf
best_valid_perf = None
best_test_perf = None
batch_offsets = np.arange(start=0, stop=valid_index, dtype=int)

total_tra_loss = []
total_tra_reg_loss = []
total_tra_rank_loss = []
total_val_loss = []
total_val_reg_loss = []
total_val_rank_loss = []
# Train loop
for epoch in range(epochs):
    np.random.shuffle(batch_offsets)
    tra_loss = 0.0
    tra_reg_loss = 0.0
    tra_rank_loss = 0.0
    # Steps
    for j in range(valid_index - parameters["seq"] - steps + 1):
        data_batch, mask_batch, price_batch, gt_batch = map(
            lambda x: torch.Tensor(x).to(device), get_batch(batch_offsets[j])
        )
        optimizer.zero_grad()
        prediction = model(data_batch)
        cur_loss, cur_reg_loss, cur_rank_loss, _ = get_loss(
            prediction,
            gt_batch,
            price_batch,
            mask_batch,
            batch_size,
            parameters["alpha"],
        )
        # Update model
        cur_loss.backward()
        optimizer.step()

        tra_loss += cur_loss.item()
        tra_reg_loss += cur_reg_loss.item()
        tra_rank_loss += cur_rank_loss.item()
    # Train loss
    tra_loss = tra_loss / (valid_index - parameters["seq"] - steps + 1)
    tra_reg_loss = tra_reg_loss / (valid_index - parameters["seq"] - steps + 1)
    tra_rank_loss = tra_rank_loss / (valid_index - parameters["seq"] - steps + 1)
    print(
        "\n\nTrain : loss:{} reg_loss:{} rank_loss:{}".format(
            tra_loss, tra_reg_loss, tra_rank_loss
        )
    )

    # Show performance on valid set
    val_loss, val_reg_loss, val_rank_loss, val_perf = validate(valid_index, test_index)
    print(
        "Valid : loss:{} reg_loss:{} rank_loss:{}".format(
            val_loss, val_reg_loss, val_rank_loss
        )
    )
    print("\t Valid performance:", val_perf)

    # show performance on valid set
    test_loss, test_reg_loss, test_rank_loss, test_perf = validate(
        test_index, trade_dates
    )
    print(
        "Test: loss:{} reg_loss:{} rank_loss:{}".format(
            test_loss, test_reg_loss, test_rank_loss
        )
    )
    print("\t Test performance:", test_perf)

    # best result
    if val_loss < best_valid_loss:
        best_valid_loss = val_loss
        # In this place, remove some var that wouldn't be printed
        # without copy.copy()
        best_valid_perf = val_perf
        best_test_perf = test_perf
    print("Better valid loss:", best_valid_loss)

    # save loss values in vector
    total_tra_loss.append(tra_loss)
    total_tra_reg_loss.append(tra_reg_loss)
    total_tra_rank_loss.append(tra_rank_loss)
    total_val_loss.append(val_loss)
    total_val_reg_loss.append(val_reg_loss)
    total_val_rank_loss.append(val_rank_loss)

print("\nBest Valid performance:", best_valid_perf)
print("Best Test performance:", best_test_perf)

# Verifica se existe model_i na folder model_output_path e cria uma pasta com o menor i inexistente
i = 1
while os.path.exists(model_output_path + "model_" + str(i)):
    i += 1
model_output_path = model_output_path + "model_" + str(i) + "/"
os.makedirs(model_output_path)

# Save model
torch.save(model, model_output_path + "model.pth")

# save yaml config file
with open(model_output_path + "train_config.yml", "w") as file:
    yaml.dump(config, file)

# Save performance
with open(model_output_path + "performance.txt", "w") as f:
    f.write("Best valid performance: " + str(best_valid_perf) + "\n")
    f.write("Best test performance: " + str(best_test_perf) + "\n")
    f.write("Valid loss: " + str(best_valid_loss) + "\n")

# Save tickers
np.savetxt(model_output_path + "tickers.txt", tickers, fmt="%s")

# save loss values
np.savetxt(model_output_path + "tra_loss.txt", total_tra_loss)
np.savetxt(model_output_path + "tra_reg_loss.txt", total_tra_reg_loss)
np.savetxt(model_output_path + "tra_rank_loss.txt", total_tra_rank_loss)
np.savetxt(model_output_path + "val_loss.txt", total_val_loss)
np.savetxt(model_output_path + "val_reg_loss.txt", total_val_reg_loss)
np.savetxt(model_output_path + "val_rank_loss.txt", total_val_rank_loss)
