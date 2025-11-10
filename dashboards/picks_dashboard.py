import streamlit as st, json, os, pandas as pd
st.set_page_config(page_title='MLB Picks', layout='wide')
st.title('MLB Picks - En vivo (Realtime)')
data_file = os.path.join('data','current_picks.json')
if os.path.exists(data_file):
    with open(data_file,'r',encoding='utf-8') as f:
        j = json.load(f)
    df = pd.DataFrame(j.get('picks',[]))
    st.write('Picks en vivo (última actualización):', j.get('generated_at'))
    if not df.empty:
        st.dataframe(df)
    else:
        st.info('No hay picks listados.')
else:
    st.info('Aún no hay picks. El pipeline debe ejecutarse para generar current_picks.json')