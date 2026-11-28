---
name: streamlit
description: A charger lorsque l'agent a besoin d'utiliser la librairie streamlit pour créer des interfaces web
---

Seules les fonctions streamlit ci-dessous sont autorisées. 

| Fonction | Explication | Exemple | Idée de skill |
|:--|:--|:--|:--|
| `st.set_page_config(page_title=, layout=)` | Titre de l'onglet et mise en page ; à appeler **en premier** | `st.set_page_config(page_title="Pokédex", layout="wide")` | Configuration de l'application |
| `st.title` / `st.header` / `st.subheader` / `st.caption` | Titres et texte secondaire | `st.title("Pokédex")` | Structurer la page |
| `st.markdown(texte)` / `st.write(objet)` | Texte Markdown / affichage de presque tout (texte, DataFrame, figure) | `st.write(df.shape)` | Afficher un résultat intermédiaire |
| `st.text_input(label, value=)` | Champ de texte, renvoie la chaîne saisie | `url = st.text_input("Adresse du site")` | Prendre l'adresse à scraper en entrée |
| `st.number_input(label, min_value=, max_value=, value=)` | Champ numérique | `n = st.number_input("Nombre de Pokémon", 1, 1025, 60)` | Régler `n` de `choisir` |
| `st.selectbox(label, options)` / `st.multiselect(...)` | Choix d'une valeur / de plusieurs valeurs dans une liste | `type_ = st.selectbox("Type", ["Water", "Fire"])` | Choisir le type pour `graphe_palettes` |
| `st.slider(label, min, max, value)` | Curseur | `ecart = st.slider("Écart", 0, 200, 60)` | Régler `ecart` et `fond` de `couleurs_principales` |
| `st.checkbox(label)` / `st.toggle(label)` | Case à cocher / interrupteur, renvoie `True` ou `False` | `if st.checkbox("Afficher le texte"): ...` | Options d'affichage |
| `st.button(label)` | Bouton, renvoie `True` au clic | `if st.button("Lancer le scraping"): ...` | Déclencher un script intermédiaire |
| `st.form(clé)` + `st.form_submit_button(label)` | Regroupe plusieurs champs, envoyés d'un seul coup | `with st.form("f"): ...` | Éviter de relancer le script à chaque réglage |
| `st.file_uploader(label, type=[...])` | Envoi d'un fichier par l'utilisateur | `f = st.file_uploader("CSV", type=["csv"])` | Charger un `pokemon.csv` existant |
| `st.download_button(label, data, file_name, mime)` | Télécharger un résultat | `st.download_button("CSV", df.to_csv(index=False), "pokemon.csv", "text/csv")` | Sauvegarde dans un format contraint |
| `st.dataframe(df)` | Tableau interactif (tri, recherche) | `st.dataframe(df)` | Afficher le DataFrame du DM |
| `st.data_editor(df)` | Tableau modifiable par l'utilisateur ; renvoie le DataFrame édité | `df2 = st.data_editor(df)` | Corriger des données avant de sauvegarder |
| `st.metric(label, value, delta=)` | Indicateur chiffré | `st.metric("Pokémon scrapés", len(df))` | Tableau de bord de synthèse |
| `st.pyplot(fig)` | Affiche une figure matplotlib | `st.pyplot(graphe_types(df))` | Réutiliser les fonctions des exercices 14 à 17, qui renvoient `fig` |
| `st.image(image, caption=)` | Affiche une image (chemin, objet PIL, tableau) | `st.image(Image.open(chemin), caption=nom)` | Montrer l'illustration d'un Pokémon |
| `st.line_chart` / `st.bar_chart(df)` | Graphiques rapides, sans matplotlib | `st.bar_chart(df["type"].value_counts())` | Visualisation simple et interactive |
| `st.columns(n)` | Colonnes côte à côte ; chaque colonne s'utilise avec `with` | `c1, c2 = st.columns(2)` | Image à gauche, informations à droite |
| `st.tabs([...])` | Onglets | `t1, t2 = st.tabs(["Données", "Graphiques"])` | Séparer scraping, données et visualisations |
| `st.sidebar` | Barre latérale | `st.sidebar.slider("Écart", 0, 200, 60)` | Regrouper les réglages |
| `st.expander(titre)` | Bloc repliable | `with st.expander("Texte"): st.write(texte)` | Cacher les détails techniques |
| `st.spinner(texte)` | Message d'attente pendant un bloc long | `with st.spinner("Scraping..."): df = construire_df(adresses)` | Opérations lentes |
| `st.progress(valeur)` | Barre de progression (0 à 1) | `barre = st.progress(0); barre.progress(i / n)` | Suivre le scraping page par page |
| `st.success` / `st.info` / `st.warning` / `st.error` | Messages colorés | `st.error("Page introuvable")` | Retour d'erreur lisible pour l'utilisateur |
| `st.session_state` | Mémoire qui persiste entre deux interactions | `st.session_state["df"] = df` | Conserver le DataFrame scrapé |
| `st.cache_data` | Décorateur : mémorise le résultat d'une fonction selon ses arguments | `@st.cache_data` au-dessus de `def charger(url): ...` | Ne pas rescraper à chaque clic |
| `st.cache_resource` | Décorateur pour les objets à partager (modèle, connexion) | `@st.cache_resource` | Charger une seule fois une ressource lourde |
| `st.secrets["NOM"]` | Lit les secrets du fichier `.streamlit/secrets.toml` | `st.secrets["API_KEY"]` | Garder les clés hors du code et du dépôt Git |
| `st.stop()` | Arrête l'exécution du script à cet endroit | `if not url: st.stop()` | Attendre que l'utilisateur ait rempli un champ |
| `st.rerun()` | Relance le script depuis le début | `st.rerun()` | Rafraîchir après une action |
| `st.chat_input(texte)` / `st.chat_message("assistant")` | Zone de saisie et bulle de conversation | `if q := st.chat_input("Question ?"): ...` | Interface de dialogue avec un agent |
