# Pestalozzi — Gestão de doadores
Projeto de extensão de ADS. Prova de conceito acadêmica, não sistema oficial da instituição.

## Objetivo
Demonstrar como registros de doações podem apoiar a análise de arrecadação e a priorização de campanhas de recuperação. A base real não foi disponibilizada. Todos os 200 doadores são sintéticos, com histórico de dezembro de 2024 a novembro de 2026.

## Executar no VS Code ou GitHub Codespaces
No repositório, selecione Code > Codespaces > Create codespace on main. No terminal:
```bash
pip install -r requirements.txt
python gerar_dados.py
python -m unittest testes -v
streamlit run app.py --server.address 0.0.0.0
```
Abra a porta 8501 quando o Codespaces oferecer. O dashboard gera a base em memória, portanto não depende dos CSVs para iniciar.

## Manual
Filtre tipo, modalidade, status e período. O período afeta arrecadação e ticket médio; status e prioridade usam o histórico até 27/11/2026. O limite padrão de inatividade é 90 dias, ajustável. Consulte a lista ordenada por pontuação, valor médio e recência. Exporte os registros fictícios quando necessário.

## Critérios demonstrativos
Recência: 2 pontos para inativos cuja última doação ocorreu até 90 dias além do limite de inatividade. Frequência: 1 ponto a partir de 4 doações e outro a partir de 8. Valor médio: 1 ponto a partir de R$ 100 e outro a partir de R$ 200. Alta: 5–6; média: 3–4; baixa: 0–2. Regra heurística inspirada em RFM, não IA nem probabilidade calibrada. O cenário de recuperação soma uma doação média de cada doador de alta prioridade; não é previsão financeira.

## Validação e limitações
Ainda é necessário apresentar o protótipo à Pestalozzi e registrar feedback real: os indicadores são úteis? O limite de inatividade faz sentido? Os critérios são adequados? Quais informações faltam? Não há evidência de recuperação efetiva, aumento de arrecadação ou validação institucional. Uma futura implantação requer autorização, proteção de dados e adaptação à rotina real.

## Roteiro de apresentação
1. Mostrar gerar_dados.py e explicar a semente fixa.
2. Explicar groupby, merge e a pontuação em analise.py.
3. Executar app.py e alterar filtros.
4. Mostrar lista prioritária e exportar CSV.
5. Mostrar os testes executados e as limitações.
