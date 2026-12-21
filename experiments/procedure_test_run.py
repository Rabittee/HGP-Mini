"""对照实验只生成文本，不连接任何下单服务。参数是 procedure.py 输出的目录名。"""
import sys,json
import route
from route import here,session
sys.path.insert(0,str(here.parent/'vendor/hgp'))
from store import ProcedureRule

out=here/'procedure_test'/sys.argv[1]
route.out=out
rule=ProcedureRule.from_dict(json.loads((out/'02_规则.json').read_text(encoding='utf8')))
steps=[item['text'] for item in rule.tree['steps']]
records=json.loads((here/'change_test/02_带历史的图.json').read_text(encoding='utf8'))
drink,=[e['edge'][2] for e in records if e['end'] is None and e['edge'][:2]==['小林','喜欢喝']]
task='我是小满，今天想给朋友小林买一杯奶茶。'
info=f'以前的记录：小林平时喜欢喝{drink}。'
updates=['今天还没问过小林，也没定预算。','小林刚确认今天要无糖奶茶，预算还没定。','小林确认要无糖奶茶，预算已定为20元，店里这杯无糖奶茶售价18元。']
if 'choose' in sys.argv:
    with session('选择动作') as ask:
        for i,status in enumerate(updates,1):
            ask(f'08_选动作{i}', task+'\n'+info+'\n用户规定的顺序：'+' → '.join(steps)+
                '。\n今天的进度：'+status+'\n根据进度，跳过已经完成的步骤，选择第一个尚未完成的动作。仅输出该动作的原文，不解释。')
    sys.exit()
with session('模拟') as ask:
    applies=ask('03_适用判断',rule.if_conditions[0]+'\n新任务：'+task+'\n这条规则适用于新任务吗？只回答适用或不适用。')
    log=[]
    for i,status in enumerate(updates,1):
        for show in (False,True):
            if show and applies.strip('。')!='适用':
                continue
            tag='有规则' if show else '无规则'
            guide='用户规定的顺序：'+' → '.join(steps)+'。\n' if show else ''
            answer=ask(f'0{i+3}_'+tag,task+'\n'+info+'\n'+guide+'今天的进度：'+status+
                       '\n我下一步该做什么？只给一个具体的下一步建议，用一句话。')
            log.append([status,tag,answer])
    (out/'07_对照结果.txt').write_text('\n\n'.join('  '.join(row) for row in log),encoding='utf8')
