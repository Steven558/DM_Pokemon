# Les starters dans pokémon

Le but de ce système agentique est de faire tourner 5 sous-agents, pour créer deux sites complets autour des pokémons, plus particulièrement des starters et leurs évolutions. Le premier site produit permet d'afficher des graphiques, la liste des pokémons ainsi que leur photo, et enfin un comparateur de taille et de poids.Le second site produit permet à l'utilisateur de découvrir son pokémon préféré. 

# Les agents

Chaque agent écrit son propre script python dans src/. 

Agent scrappeur
L'agent scrappeur est le premier à être appelé. Il récupère tous les starters, à partir d'un script python (src/scrap_starters.py). Il doit utiliser BeautifulSoup et requests en priorité pour écrire le script. Il récupère les 9 premiers pokémon de chaque génération (starters + les deux évolutions.) Il est créé pour avoir un sous-agent qui se concentre sur le scrapping, qui est une tâche énergivore. De plus, la création d'un sous-agent qui ne fait que scrapper me permet de pouvoir vérifier plus facilement si le scrapping est réussi, et contient bien tout ce que j'ai demandé.

Agent csv
Puis, j'ai décidé de créer un agent csv.toml. Cet agent crée un script (src/create_dataframe.py) qui récupère les données des fichiers json produits par l'agent scrappeur, et crée un DataFrame avec la librairie pandas. Il récupère aussi les couleurs des pokémons, en réutilisant les fonctions vues dans les anciens exercices, mais surtout dans le DM. Cet agent se concentre sur cette seule mission, pour avoir un DataFrame complet et me permettre d'avoir le contrôle sur la création du DataFrame. Si l'agent scrappeur ou l'agent csv ne produit pas les résultats convenus, la décomposition me permet plus facilement d'arrêter le système pour modifier ou reprendre. Décomposer ainsi les étapes me permet d'arrêter le système dès que les résultats ne me conviennent pas, sans avoir à devoir tout recommencer. Si le scrapping est réussi, je n'ai qu'à relancer l'agent csv.toml pour le DataFrame au cas où.

Agent visualisation
L'agent visualisation lit le CSV produit par l'agent csv et génère les graphiques dans data/visualisations/ à partir d'un script (src/visualise_pokemon.py) : régression de la taille selon le poids, poids des starters selon leurs types, trois plus grands et trois plus gros pokémons, répartition des types, couleurs des pokémons. Il est séparé de l'agent csv parce que les graphiques demandent beaucoup d'itérations (lisibilité, couleurs, annotations) : je peux les refaire autant de fois que nécessaire sans refaire le scrapping ni le DataFrame.

Agent site
L'agent site est appelé après l'agent visualisation. Il crée l'interface Streamlit (src/app.py), qui lance les trois étapes précédentes, et  permet d'explorer les données dans quatres onglets : Scrapping, Visualisations, Explorer, Comparaison. C'est lui qui fait l'interfaçage : le site ne contient aucune logique de scrapping ou de calcul, il ne fait que piloter les scripts écrits par les autres agents. Les données sont sauvegardées dans des formats contraints (JSON pour le scrapping, CSV pour le DataFrame, PNG pour les graphiques).

