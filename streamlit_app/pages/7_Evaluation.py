import json
from pathlib import Path
import streamlit as st
st.title('7. Собственный бенчмарк')
p=Path(__file__).resolve().parents[2]/'data'/'benchmark'/'questions.json'
items=json.loads(p.read_text(encoding='utf-8'))
st.metric('Подготовлено вопросов',len(items))
st.caption('Это вопросы и эталонные понятия, не результаты модели.')
st.dataframe([{'id':x['id'],'term':x['term'],'split':x['split'],'question':x['question']} for x in items],hide_index=True)
upload=st.file_uploader('Открыть CSV с реальными результатами evaluate_benchmark.py',type=['csv'])
if upload:
    import pandas as pd
    df=pd.read_csv(upload)
    st.dataframe(df)
    if {'mode','keyword_recall'}.issubset(df.columns):
        st.bar_chart(df.groupby('mode')['keyword_recall'].mean())
st.info('Число совпавших ключевых слов — слабый показатель. Для доказательств качества нужна ручная оценка.')
