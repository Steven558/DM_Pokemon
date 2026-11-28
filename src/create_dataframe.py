#!/usr/bin/env python3
"""
Script pour transformer les données scrapées en DataFrame pandas et générer un CSV.
Dépend de : data/pokemon/starters_metadata.json et des images data/pokemon/*.png
"""

import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
from PIL import Image


def parse_arguments():
    parser = argparse.ArgumentParser(
        description="Transforme le JSON scrapé en DataFrame pandas et génère un CSV."
    )
    parser.add_argument(
        "--entree",
        type=str,
        required=True,
        help="Chemin vers le fichier JSON d'entrée (ex: data/pokemon/starters_metadata.json)",
    )
    parser.add_argument(
        "--sortie",
        type=str,
        required=True,
        help="Chemin vers le fichier CSV de sortie (ex: data/pokemon_df.csv)",
    )
    return parser.parse_args()


def verifier_fichiers(chemin_json, dossier_images):
    """Vérifie que le JSON et les images existent."""
    if not os.path.isfile(chemin_json):
        print(f"ERREUR : Le fichier {chemin_json} n'existe pas.")
        sys.exit(1)

    # Vérifier que toutes les images référencées dans le JSON existent
    with open(chemin_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    images_manquantes = []
    for entry in data:
        image = entry.get("image")
        if image:
            chemin_image = os.path.join(dossier_images, image)
            if not os.path.isfile(chemin_image):
                images_manquantes.append(image)

    if images_manquantes:
        print(
            f"ERREUR : Les images suivantes sont manquantes : {', '.join(images_manquantes)}"
        )
        sys.exit(1)


def couleurs_principales(chemin, k=3, n=32, ecart=60, fond=240):
    """
    Extrait les k couleurs dominantes d'une image.
    
    Args:
        chemin (str): Chemin vers l'image.
        k (int): Nombre de couleurs à extraire (par défaut 3).
        n (int): Nombre de couleurs pour la quantification (par défaut 32).
        ecart (int): Écart minimum entre les couleurs (par défaut 60).
        fond (int): Seuil pour ignorer les couleurs proches du blanc (par défaut 240).
    
    Returns:
        list: Liste des k couleurs dominantes au format [[R, G, B], ...].
    """
    im = Image.open(chemin).convert("RGB")
    im.thumbnail((100, 100))
    comptes = im.quantize(colors=n).convert("RGB").getcolors()
    comptes.sort(reverse=True)
    couleurs = []
    for nombre, c in comptes:
        c = np.array(c)
        if c.min() > fond:
            continue
        if all(np.linalg.norm(c - g) > ecart for g in couleurs):
            couleurs.append(c)
        if len(couleurs) == k:
            break
    return [c.tolist() for c in couleurs]


def calculer_couleur_moyenne(couleurs):
    """
    Calcule la couleur moyenne à partir d'une liste de couleurs.
    
    Args:
        couleurs (list): Liste de couleurs au format [[R, G, B], ...].
    
    Returns:
        list: Couleur moyenne au format [R, G, B].
    """
    if not couleurs:
        return [0, 0, 0]
    array = np.array(couleurs)
    moyenne = np.mean(array, axis=0).tolist()
    return moyenne


def main():
    args = parse_arguments()

    # Vérifier que le fichier de sortie n'existe pas déjà
    if os.path.isfile(args.sortie):
        print(f"ERREUR : Le fichier {args.sortie} existe déjà.")
        sys.exit(1)

    # Extraire le dossier des images à partir du chemin du JSON
    dossier_json = os.path.dirname(args.entree)
    
    # Vérifier que le JSON et les images existent
    verifier_fichiers(args.entree, dossier_json)

    # Lire le JSON
    try:
        df = pd.read_json(args.entree, encoding="utf-8")
    except Exception as e:
        print(f"ERREUR : Impossible de lire le fichier JSON : {e}")
        sys.exit(1)

    # Nettoyage des données
    
    # Vérifier que 'evolution' contient bien un NOM de Pokémon et non une URL
    def nettoyer_evolution(evol):
        if pd.isna(evol) or evol is None:
            return None
        # Si c'est une URL, extraire le nom du Pokemon
        if isinstance(evol, str) and ("https://" in evol or "pokemondb.net" in evol):
            # Extraire le dernier partie de l'URL
            parts = evol.split("/")
            if len(parts) > 0:
                nom_evol = parts[-1].lower()
                # Capitaliser le nom
                return nom_evol.capitalize()
        return evol
    
    # Appliquer le nettoyage
    df["evolution"] = df["evolution"].apply(nettoyer_evolution)
    
    # Remplacer les valeurs manquantes dans 'evolution' par None
    df["evolution"] = df["evolution"].fillna(value=None)
    
    # Nettoyer le texte
    def nettoyer_texte(texte):
        if pd.isna(texte) or texte is None:
            return None
        import re
        # Corriger les espaces manquants (ex: "aWatertype" → "a Water type")
        texte = re.sub(r'([a-z])([A-Z])', r'\1 \2', texte)
        # Supprimer les espaces multiples
        texte = re.sub(r'\s+', ' ', texte)
        # Corriger les espaces avant la ponctuation
        texte = re.sub(r'\s+([.,!?;:])', r'\1', texte)
        # Ajouter des espaces après les points si manquant
        texte = re.sub(r'(\.)([A-Z])', r'\1 \2', texte)
        # Corriger les espaces avant les apostrophes et guillemets
        texte = re.sub(r'\s+([\'"])', r'\1', texte)
        return texte.strip()
    
    # Appliquer le nettoyage du texte
    df["texte"] = df["texte"].apply(nettoyer_texte)

    # Supprimer les lignes où 'nom' ou 'type' est vide
    df = df.dropna(subset=["nom", "type"])

    # Convertir les types des colonnes
    df["numero"] = pd.to_numeric(df["numero"], errors="coerce").astype("Int64")
    df["generation"] = pd.to_numeric(df["generation"], errors="coerce").astype("Int64")

    # Vérifier les valeurs manquantes
    print("Valeurs manquantes avant nettoyage des images :")
    print(df.isna().sum())

    # Filtrer les lignes dont les images existent et extraire les couleurs
    couleurs_dominantes = []
    couleurs_moyennes = []
    lignes_a_garder = []

    for index, row in df.iterrows():
        image = row["image"]
        chemin_image = os.path.join(dossier_json, image)
        
        if not os.path.isfile(chemin_image):
            print(f"AVERTISSEMENT : Image manquante {chemin_image}, ligne ignorée.")
            continue
        
        try:
            couleurs = couleurs_principales(chemin_image)
            couleur_moyenne = calculer_couleur_moyenne(couleurs)
            couleurs_dominantes.append(couleurs)
            couleurs_moyennes.append(couleur_moyenne)
            lignes_a_garder.append(index)
        except Exception as e:
            print(f"AVERTISSEMENT : Erreur lors du traitement de {chemin_image} : {e}")
            continue

    # Filtrer le DataFrame pour garder uniquement les lignes avec des images valides
    df = df.loc[lignes_a_garder].reset_index(drop=True)
    
    # Ajouter les colonnes calculées
    df["couleurs"] = couleurs_dominantes
    df["couleur_moyenne"] = couleurs_moyennes
    df["taille_cm"] = df["taille_m"] * 100
    df["poids_grammes"] = df["poids_kg"] * 1000

    # Vérifier les valeurs manquantes après nettoyage
    print("\nValeurs manquantes après nettoyage :")
    print(df.isna().sum())

    # Sauvegarder en CSV
    try:
        df.to_csv(
            args.sortie,
            index=False,
            sep=",",
            encoding="utf-8",
        )
        print(f"\nCSV généré avec succès : {args.sortie}")
    except Exception as e:
        print(f"ERREUR : Impossible d'écrire le fichier CSV : {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
