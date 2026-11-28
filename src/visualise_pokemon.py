#!/usr/bin/env python3
"""
Script pour générer des visualisations à partir d'un DataFrame Pokémon.

Exemple d'utilisation:
    python src/visualise_pokemon.py --entree data/pokemon_df.csv --sortie data/visualisations --dpi 300
"""

import os
import sys
import argparse
import ast
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from matplotlib.patches import Rectangle

# Couleurs des types Pokémon
COULEURS_TYPES = {
    "Normal": "#a8a77a",
    "Fire": "#ee8130",
    "Water": "#6390f0",
    "Electric": "#f7d02c",
    "Grass": "#7ac74c",
    "Ice": "#96d9d6",
    "Fighting": "#c22e28",
    "Poison": "#a33ea1",
    "Ground": "#e2bf65",
    "Flying": "#a98ff3",
    "Psychic": "#f95587",
    "Bug": "#a6b91a",
    "Rock": "#b6a136",
    "Ghost": "#735797",
    "Dragon": "#6f35fc",
    "Dark": "#705746",
    "Steel": "#b7b7ce",
    "Fairy": "#d685ad",
}

# Couleurs pour starters et évolutions
COULEUR_STARTER = "#e63946"
COULEUR_EVOLUTION = "#457b9d"


def appliquer_style(ax, title=None, xlabel=None, ylabel=None):
    """Applique le style commun à un axe matplotlib."""
    ax.set_facecolor("white")
    ax.grid(axis="y", linestyle="--", alpha=0.7)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    
    if title:
        ax.set_title(title, fontsize=14, fontweight="bold")
    if xlabel:
        ax.set_xlabel(xlabel, fontsize=11)
    if ylabel:
        ax.set_ylabel(ylabel, fontsize=11)
    
    ax.tick_params(axis="both", labelsize=11)


def sauvegarder_figure(fig, chemin, dpi=300):
    """Sauvegarde une figure matplotlib avec des paramètres cohérents."""
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    fig.savefig(
        chemin,
        dpi=dpi,
        bbox_inches="tight",
        facecolor=fig.get_facecolor(),
    )
    plt.close(fig)


def charger_et_preparer_data(chemin_csv):
    """Charge le CSV Pokémon et prépare les données."""
    if not os.path.exists(chemin_csv):
        raise FileNotFoundError(f"Le fichier {chemin_csv} n'existe pas.")
    
    df = pd.read_csv(chemin_csv)
    
    # Vérifier que les colonnes requises existent
    colonnes_requises = [
        "numero", "nom", "type", "generation", "taille_m", "poids_kg",
        "image", "couleurs", "est_starter", "evolution"
    ]
    for colonne in colonnes_requises:
        if colonne not in df.columns:
            raise ValueError(f"La colonne '{colonne}' est manquante dans le CSV.")
    
    # Convertir les chaînes de couleurs en listes
    df["couleurs"] = df["couleurs"].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)
    
    # Calculer couleur_moyenne si elle n'existe pas
    if "couleur_moyenne" not in df.columns:
        def calculer_couleur_moyenne(couleurs):
            if not couleurs:
                return [0, 0, 0]
            return np.mean(couleurs, axis=0).tolist()
        
        df["couleur_moyenne"] = df["couleurs"].apply(calculer_couleur_moyenne)
    else:
        df["couleur_moyenne"] = df["couleur_moyenne"].apply(
            lambda x: ast.literal_eval(x) if isinstance(x, str) else x
        )
    
    # Mettre à jour les chemins des images pour pointer vers le dossier pokemon/
    df["image"] = df["image"].apply(
        lambda x: os.path.join("pokemon", x) if isinstance(x, str) and not os.path.isabs(x) else x
    )
    
    return df



