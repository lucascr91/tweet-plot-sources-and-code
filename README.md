# Gráficos dos meus posts: fontes e código

Cada pasta corresponde a um post (no X/Twitter) com um gráfico. Ela traz a fonte exata dos dados, o código que baixa os dados brutos, faz as contas e desenha o gráfico, e o resultado consolidado em CSV. A ideia é que qualquer pessoa consiga conferir e replicar.

| Pasta | Pergunta | Fonte |
|---|---|---|
| [`2026-12-renda-topo-irpf`](2026-12-renda-topo-irpf/) | De onde vem a renda dos mais ricos no Brasil (1%, 0,5% e 0,1% dos adultos)? | Receita Federal (Grandes Números do IRPF, ano-calendário 2024) e IBGE (PNAD Contínua 2024) |

## Como replicar

Cada pasta tem um `README.md` com os passos. Em geral:

```bash
cd <pasta>
pip install -r requirements.txt
python3 baixa_dados.py    # baixa os dados brutos das fontes oficiais para dados_brutos/ (fora do Git)
python3 <script de cálculo>.py
python3 <script do gráfico>.py
```

Os dados brutos não ficam no repositório: são baixados das fontes oficiais, e o script confere o SHA-256 do arquivo usado.

## Licença

Código sob a licença MIT (ver `LICENSE`). Dados derivados (CSVs) e gráficos sob [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.pt_BR): pode usar, citando a fonte original e este repositório.
