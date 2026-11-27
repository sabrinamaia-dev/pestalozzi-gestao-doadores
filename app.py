import pandas as pd
import streamlit as st
import plotly.express as px
from gerar_dados import gerar_dados, REFERENCIA
from analise import classificar, mensal

st.set_page_config(page_title='Pestalozzi | Doadores',page_icon='📊',layout='wide',initial_sidebar_state='collapsed')
# Estilo visual: indicadores legíveis e gráficos com mais espaço.
st.markdown("""
<style>
.block-container {max-width: 1200px; padding-top: 3rem;}
h1 {font-size: 2rem !important;}
h2 {font-size: 1.35rem !important;}
[data-testid="stMetric"] {background: #f3f7f8; border: 1px solid #e0e9eb; border-radius: 12px; padding: 14px; color: #173e49;}
[data-testid="stMetricValue"] {font-size: clamp(1rem, 2.5vw, 1.65rem); overflow: visible;}
[data-testid="stMetricValue"] > div {white-space: normal; overflow-wrap: anywhere;}
[data-testid="stMetricLabel"] p {white-space: normal;}
</style>
""", unsafe_allow_html=True)
st.caption('PROJETO DE EXTENSÃO · INTELIGÊNCIA DE DADOS')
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

st.header('Visão geral')
a,b,c = st.columns(3)
a.metric('Doadores',len(perfil))
b.metric('Ativos',int((perfil.status=='Ativo').sum()))
c.metric('Inativos',len(inativos))
d,e = st.columns(2)
d.metric('Arrecadação no período',reais(periodo_dados.valor.sum()))
e.metric('Ticket médio',reais(periodo_dados.valor.mean() if len(periodo_dados) else 0))
f,g = st.columns(2)
f.metric('Prioridade alta',len(alta))
g.metric('Cenário de recuperação',reais(alta.valor_medio.sum()))
st.caption('Cenário hipotético: soma de uma doação média por doador de alta prioridade. Não é previsão de receita. Status e prioridade usam todo o histórico até a referência, independentemente do período.')
esq = st.container()
dir = st.container()
with esq:
    st.subheader('Como evoluiu a arrecadação?')
    st.plotly_chart(px.bar(mensal(historico,inicio,fim),x='mes',y='valor',labels={'mes':'Mês','valor':'Arrecadação (R$)'},color_discrete_sequence=['#176b78']),use_container_width=True)
with dir:
    st.subheader('Qual a situação dos doadores?')
    contagem = perfil.status.value_counts().rename_axis('status').reset_index(name='quantidade')
    if len(contagem):
        st.plotly_chart(px.pie(contagem,names='status',values='quantidade',hole=.65,color='status',color_discrete_map={'Ativo':'#176b78','Inativo':'#d6a044','Sem histórico':'#aab5bd'}),use_container_width=True)
    else:
        st.info('Sem doadores nos filtros selecionados.')
st.subheader('Quem devemos priorizar na recuperação?')
st.caption('Pontuação de 0 a 6: recência, frequência e valor médio. Alta: 5–6; média: 3–4; baixa: 0–2.')
st.caption('Ações sugeridas para avaliação pela instituição; nenhum contato é automático.')
acoes = {'Alta':'Contato personalizado','Média':'Campanha de reengajamento','Baixa':'Comunicação institucional'}
for nivel, coluna in zip(acoes, st.columns(3)):
    with coluna:
        st.metric('Prioridade '+nivel, int((inativos.prioridade==nivel).sum()))
        st.caption(acoes[nivel])
prioridades = st.multiselect('Prioridade',['Alta','Média','Baixa'],default=['Alta','Média','Baixa'])
lista = inativos[inativos.prioridade.isin(prioridades)][['id_doador','nome','modalidade','dias_sem_doar','frequencia','valor_medio','pontuacao','prioridade']]
# Tradução dos campos técnicos para a linguagem do gestor.
lista = lista.copy()
lista['acao'] = lista.prioridade.map(acoes)
lista = lista[['prioridade','id_doador','nome','dias_sem_doar','valor_medio','frequencia','pontuacao','modalidade','acao']]
lista = lista.rename(columns={'prioridade':'Prioridade','id_doador':'Código','nome':'Doador','dias_sem_doar':'Dias sem doar','valor_medio':'Doação média (R$)','frequencia':'Nº de doações','pontuacao':'Pontuação','modalidade':'Modalidade','acao':'Ação sugerida'})
def cor_prioridade(valor):
    return {'Alta':'color: #a12d36; font-weight: bold','Média':'color: #946000; font-weight: bold','Baixa':'color: #536b77'}.get(valor,'')
st.dataframe(lista.style.map(cor_prioridade,subset=['Prioridade']),hide_index=True,use_container_width=True,column_config={'Doação média (R$)':st.column_config.NumberColumn(format='R$ %.2f')})
st.download_button('Exportar lista de recuperação (CSV)',lista.to_csv(index=False).encode('utf-8-sig'),'recuperacao.csv','text/csv')
with st.expander('Como interpretar e utilizar'):
    st.write('Selecione o perfil dos doadores e o período. Observe a arrecadação, ajuste o limite de inatividade e consulte a lista de recuperação. A regra é demonstrativa e precisa de validação institucional. Nenhum contato é realizado automaticamente.')
    st.write('Doadores esporádicos podem exigir um limite diferente dos recorrentes. Analise as modalidades separadamente.')
with st.expander('Base de dados fictícia'):
    st.dataframe(doadores,hide_index=True)
    st.dataframe(doacoes,hide_index=True)
    st.download_button('Baixar cadastro fictício',doadores.to_csv(index=False),'doadores.csv')
    st.download_button('Baixar histórico fictício',doacoes.to_csv(index=False),'doacoes.csv')
