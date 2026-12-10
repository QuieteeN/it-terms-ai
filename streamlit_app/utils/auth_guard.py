import streamlit as st

def require_editor():
    role=st.session_state.get('role','viewer')
    if not st.session_state.get('token') or role not in ('editor','admin'):
        st.error('Для работы с HITL нужно войти под пользователем с ролью editor.')
        st.stop()
