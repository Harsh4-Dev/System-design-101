# python tests/walk.py [turn] : three step files for tests/shoot.mjs, eight chapters each, in light, dark and on a phone; a picture near the middle and at the end of each chapter
import json, sys
C=json.load(open('data/chapters.json',encoding='utf8')); W=open('tests/walk.js',encoding='utf8').read(); turn=int(sys.argv[1]) if len(sys.argv)>1 else 0; pics=len(sys.argv)<3; seeds=['moss-harbour-2210','quiet-river-77','iron-delta-9051']
for w in range(3):
    kind=(w+turn)%3; tag='LDP'[kind]; size=[[1440,810],[1440,810],[390,780]][kind]; s=[{"size":size,"mobile":kind==2},{"url":f"http://127.0.0.1:{8123+w}/?seed={seeds[kind]}&shoot&half&all{'&dark' if kind==1 else ''}","settle":6000},{"eval":W+";1"},{"eval":"ink('go 0 0 .8')&&0"}]
    for c in range(w,len(C),3):
        n=len(C[c]['steps']); mid=n//2; J=json.dumps(C[c]['steps'],ensure_ascii=True)
        s+=[{"eval":f"window.S={J};walk({c},S,0,{mid})"}]; 
        if pics: s+=[{"wait":900},{"shot":f"build/see/in/walk{tag}{c:02d}a.png"}]
        s+=[{"eval":f"walk({c},S,{mid},{n-1})"}]
        if pics: s+=[{"wait":900},{"shot":f"build/see/in/walk{tag}{c:02d}b.png"}]
        s+=[{"eval":f"walk({c},S,{n-1})"}]
    json.dump(s,open(f'build/w{w}.json','w'))
