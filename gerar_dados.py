"""Geração de dados exclusivamente fictícios, com semente fixa."""
from pathlib import Path
import random
import pandas as pd

REFERENCIA = pd.Timestamp('2026-11-27')
PASTA = Path(__file__).resolve().parent / 'dados'

def gerar_dados():
    rng = random.Random(42)
    doadores, doacoes = [], []
    meses = pd.date_range('2024-12-01', '2026-11-01', freq='MS')
    for i in range(1, 201):
        id_doador = f'D{i:03d}'
        tipo = rng.choice(['Pessoa física', 'Pessoa física', 'Pessoa jurídica'])
        modalidade = rng.choice(['Recorrente', 'Recorrente', 'Esporádica'])
        inicio = rng.randint(0, 12)
        fim = rng.randint(inicio, 19) if rng.random() < .32 else 23
        valor = rng.choice([30, 50, 80, 100, 150, 200, 300])
        if tipo == 'Pessoa jurídica':
            valor *= 3
        doadores.append(dict(id_doador=id_doador, nome=f'Doador fictício {i:03d}', tipo=tipo, modalidade=modalidade, data_cadastro=meses[inicio].date().isoformat()))
        for j in range(inicio, fim+1):
            if j != inicio and rng.random() > (.85 if modalidade == 'Recorrente' else .25):
                continue
            data = meses[j] + pd.Timedelta(days=rng.randint(0,25))
            doacoes.append(dict(id_doacao=f'T{len(doacoes)+1:05d}', id_doador=id_doador, data_doacao=data.date().isoformat(), valor=valor, pagamento=rng.choice(['PIX','Boleto','Transferência'])))
    return pd.DataFrame(doadores), pd.DataFrame(doacoes)

def salvar_dados():
    PASTA.mkdir(exist_ok=True)
    d,t = gerar_dados()
    d.to_csv(PASTA / 'doadores.csv', index=False)
    t.to_csv(PASTA / 'doacoes.csv', index=False)
    return d,t

if __name__ == '__main__':
    d,t = salvar_dados()
    print(f'Gerados {len(d)} doadores e {len(t)} doações.')
