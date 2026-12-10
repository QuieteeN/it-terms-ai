import streamlit as st
from streamlit_app.utils.api_client import api_request
st.title('8. Состояние сервисов')
if st.button('Обновить проверки'):
    try: st.json(api_request('GET','/health',timeout=10))
    except Exception as e: st.error(str(e))
st.caption('Реальные статусы: database, Ollama, Qdrant, Redis. Отключённый сервис не выдаётся за healthy.')
