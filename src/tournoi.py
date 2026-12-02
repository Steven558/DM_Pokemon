"""Pokédex - Le Tournoi du Pokémon Préféré.

Interface Streamlit : l'utilisateur voit deux Pokémon côte à côte, clique sur
celui qu'il préfère, et le gagnant passe au tour suivant, jusqu'au champion.

Lancement : uv run streamlit run src/tournoi.py
"""

import json
import os
import random

import pandas as pd
import streamlit as st
from PIL import Image

CSV_PATH = "data/pokemon_df.csv"
IMG_DIR = "data/pokemon"
RESULT_DIR = "data/tournoi"
RESULT_JSON = os.path.join(RESULT_DIR, "resultat.json")
GITHUB_URL = "https://github.com/Steven558/DM_Pokemon"
TOTAL_DUELS = 80  # 81 Pokémon -> 80 duels au total


# --------------------------------------------------------------------------- #
# Données
# --------------------------------------------------------------------------- #
@st.cache_data
def charger_pokemon() -> pd.DataFrame:
    """Lit le CSV et ne garde que les 81 Pokémon du tournoi.

    Sont retenus les starters (est_starter == True) plus leurs deux évolutions,
    ce qui exclut les Méga évolutions et les formes alternatives.
    """
    if not os.path.exists(CSV_PATH):
        st.error(f"❌ Fichier introuvable : `{CSV_PATH}`. "
                 "Place le CSV à la racine du projet.")
        return pd.DataFrame()

    try:
        df = pd.read_csv(CSV_PATH)
    except Exception as e:
        st.error(f"❌ Impossible de lire `{CSV_PATH}` : {e}")
        return pd.DataFrame()

    if df.empty:
        st.error("❌ Le DataFrame chargé est vide.")
        return pd.DataFrame()

    for col in ("nom", "image", "type", "generation", "numero"):
        if col not in df.columns:
            st.error(f"❌ Colonne `{col}` absente du CSV.")
            return pd.DataFrame()

    # Construit les lignées : starter -> évolution -> évolution suivante.
    noms = set()
    starters = df[df.get("est_starter", False) == True] if "est_starter" in df.columns else df
    for _, ligne in starters.iterrows():
        courant = ligne["nom"]
        for _ in range(3):  # starter + 2 évolutions
            if courant in set(df["nom"]):
                noms.add(courant)
            suivant = df.loc[df["nom"] == courant, "evolution"]
            if suivant.empty or pd.isna(suivant.iloc[0]):
                break
            courant = suivant.iloc[0]

    df_tournoi = df[df["nom"].isin(noms)].copy()
    if len(df_tournoi) < 2:
        st.error("❌ Moins de 2 Pokémon disponibles pour le tournoi.")
        return pd.DataFrame()
    return df_tournoi.reset_index(drop=True)


# --------------------------------------------------------------------------- #
# Logique du tournoi (état dans st.session_state)
# --------------------------------------------------------------------------- #
def initialiser_tournoi(noms: list) -> None:
    """Mélange les Pokémon et prépare le premier tour dans st.session_state."""
    noms = list(noms)
    random.shuffle(noms)
    st.session_state.tour = 1
    st.session_state.tour_stack = []      # snapshots pour l'annulation
    st.session_state.deja_exemptes = set()
    st.session_state.historique = []      # liste de dicts de duels
    st.session_state.vainqueur = None
    creer_tour(noms, set())


def creer_tour(noms: list, deja_exemptes: set) -> None:
    """Crée les duels d'un tour ; gère le Pokémon exempté si nombre impair."""
    noms = list(noms)
    random.shuffle(noms)

    exempt = None
    if len(noms) % 2 == 1:
        # Préfère un Pokémon qui n'a pas encore été exempté.
        candidats = [n for n in noms if n not in deja_exemptes]
        pool = candidats if candidats else noms
        exempt = random.choice(pool)
        noms.remove(exempt)

    duels = [(noms[i], noms[i + 1]) for i in range(0, len(noms), 2)]

    st.session_state.participants = list(noms) + ([exempt] if exempt else [])
    st.session_state.duels = duels
    st.session_state.index_duel = 0
    st.session_state.gagnants_tour = []
    st.session_state.exempt = exempt
    if exempt:
        st.session_state.deja_exemptes = set(deja_exemptes) | {exempt}
    else:
        st.session_state.deja_exemptes = set(deja_exemptes)