def graphique_regression_taille_poids(df, chemin_sortie, dpi=300, figsize=(14, 10)):
    """Génère un graphique de régression taille/poids."""
    fig, ax = plt.subplots(figsize=figsize)
    
    # Calculer la régression linéaire
    poids = df["poids_kg"].values
    taille = df["taille_m"].values
    coeffs = np.polyfit(poids, taille, 1)
    poly = np.poly1d(coeffs)
    
    # Calculer le R²
    corr = np.corrcoef(poids, taille)[0, 1]
    r_squared = corr ** 2
    
    # Tracer les points
    starters = df[df["est_starter"]]
    evolutions = df[~df["est_starter"]]
    
    ax.scatter(
        starters["poids_kg"],
        starters["taille_m"],
        color=COULEUR_STARTER,
        label="Starters",
        s=50,
    )
    ax.scatter(
        evolutions["poids_kg"],
        evolutions["taille_m"],
        color=COULEUR_EVOLUTION,
        label="Évolutions",
        s=50,
    )
    
    # Ajouter les noms à côté des points (éviter le chevauchement)
    for _, row in df.iterrows():
        offset = 0.05 if row["est_starter"] else -0.05
        ax.text(
            row["poids_kg"] + 1,
            row["taille_m"] + offset,
            row["nom"],
            fontsize=8,
            ha="left",
            va="center",
            bbox=dict(facecolor="white", alpha=0.7, edgecolor="none", boxstyle="round,pad=0.1"),
        )
    
    # Tracer la droite de régression
    x_min, x_max = np.min(poids) - 10, np.max(poids) + 10
    x_line = np.linspace(x_min, x_max, 100)
    y_line = poly(x_line)
    ax.plot(x_line, y_line, color="black", linestyle="--", label="Régression")
    
    # Ajouter l'équation et le R²
    eq_text = f"taille = {coeffs[0]:.4f} × poids + {coeffs[1]:.4f}"
    ax.text(
        x_min + 5,
        np.max(taille) - 0.3,
        f"{eq_text}\nR² = {r_squared:.4f}",
        fontsize=12,
        ha="left",
        va="top",
        bbox=dict(facecolor="white", alpha=0.9, edgecolor="black", boxstyle="round,pad=0.3"),
    )
    
    # Appliquer le style
    appliquer_style(ax, title="Régression taille/poids", xlabel="Poids (kg)", ylabel="Taille (m)")
    ax.legend()
    
    # Sauvegarder
    chemin_complet = os.path.join(chemin_sortie, "regression_taille_poids.png")
    sauvegarder_figure(fig, chemin_complet, dpi=dpi)


def graphique_poids_starters_types(df, chemin_sortie, dpi=300, figsize=(10, 8)):
    """Génère un boxplot du poids des starters par type."""
    # Filtrer pour les starters uniquement
    starters = df[df["est_starter"]].copy()
    
    # Éclater les types doubles
    starters_expanded = starters.assign(type=starters["type"].str.split("/")).explode("type")
    
    # Trier les types par poids médian
    order = (
        starters_expanded.groupby("type")["poids_kg"]
        .median()
        .sort_values(ascending=False)
        .index.tolist()
    )
    
    # Calculer les effectifs
    counts = starters_expanded["type"].value_counts()
    
    fig, ax = plt.subplots(figsize=figsize)
    
    # Générer un décalage aléatoire pour les points (graines fixes)
    np.random.seed(42)
    
    # Préparer les données pour boxplot
    box_data = [starters_expanded[starters_expanded["type"] == t]["poids_kg"].values for t in order]
    
    # Boxplot
    boxprops = dict(linewidth=2)
    medianprops = dict(color="black", linewidth=2)
    whiskerprops = dict(linewidth=1)
    capprops = dict(linewidth=1)
    
    boxplot = ax.boxplot(
        box_data,
        patch_artist=True,
        boxprops=boxprops,
        medianprops=medianprops,
        whiskerprops=whiskerprops,
        capprops=capprops,
    )
    
    # Colorier les boxplots selon le type
    for patch, t in zip(boxplot["boxes"], order):
        patch.set_facecolor(COULEURS_TYPES.get(t, "gray"))
    
    # Ajouter les points individuels avec décalage
    for i, t in enumerate(order):
        type_data = starters_expanded[starters_expanded["type"] == t]
        x_jitter = np.random.normal(i + 1, 0.04, len(type_data))
        ax.scatter(
            x_jitter,
            type_data["poids_kg"].values,
            color="black",
            alpha=0.5,
            s=20,
        )
    
    # Personnaliser les étiquettes de l'axe X
    ax.set_xticks(range(1, len(order) + 1))
    ax.set_xticklabels([f"{t} (n={counts[t]})" for t in order], fontsize=10)
    
    # Appliquer le style
    appliquer_style(ax, title="Poids des starters par type", xlabel="Type", ylabel="Poids (kg)")
    
    # Sauvegarder
    chemin_complet = os.path.join(chemin_sortie, "poids_starters_types.png")
    sauvegarder_figure(fig, chemin_complet, dpi=dpi)


