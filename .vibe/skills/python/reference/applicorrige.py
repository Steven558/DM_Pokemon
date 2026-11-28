import requests
import pandas as pd 

import streamlit as st
from bs4 import BeautifulSoup

st.title("Ma super page web ")

adresse  = st.text_input('Adresse de la page')

if st.button("Récupérer la page"): 
    st.write('Bouton appuyé')
    try : 
        r = requests.get(adresse, headers= {'User-Agent' : 'Je suis'}, timeout= 10)

        if r.ok : 
            st.write(f"Status code = {r.status_code} All good ! On peuut continuer")
            st.session_state['html'] = r.content
            st.session_state['base_url'] = r.url
            st.write('Lancement du parsing ... ')

    except : 
        st.write('Encore raté Chipper')

if 'html' in st.session_state:  
    soup= BeautifulSoup(st.session_state['html'], 'html.parser')
    titre = soup.title.get_text()
    st.subheader(titre)
    quotation = {
    'quote' : [],
    'author': [], 
    'tags': []
    }
    for quote in soup.find_all('div', class_='quote') : 
        q = quote.find('span', class_='text').get_text()
        quotation['quote'].append(q)
        auteur =  quote.find('small', class_='author').get_text()
        quotation['author'].append(auteur)
        tags = [res.get_text() for res in quote.find_all('a', class_='tag')]
        quotation['tags'].append(tags)

    df_quote = pd.DataFrame(quotation)

    st.dataframe(df_quote)
    st.download_button('Télécharger les quotes', df_quote.to_csv(),'quotes.csv')


