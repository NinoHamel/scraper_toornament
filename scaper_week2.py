from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import NoSuchElementException
from bs4 import BeautifulSoup
import pandas as pd
import time
from dotenv import load_dotenv
import os

load_dotenv()

options = Options()
options.add_argument("--headless=new")
options.add_argument("--disable-gpu")
driver = webdriver.Chrome(options=options)

BASE_URL = "https://www.opentourfrance.fr"
ID_TOURNAMENT = os.getenv("ID_TOURNAMENT")
dataset = []

for group in range(1, 3):
    driver.get(f"{BASE_URL}/fr/tournaments/{ID_TOURNAMENT}/stages/")
    time.sleep(0.5)

    driver.find_element(By.XPATH, "//a[text()='Division 1 Main event groupes']").click()
    time.sleep(0.5)  # attendre que les nouveaux éléments se chargent

    driver.find_element(By.XPATH, f"//a[text()='Group {group}']").click()
    time.sleep(0.5)  # attendre que les nouveaux éléments se chargent
    soup = BeautifulSoup(driver.page_source, "html.parser")

    # Extraire les liens vers chaque équipe / stage

    liens = [a['href'] for a in soup.find_all('a') if "/participants/" in a.get('href', '')]  

    print("Liens trouvés :", liens)
    # 2. Parcourir chaque lien et extraire les joueurs
    data = []
    liens.pop(0)
    for lien in liens:
        driver.get(BASE_URL + lien)
        time.sleep(0.5)
        driver.find_element(By.XPATH, "//a[text()='À propos']").click()
        time.sleep(0.5)
        team_soup = BeautifulSoup(driver.page_source, 'html.parser')

        # Nom de l'équipe
        h1_tags = team_soup.find_all("h1")
        nom_equipe = h1_tags[-1].text.strip() if h1_tags else "Nom inconnu"

        # Joueurs
        joueurs = []
        divs = [
            div for div in team_soup.find_all("div")
            if all(cls in div.get("class", []) for cls in ["competitor", "format-info", "expand"])
            and "#" in div.get_text()
        ]
        for a in divs:
            if "Titulaire" in a.text or "Remplaçant" in a.text:
                pseudo_joueur = a.find_all("span")[0]
                if pseudo_joueur:
                    joueurs.append(pseudo_joueur.text.strip())

        for joueur in joueurs:
            data.append({
                'equipe': nom_equipe,
                'joueur': joueur
            })

        joueurs_chaine = "%2C".join(joueurs).replace("#", "%23").replace(" ", "+")
        print(f"Team : {nom_equipe} - Joueurs : {joueurs_chaine}")
        print(f"op gg : https://op.gg/fr/lol/multisearch/euw?summoners={joueurs_chaine}")
        dataset.append({
            'Equipe': nom_equipe,
            'op gg': f"https://op.gg/fr/lol/multisearch/euw?summoners={joueurs_chaine}"
        })

    # nouvelle ligne pour séparer les groupes
    dataset.append({}) 

df = pd.DataFrame(dataset)
df.to_csv('liste_opgg_week2.csv', sep=';', index=False, encoding="utf-8-sig")