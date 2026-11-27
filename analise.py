"""Indicadores e classificação demonstrativa inspirada em RFM."""
import pandas as pd
from gerar_dados import REFERENCIA

def classificar(doadores, doacoes, referencia=REFERENCIA, limite=90):
    transacoes = doacoes.copy()
    transacoes['data_doacao'] = pd.to_datetime(transacoes['data_doacao'])
    transacoes = transacoes[transacoes['data_doacao'] <= referencia]
    resumo = transacoes.groupby('id_doador').agg(ultima_doacao=('data_doacao','max'), frequencia=('valor','count'), valor_medio=('valor','mean'), total_doado=('valor','sum')).reset_index()
    perfil = doadores.merge(resumo, on='id_doador', how='left')
    perfil['dias_sem_doar'] = (referencia-perfil['ultima_doacao']).dt.days
    perfil['status'] = 'Sem histórico'
    perfil.loc[perfil.dias_sem_doar < limite,'status'] = 'Ativo'
    perfil.loc[perfil.dias_sem_doar >= limite,'status'] = 'Inativo'
    # Regra heurística, não uma probabilidade de retorno.
    inativos = perfil.status == 'Inativo'
    recencia = (perfil.dias_sem_doar <= limite+90).astype(int)*2
    frequencia = (perfil.frequencia >= 4).astype(int)+(perfil.frequencia >= 8).astype(int)
    valor = (perfil.valor_medio >= 100).astype(int)+(perfil.valor_medio >= 200).astype(int)
    perfil['pontuacao'] = 0
    perfil.loc[inativos,'pontuacao'] = (recencia+frequencia+valor)[inativos]
    perfil['prioridade'] = 'Não se aplica'
    perfil.loc[inativos,'prioridade'] = 'Baixa'
    perfil.loc[inativos & (perfil.pontuacao >= 3),'prioridade'] = 'Média'
    perfil.loc[inativos & (perfil.pontuacao >= 5),'prioridade'] = 'Alta'
    return perfil

def mensal(doacoes,inicio,fim):
    dados = doacoes.copy()
    dados['data_doacao'] = pd.to_datetime(dados['data_doacao'])
    dados = dados[dados.data_doacao.between(inicio,fim)]
    totais = dados.groupby(dados.data_doacao.dt.to_period('M')).valor.sum()
    meses = pd.period_range(inicio,fim,freq='M')
    return pd.DataFrame({'mes':meses.astype(str),'valor':totais.reindex(meses,fill_value=0).values})
