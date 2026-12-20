"""Composição da renda do 1%, 0,5% e 0,1% mais ricos da população adulta, IRPF ano-calendário 2024.
Entrada: dados_brutos/ (rode antes baixa_dados.py). Saída: topo_irpf_2024_agregado.csv
Uso: python3 decompoe_topo.py"""
import collections, csv, json, math, os
import openpyxl

AQUI = os.path.dirname(os.path.abspath(__file__))
XLSX = os.path.join(AQUI, 'dados_brutos', 'gn_irpf_2025_ac2024_tabelas.xlsx')
SIDRA = os.path.join(AQUI, 'dados_brutos', 'sidra_6407_pop_idade_2024.json')
SM = 1412.0   # salário mínimo de 2024 (R$/mês)

# População adulta (18+): total menos 0–4, 5–13 e 14–17 anos (mil pessoas)
pop = {r['D4N']: float(r['V']) for r in json.load(open(SIDRA, encoding='utf-8'))[1:]}
ADULTOS = (pop['Total'] - pop['0 a 4 anos'] - pop['5 a 13 anos'] - pop['14 a 17 anos']) * 1000
print(f'adultos (18+): {ADULTOS / 1e6:.1f} milhões')

# Tabela 8: declarações por tipo de formulário, UF e faixa de rendimentos TOTAIS (tributáveis + exclusivos + isentos) em salários mínimos mensais
rows = list(openpyxl.load_workbook(XLSX, read_only=True)['Tab8'].iter_rows(values_only=True))
ix = {c: i for i, c in enumerate(rows[1]) if c}
COMP = {
    'Salários e aposentadorias (inclui 13º e PLR)': ['rend_tributavel_receb_de_pessoa_juridica', 'rend_tribut_exclusiva_decimo_terceiro',
        'rend_tribut_excl_particip_lucros_resultados', 'rend_tributavel_receb_acumul', 'rend_tribut_excl_recebidos_acumuladamente',
        'rend_isentos_aposentadoria_65', 'rend_isentos_pensao_molestia_inval', 'rend_isentos_indenizacao_fgts'],
    'Trabalho autônomo (carnê-leão)': ['rend_tributavel_trab_nao_assalariado'],
    'Lucros e dividendos': ['rend_isentos_lucros_dividendos'],
    'Retiradas de sócio de ME/EPP (Simples)': ['rend_isentos_socio_me_simples'],
    'Aplicações financeiras e JCP': ['rend_tribut_excl_aplicacoes_financeiras', 'rend_tribut_excl_renda_variavel',
        'rend_tribut_excl_juros_capital_proprio', 'rend_isentos_poupanca', 'rend_isentos_incorp_res_cap_bonif_acao'],
    'Ganhos de capital (venda de bens)': ['rend_tribut_excl_alienacao_bens_direitos'],
    'Aluguéis e atividade rural': ['rend_tributavel_alugueis', 'rend_tributavel_atividade_rural', 'rend_isentos_atividade_rural'],
    'Heranças e doações': ['rend_isentos_transf_heranca'],
}
TOT = ['rendimento_tributavel_total', 'rend_sujeitos_a_tribut_exclusiva', 'rend_isentos_e_nao_tributaveis']
LIM = {'Mais de 320': (320, None), 'De 240 a 320': (240, 320), 'De 160 a 240': (160, 240), 'De 80 a 160': (80, 160), 'De 60 a 80': (60, 80),
       'De 40 a 60': (40, 60), 'De 30 a 40': (30, 40), 'De 20 a 30': (20, 30), 'De 15 a 20': (15, 20), 'De 10 a 15': (10, 15), 'De 7 a 10': (7, 10),
       'De 5 a 7': (5, 7), 'De 3 a 5': (3, 5), 'De 2 a 3': (2, 3), 'De 1 a 2': (1, 2), 'De 1/2 a 1': (0.5, 1), 'Até 1/2': (0, 0.5)}
FX = list(LIM)   # da maior para a menor
num = lambda v: float(v) if isinstance(v, (int, float)) else 0.0
f = collections.defaultdict(lambda: collections.defaultdict(float))
for r in rows[2:]:
    if not r or r[2] not in LIM: continue
    d = f[r[2]]
    d['n'] += num(r[ix['qtde_contribuintes']])
    for c in TOT: d['total'] += num(r[ix[c]])
    for k, cols in COMP.items():
        for c in cols: d[k] += num(r[ix[c]])
for fx in FX:
    f[fx]['Outros'] = f[fx]['total'] - sum(f[fx][k] for k in COMP)
CATS = list(COMP) + ['Outros']
n_decl = sum(f[x]['n'] for x in FX); renda_total = sum(f[x]['total'] for x in FX)
print(f'declarantes: {n_decl / 1e6:.1f} milhões; renda total declarada: R$ {renda_total / 1e12:.2f} trilhões')

saida = []
for nome, p in [('1%', 0.01), ('0,5%', 0.005), ('0,1%', 0.001)]:
    alvo = p * ADULTOS; acc = 0; soma = collections.defaultdict(float)
    for fx in FX:
        d = f[fx]
        if acc + d['n'] <= alvo:   # faixa inteira dentro do grupo
            acc += d['n']
            for k in CATS + ['total']: soma[k] += d[k]
            continue
        # faixa de corte: entra a fração necessária, com a composição média da faixa
        frac = (alvo - acc) / d['n']
        for k in CATS + ['total']: soma[k] += frac * d[k]
        # valor do corte: Pareto dentro da faixa, N(>y) = N(>b) (y/b)^-alfa, com alfa tirado das contagens nos limites
        a, b = LIM[fx]; Na, Nb = acc + d['n'], acc
        alfa = math.log(Na / Nb) / math.log(b / a)
        corte = b * (Nb / alvo) ** (1 / alfa)
        break
    linha = {'grupo': nome, 'pessoas': round(alvo), 'faixa_de_corte': fx, 'corte_sm_mes': round(corte, 1), 'corte_reais_mes': round(corte * SM),
             'renda_media_mes': round(soma['total'] / alvo / 12), 'pct_renda_total_declarada': round(100 * soma['total'] / renda_total, 1)}
    for k in CATS: linha[k] = round(100 * soma[k] / soma['total'], 1)
    saida.append(linha)
ref = {'grupo': 'Todos os declarantes', 'pessoas': int(n_decl), 'renda_media_mes': round(renda_total / n_decl / 12), 'pct_renda_total_declarada': 100.0}
for k in CATS: ref[k] = round(100 * sum(f[x][k] for x in FX) / renda_total, 1)
saida.append(ref)
d = f['Mais de 320']
top = {'grupo': 'Mais de 320 SM/mês', 'pessoas': int(d['n']), 'renda_media_mes': round(d['total'] / d['n'] / 12), 'pct_renda_total_declarada': round(100 * d['total'] / renda_total, 1)}
for k in CATS: top[k] = round(100 * d[k] / d['total'], 1)
saida.append(top)

cols = list(dict.fromkeys(c for r in saida for c in r))
with open(os.path.join(AQUI, 'topo_irpf_2024_agregado.csv'), 'w', newline='', encoding='utf-8') as g:
    w = csv.DictWriter(g, cols); w.writeheader(); w.writerows(saida)
for r in saida: print(r['grupo'], '| lucros e dividendos:', r['Lucros e dividendos'], '% | trabalho:', r['Salários e aposentadorias (inclui 13º e PLR)'], '%')
