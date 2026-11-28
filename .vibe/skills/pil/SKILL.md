---
name: pil
description: A charger lorsque l'agent a besoin d'utiliser la librairie Pillow pour manipuler des images
---

Seules les fonctions et méthodes PIL ci-dessous sont autorisées. 

| Fonction / méthode | Explication | Exemple | Idée de skill |
|:--|:--|:--|:--|
| `Image.open(chemin ou flux)` | Ouvre une image depuis un fichier ou un flux | `Image.open(r.raw)` | Charger une image téléchargée |
| `im.size` / `im.mode` | Dimensions `(largeur, hauteur)` / mode (`RGB`, `P`, `L`...) | `im.size` | Contrôler les images reçues |
| `im.convert("RGB")` | Change le mode (RGB, niveaux de gris `L`, transparence `RGBA`) | `im.convert("L")` | Normaliser avant un traitement |
| `im.resize((l, h))` | Renvoie une image à la taille exacte demandée | `im.resize((200, 200))` | Uniformiser les tailles |
| `im.thumbnail((l, h))` | Réduit **sur place**, en gardant les proportions | `im.thumbnail((100, 100))` | Accélérer un calcul sur de grandes images |
| `im.crop((gauche, haut, droite, bas))` | Découpe un rectangle | `im.crop((0, 0, 100, 100))` | Isoler une zone |
| `im.save(chemin)` | Enregistre ; le format dépend de l'extension | `im.save("a.png")` | Sauvegarder les résultats |
| `im.quantize(colors=n)` | Réduit à `n` couleurs au plus (palette) | `im.quantize(colors=16)` | Simplifier avant de compter les couleurs |
| `im.getcolors(maxcolors=)` | Liste de couples `(nombre de pixels, couleur)` ; renvoie `None` si plus de `maxcolors` (256 par défaut) | `im.getcolors()` | Calculer une palette dominante |
| `im.getpixel((x, y))` | Couleur d'un pixel | `im.getpixel((10, 10))` | Échantillonner une couleur |
| `Image.new("RGB", (l, h), couleur)` | Crée une image unie | `Image.new("RGB", (50, 50), (255, 0, 0))` | Fabriquer des pastilles de palette |
| `im.paste(autre, (x, y))` | Colle une image sur une autre | `fond.paste(pastille, (0, 0))` | Assembler une planche de couleurs |
