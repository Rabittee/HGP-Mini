"""用同一批问题对比全部规则和前五条，参数为 rerank.py 输出目录名。"""
import sys,json
import route
out=route.here/'rerank_test'/sys.argv[1]
route.out=out
data=json.loads((out/'排名.json').read_text(encoding='utf8'))
titles=data['titles']
usage={}
rows=[]
with route.session('选规则',usage) as ask:
    for idx,r in enumerate(data['ranks']):
        row={'任务':r['query'],'目标':titles[idx],'目标排名':r['rank'],'首选':titles[r['order'][0]]}
        for name,options in [('全部',list(range(10))),('前五',r['order'][:5])]:
            tag=f'{idx+1:02}_{name}'
            menu='\n'.join(f'{j}. {titles[n]}' for j,n in enumerate(options,1))
            prompt='单选题。以下哪条规则最适用于用户的请求？\n'+menu+'\n用户请求：'+r['query']+'\n只输出一个选项编号，不要解释。'
            ans=ask(tag,prompt)
            selected=options[int(ans)-1] if ans in [str(j+1) for j in range(len(options))] else None
            row[name]=titles[selected] if selected is not None else '无效：'+ans
            row[name+'输入']=usage[tag]
        rows.append(row)
        (out/'对照.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
    for k in ['首选','全部','前五']:
        print(k,sum(x[k]==x['目标'] for x in rows))
    print(usage)
