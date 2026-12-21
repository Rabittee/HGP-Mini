"""只给本地 Qwen 分类说明，按返回的标签保存原笔记。"""
from demo import ask, here

out = here / 'classified'
out.mkdir(exist_ok=True)
notes = (here/'notes'/'03_记忆.txt').read_text(encoding='utf8').splitlines()
items = [s.strip() for s in notes if s.strip()]
rules = {
    '个人信息': '描述我是谁，如姓名、身份。',
    '个人偏好': '描述我平时喜欢什么或不喜欢什么。',
    '一次经历': '描述某一次具体发生的事情。'
}
prompt = ('给每条笔记选择一个最合适的类别。\n'
          + '\n'.join(k+'：'+v for k,v in rules.items())
          + '\n按原顺序每行只输出一个类别名，不写编号，不解释。\n笔记：\n'
          + '\n'.join(items))
record = ask(prompt, out/'分类.log')
(out/'01_分类问答.txt').write_text(record, encoding='utf8')
labels = record.split('\n\n回答：',1)[1].splitlines()
labels = [s.strip() for s in labels if s.strip()]
if len(labels) != len(items) or any(k not in rules for k in labels):
    raise ValueError('回答格式不匹配，请查看原始分类问答')
for category in rules:
    selected = [item for item,label in zip(items, labels) if label == category]
    (out/(category+'.txt')).write_text('\n'.join(selected), encoding='utf8')
    print(category, selected, flush=True)

# 本次固定测试个人偏好，不让程序猜测问题类型。
pref = (out/'个人偏好.txt').read_text(encoding='utf8')
query = ('只根据笔记回答，找不到就说“不知道”。只写甜度。\n'
         f'笔记：\n{pref}\n问题：帮我点杯奶茶，应该选几分糖？')
reply = ask(query, out/'提问.log')
(out/'02_只读偏好提问.txt').write_text(reply, encoding='utf8')
