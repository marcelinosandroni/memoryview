#!/usr/bin/env python3
"""Gera index.html (dashboard memoria-mac) no design system MATRIX do portfolio/sdd-ai-stack."""
import json,os,html
HERE=os.path.dirname(os.path.abspath(__file__))
snap=json.load(open(HERE+'/snapshot.json'))
ins=json.load(open(HERE+'/insights.json')) if os.path.exists(HERE+'/insights.json') else {'resumo':'','insights':[]}
rows=snap['rows']; tot=sum(r['mb'] for r in rows)
e=html.escape
def bar_col(i):
    return 'var(--color-tertiary)' if i>0 else 'var(--color-primary)'
def members(ms,maxmb):
    out=''
    for m in ms[:25]:
        out+=f'''<div class="mrow"><span class="mname">{e(m['name'])}</span><span class="mtrack"><span class="mbar" style="width:{max(2,m['mb']/maxmb*100):.1f}%"></span></span><span class="mmb">{m['mb']/1024:.2f} GB</span></div>'''
    if len(ms)>25: out+=f'<div class="more">+{len(ms)-25} menores</div>'
    return out
def row_html(r,i):
    mb=r['mb']; maxm=max(m['mb'] for m in r['members']) or 1
    ic=r.get('icon')
    ico=f'<img src="{ic}" alt="" class="ico-img">' if ic else f'<div class="ico-tile">{r["name"][0].upper()}</div>'
    return f'''<div class="row{' top' if i==0 else ''}" data-idx="{i}">
  <div class="rank">{i+1:02d}</div>
  <div class="ico">{ico}</div>
  <div class="info">
    <div class="top2"><span class="name">{e(r['name'])}</span><span class="mb">{mb/1024:.2f} GB <span class="chev">▾</span></span></div>
    <div class="barwrap"><div class="bar" style="width:{max(2,mb/rows[0]['mb']*100):.1f}%;background:{bar_col(i)}"></div></div>
    <div class="sub">{r['n']} processos · {mb/tot*100:.1f}% do total · clique para detalhar</div>
    <div class="details">{members(r['members'],maxm)}</div>
  </div>
</div>'''
def ins_html():
    items=''
    RISK={'baixo':'mint','medio':'warn','alto':'err'}
    RISK_LABEL={'baixo':'baixo','medio':'médio','alto':'alto'}
    for it in ins.get('insights',[]):
        rk=it.get('risco','baixo'); cls=RISK.get(rk,'mint')
        cmd=it.get('comando') or ''
        cmdblock=f'''<div class="cmd"><code>{e(cmd)}</code><button class="copy" data-cmd="{e(cmd)}">copiar</button></div>''' if cmd else ''
        items+=f'''<article class="ins">
  <div class="ins-head"><span class="badge badge-target">{e(it.get('alvo',''))}</span><span class="badge badge-{cls}">risco {e(RISK_LABEL.get(rk,rk))}</span><span class="gain">−{float(it.get('ganho_gb',0)):.1f} GB</span></div>
  <h3>{e(it.get('titulo',''))}</h3>
  <p>{e(it.get('acao',''))}</p>
  {cmdblock}
</article>'''
    return items
segs=''; off=0
PALS=['var(--color-primary)','var(--color-tertiary)','var(--color-secondary)','var(--color-container-high)']
def segcol(i): return PALS[i] if i<3 else 'var(--color-surface-container-high)'
for i,r in enumerate(rows):
    f=r['mb']/tot*100
    segs+=f'<circle r="15.9" cx="21" cy="21" fill="none" stroke="{segcol(i)}" stroke-width="4.5" stroke-dasharray="{f:.2f} {100-f:.2f}" stroke-dashoffset="{25-off:.2f}"/>'
    off+=f
