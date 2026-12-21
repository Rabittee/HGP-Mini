from split import folder, session, question
from walk import walk, options

def save(tag, data):
    (folder/(tag+'.txt')).write_text(data,encoding='utf8')
    print(tag,data,flush=True)

raw = (folder/'01_拆题.txt').read_text(encoding='utf8').split('\n\nQwen：',1)[1]
first,second = [s.strip() for s in raw.splitlines() if s.strip()]
with session('按题查找') as ask:
    trail,valid = walk('02',first,ask)
    save('03_第一问查找','\n'.join(trail))
    if not valid or not trail:
        raise ValueError('第一问没有查到有效路径')
    person = ask('04_第一问回答','根据记录回答，只输出人名，没有答案就说不知道。\n'
                 +'\n'.join(trail)+'\n问题：'+first)
    if person != trail[-1].split(' → ')[-1]:
        raise ValueError('回答与实际到达的节点不一致')
    rewritten = ask('05_代入','请用已知姓名替换待改写问题中的人物称呼或X，只输出改写后的问句，不回答。'
                    +f'\n已知：{first} 答：{person}\n待改写：{second}')
    if person not in rewritten:
        raise ValueError('第二问未包含查到的姓名')
    choices=options(person)
    rel=ask('06_第二问选路','请根据问题选择下一步，只走一步。目标已找到就选停止。\n'
            +f'问题：{rewritten}\n已走过：无\n当前位置：{person}\n选项：'
            +'、'.join(list(choices)+['停止'])+'\n只输出一个选项原文，不解释。')
    if rel not in choices:
        raise ValueError('没有选到可走的关系')
    fact=f'{person} → {rel} → {choices[rel]}'
    save('07_第二问查找',fact)
    answer=ask('08_第二问回答',f'只根据记录简短回答，信息不足就说不知道。\n{fact}\n问题：{rewritten}')
    ask('09_最终回答',f'根据两次问答回答原问题，包含人名和饮品。\n{first} {person}\n{rewritten} {answer}\n原问题：{question}')
