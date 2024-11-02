import numpy as np

# open .npy file
a = np.load(
    "data/relational_data/gpt-correlation.npy",
)
print(a.shape)

# export each [:,:,i] to a .csv file
# for i in range(a.shape[0]):
# np.savetxt(f"gpt-correlation_{i}.csv", a[i, :, :], delimiter=",")

# crie um arquivo .npy com as mesmas dimensões de a com todos os valores zerados
b = np.zeros(a.shape)
print(b.shape)

# salve o arquivo .npy
np.save("data/relational_data/fake_correlation.npy", b)
