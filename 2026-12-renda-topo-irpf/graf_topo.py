"""Gráfico: de onde vem a renda do topo (IRPF, ano-calendário 2024). Lê topo_irpf_2024_agregado.csv.
Uso: python3 graf_topo.py [--rede]   (--rede: fontes maiores, para redes sociais)"""
import csv, os, sys
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
AQUI = os.path.dirname(os.path.abspath(__file__)); REDE = '--rede' in sys.argv
VERM = '#c00000'
vg = lambda v, d=0: f'{v:.{d}f}'.replace('.', ',')
mil = lambda v: f'{v:,.0f}'.replace(',', '.')
plt.rcParams.update({'font.family': 'serif', 'font.serif': ['Georgia', 'Times New Roman', 'DejaVu Serif'], 'font.size': 10.5 if REDE else 9,
                     'axes.linewidth': 0.6, 'xtick.direction': 'in', 'ytick.direction': 'in', 'xtick.major.size': 3, 'ytick.major.size': 3})
R = {r['grupo']: r for r in csv.DictReader(open(f'{AQUI}/topo_irpf_2024_agregado.csv'))}
G = lambda r, *ks: sum(float(r[k]) for k in ks)
CATS = [
 ('Trabalho (salários, aposentadorias,\n13º, PLR e autônomos)', '#3a3a3a', lambda r: G(r, 'Salários e aposentadorias (inclui 13º e PLR)', 'Trabalho autônomo (carnê-leão)')),
 ('Retiradas de sócio do Simples', '#7a7a7a', lambda r: G(r, 'Retiradas de sócio de ME/EPP (Simples)')),
 ('Lucros e dividendos', VERM, lambda r: G(r, 'Lucros e dividendos')),
 ('Aplicações financeiras e JCP', '#a8a8a8', lambda r: G(r, 'Aplicações financeiras e JCP')),
 ('Aluguéis, atividade rural e\nvenda de bens', '#c9c9c9', lambda r: G(r, 'Aluguéis e atividade rural', 'Ganhos de capital (venda de bens)')),
 ('Heranças e doações', '#e3e3e3', lambda r: G(r, 'Heranças e doações')),
 ('Outros isentos e exclusivos', 'white', lambda r: G(r, 'Outros')),
]
GR = [('Todos os declarantes', 'Todos os declarantes\n(41,7 milhões)'), ('1%', '1% mais rico\n(1,6 milhão de adultos)'), ('0,5%', '0,5% mais rico\n(804 mil)'),
      ('0,1%', '0,1% mais rico\n(161 mil)'), ('Mais de 320 SM/mês', 'Mais de 320 SM/mês\n(45 mil; ~0,03%)')]
fig, ax = plt.subplots(figsize=(11.5, 5.4))
y = np.arange(len(GR))[::-1]
for yi, (g, _) in zip(y, GR):
    r = R[g]; esq = 0
    for nome, cor, f in CATS:
        v = f(r)
        ax.barh(yi, v, left=esq, color=cor, height=0.62, edgecolor='black' if cor == 'white' else 'white', lw=0.5)
        if v >= 4.5:
            ax.text(esq + v / 2, yi, vg(v), ha='center', va='center', fontsize=8.6 if REDE else 7.8,
                    color='white' if cor in (VERM, '#3a3a3a', '#7a7a7a') else 'black', fontweight='bold' if cor == VERM else None)
        esq += v
    lab = (f'R$ {mil(float(r["renda_media_mes"]))}/mês' if g == 'Todos os declarantes' or g.startswith('Mais')
           else f'corte: R$ {mil(float(r["corte_reais_mes"]))}/mês\nmédia: R$ {mil(float(r["renda_media_mes"]))}/mês')
    ax.text(101.5, yi, lab, va='center', fontsize=7.8 if REDE else 7.2)