dialog = os.environ.get('MEM_DIALOG')
out=f'''<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>MemoryView — memória do Mac</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&family=Playfair+Display:ital,wght@0,500;1,500&display=swap" rel="stylesheet">
<style>
:root{{
 --color-surface-base:#0a0d12; --color-surface:#111319; --color-surface-raised:#11151c; --color-surface-overlay:#181e27;
 --color-container:#1d2025; --color-container-high:#272a30; --color-container-highest:#32353b;
 --color-border-subtle:#1e2633; --color-border-prominent:#2d384b;
 --color-text-primary:#f4f1ea; --color-text-secondary:#94a3b8; --color-text-muted:#56657a;
 --color-primary:#baf336; --color-on-primary:#0a0d12; --color-primary-glow:rgba(186,243,54,.12);
 --color-secondary:#34d399; --color-secondary-glow:rgba(52,211,153,.12);
 --color-tertiary:#93c5fd; --color-error:#ffb4ab; --color-on-error:#690005;
 --font-sans:'Manrope',ui-sans-serif,system-ui,sans-serif; --font-mono:'JetBrains Mono',ui-monospace,SFMono-Regular,monospace;
 --radius:4px;
}}
*{{box-sizing:border-box}}
html,body{{margin:0;background:var(--color-surface-base);color:var(--color-text-primary);font-family:var(--font-sans);font-size:15px;line-height:24px;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:960px;margin:0 auto;padding:32px 24px 64px}}
.lbl{{font-family:var(--font-mono);font-size:11px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:var(--color-text-secondary);opacity:.85}}
h1{{font-size:32px;line-height:40px;font-weight:700;letter-spacing:-.02em;margin:6px 0 2px}}
h1 em{{font-style:italic;font-family:'Playfair Display',Georgia,serif;font-weight:500;color:var(--color-primary)}}
.ts{{font-family:var(--font-mono);font-size:11px;letter-spacing:.06em;text-transform:uppercase;color:var(--color-text-muted);margin-bottom:28px}}
.panel{{background:var(--color-surface-raised);border:1px solid var(--color-border-subtle);border-radius:var(--radius);padding:20px}}
.head{{display:grid;grid-template-columns:auto 1fr;gap:24px;align-items:center;margin-bottom:12px}}
.donutwrap{{position:relative;width:112px;height:112px}}
.donut{{width:112px;height:112px;transform:rotate(-90deg)}}
.donutc{{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center}}
.donutc b{{font-size:22px;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums}}
.donutc span{{font-family:var(--font-mono);font-size:10px;letter-spacing:.06em;text-transform:uppercase;color:var(--color-text-muted)}}
.kpis{{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}}
.kpi{{background:var(--color-surface);border:1px solid var(--color-border-subtle);border-radius:var(--radius);padding:14px 16px}}
.kpi .v{{font-size:24px;font-weight:700;letter-spacing:-.02em;font-variant-numeric:tabular-nums}}
.kpi .v small{{font-size:13px;font-weight:500;color:var(--color-text-secondary);letter-spacing:0}}
.kpi .l{{font-family:var(--font-mono);font-size:10px;letter-spacing:.06em;text-transform:uppercase;color:var(--color-text-muted);margin-top:2px}}
.track{{height:4px;background:var(--color-surface-base);border-radius:99px;margin-top:10px;overflow:hidden}}
.fill{{height:100%;border-radius:99px}}
.f-lime{{background:var(--color-primary)}} .f-mint{{background:var(--color-secondary)}} .f-slate{{background:var(--color-tertiary)}}
.sec{{margin-top:36px}}
.sec-head{{display:flex;align-items:baseline;justify-content:space-between;gap:12px;margin-bottom:12px}}
.sec-head h2{{font-size:18px;font-weight:600;letter-spacing:-.01em;margin:0}}
.panel.insights{{padding:20px}}
.resumo{{font-size:15px;color:var(--color-text-secondary);margin:0 0 18px;padding-left:12px;border-left:2px solid var(--color-primary)}}
.ins-grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px}}
.ins{{min-width:0;background:var(--color-surface);border:1px solid var(--color-border-subtle);border-radius:var(--radius);padding:16px;display:flex;flex-direction:column;gap:8px}}
.ins-head{{display:flex;align-items:center;gap:6px;flex-wrap:wrap}}
.badge{{font-family:var(--font-mono);font-size:10px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;padding:2px 7px;border-radius:2px;border:1px solid transparent}}
.badge-target{{background:var(--color-surface-overlay);border-color:var(--color-border-prominent);color:var(--color-text-secondary)}}
.badge-mint{{background:var(--color-secondary-glow);color:var(--color-secondary);border-color:rgba(52,211,153,.35)}}
.badge-warn{{background:var(--color-primary-glow);color:var(--color-primary);border-color:rgba(186,243,54,.35)}}
.badge-err{{background:rgba(255,180,171,.12);color:var(--color-error);border-color:rgba(255,180,171,.35)}}
.gain{{margin-left:auto;font-family:var(--font-mono);font-size:12px;font-weight:600;color:var(--color-primary);font-variant-numeric:tabular-nums}}
.ins h3{{font-size:15px;line-height:22px;font-weight:600;margin:0}}
.ins p{{font-size:13px;line-height:20px;color:var(--color-text-secondary);margin:0}}
.cmd{{display:flex;gap:8px;align-items:center;background:var(--color-surface-base);border:1px solid var(--color-border-subtle);border-radius:var(--radius);padding:8px 10px;margin-top:auto}}
.cmd{{min-width:0}}
.cmd code{{font-family:var(--font-mono);font-size:11px;line-height:16px;color:var(--color-text-secondary);white-space:pre-wrap;word-break:break-all;min-width:0;flex:1}}
.copy{{font-family:var(--font-mono);font-size:10px;letter-spacing:.06em;text-transform:uppercase;background:transparent;color:var(--color-primary);border:1px solid var(--color-border-prominent);border-radius:2px;padding:4px 8px;cursor:pointer}}
.copy:hover{{background:var(--color-primary-glow)}}
.list{{background:var(--color-surface-raised);border:1px solid var(--color-border-subtle);border-radius:var(--radius);overflow:hidden}}
.row{{display:grid;grid-template-columns:28px 44px 1fr;gap:12px;align-items:start;padding:14px 16px;border-bottom:1px solid var(--color-border-subtle);cursor:pointer}}
.row:last-child{{border-bottom:none}}
.row:hover{{background:var(--color-surface-overlay)}}
.row.open{{background:var(--color-surface-overlay)}}
.row.top{{box-shadow:inset 2px 0 0 var(--color-primary)}}
.rank{{font-family:var(--font-mono);font-size:11px;color:var(--color-text-muted);padding-top:14px}}
.ico{{width:44px;height:44px;display:flex;align-items:center;justify-content:center}}
.ico-img{{width:40px;height:40px;border-radius:6px;object-fit:contain}}
.ico-tile{{width:38px;height:38px;border-radius:4px;background:var(--color-surface-container-high);color:var(--color-text-secondary);display:flex;align-items:center;justify-content:center;font-weight:700;font-size:15px}}
.info{{min-width:0}} .top2{{min-width:0}}
.top2{{display:flex;justify-content:space-between;align-items:baseline;gap:10px}}
.name{{font-weight:600}}
.mb{{font-family:var(--font-mono);font-size:12px;font-weight:600;color:var(--color-text-primary);font-variant-numeric:tabular-nums;white-space:nowrap}}
.chev{{display:inline-block;margin-left:4px;color:var(--color-text-muted);font-size:10px;transition:transform .15s}}
.row.open .chev{{transform:rotate(180deg)}}
.barwrap{{height:6px;background:var(--color-surface-base);border-radius:99px;margin:7px 0 5px;overflow:hidden}}
.bar{{height:100%;border-radius:99px;opacity:.85}}
.sub{{font-size:12px;line-height:18px;color:var(--color-text-secondary);opacity:.72}}
.details{{display:none;margin-top:10px;padding:10px 12px;background:var(--color-surface-base);border:1px solid var(--color-border-subtle);border-radius:var(--radius)}}
.row.open .details{{display:block}}
.mrow{{display:grid;grid-template-columns:minmax(120px,1.1fr) 1fr auto;gap:10px;align-items:center;padding:4px 0;font-size:12px}}
.mname{{color:var(--color-text-secondary);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}}
.mtrack{{height:4px;background:var(--color-surface-overlay);border-radius:99px;overflow:hidden}}
.mbar{{display:block;height:100%;background:var(--color-tertiary);opacity:.6;border-radius:99px}}
.mmb{{font-family:var(--font-mono);font-size:11px;color:var(--color-text-muted);font-variant-numeric:tabular-nums}}
.more{{font-size:11px;color:var(--color-text-muted);padding-top:4px}}
.ft{{color:var(--color-text-muted);font-size:12px;line-height:18px;margin-top:16px}}
@media(max-width:720px){{.head,.ins-grid{{grid-template-columns:1fr}}.kpis{{grid-template-columns:1fr}}}}
</style></head><body><div class="wrap">
<div class="lbl">memory / snapshot</div>
<h1>Memória do <em>Mac</em></h1>
<div class="ts">updated {snap['ts']} · 24 GB RAM · RSS somado por app</div>
<div class="panel head">
  <div class="donutwrap"><svg class="donut" viewBox="0 0 42 42">{segs}</svg>
    <div class="donutc"><b>{tot/1024:.1f} GB</b><span>rss total</span></div></div>
  <div class="kpis">
    <div class="kpi"><div class="v">{snap['used_g']} <small>/ 24 GB</small></div><div class="l">RAM em uso</div>
      <div class="track"><div class="fill f-lime" style="width:{snap['used_g']/24*100:.0f}%"></div></div></div>
    <div class="kpi"><div class="v">{snap['swap_used']/1024:.1f} <small>/ {snap['swap_total']/1024:.0f} GB</small></div><div class="l">Swap em uso</div>
      <div class="track"><div class="fill f-slate" style="width:{snap['swap_used']/snap['swap_total']*100:.0f}%"></div></div></div>
    <div class="kpi"><div class="v">{snap['unused_mb']/1024:.1f} <small>GB</small></div><div class="l">RAM ociosa</div>
      <div class="track"><div class="fill f-mint" style="width:{snap['unused_mb']/1024/24*100:.0f}%"></div></div></div>
  </div>
</div>

<div class="sec">
  <div class="sec-head"><h2>Insights de IA</h2><span class="lbl">{e(ins.get('model','deepseek-v4.1-flash'))} · {e(ins.get('generated_at',''))}</span></div>
  <div class="panel insights">
    <p class="resumo">{e(ins.get('resumo','—'))}</p>
    <div class="ins-grid">{ins_html()}</div>
  </div>
</div>

<div class="sec">
  <div class="sec-head"><h2>Consumo por app</h2><span class="lbl">clique para detalhar</span></div>
  <div class="list">{''.join(row_html(r,i) for i,r in enumerate(rows))}</div>
  <div class="ft">RSS soma páginas compartilhadas (contagem acima da RAM real). Daemons do sistema agrupados em "Sistema &amp; daemons".</div>
</div>
</div>
<script>
document.querySelectorAll('.row').forEach(function(r){{r.addEventListener('click',function(e){{if(e.target.closest('.copy'))return;r.classList.toggle('open')}})}});
document.querySelectorAll('.copy').forEach(function(b){{b.addEventListener('click',function(ev){{ev.stopPropagation();navigator.clipboard.writeText(b.dataset.cmd).then(function(){{b.textContent='copiado';setTimeout(function(){{b.textContent='copiar'}},1200)}})}})}});
</script></body></html>'''
open(HERE+'/local-report.html','w').write(out)
open(os.path.expanduser('~/dev/memoryview.html'),'w').write(out)
print('html ok',len(out))
