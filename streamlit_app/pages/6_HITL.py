import streamlit as st
from streamlit_app.utils.api_client import api_request
from streamlit_app.utils.auth_guard import require_editor
st.title('6. Human-in-the-Loop')
require_editor()
try:
    st.json(api_request('GET','/hitl/stats'))
    items=api_request('GET','/hitl/pending')['items']
    for item in items:
        with st.expander(f"#{item['id']} {item['term']} (score={item['critic_score']})"):
            st.write('Исходный ответ:');st.write(item['answer'])
            corrected=st.text_area('Исправленный ответ',value=item['answer'],key=f"answer-{item['id']}")
            a,b=st.columns(2)
            if a.button('Подтвердить',key=f"confirm-{item['id']}"):
                st.json(api_request('POST',f"/hitl/{item['id']}/confirm",json_data={'corrected_text':corrected}));st.rerun()
            if b.button('Отклонить',key=f"reject-{item['id']}"):
                st.json(api_request('POST',f"/hitl/{item['id']}/reject"));st.rerun()
except Exception as e: st.error(str(e))
