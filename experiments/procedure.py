"""一次教规则，关闭模型，再测试一个新的模拟订单。"""
from datetime import datetime
import json,sys
import route
from route import here,session
sys.path.insert(0,str(here.parent/'vendor/hgp'))
from store import ProcedureRule

out=here/'procedure_test'/datetime.now().strftime('%Y%m%d_%H%M%S')
out.mkdir(parents=True)
route.out=out
print(out,flush=True)
source='以后给朋友买饮料之前，先确认对方的口味，再确认预算，最后才下单。'
with session('学习') as ask:
    raw=ask('01_整理规则','请把用户的要求整理成可以重复使用的做事规则。第一行写适用场景，后面每行写一个动作，按原文顺序，不编号，不解释。\n用户：'+source)
condition,*steps=[s.strip() for s in raw.splitlines() if s.strip()]
if len(steps)!=3:
    raise ValueError('规则格式需检查')
rule=ProcedureRule.from_dict(dict(if_conditions=[condition],then_steps=steps,source_text=source))
path=out/'02_规则.json'
path.write_text(json.dumps(rule.to_dict(),ensure_ascii=False,indent=2),encoding='utf8')
