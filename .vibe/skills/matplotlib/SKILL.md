---
name: matplotlib
description: A charger lorsque l'agent a besoin d'utiliser la librairie matplotlib pour générer des graphiques
---

Seules les fonctions et méthodes matplotlib ci-dessous sont autorisées. 

| Fonction / méthode | Explication | Exemple | Idée de skill |
|:--|:--|:--|:--|
| `plt.subplots(l, c, figsize=)` | Crée la figure et une grille de cases (`axes`) | `fig, axes = plt.subplots(1, 2, figsize=(9, 4))` | Structure de toute fonction graphique |
| `ax.plot(x, y)` | Courbe | `ax.plot(annees, valeurs)` | Évolutions dans le temps |
| `ax.bar(x, h)` / `ax.barh(y, largeur)` | Barres verticales / horizontales | `ax.barh(types, effectifs)` | Comparer des catégories |
| `ax.hist(valeurs, bins=)` | Histogramme | `ax.hist(df["poids_kg"], bins=20)` | Distribution d'une variable |
| `ax.scatter(x, y)` | Nuage de points | `ax.scatter(df["taille_m"], df["poids_kg"])` | Relation entre deux variables |
| `ax.imshow(image)` | Affiche une image ou une matrice | `ax.imshow(Image.open(chemin))` | Planches d'images et de couleurs |
| `ax.set_title` / `set_xlabel` / `set_ylabel` | Titre et noms des axes | `ax.set_title("Types")` | Graphiques lisibles |
| `ax.legend()` | Affiche la légende | `ax.legend(title="Génération")` | Graphiques à plusieurs séries |
| `ax.tick_params(axis="x", rotation=45)` | Incline les étiquettes d'un axe | `ax.tick_params(axis="x", rotation=45)` | Étiquettes longues |
| `ax.axis("off")` | Retire les axes | `ax.axis("off")` | Cases réservées aux images |
| `fig.tight_layout()` | Ajuste les marges pour éviter les chevauchements | `fig.tight_layout()` | Dernière ligne avant `return fig` |
| `fig.savefig(chemin, dpi=, bbox_inches="tight")` | Enregistre la figure dans un fichier | `fig.savefig("types.png", dpi=150, bbox_inches="tight")` | Exporter des visuels |
| `plt.close(fig)` | Ferme la figure et libère la mémoire | `plt.close(fig)` | Boucles qui produisent beaucoup de figures |
