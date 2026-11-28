---
name: requests
description: A charger lorsque l'agent à besoin d'utiliser la librairie requests
---

Seules les fonctions requests ci-dessous sont autorisées. 

| Fonction / attribut | Explication | Exemple | Idée de skill |
|:--|:--|:--|:--|
| `requests.get(url, headers=, params=, timeout=)` | Requête GET. `params` ajoute la chaîne de requête (`?q=...`), `timeout` évite d'attendre indéfiniment | `requests.get(url, params={"q": "pikachu"}, timeout=10)` | Récupérer une page ou un résultat de recherche |
| `requests.post(url, json=)` | Envoie des données à une API, au format JSON | `requests.post(url, json={"nom": "x"}, timeout=10)` | Appeler une API qui demande un envoi |
| `r.status_code` | Code de réponse (200 = succès, 404 = introuvable, 403 = refusé) | `if r.status_code != 200: ...` | Contrôler qu'une requête a réussi |
| `r.raise_for_status()` | Lève une exception si le code est une erreur (4xx, 5xx) | `try: ... except requests.RequestException: ...` | Gestion d'erreurs propre dans tous les scripts |
| `r.text` / `r.content` | Contenu en texte / en octets (images, PDF) | `open("a.png", "wb").write(r.content)` | Télécharger des fichiers |
| `r.json()` | Convertit une réponse JSON en dictionnaire ou en liste | `r.json()["results"]` | Lire une API plutôt que scraper du HTML |
| `r.headers` | En-têtes de la réponse (type de contenu, taille...) | `r.headers["Content-Type"]` | Vérifier qu'on reçoit bien du HTML ou une image |
| `requests.Session()` | Réutilise connexion et en-têtes pour plusieurs requêtes | `s = requests.Session(); s.headers.update({"User-Agent": "..."})` | Scraper de nombreuses pages du même site |
| `stream=True` + `r.iter_content(taille)` | Télécharge par morceaux, sans tout charger en mémoire | `for morceau in r.iter_content(8192): f.write(morceau)` | Télécharger de gros fichiers |

