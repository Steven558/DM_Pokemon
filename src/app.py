#!/usr/bin/env python3
"""Application Streamlit pour le Pokédex."""

import os
import subprocess
import time
import ast

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from PIL import Image


st.set_page_config(page_title="Pokédex - Analyse des Starters et Évolutions", layout="wide", page_icon="🎮")


def executer_script(script, args, timeout):
    """Exécute un script avec timeout et capture la sortie."""
    try:
        result = subprocess.run(
            ["uv", "run", "python", script] + args,
            capture_output=True, text=True, timeout=timeout
        )
        return result.returncode == 0, result.stdout, result.stderr
    except subprocess.TimeoutExpired:
        return False, "", f"Timeout dépassé après {timeout} secondes."
    except Exception as e:
        return False, "", f"Erreur : {str(e)}"


def page_scrapping():
    """Onglet Scrapping."""
    st.header("Scrapping des Starters et Évolutions")
    dossier_sortie = st.text_input("Dossier de sortie", "data/pokemon")

    if st.button("Scrapper les Starters", disabled=st.session_state.get("scrapping_en_cours", False)):
        st.session_state.scrapping_en_cours = True
        progress_bar = st.progress(0)
        status_text = st.empty()

        try:
            args = ["--dossier-sortie", dossier_sortie]
            succes, sortie, erreur = executer_script("src/scrap_starters.py", args, timeout=300)

            for i in range(100):
                time.sleep(0.05)
                progress_bar.progress(i + 1)
                status_text.text(f"Scrapping en cours... {i + 1}%")

            if succes:
                st.success("Scrapping terminé !")
                try:
                    metadata_path = os.path.join(dossier_sortie, "starters_metadata.json")
                    if os.path.exists(metadata_path):
                        with open(metadata_path, "r", encoding="utf-8") as f:
                            metadata = ast.literal_eval(f.read())
                        st.info(f"Pokémon récupérés : {len(metadata)}")
                except Exception as e:
                    st.warning(f"Impossible de compter les Pokémon : {str(e)}")
                st.code(sortie, language="bash")
            else:
                st.error(f"Erreur : {erreur}")
                st.code(sortie, language="bash")
        except Exception as e:
            st.error(f"Erreur inattendue : {str(e)}")
        finally:
            st.session_state.scrapping_en_cours = False
            progress_bar.empty()
            status_text.empty()

    if st.session_state.get("scrapping_en_cours", False):
        st.warning("Scrapping en cours...")


def page_visualisations():
    """Onglet Visualisations."""
    st.header("Visualisations")
    csv_path = "data/pokemon_df.csv"
    visualisations_path = "data/visualisations"

    if st.button("Générer les Graphiques", disabled=st.session_state.get("generation_en_cours", False)):
        st.session_state.generation_en_cours = True
        try:
            if not os.path.exists(csv_path):
                st.error(f"Fichier {csv_path} introuvable.")
                st.session_state.generation_en_cours = False
                return
            progress_bar = st.progress(0)
            status_text = st.empty()
            args = ["--entree", csv_path, "--sortie", visualisations_path]
            succes, sortie, erreur = executer_script("src/visualise_pokemon.py", args, timeout=60)
            progress_bar.progress(100)
            status_text.text("Génération terminée")
            if succes:
                st.success("Graphiques générés !")
                st.code(sortie, language="bash")
            else:
                st.error(f"Erreur : {erreur}")
                st.code(sortie, language="bash")
        except Exception as e:
            st.error(f"Erreur : {str(e)}")
        finally:
            st.session_state.generation_en_cours = False
            progress_bar.empty()
            status_text.empty()

    if st.button("Afficher les Visualisations"):
        if not os.path.exists(visualisations_path):
            st.error(f"Dossier {visualisations_path} introuvable.")
            return
        png_files = [f for f in os.listdir(visualisations_path) if f.endswith(".png")]
        if not png_files:
            st.error("Aucun graphique PNG trouvé.")
            return
        st.subheader("Graphiques générés")
        selected_files = png_files[:5]
        for i in range(0, len(selected_files), 2):
            cols = st.columns(2)
            for j, file in enumerate(selected_files[i:i+2]):
                image_path = os.path.join(visualisations_path, file)
                try:
                    image = Image.open(image_path)
                    cols[j].image(image, caption=file, width=400)
                except Exception as e:
                    cols[j].write(f"❌ {file}")


