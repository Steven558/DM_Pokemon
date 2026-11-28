---
name: numpy
description: A charger lorsque l'agent a besoin d'utiliser la librairie numpy pour des calculs sur tableaux
---

Seules les fonctions numpy ci-dessous sont autorisées. 

| Fonction | Explication | Exemple | Idée de skill |
|:--|:--|:--|:--|
| `np.array(liste)` | Crée un tableau | `np.array([143, 207, 179])` | Passer des listes à des calculs vectoriels |
| `arr.shape` / `arr.dtype` / `arr.astype(t)` | Forme, type, conversion de type | `arr.astype(int)` | Vérifier et convertir les données |
| `np.linspace(début, fin, n)` | `n` valeurs régulièrement espacées | `np.linspace(0, 1024, 60).astype(int)` | Échantillonner de façon régulière |
| `np.arange(début, fin, pas)` | Suite de valeurs avec un pas | `np.arange(0, 10, 2)` | Générer des indices |
| `np.mean` / `np.median` / `np.std` | Moyenne, médiane, écart-type (`axis=` pour choisir le sens) | `np.mean(df["poids_kg"])` | Statistiques résumées |
| `np.argmax` / `np.argmin` | Indice du maximum / du minimum | `np.argmax([3, 9, 2])` donne `1` | Trouver le plus grand ou le plus petit élément |
| `np.where(condition, a, b)` | Choix vectorisé entre deux valeurs | `np.where(x > 0, "oui", "non")` | Étiqueter des données |
| `np.unique(x, return_counts=True)` | Valeurs distinctes et leur nombre | `np.unique(types, return_counts=True)` | Compter les occurrences |
| `np.sort` / `np.argsort` | Trie / renvoie l'ordre de tri | `np.argsort(valeurs)` | Classer des éléments |
| `np.nan` / `np.isnan` / `np.nanmean` | Valeur manquante, test, moyenne en ignorant les `nan` | `np.nanmean(df["taille_m"])` | Gérer les données incomplètes |
| `np.linalg.norm(c - g)` | Distance euclidienne entre deux points | `np.linalg.norm(c1 - c2)` | Comparer des couleurs ou des vecteurs |
| `np.log10` / `np.sqrt` | Logarithme décimal / racine carrée | `np.log10(df["poids_kg"])` | Transformer des données très étalées |
| `np.clip(x, min, max)` | Borne les valeurs | `np.clip(x, 0, 255)` | Garder des couleurs valides |
| `np.random.default_rng(graine).choice(a, n, replace=False)` | Tirage aléatoire **reproductible** | `rng.choice(adresses, 60, replace=False)` | Échantillonner avec un résultat répétable |
