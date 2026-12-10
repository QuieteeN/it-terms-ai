import streamlit as st
from streamlit_app.utils.api_client import api_request
st.title('3. Сравнение режимов: baseline vs RAG vs agents')
st.warning('Три последовательных вызова Qwen2.5 3B могут выполняться долго на CPU.')
term=st.text_input('Термин','Docker')
if st.button('Сравнить'):
    for mode in ('baseline','rag','full'):
        st.subheader(mode)
        try:
            r=api_request('POST','/explain',json_data={'term':term,'mode':mode},timeout=900)
            st.write(r['answer'])
            st.caption(f"Score: {r['critic_score']}; time: {r['latency_s']} s; sources: {len(r['sources'])}")
        except Exception as e: st.error(str(e))
