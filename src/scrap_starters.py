#!/usr/bin/env python3
"""
Script pour scraper les 81 Pokémon (3 starters par génération + leurs deux premières évolutions)
depuis pokemondb.net/pokedex/all.
"""

import argparse
import json
import os
import re
import time
from io import BytesIO

import requests
from bs4 import BeautifulSoup
from PIL import Image


BASE_URL = "https://pokemondb.net"
POKEDEX_URL = f"{BASE_URL}/pokedex/all"
USER_AGENT = "PokeScraper/1.0"
TIMEOUT = 10
REQUEST_DELAY = 2


def get_soup(url: str) -> BeautifulSoup | None:
    """Récupère le contenu HTML d'une URL et retourne un objet BeautifulSoup."""
    headers = {"User-Agent": USER_AGENT}
    try:
        response = requests.get(url, headers=headers, timeout=TIMEOUT)
        if response.status_code == 200:
            return BeautifulSoup(response.text, "html.parser")
        else:
            print(f"Erreur {response.status_code} pour {url}")
            return None
    except (requests.RequestException, requests.Timeout) as e:
        print(f"Erreur lors de la requête pour {url}: {e}")
        return None


def liste_starters() -> list[str]:
    """
    Récupère les 27 starters (3 par génération) et leurs deux premières évolutions.
    Retourne une liste d'URLs uniques des 81 Pokémon.
    """
    # Liste complète des starters et de leurs deux premières évolutions
    # Format: (nom_starter, [nom_evolution1, nom_evolution2])
    starter_evolutions = {
        # Génération 1
        "bulbasaur": ["ivysaur", "venusaur"],
        "charmander": ["charmeleon", "charizard"],
        "squirtle": ["wartortle", "blastoise"],
        
        # Génération 2
        "chikorita": ["bayleef", "meganium"],
        "cyndaquil": ["quilava", "typhlosion"],
        "totodile": ["croconaw", "feraligatr"],
        
        # Génération 3
        "treecko": ["grovyle", "sceptile"],
        "torchic": ["combusken", "blaziken"],
        "mudkip": ["marshtomp", "swampert"],
        
        # Génération 4
        "turtwig": ["grotle", "torterra"],
        "chimchar": ["monferno", "infernape"],
        "piplup": ["prinplup", "empoleon"],
        
        # Génération 5
        "snivy": ["servine", "serperior"],
        "tepig": ["pignite", "emboar"],
        "oshawott": ["dewott", "samurott"],
        
        # Génération 6
        "chespin": ["quilladin", "chesnaught"],
        "fennekin": ["braixen", "delphox"],
        "froakie": ["frogadier", "greninja"],
        
        # Génération 7
        "rowlet": ["dartrix", "decidueye"],
        "litten": ["torracat", "incineroar"],
        "popplio": ["brionne", "primarina"],
        
        # Génération 8
        "grookey": ["thwackey", "rillaboom"],
        "scorbunny": ["raboot", "cinderace"],
        "sobble": ["drizzile", "inteleon"],
        
        # Génération 9
        "sprigatito": ["floragato", "meowscarada"],
        "fuecoco": ["crocalor", "skeledirge"],
        "quaxly": ["quaxwell", "quaquaval"],
    }
    
    # Construire les URLs
    all_urls = []
    for starter, evolutions in starter_evolutions.items():
        all_urls.append(f"{BASE_URL}/pokedex/{starter}")
        for evolution in evolutions:
            all_urls.append(f"{BASE_URL}/pokedex/{evolution}")
    
    # Supprimer les doublons (au cas où)
    all_urls = list(set(all_urls))
    
    return all_urls


def get_starter_list() -> list[str]:
    """
    Retourne la liste des noms des starters (3 par génération).
    """
    return [
        # Génération 1
        "bulbasaur", "charmander", "squirtle",
        # Génération 2
        "chikorita", "cyndaquil", "totodile",
        # Génération 3
        "treecko", "torchic", "mudkip",
        # Génération 4
        "turtwig", "chimchar", "piplup",
        # Génération 5
        "snivy", "tepig", "oshawott",
        # Génération 6
        "chespin", "fennekin", "froakie",
        # Génération 7
        "rowlet", "litten", "popplio",
        # Génération 8
        "grookey", "scorbunny", "sobble",
        # Génération 9
        "sprigatito", "fuecoco", "quaxly",
    ]


