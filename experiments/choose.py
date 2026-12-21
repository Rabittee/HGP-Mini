"""先选类别，再逐题只读取所选文件。每次 ask 都新启动 Jan 的模型程序。"""
from demo import ask, here

out = here / 'selection' / '分类测试'
out.mkdir(parents=True,exist_ok=True)
categories = ('个人信息', '个人偏好', '一次经历')
questions = ['我今天出门忘记带什么了？', '我叫什么名字？', '帮我点杯奶茶，应该选几分糖？']

def run(name, prompt):
    record = ask(prompt, out / (name+'.log'))
    (out / (name+'.txt')).write_text(record, encoding='utf8')
    return record.split('\n\n回答：', 1)[1].strip()

# 先保存模型的选择。到这里还没有打开任何一份记忆。
choices = []
for i, question in enumerate(questions, start=1):
    choice = run(f'选{i}', '文本分类任务。请判断下面的文本属于哪一类。\n'
                 +'个人信息：描述我是谁，如姓名、身份。\n个人偏好：描述我平时喜欢什么或不喜欢什么。'
                 +'\n一次经历：描述某一次具体发生的事情。\n文本：'+question+
                 '\n只能输出“个人信息”、“个人偏好”、“一次经历”中的一个，不要回答文本中的问题。\n类别：')
    choices.append(choice)

for i, (question, choice) in enumerate(zip(questions, choices), start=1):
    if choice not in categories:
        print('无法识别，跳过', question)
        continue
    path = here / 'classified' / (choice+'.txt')
    print(question, '只打开', path.name, flush=True)
    note = path.read_text(encoding='utf8').strip()
    run(f'答{i}', '只根据下面这条笔记简短回答问题。没有答案就说“不知道”。'
        +f'\n笔记：{note}\n问题：{question}')
