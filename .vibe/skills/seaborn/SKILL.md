---
name: seaborn
description: A charger lorsque l'agent a besoin d'utiliser la librairie seaborn pour générer des graphiques statistiques
---

Seules les fonctions seaborn ci-dessous sont autorisées. 

| Fonction | Explication | Exemple | Idée de skill |
|:--|:--|:--|:--|
| `sns.countplot(data=, x= ou y=, order=)` | Compte et trace une barre par catégorie | `sns.countplot(data=df, y="type")` | Fréquences par catégorie |
| `sns.barplot(data=, x=, y=)` | Valeur moyenne par catégorie, avec intervalle d'incertitude | `sns.barplot(data=df, x="generation", y="poids_kg")` | Comparer des moyennes |
| `sns.histplot(data=, x=, bins=, kde=True)` | Histogramme, avec courbe de densité en option | `sns.histplot(df["taille_m"], kde=True)` | Distribution d'une variable |
| `sns.scatterplot(data=, x=, y=, hue=)` | Nuage de points coloré par catégorie | `sns.scatterplot(data=df, x="taille_m", y="poids_kg", hue="generation")` | Explorer une relation par groupe |
| `sns.regplot(x=, y=, ax=)` | Nuage de points, droite de régression et bande de confiance | `sns.regplot(data=df, x="taille_m", y="poids_kg")` | Tester une tendance |
| `sns.boxplot(data=, x=, y=)` | Boîte à moustaches : médiane, quartiles et valeurs extrêmes | `sns.boxplot(data=df, x="generation", y="poids_kg")` | Comparer des distributions |
| `sns.heatmap(df.corr(numeric_only=True), annot=True)` | Carte de chaleur des corrélations | `sns.heatmap(df.corr(numeric_only=True), annot=True)` | Repérer les variables liées |
| `sns.lineplot(data=, x=, y=)` | Courbe, avec intervalle pour des données répétées | `sns.lineplot(data=df, x="generation", y="poids_kg")` | Évolutions |
| `sns.set_theme(style=)` | Applique un style global | `sns.set_theme(style="whitegrid")` | Cohérence visuelle des figures |
| `sns.color_palette("pastel")` | Palette de couleurs prête à l'emploi | `sns.color_palette("pastel", 6)` | Couleurs homogènes |
