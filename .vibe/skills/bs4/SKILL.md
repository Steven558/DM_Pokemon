---
name: bs4
description: A charger lorsque l'agent a besoin d'utiliser la librairie BeautifulSoup pour lire le HTML
---

Seules les fonctions et méthodes bs4 ci-dessous sont autorisées. 

| Fonction / méthode | Explication | Exemple | Idée de skill |
|:--|:--|:--|:--|
| `BeautifulSoup(html, "html.parser")` | Transforme le texte HTML en objet interrogeable | `soup = BeautifulSoup(html, "html.parser")` | Première étape de tout scraping |
| `soup.find(balise, class_=)` | **Première** balise correspondante, ou `None` | `soup.find("table", class_="vitals-table")` | Isoler un bloc de la page |
| `soup.find_all(balise, recursive=, limit=)` | **Toutes** les balises, dans une liste | `soup.find("main").find_all("p", recursive=False)` | Extraire une liste d'éléments |
| `soup.select("sélecteur CSS")` / `select_one` | Cherche avec un sélecteur CSS, plus concis | `soup.select("table.vitals-table tr")` | Cibler des éléments imbriqués en une ligne |
| `tag.get("attr")` / `tag["attr"]` | Valeur d'un attribut (`src`, `href`...) | `a.get("href")` | Récupérer des liens et des images |
| `tag.get_text(separator=" ", strip=True)` | Texte de la balise ; `separator` garde des espaces corrects entre les sous-balises | `p.get_text(" ", strip=True)` | Extraire un texte propre |
| `tag.find_next_sibling(...)` / `find_parent(...)` | Se déplace vers la balise voisine suivante / parente | `th.find_next_sibling("td")` | Lire un tableau libellé puis valeur |
| `tag.decompose()` | Supprime une balise de l'arbre | `for s in soup.find_all("script"): s.decompose()` | Retirer scripts et publicités avant l'extraction |
| `soup.prettify()` | HTML indenté lisible | `print(soup.prettify()[:500])` | Déboguer la structure d'une page |
