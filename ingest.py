import duckdb
from ucimlrepo import fetch_ucirepo


data = fetch_ucirepo(id=296)
df = data.data.original


con = duckdb.connect("hopital.duckdb")
con.execute("CREATE OR REPLACE TABLE raw_sejours AS SELECT * FROM df")

print(con.execute("SELECT COUNT(*) FROM raw_sejours").fetchone())
print(con.execute("SELECT readmitted, COUNT(*) FROM raw_sejours GROUP BY 1").fetchall())