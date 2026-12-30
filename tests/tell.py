# python tests/tell.py : three step files for tests/shoot.mjs, in which the story plays all chapters by itself, in light, dark and on a phone
import json
C=json.load(open('data/chapters.json',encoding='utf8')); W=open('tests/tell.js',encoding='utf8').read(); seeds=['moss-harbour-2210','quiet-river-77','iron-delta-9051']
load=[sum(1+3*('look' in s)+4*('code' in s)+1.5*('goal' in s) for s in c['steps']) for c in C]; part=[[],[],[]]; full=[0,0,0]
for c in sorted(range(len(C)),key=lambda c:-load[c]): w=full.index(min(full)); part[w].append(c); full[w]+=load[c]   # about the same work for each
for w in range(3):
    size=[[1440,810],[1440,810],[390,780]][w]; s=[{"size":size,"mobile":w==2},{"url":f"http://127.0.0.1:{8133+w}/?seed={seeds[w]}&shoot&half&all&quiet{'&dark' if w==1 else ''}","settle":6000},{"eval":W+";1"}]
    s+=[{"eval":f"tell({c},{json.dumps(C[c]['steps'],ensure_ascii=True)})"} for c in sorted(part[w])]; 
    if w!=1: s+=[{"eval":open('tests/take.js',encoding='utf8').read()+';1'},{"eval":'take()'}]
    own='{"ch":4,"i":2,"done":4,"seed":"quiet-river-77"}'; s+=[{"eval":f"localStorage.setItem('inkwork-2',{json.dumps(own)});1"},{"url":f"http://127.0.0.1:{8133+w}/?dev&shoot&half","settle":4000},{"eval":open('tests/dev.js',encoding='utf8').read()+';1'},{"eval":f'dev({json.dumps(own)})'}] if w!=0 else []
    json.dump(s,open(f'build/t{w}.json','w'))
