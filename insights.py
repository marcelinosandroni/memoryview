#!/usr/bin/env python3
"""Chama opencode-go (OpenAI-compatible) e gera insights de memoria em JSON."""
import json,os,re,urllib.request,sys,time
HERE=os.path.dirname(os.path.abspath(__file__))
KEYFILE=os.path.expanduser('~/.config/memoria-mac/opencode.key')
def get_key():
    if os.path.exists(KEYFILE):
        k=open(KEYFILE).read().strip()
        if k: return k
    env=os.path.expanduser('~/.hermes/.env')
    if os.path.exists(env):
        for l in open(env):
            if l.startswith('OPENCODE_GO_API_KEY='): return l.split('=',1)[1].strip().strip('"')
    return os.environ.get('OPENCODE_GO_API_KEY','')
snap=json.load(open(HERE+'/snapshot.json'))
rows=snap['rows']
compact=[]
for r in rows:
    compact.append({'grupo':r['name'],'gb':round(r['mb']/1024,2),'processos':r['n'],
        'top_processos':[{'nome':m['name'],'gb':round(m['mb']/1024,2),'n':m['n']} for m in r['members'][:8]]})
payload={
 'ram_total_gb':snap['total_gb'],'ram_usada_gb':snap['used_g'],'ram_ociosa_gb':round(snap['unused_mb']/1024,1),
 'swap_usado_gb':round(snap['swap_used']/1024,1),'swap_total_gb':round(snap['swap_total']/1024,1),
 'compressor_mb':snap['compress_mb'],'wired_mb':snap['wired_mb'],'grupos':compact}
sys_prompt=("Voce e um engenheiro de performance de macOS. Recebe um retrato de uso de memoria por app/grupo "
 "(RSS somado, entao ha paginas compartilhadas contadas mais de uma vez). Devolva SOMENTE JSON valido, sem markdown, "
 "no formato: {\"resumo\":\"1-2 frases sobre o estado geral\",\"insights\":[{\"alvo\":\"nome do app/grupo\",\"titulo\":\"curto\","
 "\"acao\":\"o que fazer\",\"comando\":\"comando shell macOS concreto ou vazio\",\"ganho_gb\":numero,\"risco\":\"baixo|medio|alto\"}]}. "
 "Regras: no maximo 6 insights, ordenados por ganho_gb desc; foque em apps que o usuario controla (fechar/reiniciar, matar renderer, "
 "limpar indice do Spotlight, configurar Docker/VM, limitar abas do Chrome, desligar agentes desnecessarios). NAO sugira mexer em "
 "processos do sistema critico (WindowServer, loginwindow, kernel_task). Comandos devem ser seguros e especificos (ex: 'osascript -e "
 "\"quit app \\\"Google Chrome\\\"\"', 'kill <pid>', 'mdutil -i off /' no). ganho_gb realista (estimativa conservadora). Responda em portugues do Brasil.")
body=json.dumps({'model':'deepseek-v4.1-flash','temperature':0.2,'messages':[
 {'role':'system','content':sys_prompt},
 {'role':'user','content':json.dumps(payload,ensure_ascii=False)}]}).encode()
req=urllib.request.Request('https://opencode.ai/zen/go/v1/chat/completions',data=body,
  headers={'Content-Type':'application/json','Authorization':'Bearer '+get_key(),'User-Agent':'memoria-mac/1.0','x-opencode-session':'memoria-mac-insights'})
try:
    r=urllib.request.urlopen(req,timeout=180).read().decode()
    txt=json.loads(r)['choices'][0]['message']['content']
    m=re.search(r'\{.*\}',txt,re.S)
    data=json.loads(m.group(0))
    data['generated_at']=time.strftime('%d/%m/%Y %H:%M:%S')
    data['model']='deepseek-v4.1-flash'
    json.dump(data,open(HERE+'/insights.json','w'),ensure_ascii=False,indent=1)
    print('insights ok',len(data.get('insights',[])))
except Exception as e:
    print('insights falhou:',e,file=sys.stderr)
    if not os.path.exists(HERE+'/insights.json'):
        json.dump({'resumo':'','insights':[]},open(HERE+'/insights.json','w'))
    sys.exit(1)