def graphique_types(df, chemin_sortie, dpi=300, figsize=(10, 8)):
    """Génère un graphique en barres horizontales des types."""
    # Éclater les types doubles
    df_expanded = df.assign(type=df["type"].str.split("/")).explode("type")
    
    # Compter par type
    counts = df_expanded["type"].value_counts().sort_values(ascending=False)
    
    fig, ax = plt.subplots(figsize=figsize)
    
    # Barres horizontales
    y_pos = np.arange(len(counts))
    bars = ax.barh(y_pos, counts.values, color=[COULEURS_TYPES.get(t, "gray") for t in counts.index])
    
    # Ajouter les effectifs au bout des barres
    for i, (count, t) in enumerate(zip(counts.values, counts.index)):
        ax.text(count + 1, i, str(count), va="center", fontsize=10, fontweight="bold")
    
    # Personnaliser l'axe Y
    ax.set_yticks(y_pos)
    ax.set_yticklabels(counts.index, fontsize=10)
    
    # Appliquer le style
    appliquer_style(ax, title="Répartition des types", xlabel="Nombre de Pokémon")
    
    # Sauvegarder
    chemin_complet = os.path.join(chemin_sortie, "types.png")
    sauvegarder_figure(fig, chemin_complet, dpi=dpi)


def graphique_top3(df, chemin_sortie, dpi=300, figsize=(10, 8)):
    """Génère un graphique des 3 plus grands et plus gros Pokémon."""
    # Trouver les top 3
    top_taille = df.nlargest(3, "taille_m")
    top_poids = df.nlargest(3, "poids_kg")
    
    fig, (ax_taille, ax_poids) = plt.subplots(2, 1, figsize=figsize, sharex=True)
    
    # Top 3 taille
    for i, (_, row) in enumerate(top_taille.iterrows()):
        color = COULEUR_STARTER if row["est_starter"] else COULEUR_EVOLUTION
        ax_taille.barh(i, row["taille_m"], color=color)
        ax_taille.text(row["taille_m"] + 0.1, i, f"{row['taille_m']:.2f} m", va="center", fontsize=10)
        
        # Ajouter l'image si disponible
        image_path = row["image"]
        if isinstance(image_path, str) and os.path.exists(image_path):
            try:
                img = plt.imread(image_path)
                imagebox = OffsetImage(img, zoom=0.05)
                ab = AnnotationBbox(imagebox, (row["taille_m"] + 0.2, i), frameon=False)
                ax_taille.add_artist(ab)
            except Exception:
                pass
        
        ax_taille.text(-0.1, i, row["nom"], va="center", ha="right", fontsize=10, fontweight="bold")
    
    # Top 3 poids
    for i, (_, row) in enumerate(top_poids.iterrows()):
        color = COULEUR_STARTER if row["est_starter"] else COULEUR_EVOLUTION
        ax_poids.barh(i, row["poids_kg"], color=color)
        ax_poids.text(row["poids_kg"] + 2, i, f"{row['poids_kg']:.2f} kg", va="center", fontsize=10)
        
        # Ajouter l'image si disponible
        image_path = row["image"]
        if isinstance(image_path, str) and os.path.exists(image_path):
            try:
                img = plt.imread(image_path)
                imagebox = OffsetImage(img, zoom=0.05)
                ab = AnnotationBbox(imagebox, (row["poids_kg"] + 3, i), frameon=False)
                ax_poids.add_artist(ab)
            except Exception:
                pass
        
        ax_poids.text(-2, i, row["nom"], va="center", ha="right", fontsize=10, fontweight="bold")
    
    # Ajuster les axes
    ax_taille.set_yticks([])
    ax_poids.set_yticks([])
    ax_taille.set_title("Top 3 plus grands Pokémon", fontsize=14, fontweight="bold")
    ax_poids.set_title("Top 3 plus gros Pokémon", fontsize=14, fontweight="bold")
    ax_poids.set_xlabel("Valeur")
    
    # Appliquer le style
    appliquer_style(ax_taille, ylabel="Taille (m)")
    appliquer_style(ax_poids, ylabel="Poids (kg)")
    
    # Sauvegarder
    chemin_complet = os.path.join(chemin_sortie, "top3_taille_poids.png")
    sauvegarder_figure(fig, chemin_complet, dpi=dpi)





