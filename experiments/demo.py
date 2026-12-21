"""Run with Python 3.10+ on Windows. No third-party Python packages."""
import json, os, subprocess, sys, tempfile, urllib.request
from pathlib import Path

here = Path(__file__).resolve().parents[1]/'runs'
here.mkdir(exist_ok=True)
worker = Path(os.getenv('JAN_WORKER', Path.home() / 'AppData/Local/Programs/Jan/resources/bin/jan-llama-worker.exe'))
model = Path(os.getenv('QWEN_GGUF',here.parent/'models/Qwen3-1.7B-origin.gguf')).resolve()
memory = here / 'memory.txt'
question = '我给蓝色包裹起的代号是什么？'

def ask(prompt, log_path=here/'worker.log'):
    with tempfile.TemporaryDirectory() as folder:
        preset = Path(folder)/'demo.ini'
        preset.write_text(f'[*]\nctx-size = 2048\n[demo]\nmodel = {model}\n',encoding='utf8')
        with log_path.open('wb') as log, subprocess.Popen(
                [worker,'--preset',preset],stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                stderr=log,creationflags=subprocess.CREATE_NO_WINDOW) as p:
            try:
                port = json.loads(p.stdout.readline())['port']
                body = dict(model='demo', messages=[dict(role='user',content=prompt+' /no_think')],
                            temperature=0,max_tokens=100,stream=False,chat_template_kwargs=dict(enable_thinking=False))
                req = urllib.request.Request(f'http://127.0.0.1:{port}/v1/chat/completions',
                       json.dumps(body).encode(),{'Content-Type':'application/json'})
                http = urllib.request.build_opener(urllib.request.ProxyHandler({}))
                try:
                    with http.open(req,timeout=120) as reply:
                        answer = json.load(reply)['choices'][0]['message']['content'].strip()
                except urllib.error.HTTPError as e:
                    raise RuntimeError(e.read()[:500]) from e
                print(body['messages'][0]['content'], '回答：'+answer,sep='\n',flush=True)
                return body['messages'][0]['content']+'\n\n回答：'+answer
            finally:
                p.stdin.close()
                try:
                    p.wait(timeout=4)
                except subprocess.TimeoutExpired:
                    p.kill()

if __name__ == '__main__':
    if len(sys.argv)==1:
        for step in ('before','save','after'):
            subprocess.run([sys.executable,'-X','utf8',__file__,step],check=True)
    elif sys.argv[1]=='save':
        memory.write_text('我给蓝色包裹起的代号是“松饼731”。',encoding='utf8')
        print('已保存一行虚构记录，程序现在退出。')
    elif sys.argv[1] in ('before','after'):
        step=sys.argv[1]
        note=memory.read_text(encoding='utf8') if step=='after' else ''
        prompt=f'请只根据记录回答问题。记录里没有答案时，只回答“不知道”。有答案时只写代号。\n记录：{note}\n问题：{question}'
        (here/(step+'.txt')).write_text(ask(prompt),encoding='utf8')
