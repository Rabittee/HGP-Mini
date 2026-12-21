from demo import ask, here
import json
import sys

folder = here / 'graph'
folder.mkdir(exist_ok=True)
def save(name, text):
    (folder/name).write_text(text, encoding='utf8')

def request(name, prompt):
    record = ask(prompt, folder/(name+'.log'))
    save(name+'.txt', record)
    return record.split('\n\n回答：',1)[1].strip()

chat = '我叫小满，住在南京，喜欢喝三分糖奶茶。我的朋友叫小林，小林喜欢喝全糖奶茶。'
save('01_原话.txt', chat)
def build(raw):
    edges = []
    for row in raw.splitlines():
        a,r,b = [x.strip() for x in row.split('|')]
        if a == b and r == '叫':
            continue
        if r not in ('叫','住在','喜欢喝','朋友') or a not in chat or b not in chat:
            raise ValueError(row)
        edges.append([a,r,b])
    save('03_记忆图.json',json.dumps(edges,ensure_ascii=False,indent=2))

def query():
    edges = json.loads((folder/'03_记忆图.json').read_text(encoding='utf8'))
    def step(a,r):
        options = {y for x,t,y in edges if x==a and t==r}
        if r=='朋友':
            options.update(x for x,t,y in edges if y==a and t==r)
        if len(options)!=1:
            raise ValueError((a,r,options))
        return options.pop()
    question = '我的朋友喜欢喝几分糖的奶茶？'
    # 演示固定问题，预先指定关系顺序，具体人名和答案从图中查。
    current = '我'
    trail = []
    for relation in ('叫','朋友','喜欢喝'):
        target = step(current,relation)
        trail.append(f'{current} → {relation} → {target}')
        current = target
    evidence = '\n'.join(trail)
    save('04_查找过程.txt',evidence)
    print(evidence,flush=True)
    request('05_回答','根据以下关系用一句中文简短回答，保留原来的甜度说法。\n'+evidence+'\n问题：'+question)

if __name__ == '__main__':
    if 'replay' in sys.argv:
        raw = (folder/'02_提取.txt').read_text(encoding='utf8').split('\n\n回答：',1)[1]
    else:
        raw = request('02_提取', '从原文提取人物关系。每行按 主体|关系|对象 输出。第一行写 我|叫|姓名，后面用真实姓名代替我。关系只能用：叫、住在、喜欢喝、朋友。饮品保留甜度。不要解释。\n原文：'+chat)
    build(raw)
    query()
