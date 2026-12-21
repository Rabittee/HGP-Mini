import route
from route import here, questions, session

folder = here/'split_test'
folder.mkdir(exist_ok=True)
route.out = folder
question = questions[3]
prompt = ('请把下面的问题拆成两个有先后依赖的简单问句。第一问确定人物身份，第二问用“X”代表第一问找到的人。'
          '每行一个问句，不加编号，不回答，不解释。\n原问题：'+question)
if __name__=='__main__':
    with session('拆题') as ask:
        ask('01_拆题',prompt)
