"""Baixa os dados brutos para dados_brutos/ (fora do Git).
1) Receita Federal — Grandes Números do IRPF 2025 (ano-calendário 2024), planilha de tabelas (~19 MB).
   O servidor do gov.br costuma cortar o download no meio: o script retoma (HTTP Range) até completar e confere o SHA-256.
2) IBGE — PNAD Contínua 2024, população por grupos de idade (SIDRA, tabela 6407), para a população adulta.
Uso: python3 baixa_dados.py"""
import hashlib, json, os, time, urllib.request

AQUI = os.path.dirname(os.path.abspath(__file__))
DEST = os.path.join(AQUI, 'dados_brutos')
os.makedirs(DEST, exist_ok=True)
UA = {'User-Agent': 'Mozilla/5.0'}

IRPF_URL = ('https://www.gov.br/receitafederal/pt-br/centrais-de-conteudo/publicacoes/estudos/imposto-de-renda/estudos-por-ano/'
            'grandes-numeros-do-IRPF-2008-a-2025/grandes-numeros-do-irpf-2025-ano-calendario-2024-tabelas')
IRPF_ARQ = os.path.join(DEST, 'gn_irpf_2025_ac2024_tabelas.xlsx')
IRPF_SHA = '11c257affb3d00dce5de63baae86924213e2ffe0a36a76176c697358b5098334'   # versão usada (baixada em 12/2026)
SIDRA_URL = 'https://apisidra.ibge.gov.br/values/t/6407/n1/all/v/606/p/2024/c58/all'
SIDRA_ARQ = os.path.join(DEST, 'sidra_6407_pop_idade_2024.json')


def baixa_com_retomada(url, arq, tentativas=30):
    for i in range(tentativas):
        ja = os.path.getsize(arq) if os.path.exists(arq) else 0
        req = urllib.request.Request(url, headers=dict(UA, **({'Range': f'bytes={ja}-'} if ja else {})))
        try:
            with urllib.request.urlopen(req, timeout=120) as r, open(arq, 'ab' if ja else 'wb') as f:
                total = r.headers.get('Content-Range', '').split('/')[-1] or r.headers.get('Content-Length')
                while True:
                    b = r.read(1 << 20)
                    if not b: break
                    f.write(b)
            if total and total.isdigit() and os.path.getsize(arq) >= int(total):
                return
        except Exception as e:
            print(f'  tentativa {i + 1}: {type(e).__name__}, retomando de {os.path.getsize(arq) if os.path.exists(arq) else 0} bytes')
            time.sleep(2)
    raise SystemExit('não consegui completar o download')


if not os.path.exists(IRPF_ARQ) or hashlib.sha256(open(IRPF_ARQ, 'rb').read()).hexdigest() != IRPF_SHA:
    print('Baixando Grandes Números do IRPF 2025...')
    if os.path.exists(IRPF_ARQ): os.remove(IRPF_ARQ)
    baixa_com_retomada(IRPF_URL, IRPF_ARQ)
sha = hashlib.sha256(open(IRPF_ARQ, 'rb').read()).hexdigest()
print('IRPF ok' if sha == IRPF_SHA else f'AVISO: SHA-256 diferente ({sha}); a Receita pode ter republicado a planilha.')

print('Baixando população (SIDRA 6407)...')
with urllib.request.urlopen(urllib.request.Request(SIDRA_URL, headers=UA), timeout=60) as r:
    open(SIDRA_ARQ, 'wb').write(r.read())
print('SIDRA ok')
