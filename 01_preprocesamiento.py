import seaborn as sns
df = sns.load_dataset('penguins').dropna()
df.to_csv('penguins_clean.csv', index=False)
print("Datos limpios guardados.")