ax.set_yticks(y); ax.set_yticklabels([n for _, n in GR], fontsize=8.8 if REDE else 8)
ax.set_xlim(0, 100); ax.set_xticks(range(0, 101, 20))
ax.set_xlabel('% da renda total declarada pelo grupo')
ax.axhline(3.5, color='#999999', lw=0.6, ls='--')
hs = [plt.Rectangle((0, 0), 1, 1, fc=c, ec='black' if c == 'white' else 'none', lw=0.5) for _, c, _ in CATS]
ax.legend(hs, [n for n, _, _ in CATS], ncol=4, frameon=False, fontsize=7.8 if REDE else 7.4, loc='upper center', bbox_to_anchor=(0.5, -0.13))
tit = 'De onde vem a renda dos mais ricos no Brasil, ano-calendário 2024'
fig.text(0.5, 0.215, tit, ha='center', fontsize=12 if REDE else 10.5)
r1, r05, r01 = R['1%'], R['0,5%'], R['0,1%']
fig.text(0.04, 0.008,
 'Fonte: Receita Federal, Grandes Números do IRPF 2025 (ano-calendário 2024), Tabela 8 (declarações por faixa de rendimentos totais em salários mínimos); '
 'IBGE, PNAD Contínua 2024 (SIDRA 6407) para a população adulta. Notas: (1) Renda total = rendimentos tributáveis + sujeitos à tributação exclusiva + isentos e '
 'não tributáveis, como declarados no IRPF (a unidade é a declaração; rendimentos de dependentes entram na do titular). (2) Os grupos são frações da população '
 'adulta (18 anos ou mais, 160,8 milhões), não dos declarantes: 1% = 1,61 milhão de pessoas, 0,5% = 804 mil, 0,1% = 161 mil; quase todos nesse topo declaram. '
 'Os declarantes foram ordenados pelas faixas de renda total (salário mínimo de 2024, R$ 1.412) e acumulados de cima para baixo; na faixa onde cai o corte, '
 'entra só a fração necessária, com a composição média da faixa, e o valor do corte é interpolado por uma Pareto dentro da faixa. '
 f'Participação na renda total declarada: 1% = {vg(float(r1["pct_renda_total_declarada"]), 1)}%, 0,5% = {vg(float(r05["pct_renda_total_declarada"]), 1)}%, '
 f'0,1% = {vg(float(r01["pct_renda_total_declarada"]), 1)}%. (3) Trabalho = rendimentos tributáveis recebidos de pessoa jurídica (salários, aposentadorias e '
 'pensões), 13º, PLR, rendimentos recebidos acumuladamente, aposentadoria isenta de maiores de 65 anos, pensão por moléstia grave, FGTS e trabalho não '
 'assalariado (carnê-leão). Lucros e dividendos = isentos (Lei 9.249/1995). Retiradas de sócio do Simples = rendimentos isentos de sócio ou titular de ME e EPP, '
 'em boa parte remuneração do trabalho de quem atua como PJ. Aplicações financeiras = renda fixa e fundos (exclusiva), renda variável, juros sobre capital próprio, '
 'poupança e bonificações em ações. Outros = demais isentos (inclui restituições de IR) e exclusivos. (4) Limitações: lucro retido nas empresas, renda de '
 'fundos exclusivos e offshore antes da Lei 14.754/2023 e rendimentos não declarados não aparecem; heranças e doações contam como renda e podem levar ao topo quem '
 'recebeu uma herança no ano. A isenção de dividendos muda a partir de 2026 (Lei 15.270/2025, imposto mínimo para altas rendas).',
 fontsize=6.4 if not REDE else 6.6, style='italic', wrap=True, va='bottom')
fig.tight_layout(rect=(0, 0.235, 0.9, 1))
fig.savefig(f'{AQUI}/grafico_composicao_renda_topo_irpf_2024' + ('_rede' if REDE else '') + '.png', dpi=200, facecolor='white')
print('ok')
