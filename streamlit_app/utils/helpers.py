import streamlit as st

def show_result(result: dict):
    st.markdown(result.get('answer',''))
    a,b,c=st.columns(3)
    a.metric('Critic', 'нет оценки' if result.get('critic_score') is None else str(result['critic_score']))
    b.metric('Validator','OK' if result.get('validation_passed') else 'Needs review')
    c.metric('Latency',f"{result.get('latency_s','?')} s")
    if result.get('review_id'): st.warning(f"Ответ отправлен человеку: review #{result['review_id']}")
    if result.get('critic_failed'): st.warning('Critic не смог проверить качество; оценка не выдумана.')
    with st.expander('Найденные источники / RAG'):
        st.json(result.get('sources',[]))
    with st.expander('Агенты: reasoning log (решения, а не скрытые мысли модели)'):
        st.json(result.get('reasoning_log',[]))
    with st.expander('Черновой ответ'):
        st.write(result.get('draft',''))