def scraper_pokemon(url: str, dossier_sortie: str) -> dict | None:
    """
    Scrape les données d'un Pokémon depuis son URL.
    Retourne un dictionnaire avec les métadonnées ou None si échec.
    """
    soup = get_soup(url)
    if not soup:
        return None
    
    # Extraire le nom depuis le <h1>
    h1 = soup.find("h1")
    nom = h1.get_text(strip=True) if h1 else None
    
    # Extraire le numéro depuis la table vitals-table ou le titre
    numero = None
    vitals_table = soup.find("table", {"class": "vitals-table"})
    if vitals_table:
        for row in vitals_table.find_all("tr"):
            th = row.find("th")
            if th:
                th_text = th.get_text(strip=True)
                if "National №" in th_text or "Pokédex" in th_text or "No." in th_text or "#" in th_text:
                    td = row.find("td")
                    if td:
                        # Extraire le numéro (ex: "#001")
                        numero_text = td.get_text(strip=True)
                        numero_match = re.search(r"#(\d+)", numero_text)
                        if numero_match:
                            numero = int(numero_match.group(1))
    
    # Si le numéro n'est pas trouvé dans la table, essayer depuis le titre ou le text
    if numero is None and h1:
        title_text = h1.get_text(strip=True)
        numero_match = re.search(r"#(\d+)", title_text)
        if numero_match:
            numero = int(numero_match.group(1))
    
    # Dernière tentative : chercher dans tout le texte de la page
    if numero is None:
        full_text = soup.get_text()
        numero_match = re.search(r"#(\d{1,4})\s*(?:\n|\r|\s)*" + re.escape(nom) if nom else r"#(\d{1,4})", full_text, re.IGNORECASE)
        if numero_match:
            numero = int(numero_match.group(1))
    
    # Extraire les types
    types = []
    if vitals_table:
        for row in vitals_table.find_all("tr"):
            th = row.find("th")
            if th and "Type" in th.get_text(strip=True):
                td = row.find("td")
                if td:
                    type_links = td.find_all("a")
                    for link in type_links:
                        types.append(link.get_text(strip=True))
    
    type_str = "/".join(types) if types else None
    
    # Extraire la génération avec regex
    generation = None
    text = soup.get_text()
    gen_match = re.search(r"introduced in Generation (\d+)", text)
    if gen_match:
        generation = int(gen_match.group(1))
    
    # Extraire la taille en mètres
    taille_m = None
    if vitals_table:
        for row in vitals_table.find_all("tr"):
            th = row.find("th")
            if th and "Height" in th.get_text(strip=True):
                td = row.find("td")
                if td:
                    height_text = td.get_text(strip=True)
                    # Extraire le premier float (ex: "0.7 m")
                    height_match = re.search(r"([\d.]+)\s*m", height_text)
                    if height_match:
                        taille_m = float(height_match.group(1))
    
    # Extraire le poids en kg
    poids_kg = None
    if vitals_table:
        for row in vitals_table.find_all("tr"):
            th = row.find("th")
            if th and "Weight" in th.get_text(strip=True):
                td = row.find("td")
                if td:
                    weight_text = td.get_text(strip=True)
                    # Extraire le premier float (ex: "6.9 kg")
                    weight_match = re.search(r"([\d.]+)\s*kg", weight_text)
                    if weight_match:
                        poids_kg = float(weight_match.group(1))
    
    # Extraire le texte (tous les <p> directs de <main>)
    main = soup.find("main")
    texte_parts = []
    if main:
        for p in main.find_all("p", recursive=False):
            text = p.get_text(" ", strip=True)
            # Nettoyer le texte : corriger les espaces manquants (ex: "aWatertype" → "a Water type")
            text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
            # Nettoyer le texte : remplacer les sauts de ligne et espaces multiples
            text = re.sub(r'\s+', ' ', text).strip()
            # Corriger les espaces avant les points, virgules, etc.
            text = re.sub(r'\s+([.,!?;:])', r'\1', text)
            # Ajouter des espaces après les points si manquant
            text = re.sub(r'(\.)([A-Z])', r'\1 \2', text)
            # Corriger les espaces avant les apostrophes et guillemets
            text = re.sub(r'\s+([\'"])', r'\1', text)
            texte_parts.append(text)
    texte = " ".join(texte_parts) if texte_parts else None
    
    # Extraire l'image (première <img> de <main>)
    image_url = None
    if main:
        img = main.find("img", src=True)
        if img:
            image_url = img["src"]
            if not image_url.startswith("http"):
                image_url = f"{BASE_URL}{image_url}"
    
    # Télécharger et sauvegarder l'image
    image_path = None
    if image_url and nom:
        try:
            img_response = requests.get(image_url, headers={"User-Agent": USER_AGENT}, timeout=TIMEOUT)
            if img_response.status_code == 200:
                image_path = os.path.join(dossier_sortie, f"{nom}.png")
                img = Image.open(BytesIO(img_response.content))
                img.save(image_path)
        except Exception as e:
            print(f"Erreur lors du téléchargement de l'image pour {nom}: {e}")
    
    # Extraire l'évolution (NOM de la première évolution suivante, pas une URL)
    evolution = None
    current_name = url.split("/")[-1].lower() if url else None
    
    # Définir les chaînes d'évolution
    starter_evolutions = {
        "bulbasaur": ["ivysaur", "venusaur"],
        "charmander": ["charmeleon", "charizard"],
        "squirtle": ["wartortle", "blastoise"],
        "chikorita": ["bayleef", "meganium"],
        "cyndaquil": ["quilava", "typhlosion"],
        "totodile": ["croconaw", "feraligatr"],
        "treecko": ["grovyle", "sceptile"],
        "torchic": ["combusken", "blaziken"],
        "mudkip": ["marshtomp", "swampert"],
        "turtwig": ["grotle", "torterra"],
        "chimchar": ["monferno", "infernape"],
        "piplup": ["prinplup", "empoleon"],
        "snivy": ["servine", "serperior"],
        "tepig": ["pignite", "emboar"],
        "oshawott": ["dewott", "samurott"],
        "chespin": ["quilladin", "chesnaught"],
        "fennekin": ["braixen", "delphox"],
        "froakie": ["frogadier", "greninja"],
        "rowlet": ["dartrix", "decidueye"],
        "litten": ["torracat", "incineroar"],
        "popplio": ["brionne", "primarina"],
        "grookey": ["thwackey", "rillaboom"],
        "scorbunny": ["raboot", "cinderace"],
        "sobble": ["drizzile", "inteleon"],
        "sprigatito": ["floragato", "meowscarada"],
        "fuecoco": ["crocalor", "skeledirge"],
        "quaxly": ["quaxwell", "quaquaval"],
    }
    
    # Trouver l'évolution suivante dans la chaîne (retourner le NOM, pas l'URL)
    if current_name:
        for starter, evo_list in starter_evolutions.items():
            if current_name == starter.lower():
                evolution = evo_list[0].capitalize() if evo_list else None
                break
            elif current_name == evo_list[0].lower():
                if len(evo_list) > 1:
                    evolution = evo_list[1].capitalize()
                else:
                    evolution = None
                break
    
    # Si on n'a pas trouvé via la liste, essayer depuis la page
    if evolution is None:
        evolution_section = soup.find("h2", string=re.compile(r"Evolution", re.IGNORECASE))
        if evolution_section:
            parent = evolution_section.find_next("div")
            if parent:
                links = parent.find_all("a", href=True)
                for link in links:
                    href = link["href"]
                    if href.startswith("/pokedex/"):
                        evol_name = href.split("/")[-1].lower()
                        
                        # Utiliser la liste des starters et leurs évolutions pour déterminer l'ordre
                        for starter, evo_list in starter_evolutions.items():
                            if current_name == starter.lower() and evol_name == evo_list[0].lower():
                                evolution = evo_list[0].capitalize()
                                break
                            elif current_name == evo_list[0].lower() and evol_name == evo_list[1].lower():
                                evolution = evo_list[1].capitalize()
                                break
                        
                        if evolution:
                            break
    
    # Sauvegarder la page HTML
    html_path = os.path.join(dossier_sortie, f"{nom}.html")
    if soup and nom:
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(soup.prettify())
    
    # Déterminer si c'est un starter
    # Un Pokémon est un starter s'il est dans la liste des starters connue
    starter_list = get_starter_list()
    est_starter = nom and nom.lower() in starter_list
    
    # Construct the result
    # Rendre le chemin de l'image relatif au dossier de sortie
    relative_image_path = None
    if image_path and dossier_sortie:
        relative_image_path = os.path.relpath(image_path, start=dossier_sortie)
    
    result = {
        "numero": numero,
        "nom": nom,
        "type": type_str,
        "generation": generation,
        "taille_m": taille_m,
        "poids_kg": poids_kg,
        "image": relative_image_path,
        "texte": texte,
        "est_starter": est_starter,
        "evolution": evolution,
    }
    
    return result


