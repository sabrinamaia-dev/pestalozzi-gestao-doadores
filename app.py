import pandas as pd
import streamlit as st
import plotly.express as px
from gerar_dados import gerar_dados, REFERENCIA
from analise import classificar, mensal

st.set_page_config(page_title='Pestalozzi | Doadores',page_icon='📊',layout='wide')
st.title('Pestalozzi | Gestão de doadores')
st.info('Protótipo acadêmico • Dados 100% fictícios • Referência: 27/11/2026. Não representa a situação real da instituição.')

@st.cache_data
def carregar():
    return gerar_dados()

doadores,doacoes = carregar()
doacoes['data_doacao'] = pd.to_datetime(doacoes.data_doacao)
st.sidebar.header('Filtros')
tipos = sorted(doadores.tipo.unique())
modalidades = sorted(doadores.modalidade.unique())
tipo = st.sidebar.multiselect('Tipo de doador',tipos,default=tipos)
modalidade = st.sidebar.multiselect('Modalidade',modalidades,default=modalidades)
limite = st.sidebar.slider('Dias sem doar para considerar inativo',30,180,90,15)
periodo = st.sidebar.date_input('Período da arrecadação',(pd.Timestamp('2024-12-01').date(),REFERENCIA.date()),min_value=pd.Timestamp('2024-12-01').date(),max_value=REFERENCIA.date())
if len(periodo)!=2:
    st.warning('Selecione as duas datas do período.')
    st.stop()
inicio,fim = map(pd.Timestamp,periodo)
perfil = classificar(doadores,doacoes,limite=limite)
perfil = perfil[perfil.tipo.isin(tipo) & perfil.modalidade.isin(modalidade)]
status = st.sidebar.multiselect('Status na data de referência',['Ativo','Inativo','Sem histórico'],default=['Ativo','Inativo','Sem histórico'])
perfil = perfil[perfil.status.isin(status)]
historico = doacoes[doacoes.id_doador.isin(perfil.id_doador)]
periodo_dados = historico[historico.data_doacao.between(inicio,fim)]
inativos = perfil[perfil.status=='Inativo'].sort_values(['pontuacao','valor_medio','dias_sem_doar'],ascending=[False,False,True])
alta = inativos[inativos.prioridade=='Alta']

def reais(valor):
    return 'R$ '+f'{valor:,.2f}'.replace(',','_').replace('.',',').replace('_','.')

a,b,c,d = st.columns(4)
a.metric('Doadores selecionados',len(perfil))
b.metric('Ativos',int((perfil.status=='Ativo').sum()))
c.metric('Inativos',len(inativos))
d.metric('Arrecadação no período',reais(periodo_dados.valor.sum()))
e,f,g = st.columns(3)
e.metric('Ticket médio por doação',reais(periodo_dados.valor.mean() if len(periodo_dados) else 0))
f.metric('Prioridade alta',len(alta))
g.metric('Cenário: uma doação por prioritário',reais(alta.valor_medio.sum()))
st.caption('Cenário hipotético: soma de uma doação média por doador de alta prioridade. Não é previsão de receita. Status e prioridade usam todo o histórico até a referência, independentemente do período.')
esq,dir = st.columns([2,1])
with esq:
    st.subheader('Como evoluiu a arrecadação?')
    st.plotly_chart(px.bar(mensal(historico,inicio,fim),x='mes',y='valor',labels={'mes':'Mês','valor':'Arrecadação (R$)'}),use_container_width=True)
with dir:
    st.subheader('Qual a situação dos doadores?')
    contagem = perfil.status.value_counts().rename_axis('status').reset_index(name='quantidade')
    if len(contagem):
        st.plotly_chart(px.pie(contagem,names='status',values='quantidade',hole=.55),use_container_width=True)
    else:
        st.info('Sem doadores nos filtros selecionados.')
st.subheader('Quem devemos priorizar na recuperação?')
st.caption('Pontuação de 0 a 6: recência, frequência e valor médio. Alta: 5–6; média: 3–4; baixa: 0–2.')
prioridades = st.multiselect('Prioridade',['Alta','Média','Baixa'],default=['Alta','Média','Baixa'])
lista = inativos[inativos.prioridade.isin(prioridades)][['id_doador','nome','modalidade','dias_sem_doar','frequencia','valor_medio','pontuacao','prioridade']]
st.dataframe(lista,hide_index=True,use_container_width=True)
st.download_button('Exportar lista de recuperação (CSV)',lista.to_csv(index=False).encode('utf-8-sig'),'recuperacao.csv','text/csv')
with st.expander('Como interpretar e utilizar'):
    st.write('Selecione o perfil dos doadores e o período. Observe a arrecadação, ajuste o limite de inatividade e consulte a lista de recuperação. A regra é demonstrativa e precisa de validação institucional. Nenhum contato é realizado automaticamente.')
    st.write('Doadores esporádicos podem exigir um limite diferente dos recorrentes. Analise as modalidades separadamente.')
with st.expander('Base de dados fictícia'):
    st.dataframe(doadores,hide_index=True)
    st.dataframe(doacoes,hide_index=True)
    st.download_button('Baixar cadastro fictício',doadores.to_csv(index=False),'doadores.csv')
    st.download_button('Baixar histórico fictício',doacoes.to_csv(index=False),'doacoes.csv')
