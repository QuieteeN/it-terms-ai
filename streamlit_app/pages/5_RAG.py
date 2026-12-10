import streamlit as st
from streamlit_app.utils.api_client import api_request
st.title('5. Отладка гибридного RAG')
q=st.text_input('Поисковый запрос','Как работают контейнеры?')
if st.button('Найти контекст'):
    try:
        result=api_request('GET','/debug/retrieval',params={'q':q})
        st.info(result.get('mode',''))
        st.json(result['hits'])
    except Exception as e: st.error(str(e))
st.caption('Для векторной ветки сначала запусти Qdrant, построй индекс и выставь RAG_USE_VECTORS=true.')