def main():
    parser = argparse.ArgumentParser(description="Scraper les starters et leurs évolutions depuis pokemondb.net")
    parser.add_argument("--dossier-sortie", type=str, default="data/pokemon", help="Dossier de sortie pour les fichiers scrapés")
    args = parser.parse_args()
    
    dossier_sortie = args.dossier_sortie
    
    # Vérifier si le fichier de sortie existe déjà
    json_output_path = os.path.join(dossier_sortie, "starters_metadata.json")
    if os.path.exists(json_output_path):
        print(f"Le fichier {json_output_path} existe déjà. Arrêt du script.")
        return
    
    # Créer le dossier de sortie s'il n'existe pas
    os.makedirs(dossier_sortie, exist_ok=True)
    
    # Récupérer la liste des URLs
    print("Récupération des URLs des Pokémon...")
    urls = liste_starters()
    
    if not urls:
        print("Aucune URL de Pokémon trouvée.")
        return
    
    print(f"Trouvé {len(urls)} URLs de Pokémon à scraper.")
    
    # Scraper chaque Pokémon
    metadata = []
    for i, url in enumerate(urls):
        print(f"Scraping {i+1}/{len(urls)}: {url}")
        result = scraper_pokemon(url, dossier_sortie)
        if result:
            metadata.append(result)
        
        # Délai entre les requêtes
        if i < len(urls) - 1:
            time.sleep(REQUEST_DELAY)
    
    # Sauvegarder les métadonnées au format JSON
    with open(json_output_path, "w", encoding="utf-8") as f:
        json.dump(metadata, f, indent=2, ensure_ascii=False)
    
    print(f"Scraping terminé. {len(metadata)} Pokémon scrapés et sauvegardés dans {json_output_path}")


if __name__ == "__main__":
    main()
