from route import here, out, session, questions, json
import sys

edges = json.loads((here/'graph'/'03_记忆图.json').read_text(encoding='utf8'))
def options(node):
    paths = {}
    for a,r,b in edges:
        if a==node:
            paths[r]=b
        if r=='朋友' and b==node:
            paths[r]=a
    return paths

def replay(q, plan):
    node = '我'
    lines = [q,plan]
    for rel in plan.split('→'):
        rel = rel.strip()
        if rel not in options(node):
            lines.append(f'中止：从{node}不能走“{rel}”')
            break
        nxt = options(node)[rel]
        lines.append(f'{node} → {rel} → {nxt}')
        node = nxt
    return '\n'.join(lines)

def walk(i, q, ask, reminder=''):
    node = '我'
    trace = []
    for step in range(1,6):
        paths = options(node)
        if not paths:
            break
        choices = list(paths)+['停止']
        prompt = (reminder+'请根据问题选择下一步，只走一步。目标已找到就选停止。\n'
                  f'问题：{q}\n已走过：'+('；'.join(trace) or '无')+f'\n当前位置：{node}\n'
                  +'选项：'+'、'.join(choices)+'\n只输出一个选项原文，不解释。')
        rel = ask(f'{i}_第{step}步',prompt)
        if rel=='停止':
            break
        if rel not in paths:
            return trace+[f'无法执行：{rel}'],False
        nxt = paths[rel]
        trace.append(f'{node} → {rel} → {nxt}')
        print(trace[-1],flush=True)
        node = nxt
    return trace,True

if __name__=='__main__':
    plans=json.loads((out/'plans.json').read_text(encoding='utf8'))
    (out/'整条路线验证.txt').write_text('\n\n'.join(map(replay,questions,plans)),encoding='utf8')
    reminder = ''
    if 'focus' in sys.argv:
        reminder = '先确认问的是谁，再查这个人的信息。若当前位置还不是要查的人，先找到那个人。\n'
        out = out/'先找人'
        out.mkdir(exist_ok=True)
        import route
        route.out = out
    with session('逐步选择') as ask:
        for i,q in enumerate(questions,1):
            trail,valid=walk(i,q,ask,reminder)
            evidence='\n'.join(trail)
            (out/f'{i}_查找.txt').write_text(q+'\n'+evidence,encoding='utf8')
            if valid:
                ask(f'{i}_回答','只根据下列记录简短回答，信息不足就说不知道。\n'+evidence+'\n问题：'+q)
