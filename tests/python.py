# python tests/python.py : steps for tests/shoot.mjs. Every exercise with its solution, its first code and an endless loop, in the Python that players get (Pyodide in the browser)
import json
C=[{k:c[k] for k in ('id','api','cases','js','genjs','py','start') if k in c} for c in json.load(open('data/challenges.json',encoding='utf8'))]
JS='''(async()=>{const C=%s,bad=[],w=new Worker('run.js');let n=0,wake,cases=0;const run=(c,code)=>new Promise((ok)=>{const id=++n;w.onmessage=(e)=>{const r=JSON.parse(e.data);if(r.id===id&&r.state==='done')ok(r)};w.postMessage(JSON.stringify({id,what:'test',lang:'py',code,c}))});
const t0=performance.now();let slow=[0,''];for(const c of C){const a=await run(c,c.py);cases+=a.total;if(!a.total||a.pass!==a.total)bad.push(`${c.id}: the solution passes ${a.pass} of ${a.total} ${a.error||''}`);if(a.ms>slow[0])slow=[Math.round(a.ms),c.id];const s=c.start?.py??c.start;if(typeof s==='string'){const b=await run(c,s);if(b.total&&b.pass===b.total)bad.push(c.id+': the first code passes already');}}
return JSON.stringify({exercises:C.length,cases,bad,seconds:Math.round((performance.now()-t0)/1000),slow})})()'''%json.dumps(C,ensure_ascii=True)
json.dump([{"size":[1280,760],"mobile":False},{"url":"http://127.0.0.1:8151/?seed=moss&shoot&half","settle":3000},{"eval":JS}],open('build/py.json','w'))