def enregistrer_choix(gagnant: str) -> None:
    """Enregistre le gagnant du duel courant, met à jour l'historique et
    passe au duel suivant ou au tour suivant."""
    s = st.session_state
    p1, p2 = s.duels[s.index_duel]
    perdant = p2 if gagnant == p1 else p1
    s.historique.append({
        "tour": s.tour,
        "duel": s.index_duel + 1,
        "pokemon_1": p1,
        "pokemon_2": p2,
        "gagnant": gagnant,
        "perdant": perdant,
    })
    s.gagnants_tour.append(gagnant)
    s.index_duel += 1

    if s.index_duel >= len(s.duels):
        # Fin du tour : les gagnants (+ l'exempté) passent au tour suivant.
        suivants = list(s.gagnants_tour)
        if s.exempt:
            suivants.append(s.exempt)
        if len(suivants) == 1:
            s.vainqueur = suivants[0]
        else:
            s.tour_stack.append({
                "tour": s.tour,
                "participants": list(s.participants),
                "duels": list(s.duels),
                "index_duel": len(s.duels),
                "gagnants_tour": list(s.gagnants_tour),
                "exempt": s.exempt,
                "deja_exemptes": set(s.deja_exemptes),
            })
            s.tour += 1
            creer_tour(suivants, s.deja_exemptes)
    st.rerun()


def annuler_dernier_choix() -> None:
    """Annule le dernier choix enregistré et revient au duel précédent."""
    s = st.session_state
    if not s.historique:
        st.rerun()
    s.historique.pop()
    s.vainqueur = None
    if s.index_duel > 0:
        # Le dernier choix était au sein du tour courant.
        s.index_duel -= 1
        if s.gagnants_tour:
            s.gagnants_tour.pop()
    elif s.tour_stack:
        # Le dernier choix avait fait passer au tour suivant : on restaure
        # le tour précédent, un duel en arrière (l'entrée retirée de
        # l'historique correspondait à son dernier duel).
        snap = s.tour_stack.pop()
        s.tour = snap["tour"]
        s.participants = snap["participants"]
        s.duels = snap["duels"]
        s.index_duel = snap["index_duel"] - 1
        s.gagnants_tour = snap["gagnants_tour"][:-1]
        s.exempt = snap["exempt"]
        s.deja_exemptes = snap["deja_exemptes"]
    st.rerun()


def recommencer_tournoi() -> None:
    """Nouveau tournoi avec un mélange complet."""
    initialiser_tournoi(list(st.session_state.noms_initiaux))
    st.rerun()


def nom_du_tour() -> str:
    """'Finale' pour le dernier duel, sinon 'Tour N'."""
    s = st.session_state
    if len(s.participants) == 2 and len(s.duels) == 1:
        return "Finale"
    return f"Tour {s.tour}"


# --------------------------------------------------------------------------- #
# Affichage
# --------------------------------------------------------------------------- #
def afficher_pokemon(ligne: pd.Series, cle: str) -> None:
    """Image (avec vérifications) + infos + bouton de choix d'un Pokémon."""
    nom = str(ligne["nom"])
    st.subheader(f"{nom}")
    chemin = os.path.join(IMG_DIR, str(ligne["image"]))
    image_ok = False
    if os.path.exists(chemin):
        try:
            img = Image.open(chemin)
            img.load()  # force le décodage pour détecter une image corrompue
            st.image(img, width="stretch")
            image_ok = True
        except Exception:
            image_ok = False
    if not image_ok:
        st.info(f"🃏 Image indisponible pour **{nom}** "
                f"(`{os.path.basename(chemin)}`)")
    st.markdown(
        f"- **N°** : {ligne['numero']}\n"
        f"- **Type** : {ligne['type']}\n"
        f"- **Génération** : {ligne['generation']}"
    )
    if st.button(f"❤️ Je choisis {nom}", key=f"btn_{cle}_{nom}"):
        enregistrer_choix(nom)


def page_duel() -> None:
    """Affiche le duel en cours."""
    s = st.session_state
    df = charger_pokemon()

    st.header(f"{nom_du_tour()} — Duel {s.index_duel + 1} / {len(s.duels)}")
    st.progress(len(s.historique) / TOTAL_DUELS)
    st.caption(f"Duels joués : {len(s.historique)} / {TOTAL_DUELS}")

    if s.exempt:
        st.info(f"🌟 **{s.exempt}** est qualifié d'office ce tour-ci !")

    p1, p2 = s.duels[s.index_duel]
    l1 = df.loc[df["nom"] == p1].iloc[0]
    l2 = df.loc[df["nom"] == p2].iloc[0]
    cle = f"t{s.tour}d{s.index_duel}"
    c1, c2 = st.columns(2)
    with c1:
        afficher_pokemon(l1, f"{cle}a")
    with c2:
        afficher_pokemon(l2, f"{cle}b")

    b1, b2 = st.columns(2)
    with b1:
        if st.button("↩️ Annuler le dernier choix", key="btn_annuler",
                     disabled=not s.historique):
            annuler_dernier_choix()
    with b2:
        if st.button("🔄 Recommencer le tournoi", key="btn_recommencer"):
            recommencer_tournoi()


