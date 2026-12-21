"""一条虚构聊天，两次独立启动本地 Qwen。"""
import sys
from pathlib import Path
from demo import ask

from demo import here
folder = here / 'notes'
folder.mkdir(exist_ok=True)

def save(name, text):
    (folder/name).write_text(text, encoding='utf8')

def extract():
    chat = '我叫小满，平时喝奶茶喜欢三分糖，今天出门忘带伞了。'
    print('第一步，收到一句聊天：', chat, flush=True)
    save('01_聊天.txt', chat)
    prompt = ('请从下面这句话里挑出以后还用得上的个人信息。'
              '忽略今天偶然发生的事。每条写一行，只写笔记，不要猜测。\n'+chat)
    print('第二步，让 Qwen 自己写笔记。', flush=True)
    record = ask(prompt, folder/'extract.log')
    save('02_提取过程.txt', record)
    # 只去掉提问和程序加的“回答：”前缀，不替模型挑选或改写内容。
    note = record.split('\n\n回答：', 1)[1]
    if not note:
        raise ValueError('模型没有返回笔记')
    save('03_记忆.txt', note)
    print('第三步，模型已关闭，笔记已保存。', flush=True)

def recall():
    note = (folder/'03_记忆.txt').read_text(encoding='utf8')
    print('第四步，只读回笔记，重新启动 Qwen。', flush=True)
    prompt = ('只根据笔记回答，找不到就说“不知道”。只写甜度。\n'
              f'笔记：\n{note}\n问题：帮我点杯奶茶，应该选几分糖？')
    save('04_重新提问.txt', ask(prompt, folder/'recall.log'))

if __name__ == '__main__':
    if sys.argv[1:] != ['recall']:
        extract()
    recall()
