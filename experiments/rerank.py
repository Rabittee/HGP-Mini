"""用 Jan 本地模型代替 HGP 默认编码器，调用原版规则库。"""
import sys, os, json, subprocess, tempfile, urllib.request
from pathlib import Path
from datetime import datetime
import route
from route import here,worker,session
sys.path.insert(0,str(here.parent/'vendor/hgp'))
from store import ProcedureRule, ProceduralMemoryStore, EmbeddingHelper

out=here/'rerank_test'/datetime.now().strftime('%Y%m%d_%H%M%S')
out.mkdir(parents=True)
route.out=out
print(out,flush=True)
model=Path(os.getenv('JAN_EMBED',Path(os.environ['APPDATA'])/'Jan/data/llamacpp/models/sentence-transformer-mini/model.gguf')).resolve()
db=out/'rules.jsonl'
old=json.loads((here.parent/'results/procedure/02_规则.json').read_text(encoding='utf8'))
rules=[ProcedureRule.from_dict(dict(if_conditions=[cond],then_steps=steps))
       for cond,steps in [('安排出差行程',['确定出发日期','查询车次','预订车票']),
                          ('阅读学术论文',['阅读摘要','分析实验','整理笔记'])]]
rules.insert(1,ProcedureRule.from_dict(old))
task='我是小满，今天想给朋友小林买一杯奶茶。'
extra=[
 ('为朋友挑选生日礼物',['了解兴趣','设定预算','包装礼物'],'明天是小林生日，想送他一件礼物。'),
 ('预订聚餐餐厅',['统计人数','确认忌口','订桌'],'周末和朋友一起吃饭，要提前订桌。'),
 ('安排健身训练',['热身','练习动作','拉伸'],'我去健身房锻炼，如何安排训练？'),
 ('预约理发',['选择发型师','选时间','确认预约'],'我想预约明天剪头发。'),
 ('寄送快递',['核对地址','包装物品','联系快递员'],'我有包裹要寄给同学，先做什么？'),
 ('整理会议纪要',['核对议题','汇总决议','列出待办'],'会开完了，帮我整理会议纪要。'),
 ('洗衣服',['检查口袋','按颜色分类','选择洗涤程序'],'我要用洗衣机洗衣服。')]
queries=['我下周出差，想订车票。',task,'想阅读一篇论文，怎么开始？']
for cond,steps,q in extra:
    rules.append(ProcedureRule.from_dict(dict(if_conditions=[cond],then_steps=steps)))
    queries.append(q)
titles=[r.if_conditions[0] for r in rules]
ranks=[]
with tempfile.TemporaryDirectory() as d,(out/'搜索.log').open('wb') as log:
    ini=Path(d)/'config.ini'
    ini.write_text(f'[mini]\nmodel = {model}\nembeddings = true\nctx-size = 0\npooling = mean\nubatch-size = 2048\nbatch-size = 2048\n',encoding='utf8')
    with subprocess.Popen([worker,'--preset',ini],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                          stderr=log,creationflags=subprocess.CREATE_NO_WINDOW) as p:
        try:
            port=json.loads(p.stdout.readline())['port']
            http=urllib.request.build_opener(urllib.request.ProxyHandler({}))
            def encode(text):
                req=urllib.request.Request(f'http://127.0.0.1:{port}/v1/embeddings',
                      json.dumps(dict(model='mini',input=text)).encode(),{'Content-Type':'application/json'})
                with http.open(req,timeout=90) as reply:
                    return json.load(reply)['data'][0]['embedding']
            EmbeddingHelper.encode=staticmethod(encode)
            store=ProceduralMemoryStore(db)
            # 固定十个不同测试类别，仅在此次建库时禁用语义去重。
            store._find_semantic_duplicate=lambda emb: None
            ids=store.add_rules(rules)
            assert len(set(ids))==10
            store=ProceduralMemoryStore(db)
            for idx,q in enumerate(queries):
                ranked=store.vector_search(q,top_k=10,threshold=-1)
                order=[ids.index(r.id) for r,s in ranked]
                assert len(order)==10
                ranks.append(dict(query=q,order=order,scores=[s for r,s in ranked],rank=order.index(idx)+1))
                print(q,order.index(idx)+1,flush=True)
            (out/'排名.json').write_text(json.dumps(dict(titles=titles,ranks=ranks),ensure_ascii=False,indent=2),encoding='utf8')
        finally:
            p.stdin.close()
            try: p.wait(timeout=4)
            except subprocess.TimeoutExpired: p.kill()
