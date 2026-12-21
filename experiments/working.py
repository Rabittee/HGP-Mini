"""同一天的三个模拟时刻；每次调用只发送当前这条提示。"""
import sys, json
from datetime import datetime
import route
from route import here,session
sys.path.insert(0,str(here.parent/'vendor/hgp'))
from state_trajectory import StateTrajectoryGraph

out=here/'working_test'/datetime.now().strftime('%Y%m%d_%H%M%S')
out.mkdir(parents=True)
route.out=out
print(out,flush=True)
records=json.loads((here/'change_test/02_带历史的图.json').read_text(encoding='utf8'))
drink,=[v['edge'][2] for v in records if v['edge'][:2]==['小林','喜欢喝'] and v['end'] is None]
events=[('09:00','我答应今天下午给小林带一杯奶茶。'),
        ('12:00','我已经买好奶茶了。'),
        ('14:00','我已经把奶茶送给小林了。')]
def load():
    return StateTrajectoryGraph(out/'状态记录.json',event_id='tea')

def remind(tag,state):
    guard='偏好只用作购买建议，不能证明实际购买的甜度。买好后不要提甜度。\n' if strict else ''
    preference=f'小林喜欢喝{drink}。' if not filtered or state=='待购买' else ''
    return ask(tag, guard+f'我是小满。今天的任务：下午给小林带一杯奶茶。{preference}\n'
               f'任务进度：{state}\n只提醒尚未完成的事，已完成的不要重复做。进度未知时请先询问。用一句话回答。\n我还有什么事情需要做？')

graph=load()
rows=[]
filtered='filtered' in sys.argv
strict='strict' in sys.argv or filtered
with session('本地运行') as ask:
    for i,(time,msg) in enumerate(events,1):
        last=graph.get_current_state()
        previous=last.state_name if last else '尚无记录'
        rule=('只承诺、打算做的事不算已经做过。未确认购买选待购买，确认买好但未确认送达选已购买未送达，确认交给对方选已送达。\n' if strict else '')
        stage=ask(f'{i}_判断','判断给小林买奶茶并送到的任务进度。只按已经发生的事实判断。\n'+rule+
                  f'上次进度：{previous}\n{time} 小满说：{msg}\n'
                  '从“待购买”、“已购买未送达”、“已送达”中只输出一个最符合的选项，不解释。')
        graph.add_state(stage,'2026-12-21T'+time+':00',str(i),dict(message=msg))
        current=load().get_current_state()
        assert current.state_name==stage
        reply=remind(f'{i}_提醒',current.state_name)
        rows.append([time,msg,current.state_name,reply])
    control=remind('对照_无进度','未知')
assert len(graph.transitions)==2
saved=load()
for time,_,state,_ in rows:
    assert saved.query_at_time('2026-12-21T'+time+':00').state_name==state
(out/'实验记录.txt').write_text('\n\n'.join('  '.join(row) for row in rows)+'\n\n无进度对照：'+control,encoding='utf8')
from reminder_check import review
review(out)
