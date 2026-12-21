"""每次请求只发送一条新消息，不传之前的问答。"""
import json, subprocess, tempfile, urllib.request
from contextlib import contextmanager
from pathlib import Path
from demo import worker, model, here

out = here/'routes'
out.mkdir(exist_ok=True)
questions = ['我住在哪里？','我喜欢喝什么？','我的朋友是谁？','我的朋友喜欢喝什么？']
rules = """你是查找路线规划器。把问题转换为从“我”出发的关系序列，不要回答问题。
可用关系：
叫：从“我”走到本人。
住在：从一个人走到居住地。
朋友：从一个人走到另一个人。
喜欢喝：从一个人走到饮品。
走到目标就停止。只输出沿途的关系名，用箭头→分隔，不写人名或解释。
问题："""

@contextmanager
def session(name, usage=None):
    with tempfile.TemporaryDirectory() as d, (out/(name+'.log')).open('wb') as log:
        ini = Path(d)/'demo.ini'
        ini.write_text(f'[*]\nctx-size = 2048\n[demo]\nmodel = {model}\n',encoding='utf8')
        with subprocess.Popen([worker,'--preset',ini],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                              stderr=log,creationflags=subprocess.CREATE_NO_WINDOW) as p:
            try:
                port = json.loads(p.stdout.readline())['port']
                http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                def ask(tag, prompt):
                    text = prompt+' /no_think'
                    body = dict(model='demo', messages=[dict(role='user',content=text)],
                                temperature=0,max_tokens=80,stream=False,chat_template_kwargs=dict(enable_thinking=False))
                    req = urllib.request.Request(f'http://127.0.0.1:{port}/v1/chat/completions',
                            json.dumps(body).encode(),{'Content-Type':'application/json'})
                    with http.open(req,timeout=120) as reply:
                        data = json.load(reply)
                        result = data['choices'][0]['message']['content'].strip()
                        if usage is not None:
                            usage[tag] = data.get('usage',{}).get('prompt_tokens')
                    (out/(tag+'.txt')).write_text(text+'\n\nQwen：'+result,encoding='utf8')
                    print(tag,result,flush=True)
                    return result
                yield ask
            finally:
                p.stdin.close()
                try:
                    p.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    p.kill()

if __name__ == '__main__':
    with session('规划') as ask:
        plans = [ask(f'{i}_路线', rules+q) for i,q in enumerate(questions,1)]
    (out/'plans.json').write_text(json.dumps(plans,ensure_ascii=False),encoding='utf8')