def page_explorer():
    """Onglet Explorer."""
    st.header("Explorer les Pokémon")
    csv_path = "data/pokemon_df.csv"
    if not os.path.exists(csv_path):
        st.error(f"Fichier {csv_path} introuvable.")
        return
    try:
        df = pd.read_csv(csv_path)
        if "couleurs" in df.columns:
            df["couleurs"] = df["couleurs"].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)
        if "couleur_moyenne" in df.columns:
            df["couleur_moyenne"] = df["couleur_moyenne"].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)
        if df.empty:
            st.error("DataFrame vide.")
            return
    except Exception as e:
        st.error(f"Erreur : {str(e)}")
        return

    if "afficher_evolutions" not in st.session_state:
        st.session_state.afficher_evolutions = False

    st.subheader("Filtres")
    generations = sorted(df["generation"].unique()) if "generation" in df.columns else []
    selected_generations = st.multiselect("Génération", options=generations, default=generations)
    all_types = []
    if "type" in df.columns:
        for types_str in df["type"]:
            if isinstance(types_str, str) and "/" in types_str:
                all_types.extend([t.strip() for t in types_str.split("/")])
            else:
                all_types.append(types_str)
        all_types = sorted(list(set(all_types)))
    selected_types = st.multiselect("Type", options=all_types, default=all_types)
    pokemon_type_filter = st.radio("Type de Pokémon", ["Tous", "Starters", "Évolutions"])

    filtered_df = df.copy()
    if selected_generations:
        filtered_df = filtered_df[filtered_df["generation"].isin(selected_generations)]
    if selected_types:
        filtered_df = filtered_df[filtered_df["type"].apply(lambda x: any(tp in str(x) for tp in selected_types))]
    if pokemon_type_filter == "Starters":
        filtered_df = filtered_df[filtered_df["est_starter"] == True]
    elif pokemon_type_filter == "Évolutions":
        filtered_df = filtered_df[filtered_df["est_starter"] == False]

    st.subheader("Tableau des Pokémon filtrés")
    st.dataframe(filtered_df, hide_index=True)

    if st.button("Masquer les Évolutions" if st.session_state.afficher_evolutions else "Afficher les Évolutions"):
        st.session_state.afficher_evolutions = not st.session_state.afficher_evolutions
        st.rerun()

    st.subheader("Galerie d'images")
    pokemon_to_display = filtered_df if st.session_state.afficher_evolutions else filtered_df[filtered_df["est_starter"] == True]
    image_dir = "data/pokemon"
    if not os.path.exists(image_dir):
        st.error(f"Dossier {image_dir} introuvable.")
        return
    for i in range(0, len(pokemon_to_display), 3):
        cols = st.columns(3)
        for j, (_, row) in enumerate(pokemon_to_display.iloc[i:i+3].iterrows()):
            pokemon_name = row["nom"]
            pokemon_type = row["type"]
            image_path = os.path.join(image_dir, f"{pokemon_name}.png")
            if os.path.exists(image_path):
                try:
                    image = Image.open(image_path)
                    cols[j].image(image, width=200)
                except Exception:
                    cols[j].write(f"❌ {pokemon_name}")
            else:
                cols[j].write(f"🔍 {pokemon_name}")
            cols[j].write(f"**{pokemon_name}**")
            cols[j].write(f"Type: {pokemon_type}")