def construire_podium() -> dict:
    """Déduit champion, finaliste et demi-finalistes de l'historique."""
    s = st.session_state
    dernier = s.historique[-1]
    finaliste = dernier["perdant"]
    tour_demi = dernier["tour"] - 1
    demis = [h["perdant"] for h in s.historique if h["tour"] == tour_demi]
    return {
        "champion": s.vainqueur,
        "finaliste": finaliste,
        "demi_finalistes": demis,
    }


def page_resultat() -> None:
    """Écran final : champion, podium, historique, téléchargement JSON."""
    s = st.session_state
    df = charger_pokemon()
    st.balloons()

    st.header(f"🏆 Le Pokémon préféré : {s.vainqueur} !")
    ligne = df.loc[df["nom"] == s.vainqueur].iloc[0]
    c1, c2 = st.columns([1, 2])
    with c1:
        chemin = os.path.join(IMG_DIR, str(ligne["image"]))
        if os.path.exists(chemin):
            try:
                img = Image.open(chemin)
                img.load()
                st.image(img, width=400)
            except Exception:
                st.info(f"🃏 Image indisponible pour **{s.vainqueur}**")
        else:
            st.info(f"🃏 Image indisponible pour **{s.vainqueur}**")
    with c2:
        st.markdown(
            f"# {s.vainqueur}\n"
            f"- **N°** : {ligne['numero']}\n"
            f"- **Type** : {ligne['type']}\n"
            f"- **Génération** : {ligne['generation']}"
        )

    podium = construire_podium()
    st.subheader("🥇 Podium")
    st.markdown(
        f"🥇 **Champion** : {podium['champion']}\n\n"
        f"🥈 **Finaliste** : {podium['finaliste']}\n\n"
        f"🥉 **Demi-finalistes** : {', '.join(podium['demi_finalistes'])}"
    )

    with st.expander("📜 Historique des duels"):
        df_hist = pd.DataFrame(s.historique)[
            ["tour", "duel", "pokemon_1", "pokemon_2", "gagnant"]
        ].rename(columns={
            "tour": "Tour", "duel": "Duel", "pokemon_1": "Pokémon 1",
            "pokemon_2": "Pokémon 2", "gagnant": "Gagnant",
        })
        st.dataframe(df_hist, hide_index=True, width="stretch")

    resultat = {
        "champion": podium["champion"],
        "podium": podium,
        "duels_joues": len(s.historique),
        "historique": s.historique,
    }
    try:
        os.makedirs(RESULT_DIR, exist_ok=True)
        with open(RESULT_JSON, "w", encoding="utf-8") as f:
            json.dump(resultat, f, ensure_ascii=False, indent=2)
        st.success(f"💾 Résultat sauvegardé dans `{RESULT_JSON}`")
    except OSError as e:
        st.warning(f"⚠️ Impossible de sauvegarder le fichier JSON : {e}")

    st.download_button(
        "📥 Télécharger le résultat (JSON)",
        data=json.dumps(resultat, ensure_ascii=False, indent=2),
        file_name="resultat_tournoi.json",
        mime="application/json",
    )

    if st.button("🔁 Rejouer", key="btn_rejouer"):
        recommencer_tournoi()


# --------------------------------------------------------------------------- #
# Point d'entrée
# --------------------------------------------------------------------------- #
def main() -> None:
    st.set_page_config(
        page_title="Pokédex - Le Tournoi du Pokémon Préféré",
        layout="wide",
    )
    st.title("🏆 Pokédex — Le Tournoi du Pokémon Préféré")
    st.sidebar.markdown(f"💻 [Voir le projet sur GitHub]({GITHUB_URL})")

    df = charger_pokemon()
    if df.empty or len(df) < 2:
        st.error("❌ Impossible de lancer le tournoi : moins de 2 Pokémon "
                 "disponibles. Vérifie `data/pokemon_df.csv`.")
        st.stop()

    if "noms_initiaux" not in st.session_state:
        st.session_state.noms_initiaux = df["nom"].tolist()
        initialiser_tournoi(st.session_state.noms_initiaux)

    s = st.session_state
    if s.vainqueur:
        restants = 1
    else:
        restants = (len(s.gagnants_tour)
                    + 2 * (len(s.duels) - s.index_duel)
                    + (1 if s.exempt else 0))
    st.sidebar.metric("⚔️ Pokémon restants", restants)
    st.sidebar.metric("📊 Duels joués", f"{len(s.historique)} / {TOTAL_DUELS}")

    if s.vainqueur:
        page_resultat()
    else:
        page_duel()


if __name__ == "__main__":
    main()
