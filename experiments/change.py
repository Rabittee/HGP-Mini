"""小范围测试：同一人明确说从一种饮品改喝另一种。"""
import json
import route
from route import here, session

out = here/'change_test'
out.mkdir(exist_ok=True)
route.out = out
source = here/'graph'/'03_记忆图.json'
news = '小林最近开始减肥了，他现在不喝全糖奶茶了，改喝无糖奶茶。'

def update():
    with session('提取') as ask:
        raw = ask('01_提取', '从消息中提取饮品偏好的变化，按 姓名|以前的饮品|现在的饮品 输出一行。'
                  '保留甜度和饮品全名，直接复制原文中的词，不要解释。\n消息：'+news)
    person,old,new = (s.strip() for s in raw.split('|'))
    edges = json.loads(source.read_text(encoding='utf8'))
    old_edge = [person,'喜欢喝',old]
    if (edges.count(old_edge)!=1 or not new or old==new or
        f'不喝{old}了，改喝{new}' not in news or person not in news):
        raise ValueError('未匹配原图和明确的替换语句，暂停更新')
    history = [dict(edge=e,start=1,end=2 if e==old_edge else None) for e in edges]
    history.append(dict(edge=[person,'喜欢喝',new],start=2,end=None))
    (out/'02_带历史的图.json').write_text(json.dumps(history,ensure_ascii=False,indent=2),encoding='utf8')
    print('已保存副本',old_edge,'=>',history[-1]['edge'])

if __name__=='__main__':
    update()
