#!/usr/bin/env python3
"""Coleta uso de memoria por app no macOS -> snapshot.json"""
import subprocess,re,os,plistlib,base64,json,collections,glob,time
SYS={'Spotlight','ControlCenter','WindowServer','Dock','loginwindow','AppSSOAgent','SystemUIServer','Finder'}
sh=lambda c: subprocess.run(c,shell=True,capture_output=True,text=True).stdout.strip()
groups=collections.defaultdict(lambda:{'rss':0,'n':0,'bundle':None,'members':[]})
out=subprocess.run(['ps','-eo','pid,rss,comm'],capture_output=True,text=True).stdout
for line in out.splitlines()[1:]:
    m=re.match(r'\s*(\d+)\s+(\d+)\s+(.*)$',line)
    if not m: continue
    pid,rss,comm=int(m.group(1)),int(m.group(2)),m.group(3).strip()
    mm=re.search(r'^(.*?\.app)(?:/|$)',comm)
    b,name=(mm.group(1),os.path.basename(mm.group(1))[:-4]) if mm else (None,os.path.basename(comm))
    if b and not os.path.exists(b):
        c=os.path.join('/Applications',os.path.basename(b))
        if os.path.exists(c): b=c
    g=groups[name]; g['rss']+=rss; g['n']+=1
    g['members'].append((os.path.basename(comm),rss/1024,pid))
    if b and not g['bundle']: g['bundle']=b
items=[]
for k,v in groups.items():
    if v['rss']/1024<10: continue
    agg=collections.defaultdict(lambda:[0,0,[]])
    for nm,mb,pid in v['members']:
        a=agg[nm]; a[0]+=mb; a[1]+=1; a[2].append(pid)
    mem=sorted([{'name':n,'mb':x[0],'n':x[1],'pids':x[2]} for n,x in agg.items()],key=lambda y:-y['mb'])
    items.append({'name':k,'rss_mb':v['rss']/1024,'n':v['n'],'bundle':v['bundle'],'members':mem})
items.sort(key=lambda x:-x['rss_mb'])
def icon_b64(bundle):
    if not bundle: return None
    try:
        pl=plistlib.load(open(os.path.join(bundle,'Contents','Info.plist'),'rb'))
        ic=pl.get('CFBundleIconFile') or pl.get('CFBundleIconName'); rp=os.path.join(bundle,'Contents','Resources')
        cands=[os.path.join(rp,ic if ic.endswith('.icns') else ic+'.icns')] if ic else []
        cands+=glob.glob(os.path.join(rp,'*.icns'))
        icns=next((c for c in cands if os.path.exists(c)),None)
        if not icns: return None
        png='/tmp/_ico_%s.png'%abs(hash(icns))
        subprocess.run(['sips','-s','format','png','-Z','128',icns,'--out',png],capture_output=True)
        if not os.path.exists(png): return None
        b=base64.b64encode(open(png,'rb').read()).decode(); os.remove(png)
        return 'data:image/png;base64,'+b if len(b)<400000 else None
    except Exception: return None
for i in items[:20]: i['icon']=icon_b64(i['bundle'])
apps=[i for i in items if i['bundle'] and i['name'] not in SYS]
sysi=[i for i in items if not i['bundle'] or i['name'] in SYS]
apps.sort(key=lambda x:-x['rss_mb']); top=apps[:14]; rest=apps[14:]
sysmem={}
for i in sysi:
    for m in i['members']:
        e=sysmem.setdefault(m['name'],[0,0]); e[0]+=m['mb']; e[1]+=m['n']
rows=[{'name':i['name'],'mb':i['rss_mb'],'n':i['n'],'icon':i.get('icon'),'members':i['members']} for i in top]
rows.append({'name':'Sistema & daemons','mb':sum(i['rss_mb'] for i in sysi),'n':sum(i['n'] for i in sysi),'icon':None,
             'members':sorted([{'name':k,'mb':v[0],'n':v[1],'pids':[]} for k,v in sysmem.items()],key=lambda x:-x['mb'])})
if rest:
    rows.append({'name':'Outros apps','mb':sum(i['rss_mb'] for i in rest),'n':sum(i['n'] for i in rest),'icon':None,
                 'members':[{'name':i['name'],'mb':i['rss_mb'],'n':i['n'],'pids':[]} for i in rest]})
rows.sort(key=lambda r:-r['mb'])
phys=sh("top -l 1 -n 0 | grep PhysMem"); mm=re.search(r'(\d+)G used.*?(\d+)M unused',phys)
used_g=int(mm.group(1)); unused_m=int(mm.group(2))
sw=re.search(r'total = ([\d.]+)M\s+used = ([\d.]+)M',sh("sysctl -n vm.swapusage")); swt,swu=float(sw.group(1)),float(sw.group(2))
snap={'ts':time.strftime('%d/%m/%Y %H:%M:%S'),'rows':rows,'used_g':used_g,'unused_mb':unused_m,'swap_total':swt,'swap_used':swu,'total_gb':24,
      'compress_mb':int(re.search(r'(\d+)M compressor',phys).group(1)) if re.search(r'(\d+)M compressor',phys) else 0,
      'wired_mb':int(re.search(r'(\d+)M wired',phys).group(1)) if re.search(r'(\d+)M wired',phys) else 0}
json.dump(snap,open(os.path.dirname(os.path.abspath(__file__))+'/snapshot.json','w'))
print('snapshot ok', len(rows), 'grupos', round(sum(r['mb'] for r in rows)))
