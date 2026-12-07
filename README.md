# Qui revient à l'hôpital ?

J'adore la médecine, et je suis en master data engineering.
Alors j'ai voulu mélanger les deux.

Je suis tombée sur un chiffre qui m'a marquée : 1 patient diabétique sur 11
revient à l'hôpital moins d'un mois après sa sortie. Pour le patient c'est dur,
pour l'hôpital ça coûte cher. Je me suis demandé si on pouvait les repérer avant.

<img width="2000" height="2500" alt="facteurs_readmission" src="https://github.com/user-attachments/assets/8508451d-3ad9-41d2-9f06-5db5dd623395" />

## Ce que j'ai fait

J'ai récupéré les données de 100 000 séjours dans 130 hôpitaux américains,
je les ai chargées dans DuckDB, nettoyées en SQL, puis j'ai entraîné un modèle simple.

- ingest.py : je charge les données brutes
- explore.py : je regarde ce qui manque
- clean.py : je nettoie, une ligne par patient
- model.py : je prédis et je fais le graphique

## Ce qui m'a surprise

Au début je voulais supprimer les colonnes presque vides. Mauvaise idée.
Pour le test de glycémie, une case vide ne veut pas dire « erreur »,
elle veut dire « le médecin ne l'a pas fait ». Et ça compte.

Autre piège : seulement 9 % des patients reviennent. Un modèle qui répond
toujours « non » aurait 91 % de bonnes réponses… et ne servirait à rien.

## Le résultat

Mon modèle repère un peu plus de la moitié des patients qui vont revenir.
Ce n'est pas parfait, mais c'est un début.

Le plus intéressant, c'est le pourquoi : ce n'est pas le diabète seul qui fait revenir,
ce sont ses complications (reins, pied diabétique), le cancer,
et surtout la fragilité au moment de la sortie.

## Pour le lancer

pip install -r requirements.txt
python ingest.py
python clean.py
python model.py

Les données viennent du site UCI : https://archive.ics.uci.edu/dataset/296
