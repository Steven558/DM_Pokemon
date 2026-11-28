import requests
import pandas as pd
import streamlit as st
from bs4 import BeautifulSoup

#dans python librairie pour créer page web sans avoir besoin de faire des pages web
#strimlit et gradio = permet de faire un web en python 

st.title ("le monde de l'horreur lovecraftienne")

adresse= st.text_input('Adresse de la page')

if st.button("récupère la page"):
    st.write("don't push the button!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
    r= requests.get(adresse, headers={'User-Agent': 'vj'}, timeout= 10)
    if r.ok:
        st.write(f"Status code = {r.status_code} tu n'est pas si bête")
        st.session_state['html']= r.content
        #session state dico 
        st.session_state['base_url']= r.url


    st.write('paré au décollage........wilson we are a problem')

    if 'html' in st.session_state:
        soup = BeautifulSoup(st.session_state['html'], 'html.parser')
        titre = soup.title.get_text()
        st.subheader(titre)


    quotation={

        'quote':[],
        'author': [],
        'tags':[]

        }
    for quote in soup.find_all('div', class_='quote'): 
        q= quote.find('span', class_='text').get_text()
        quotation['quote'].append(q)
        auteur = quote.find('small', class_='author').get_text()
        quotation['author'].append(auteur)
        tags = [res.get_text() for res in quote.find_all('a', class_='tag')] #compréhension de liste
        quotation['tags'].append(tags)

    df_q= pd.DataFrame(quotation)

    st.dataframe(df_q)
    st.download_button('piratage en cours', df_q.to_csv(),'citations.csv')