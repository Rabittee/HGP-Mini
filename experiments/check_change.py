"""独立进程重新读取图。只将问题需要的时间段交给 Qwen。"""
import json
import route
from route import here, session

out = here/'change_test'
route.out = out
history = json.loads((out/'02_带历史的图.json').read_text(encoding='utf8'))
original = json.loads((here/'graph'/'03_记忆图.json').read_text(encoding='utf8'))

def snapshot(t):
    return [r['edge'] for r in history if r['start']<=t and (r['end'] is None or t<r['end'])]

assert snapshot(1)==original
assert [e for e in snapshot(2) if e in original]==[e for e in original if e[:2]!=['小林','喜欢喝']]
assert len(snapshot(2))==len(original)
names = {a for a,r,b in original if r=='喜欢喝'}
questions = ['小林以前喜欢喝什么？','小林现在喜欢喝什么？','小林的饮食偏好发生了什么变化？','小满现在喜欢喝什么？']
with session('回查') as ask:
    for i,q in enumerate(questions,3):
        person, = [n for n in names if n in q]
        times = [1,2] if '变化' in q else [1] if '以前' in q else [2]
        evidence = []
        for t in times:
            drink, = [b for a,r,b in snapshot(t) if a==person and r=='喜欢喝']
            evidence.append(('以前' if t==1 else '现在')+'：'+person+'喜欢喝'+drink)
        print(q,evidence,flush=True)
        ask(f'{i:02}_问答','只根据以下记录回答问题，简短回答，保留甜度和饮品全名。\n'+'\n'.join(evidence)+'\n问题：'+q)
