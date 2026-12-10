import streamlit as st
from streamlit_app.utils.api_client import api_request
st.title('4. База знаний IT-терминов')
q=st.text_input('Фильтр по названию')
try:
    rows=api_request('GET','/terms',params={'q':q,'limit':100})['items']
    st.metric('Найдено',len(rows))
    for entry in rows:
        with st.expander(entry['name']):
            st.write(entry['definition']);st.write(entry['example']);st.caption('Источник: '+(entry['source_url'] or 'учебный черновик'))
except Exception as e: st.error(str(e))