Agent tournoi
L'Agent tournoi est appelé en dernier. IL crée une interface Streamlit (src/tournoi.py) qui récupère les fichiers PNG. Ce script ne contient aucune logique de scrapping ou de calcul, il ne fait que produire une inferface Streamlit. Un tournoi est crée où les 81 pokémons s'affrontent pour pour découvrir le grand gagnant (et le pokémon préféré de l'utilisateur.) Ce tournoi peut être refait, puisque les résultats sont gardé entre chaque partie, pour une réutilisabilité complète.



Chaque agent vérifie au début que les fichiers dont il dépend existent, sinon il s'arrête et le signale. Le dossier src/ est vide au lancement du système : les scripts présents dans le dépôt ont été écrits par les agents. Pour relancer le système à zéro, il faut vider src/.

Les skills
Les skills donnent aux agents la documentation et les exemples dont ils ont besoin, sans qu'ils aient à tout deviner. Ils sont dans .vibe/skills/.

Skill	
python	est utilisé par tous => Rappelle les bases vues en cours (structures, fichiers, regex, pandas) ; le dossier reference/ contient les notebooks du cours et le DM, dont les fonctions sont réutilisées
requests	scrappeur	Requêtes HTTP : timeout, User-Agent, vérification du code 200
bs4	=> extraction des champs dans le HTML (nom, types, taille, poids, texte, image)
pandas-tuto	=> Construction et nettoyage du DataFrame et export en CSV
numpy => Calculs sur les pixels pour les couleurs
pil	=> Ouverture des images et  extraction des couleurs dominantes
matplotlib	=> Création des graphiques en PNG
seaborn	=> Graphiques statistiques 
streamlit => Création de l'interface (onglets, affichage des images, des logs et des graphiques)


# Structure du projet Pokédex

```
dmpython/
├── README.md
├── dm
├── uv.lock
├── pyproject.toml
├── AGENTS.md
├── .vibe/
│   ├── agents/
│   │   ├── csv.toml
│   │   ├── scrappeur.toml
│   │   ├── site.toml
│   │   └── visualisation.toml
│   └── skills/
│       ├── bs4/
│       │   └── SKILL.md
│       ├── matplotlib/
│       │   └── SKILL.md
│       ├── numpy/
│       │   └── SKILL.md
│       ├── pandas-tuto/
│       │   └── SKILL.md
│       ├── pil/
│       │   └── SKILL.md
│       ├── python/
│       │   ├── SKILL.md
│       │   └── reference/
│       │       ├── 1_structures_methodes_fichiers.ipynb
│       │       ├── 2_regex.ipynb
│       │       ├── 3_pandas_corpus.ipynb
│       │       ├── 4_pandas_exercices_HYE_corrige2.ipynb
│       │       ├── applicorrige.py
│       │       ├── apply.py
│       │       ├── cours_5-matplotlib_seaborn.ipynb
│       │       ├── courspanda.ipynb
│       │       ├── dm_python_s1.ipynb
│       │       ├── seance_5.ipynb
│       │       ├── tutorat1.ipynb
│       │       └── web.ipynb
│       ├── requests/
│       │   └── SKILL.md
│       ├── seaborn/
│       │   └── SKILL.md
│       └── streamlit/
│           └── SKILL.md
├── data/
│   ├── pokemon/
│   │   ├── starters_metadata.json
│   │   ├── pokemon_df.csv
│   │   └── [81 fichiers HTML/PNG des Pokémon starters et leurs évolutions]
│   |── visualisations/
│   |    ├── couleurs_pokemon.png
│   |    ├── poids_starters_types.png
│   |    ├── regression_taille_poids.png
│   |    ├── top3_taille_poids.png
│   |    └── types.png
|   |
|   └── tournoi/
|        └── résultats.json
|
├── pokemon/  [fichiers HTML/PNG des pokémons de dm_python_s1.ipynb]
└── src/
    ├── app.py
    ├── create_dataframe.py
    ├── scrap_starters.py
    ├── visualise_pokemon.py
    ├── tournoi.py
    └── dmpython/
        └── __init__.py
```

PS: il est vrai que le DM portait déjà sur Pokémon, mais réutiliser le même thème pour le système agentique me permet de créer autour d'une de mes passions. En parlant de cela, quel est votre premier Starter mais surtout le meilleur starter (coeur sur Torterra de mon côté et Tortank.) Pour le savoir, src/tournoi.py, vous aidera à faire votre choix.  
Je compte aussi essayé de modifier les scripts pour faire l'étude sur les légendaires et les fabuleux. (parce que Shaymin est le meilleur pokémon. )
