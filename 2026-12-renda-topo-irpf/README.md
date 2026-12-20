# De onde vem a renda dos mais ricos no Brasil? (IRPF, ano-calendário 2024)

![Composição da renda do topo](grafico_composicao_renda_topo_irpf_2024.png)

## Resultado

Quanto mais alto no topo, menor o peso do trabalho e maior o de lucros e dividendos (isentos de IR em 2024).

| Grupo (fração da população adulta) | Renda mínima | Renda média | Trabalho¹ | Lucros e dividendos | Aplicações financeiras e JCP | Heranças e doações |
|---|---|---|---|---|---|---|
| Todos os declarantes (41,7 milhões) | — | R$ 12.175/mês | 57% | 13% | 7% | 4% |
| 1% mais rico (1,6 milhão) | R$ 38.656/mês | R$ 124.943/mês | 24% | 28% | 12% | 9% |
| 0,5% mais rico (804 mil) | R$ 59.254/mês | R$ 203.622/mês | 18% | 32% | 14% | 11% |
| 0,1% mais rico (161 mil) | R$ 174.366/mês | R$ 645.002/mês | 9% | 37% | 16% | 14% |
| Mais de 320 salários mínimos/mês (45 mil) | R$ 451.840/mês | R$ 1.685.155/mês | 6% | 38% | 18% | 16% |

¹ Salários, aposentadorias e pensões, 13º, PLR e trabalho autônomo. As retiradas isentas de sócio de empresas do Simples aparecem à parte (5% no 1%, 2% no 0,1%). Todas as categorias estão em [`topo_irpf_2024_agregado.csv`](topo_irpf_2024_agregado.csv).

O 1% mais rico declarou 39,6% de toda a renda declarada no IRPF; o 0,5%, 32,3%; o 0,1%, 20,4%.

## Fontes

- **Receita Federal**, [Grandes Números do IRPF 2025 (ano-calendário 2024)](https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/imposto-de-renda/estudos-por-ano/grandes-numeros-do-IRPF-2008-a-2025), arquivo de tabelas, **Tabela 8**: resumo das declarações por tipo de formulário, UF e faixa de rendimentos totais em salários mínimos.
- **IBGE**, PNAD Contínua 2024, [SIDRA tabela 6407](https://sidra.ibge.gov.br/tabela/6407): população residente por grupos de idade, usada para a população adulta (18 anos ou mais: 160,8 milhões).

## Método

1. **Renda total** = rendimentos tributáveis + sujeitos à tributação exclusiva + isentos e não tributáveis, como declarados. A unidade é a declaração; rendimentos de dependentes entram na do titular.
2. **Os grupos são frações da população adulta**, não dos declarantes: 1% = 1,61 milhão de pessoas, 0,5% = 804 mil, 0,1% = 161 mil. Praticamente todos nesse topo declaram IR.
3. As faixas da Tabela 8 (em salários mínimos mensais; SM de 2024 = R$ 1.412) são somadas sobre as UFs e os tipos de formulário e **acumuladas de cima para baixo** até atingir o tamanho do grupo. Na faixa onde cai o corte, entra só a fração necessária, com a composição média da faixa.
4. O **valor do corte** é interpolado supondo uma distribuição de Pareto dentro da faixa (alfa estimado pelas contagens acima de cada limite da faixa).
5. **Categorias** (nomes das colunas da Tabela 8 em [`decompoe_topo.py`](decompoe_topo.py)):
   - Trabalho: rendimentos tributáveis recebidos de pessoa jurídica, 13º, PLR, rendimentos recebidos acumuladamente, aposentadoria isenta de maiores de 65 anos, pensão por moléstia grave, FGTS e trabalho não assalariado.
   - Lucros e dividendos: isentos (Lei 9.249/1995).
   - Retiradas de sócio do Simples: rendimentos isentos de sócio ou titular de ME e EPP (em boa parte, remuneração do trabalho de quem atua como PJ).
   - Aplicações financeiras e JCP: renda fixa e fundos (tributação exclusiva), renda variável, juros sobre capital próprio, poupança e bonificações em ações.
   - Ganhos de capital, aluguéis e atividade rural, heranças e doações.
   - Outros: demais isentos (inclui restituições de IR) e exclusivos.

## Limitações

- Lucro retido nas empresas, renda de fundos exclusivos e offshore antes da Lei 14.754/2023 e rendimentos não declarados não aparecem.
- Heranças e doações entram como renda e podem levar ao topo quem recebeu uma herança no ano.
- Dentro da faixa de corte, a composição é suposta igual à média da faixa.
- A isenção de lucros e dividendos muda a partir de 2026 (imposto mínimo sobre altas rendas).

## Como replicar

```bash
pip install -r requirements.txt
python3 baixa_dados.py      # baixa a planilha da Receita (~19 MB, com retomada) e a tabela do SIDRA para dados_brutos/
python3 decompoe_topo.py    # gera topo_irpf_2024_agregado.csv
python3 graf_topo.py        # gera o gráfico (use --rede para a versão com fontes maiores)
```

Testado com Python 3.9. O script confere o SHA-256 da planilha usada; se a Receita republicar o arquivo, ele avisa.
