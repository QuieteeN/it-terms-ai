import streamlit as st
from streamlit_app.utils.api_client import api_request
st.title('2. Пакетная обработка (до 5 терминов)')
text=st.text_area('По одному термину на строку','Docker\nAPI\nSQL')
mode=st.selectbox('Режим',['baseline','rag','full'])
if st.button('Запустить пакет'):
    terms=[x.strip() for x in text.splitlines() if x.strip()]
    if len(terms)>5: st.error('Не более 5 терминов на ноутбуке с 8 ГБ')
    else:
        try:
            result=api_request('POST','/explain/batch',json_data={'terms':terms,'mode':mode},timeout=900)
            for row in result['results']:
                st.subheader(row['term']);st.write(row['answer'])
        except Exception as e: st.error(str(e))
