"""Benchmark runner: no fabricated results; model must be running."""
import argparse
import asyncio
import csv
import json
from pathlib import Path
from backend.services.pipeline import explain_term
from backend.db.session import init_db, AsyncSessionLocal

ROOT=Path(__file__).resolve().parents[1]

async def evaluate(mode: str, output: Path, limit: int):
    await init_db()
    cases=json.loads((ROOT/'data/benchmark/questions.json').read_text(encoding='utf-8'))[:limit]
    rows=[]
    async with AsyncSessionLocal() as db:
        for idx, case in enumerate(cases):
            try:
                result=await explain_term(case['term'], mode, db, question=case['question'], save=False)
                answer=result['answer'].lower()
                expected=case['expected_keywords']
                matches=sum(word.lower() in answer for word in expected)
                rows.append({'id':case['id'],'mode':mode,'term':case['term'], 'split':case['split'], 'keyword_recall':round(matches/max(1,len(expected)),3), 'valid':result['validation_passed'], 'critic_score':result.get('critic_score'), 'latency_s':result['latency_s'],'answer':result['answer'], 'error':''})
            except Exception as exc:
                rows.append({'id':case['id'],'mode':mode,'term':case['term'],'split':case['split'],'keyword_recall':'','valid':'','critic_score':'','latency_s':'','answer':'','error':type(exc).__name__+': '+str(exc)[:180]})
            print(f'{idx+1}/{len(cases)} {case["id"]} {mode}', flush=True)
    output.parent.mkdir(parents=True,exist_ok=True)
    with output.open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=['id','mode','term','split','keyword_recall','valid','critic_score','latency_s','answer','error']);writer.writeheader();writer.writerows(rows)
    print('Saved raw results:', output)
    print('Note: keyword_recall is a limited proxy; human factuality review is required.')

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--mode',choices=['baseline','rag','full'],default='baseline')
    p.add_argument('--limit',type=int,default=10)
    p.add_argument('--output',type=Path,default=ROOT/'data'/'benchmark'/'results.csv')
    a=p.parse_args()
    asyncio.run(evaluate(a.mode,a.output,a.limit))