def graphique_couleurs_pokemon(df, chemin_sortie, dpi=300, figsize=(10, 8)):
    """Génère une grille de fiches Pokémon avec leurs couleurs."""
    # Trier par génération puis numéro
    df_sorted = df.sort_values(["generation", "numero"])
    
    n_pokemon = len(df_sorted)
    n_cols = 6
    n_rows = (n_pokemon + n_cols - 1) // n_cols
    
    # Calculer la hauteur nécessaire
    hauteur = max(figsize[1], n_rows * 2)
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(figsize[0], hauteur))
    
    if n_rows == 1:
        axes = axes.reshape(1, -1)
    
    for i, (_, row) in enumerate(df_sorted.iterrows()):
        r = i // n_cols
        c = i % n_cols
        ax = axes[r, c] if n_rows > 1 else axes[c]
        
        # Titre avec le nom
        ax.set_title(row["nom"], fontsize=10, fontweight="bold")
        
        # Afficher l'image si disponible
        image_path = row["image"]
        if isinstance(image_path, str) and os.path.exists(image_path):
            try:
                img = plt.imread(image_path)
                ax.imshow(img, aspect="auto")
                ax.axis("off")
            except Exception:
                ax.axis("off")
                ax.text(0.5, 0.5, row["nom"], ha="center", va="center", fontsize=10)
        else:
            ax.axis("off")
            ax.text(0.5, 0.5, row["nom"], ha="center", va="center", fontsize=10)
            ax.set_facecolor("white")
        
        # Ajouter les 3 couleurs dominantes (barre horizontale en bas)
        colors = row["couleurs"][:3]
        x_start = 0.05
        for j, color in enumerate(colors):
            rgb = [c / 255 for c in color]
            rect = Rectangle(
                (x_start + j * 0.3, 0.05), 
                0.28, 0.1, 
                facecolor=rgb, 
                edgecolor="black", 
                linewidth=0.5
            )
            ax.add_patch(rect)
    
    # Masquer les axes inutilisés
    for i in range(n_pokemon, n_rows * n_cols):
        r = i // n_cols
        c = i % n_cols
        if n_rows > 1:
            axes[r, c].axis("off")
        else:
            axes[c].axis("off")
    
    plt.tight_layout()
    
    # Sauvegarder
    chemin_complet = os.path.join(chemin_sortie, "couleurs_pokemon.png")
    sauvegarder_figure(fig, chemin_complet, dpi=dpi)


def generer_tous_graphiques(df, dossier_sortie, dpi=300, figsize=(14, 10)):
    """Génère tous les graphiques dans le dossier de sortie."""
    os.makedirs(dossier_sortie, exist_ok=True)
    
    print("Génération des graphiques...")
    
    # 1. Régression taille/poids (figsize personnalisé pour plus de lisibilité)
    graphique_regression_taille_poids(df, dossier_sortie, dpi=dpi, figsize=(14, 10))
    print("✓ Régression taille/poids")
    
    # 2. Poids des starters par type
    graphique_poids_starters_types(df, dossier_sortie, dpi=dpi, figsize=figsize)
    print("✓ Poids des starters par type")
    
    # 3. Répartition des types
    graphique_types(df, dossier_sortie, dpi=dpi, figsize=figsize)
    print("✓ Répartition des types")
    
    # 4. Top 3 taille et poids
    graphique_top3(df, dossier_sortie, dpi=dpi, figsize=figsize)
    print("✓ Top 3 taille et poids")
    
    # 5. Couleurs des Pokémon
    graphique_couleurs_pokemon(df, dossier_sortie, dpi=dpi, figsize=figsize)
    print("✓ Couleurs des Pokémon")
    
    print(f"Tous les graphiques ont été générés dans {dossier_sortie}")


def main():
    """Fonction principale pour l'exécution du script."""
    parser = argparse.ArgumentParser(
        description="Génère des visualisations à partir d'un DataFrame Pokémon."
    )
    parser.add_argument(
        "--entree",
        required=True,
        help="Chemin vers le fichier CSV d'entrée (ex: data/pokemon_df.csv)",
    )
    parser.add_argument(
        "--sortie",
        required=True,
        help="Dossier de sortie pour les graphiques (ex: data/visualisations)",
    )
    parser.add_argument(
        "--dpi",
        type=int,
        default=300,
        help="Résolution des images (défaut: 300)",
    )
    parser.add_argument(
        "--figsize",
        type=int,
        nargs=2,
        default=[10, 8],
        help="Taille des figures (défaut: 10 8)",
    )
    
    args = parser.parse_args()
    
    try:
        # Charger et préparer les données
        df = charger_et_preparer_data(args.entree)
        
        # Générer tous les graphiques
        generer_tous_graphiques(
            df,
            args.sortie,
            dpi=args.dpi,
            figsize=tuple(args.figsize),
        )
    
    except Exception as e:
        print(f"Erreur: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
