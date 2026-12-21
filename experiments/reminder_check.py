from pathlib import Path
import json, sys

def review(folder):
    nodes=json.loads((folder/'状态记录.json').read_text(encoding='utf8'))['tea']['nodes']
    lines=[]
    for i,node in enumerate(nodes,1):
        raw=(folder/f'{i}_提醒.txt').read_text(encoding='utf8').split('\n\nQwen：',1)[1]
        state=node['state_name']
        result='任务结束，跳过提醒' if state=='已送达' else raw
        lines.append(f"{node['timestamp'][11:16]}  {state}  {result}")
    print(*lines,sep='\n')
    (folder/'提醒检查.txt').write_text('\n'.join(lines),encoding='utf8')

if __name__=='__main__':
    review(Path(sys.argv[1]))
