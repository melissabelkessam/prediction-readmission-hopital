import duckdb

con = duckdb.connect("hopital.duckdb")
df = con.execute("SELECT * FROM raw_sejours").df()


for col in df.columns:
    manquants = df[col].isna().sum() + (df[col].astype(str).str.strip() == "?").sum()
    if manquants > 0:
        print(f"{col}: {manquants} manquants ({manquants/len(df):.0%})")

# Combien de patients reviennent plusieurs fois
print("Patients uniques :", df["patient_nbr"].nunique())