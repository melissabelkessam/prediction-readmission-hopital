import duckdb
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score, classification_report

# 1. Charger les données propres
con = duckdb.connect("hopital.duckdb")
df = con.execute("SELECT * FROM clean_sejours").df()

y = df["readmis_30j"]
X = df.drop(columns=["readmis_30j", "encounter_id", "patient_nbr"])

cat_cols = ["race", "gender", "age", "admission_type_id", "discharge_disposition_id",
            "admission_source_id", "medical_specialty", "diag_1", "diag_2", "diag_3",
            "max_glu_serum", "A1Cresult", "insulin", "change", "diabetesMed"]
num_cols = [c for c in X.columns if c not in cat_cols]
X[cat_cols] = X[cat_cols].astype(str)

# 2. Modèle
prep = ColumnTransformer([
    ("cat", OneHotEncoder(handle_unknown="ignore", min_frequency=100), cat_cols),
    ("num", StandardScaler(), num_cols),
])
model = Pipeline([
    ("prep", prep),
    ("clf", LogisticRegression(max_iter=1000, class_weight="balanced")),
])

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, stratify=y, random_state=42)

model.fit(X_train, y_train)
proba = model.predict_proba(X_test)[:, 1]

print("AUC :", round(roc_auc_score(y_test, proba), 3))
print(classification_report(y_test, model.predict(X_test)))

# 3. Facteurs de risque
noms = model.named_steps["prep"].get_feature_names_out()
coefs = model.named_steps["clf"].coef_[0]
facteurs = pd.Series(coefs, index=noms).sort_values(ascending=False)
print("\nTop 10 facteurs qui AUGMENTENT le risque :")
print(facteurs.head(10))

# 4. Graphique 
import numpy as np

libelles = {
    "cat__discharge_disposition_id_22": "Sortie vers un centre de rééducation",
    "cat__discharge_disposition_id_infrequent_sklearn": "Sortie vers une autre structure de soins",
    "cat__discharge_disposition_id_5": "Transfert vers un autre hôpital",
    "cat__medical_specialty_Oncology": "Suivi en oncologie",
    "cat__diag_1_403": "Maladie rénale + hypertension",
    "cat__diag_1_707": "Ulcère chronique, pied diabétique",
    "cat__diag_2_198": "Métastases",
    "cat__diag_3_536": "Troubles de l'estomac",
    "cat__medical_specialty_PhysicalMedicineandRehabilitation": "Suivi en rééducation",
    "cat__diag_1_511": "Liquide autour des poumons",
}
themes = {
    "Fragilité à la sortie": ("#FF6B6B", ["discharge_disposition", "Rehabilitation"]),
    "Complications du diabète": ("#4ECDC4", ["403", "707", "536", "511"]),
    "Cancer": ("#A78BFA", ["Oncology", "198"]),
}

FOND = "#0F172A"
BLANC = "#F8FAFC"
GRIS = "#94A3B8"

top = facteurs.head(10).sort_values()
multiplicateurs = np.exp(top.values)  # combien de fois plus de risque

couleurs = []
for nom in top.index:
    couleur = GRIS
    for theme, (c, mots) in themes.items():
        if any(m in nom for m in mots):
            couleur = c
            break
    couleurs.append(couleur)
etiquettes = [libelles.get(n, n) for n in top.index]

fig = plt.figure(figsize=(10, 12.5), facecolor=FOND)

# En-tête
fig.text(0.06, 0.94, "1 patient sur 11", fontsize=46, fontweight="bold", color="#FF6B6B")
fig.text(0.06, 0.905, "revient à l'hôpital dans le mois qui suit sa sortie.",
         fontsize=20, color=BLANC)
fig.text(0.06, 0.875, "J'ai analysé 70 000 patients diabétiques pour comprendre qui.",
         fontsize=14, color=GRIS)

# Barres
ax = fig.add_axes([0.06, 0.12, 0.88, 0.70], facecolor=FOND)
y = np.arange(len(top))
ax.barh(y, multiplicateurs, color=couleurs, height=0.72)

for i, (lab, m) in enumerate(zip(etiquettes, multiplicateurs)):
    ax.text(0.08, i, lab, va="center", ha="left", fontsize=14,
            color=FOND, fontweight="bold")
    ax.text(m + 0.05, i, f"×{m:.1f}".replace(".", ","), va="center",
            ha="left", fontsize=17, color=BLANC, fontweight="bold")

ax.set_xlim(0, multiplicateurs.max() * 1.15)
ax.set_yticks([])
ax.set_xticks([])
for spine in ax.spines.values():
    spine.set_visible(False)

# Légende
ax.legend(handles=[Patch(color=c, label=t) for t, (c, _) in themes.items()],
          loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3,
          frameon=False, fontsize=13, labelcolor=BLANC)

fig.text(0.06, 0.045, "×2,8 = risque de revenir 2,8 fois plus élevé",
         fontsize=12, color=GRIS)
fig.text(0.06, 0.02, "Source : UCI Diabetes 130-US Hospitals  •  Analyse : Melissa Belkessam",
         fontsize=11, color=GRIS)

plt.savefig("facteurs_readmission.png", dpi=200, facecolor=FOND)
print("\nGraphique enregistré : facteurs_readmission.png")