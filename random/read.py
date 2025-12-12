import pandas as pd

df = pd.read_csv("data.txt", skiprows=23, sep=r'\s+', header=None)
print(df.shape)
print(df)