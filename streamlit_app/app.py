import streamlit as st
from streamlit_app.utils.api_client import api_request
from streamlit_app.utils.helpers import show_result

st.set_page_config(page_title='IT Terms AI',page_icon='🧠',layout='wide')
st.title('IT Terms AI')
st.caption('Локальный объяснитель IT-терминов · RAG · агенты · HITL')
with st.sidebar:
    st.subheader('Вход')
    if st.session_state.get('token'):
        st.success('Роль: '+st.session_state.get('role','viewer'))
        if st.button('Выйти'):
            st.session_state.clear();st.rerun()
    else:
        email=st.text_input('Email')
        password=st.text_input('Пароль',type='password')
        if st.button('Войти'):
            try:
                login=api_request('POST','/auth/login',json_data={'email':email,'password':password})
                st.session_state['token']=login['access_token']
                me=api_request('GET','/auth/me')
                st.session_state['role']=me['role']
                st.rerun()
            except Exception as exc: st.error(str(exc))
        if st.button('Зарегистрироваться'):
            try:
                api_request('POST','/auth/register',json_data={'email':email,'password':password})
                st.success('Создан viewer; для роли editor см. scripts/promote_editor.py')
            except Exception as exc: st.error(str(exc))

st.write('Введи термин для объяснения. Для ноутбука с 8 ГБ начни с режима baseline.')
with st.form('explain'):
    term=st.text_input('Термин',value='Docker')
    mode=st.selectbox('Режим',['baseline','rag','full'])
    run=st.form_submit_button('Объяснить')
if run:
    with st.spinner('Модель отвечает на CPU; полный режим делает несколько вызовов...'):
        try: show_result(api_request('POST','/explain',json_data={'term':term,'mode':mode}))
        except Exception as exc: st.error(str(exc))

st.info(
    'Остальные 8 страниц доступны через левое меню. '
    'В текущей Docker-конфигурации включён гибридный поиск: '
    'BM25 + эмбеддинги Sentence Transformers + Qdrant + RRF.'
)
