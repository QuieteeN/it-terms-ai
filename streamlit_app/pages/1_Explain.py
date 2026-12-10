import streamlit as st
from streamlit_app.utils.api_client import api_request
from streamlit_app.utils.helpers import show_result
st.title('1. Объяснение термина')
term=st.text_input('IT-термин','API')
question=st.text_input('Уточняющий вопрос (необязательно)','')
mode=st.radio('Режим',['baseline','rag','full'],horizontal=True)
if st.button('Сгенерировать'):
    try: show_result(api_request('POST','/explain',json_data={'term':term,'question':question or None,'mode':mode}))
    except Exception as e: st.error(str(e))
