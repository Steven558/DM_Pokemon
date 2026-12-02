# Création système agentique : Pokédex (starters et premières évolutions)

Scraper les starters (9 premiers Pokémon de chaque génération, donc les starters et leurs deux évolutions soit 81 pokémons.) depuis https://pokemondb.net/pokedex/all, puis les étudier avec cinqs agents successifs : scraping, DataFrame, visualisation, site Streamlit et tournoi avec Streamlit. Le système démarre de zéro : aucun script n'existe au départ, chaque agent écrit le sien.
 Chaque agent écrit un script python dans 'src/'. L'agent `csv` s'appuie sur les données de `scrappeur`, `visualisation` sur le CSV de `csv`, `site` et `tournoi` sur les trois scripts précédents.

## Règles

- Python : `uv run python src/…`. Jamais `pip`.
- Démarrage à zéro : 'src/' est vide au lancement du système. Chaque agent écrit son script, dans un seul fichier autonome (aucun import d'un autre script du projet) et ne lit aucun script des autres agents.
- Ne jamais écraser un fichier qui existait avant le début de l'agent : si le fichier à créer existe déjà, l'agent s'arrête et le signale (pas de suffixe `_v2`, qui casserait les commandes autorisées). Pendant ses 3 essais, un agent peut corriger son propre fichier avec `edit`.
- Ne pas modifier les scripts écrits par les autres agents.
- Bibliothèques : n'utiliser que celles déjà installées dans le projet `uv`.
- Chaque agent vérifie au début que les fichiers dont il dépend existent ; sinon il s'arrête et le signale.
- Respect du site source : 2 secondes entre deux requêtes, User-Agent personnalisé, timeout de 10 secondes, `robots.txt` respecté.

## Contraintes techniques

- Taille : chaque script fait 300 lignes au maximum (400 pour `app.py` uniquement).
- Réutilisabilité : chaque script se lance en ligne de commande avec des paramètres clairs (`--dossier-sortie`, `--entree`, `--sortie`) et peut aussi être importé comme module.
- Robustesse : chaque script vérifie les chemins et les données manquantes, et affiche une erreur claire.
- Graphiques : PNG, **300 DPI**, `figsize=(14, 10)` au minimum pour une bonne lisibilité (agrandi si besoin), valeurs annotées, starters en rouge et évolutions en bleu. Bordures noires pour les carrés de couleurs dans `couleurs_pokemon.png`.
- Performance: les graphiques se génèrent en moins de 10 secondes ; l'interface reste fluide avec 81 Pokémon.
- Timeouts du site: 5 minutes pour le scraping, 1 minute pour les autres scripts.
- Éviter les erreurs courantes*:
  - Ne jamais utiliser `use_column_width` dans Streamlit (déprécié). Utiliser `width='stretch'`, `width='content'`, ou une valeur entière en pixels.
  - Toujours vérifier l'intégrité des images avec `try/except` autour de `Image.open()` et `plt.imread()`.


## Rôles

### Agent `scrappeur`
- **Mission** : Scraper les starters et leur première évolution uniquement (pas d'évolutions finales, pas de Mega évolutions).
- **Exigences** :
  - Récupérer : nom, numéro, types, génération, taille (m), poids (kg), texte, image, évolution.
  - Sauvegarder chaque page HTML et chaque image PNG dans le dossier de sortie.
  - Si une page ne répond pas 200, passer au Pokémon suivant.

### Agent `csv`
- **Mission** : Transformer le JSON scrapé en DataFrame pandas et l'enregistrer en CSV.
- **Exigences** :
  - Remplacer les `evolution` manquantes par `None` et supprimer les lignes sans `nom` ou sans `type`.
  - Extraire les 3 couleurs dominantes de chaque image (`PIL`, `numpy`).
  - Ajouter `couleur_moyenne`, `taille_cm` et `poids_grammes`.

### Agent `visualisation`
- **Mission** : Générer 5 graphiques comparant les starters et leurs premières évolutions : régression de la taille selon le poids, poids des starters selon leurs types, trois plus grands et trois plus gros Pokémon, répartition des types, couleurs de chaque lignée, fiche des 3 couleurs principales de chaque Pokémon.
- **Exigences** :
  - Une fonction par graphique, plus `generer_tous_graphiques(df, dossier_sortie)`.
  - Reconstituer les lignées (starter → première évolution) à partir de la colonne `evolution`.
  - Lire `couleurs` avec `ast.literal_eval` (le CSV la stocke en texte).
  - Éclater les types doubles (`Grass/Poison` → `Grass`, `Poison`) avant de compter les types.
  - Paramètres `--dpi` et `--figsize`.

### Agent `site`
- **Mission** : Créer une interface **Streamlit** qui lance les trois étapes précédentes et permet d'explorer les données.
- **Exigences** :
  - Quatres onglets : Scrapping, Visualisations, Explorer, Comparaison.
  - Les scripts sont lancés avec `subprocess` et leurs logs sont affichés dans l'interface.
  - Vérifier que les images existent avant de les afficher.

## agent `tournoi`
- **Mission** : Créer une interface **Streamlit** qui lance un tournoi pour
découvrir le pokémon préféré de l'utilisateur.
- **Exigences** :
  - Ce tournoi se déroule en plusieurs tours et qu'il n'y a pas d'erreur
  fatale. 
  - Les scripts sont lancés avec `subprocess` et leurs logs sont affichés dans l'interface.
  - Vérifier que les images existent avant de les afficher.

## Ordre d'exécution

1. L'agent `scrappeur` se lance en premier.
2. L'agent `csv` se lance dès que `scrappeur` a terminé.
3. L'agent `visualisation` se lance dès que `csv` a terminé.
4. L'agent `site` se lance dès que `visualisation` a terminé.
5. L'agent `tournoi` se lance en dernier, une fois que tous les autres
agents ont terminé. 

## Repères

- Les scripts écrits par les agents dans `src/`
- Les données scrapées (JSON, HTML, PNG) dans `data/pokemon/`
- Le DataFrame final dans `data/pokemon_df.csv`
- Les graphiques dans `data/visualisations/`

## Fichiers générés par chaque agent

| Agent | Script Python | Résultats |
|-------|---------------|-----------|
| `scrappeur` | `src/scrap_starters.py` | `data/pokemon/starters_metadata.json` + `*.html` et `*.png` dans `data/pokemon/` |
| `csv` | `src/create_dataframe.py` | `data/pokemon_df.csv` |
| `visualisation` | `src/visualise_pokemon.py` | 6 PNG dans `data/visualisations/` |
| `site` | `src/app.py` | Aucun (interface Streamlit) |
| `tournoi` | `src/tournoi.py` | Aucun (interface Streamlit) |


## Formats d'échange (colonnes minimales)

- `starters_metadata.json` : liste de `numero`, `nom`, `type`, `generation`, `taille_m`, `poids_kg`, `image`, `texte`, `est_starter`, `evolution`.
- `pokemon_df.csv` : les mêmes colonnes, plus `couleurs` (3 RGB), `couleur_moyenne` (RGB), `taille_cm`, `poids_grammes`.
- Graphiques : `regression_taille_poids.png`, `poids_starters_types.png`, `top3_taille_poids.png`, `types.png`, `couleurs_pokemon.png`.