def page_comparaison():
    """Onglet Comparaison."""
    st.header("Comparaison de Pokémon")
    csv_path = "data/pokemon_df.csv"
    if not os.path.exists(csv_path):
        st.error(f"Fichier {csv_path} introuvable.")
        return
    try:
        df = pd.read_csv(csv_path)
        if "couleurs" in df.columns:
            df["couleurs"] = df["couleurs"].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)
        if "couleur_moyenne" in df.columns:
            df["couleur_moyenne"] = df["couleur_moyenne"].apply(lambda x: ast.literal_eval(x) if isinstance(x, str) else x)
        if df.empty:
            st.error("DataFrame vide.")
            return
    except Exception as e:
        st.error(f"Erreur : {str(e)}")
        return

    pokemon_list = sorted(df["nom"].unique())
    pokemon1 = st.selectbox("Pokémon 1", options=pokemon_list, index=0)
    pokemon2 = st.selectbox("Pokémon 2", options=pokemon_list, index=1 if len(pokemon_list) >= 2 else 0)

    pokemon1_data = df[df["nom"] == pokemon1].iloc[0]
    pokemon2_data = df[df["nom"] == pokemon2].iloc[0]

    st.subheader("Images")
    image_dir = "data/pokemon"
    col1, col2 = st.columns(2)
    for idx, (pokemon, data) in enumerate([(pokemon1, pokemon1_data), (pokemon2, pokemon2_data)]):
        image_path = os.path.join(image_dir, f"{pokemon}.png")
        col = col1 if idx == 0 else col2
        if os.path.exists(image_path):
            try:
                image = Image.open(image_path)
                col.image(image, caption=pokemon, width=200)
            except Exception:
                col.write(f"❌ {pokemon}")
        else:
            col.write(f"🔍 {pokemon}")

    st.subheader("Tableau comparatif")
    delta_taille = pokemon2_data["taille_m"] - pokemon1_data["taille_m"]
    delta_poids = pokemon2_data["poids_kg"] - pokemon1_data["poids_kg"]
    comparison_data = {
        "Attribut": ["Nom", "Numéro", "Génération", "Type", "Taille (m)", "Poids (kg)", "Couleur moyenne (RGB)"],
        pokemon1: [
            pokemon1_data["nom"], pokemon1_data["numero"], pokemon1_data["generation"],
            pokemon1_data["type"], pokemon1_data["taille_m"], pokemon1_data["poids_kg"],
            str(pokemon1_data["couleur_moyenne"])
        ],
        pokemon2: [
            pokemon2_data["nom"], pokemon2_data["numero"], pokemon2_data["generation"],
            pokemon2_data["type"], pokemon2_data["taille_m"], pokemon2_data["poids_kg"],
            str(pokemon2_data["couleur_moyenne"])
        ],
        "Δ": [
            "-", f"{pokemon2_data['numero'] - pokemon1_data['numero']}",
            f"{pokemon2_data['generation'] - pokemon1_data['generation']}", "-",
            f"{delta_taille:.2f}", f"{delta_poids:.2f}", "-"
        ]
    }
    st.dataframe(pd.DataFrame(comparison_data), hide_index=True)

    st.subheader("Comparaison Taille et Poids")
    try:
        def normalize_color(color):
            if isinstance(color, list) and len(color) == 3:
                return [c / 255 for c in color]
            return [0, 0, 0]
        color1 = normalize_color(pokemon1_data["couleur_moyenne"])
        color2 = normalize_color(pokemon2_data["couleur_moyenne"])
        fig, ax = plt.subplots(figsize=(8, 6))
        ax.bar([pokemon1, pokemon2], [pokemon1_data["taille_m"], pokemon2_data["taille_m"]], color=[color1, color2], width=0.4, label="Taille (m)")
        ax.bar([pokemon1 + " (Poids)", pokemon2 + " (Poids)"], [pokemon1_data["poids_kg"], pokemon2_data["poids_kg"]], color=[color1, color2], width=0.4, label="Poids (kg)")
        for i, (pokemon, taille, poids) in enumerate(zip([pokemon1, pokemon2], [pokemon1_data["taille_m"], pokemon2_data["taille_m"]], [pokemon1_data["poids_kg"], pokemon2_data["poids_kg"]])):
            ax.text(i, taille + 0.1, f"{taille:.2f}", ha="center", va="bottom")
            ax.text(i + 1, poids + 2, f"{poids:.2f}", ha="center", va="bottom")
        ax.set_title("Comparaison Taille et Poids")
        ax.set_ylabel("Valeur")
        ax.set_xticks([0, 1, 2, 3])
        ax.set_xticklabels([pokemon1, pokemon1 + " (Poids)", pokemon2, pokemon2 + " (Poids)"])
        ax.legend()
        plt.tight_layout()
        st.pyplot(fig)
        plt.close(fig)
    except Exception as e:
        st.error(f"Erreur : {str(e)}")


def main():
    """Fonction principale."""
    st.sidebar.title("Pokédex")
    st.sidebar.markdown("---")
    st.sidebar.markdown("[Lien vers le GitHub du projet](https://github.com/stev/TP/dmpython)")
    tab1, tab2, tab3, tab4 = st.tabs(["Scrapping", "Visualisations", "Explorer", "Comparaison"])
    with tab1:
        page_scrapping()
    with tab2:
        page_visualisations()
    with tab3:
        page_explorer()
    with tab4:
        page_comparaison()


if __name__ == "__main__":
    main()
