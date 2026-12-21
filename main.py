"""Offline audit of the bundled run, or a new local Jan run."""
from pathlib import Path
import argparse
import json

ROOT = Path(__file__).resolve().parent
DEFAULT = ROOT / 'results' / 'retrieval'


def check(value, message):
    if not value:
        raise ValueError(message)


def audit(folder=DEFAULT):
    def read(name):
        return (folder / name).read_text(encoding='utf8')

    data = json.loads(read('排名.json'))
    titles, ranks = data['titles'], data['ranks']
    rows = json.loads(read('对照.json'))
    check(len(rows) == len(ranks) == len(set(titles)) == len(titles) == 10, 'Expected ten cases')
    hits = [0, 0, 0]
    tokens = [0, 0]
    recall = 0
    for i, (rank, row) in enumerate(zip(ranks, rows)):
        order = rank['order']
        check(sorted(order) == list(range(10)), 'Bad ranking')
        check(len(rank['scores']) == 10 and rank['scores'] == sorted(rank['scores'], reverse=True), 'Bad scores')
        check(row['目标'] == titles[i] and row['任务'] == rank['query'], 'Task mismatch')
        check(row['目标排名'] == rank['rank'] == order.index(i)+1, 'Rank mismatch')
        check(row['首选'] == titles[order[0]], 'Top result mismatch')
        hits[0] += order[0] == i
        recall += i in order[:5]
        for j, (mode, options) in enumerate([('前五', order[:5]), ('全部', range(10))]):
            name = f'{i+1:02}_{mode}.txt'
            prompt, answer = read(name).rsplit('Qwen：', 1)
            answer = answer.strip()
            menu = '\n'.join(f'{n}. {titles[k]}' for n,k in enumerate(options,1))
            check(menu in prompt and row['任务'] in prompt, name)
            choices = {str(n): titles[k] for n,k in enumerate(options,1)}
            chosen = choices.get(answer, '无效：'+answer)
            check(row[mode] == chosen, name)
            hits[j+1] += chosen == titles[i]
            count = row[mode+'输入']
            check(isinstance(count,int) and count > 0, 'Missing prompt token count')
            tokens[j] += count
    return hits, recall, tokens


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('folder', nargs='?', type=Path, default=DEFAULT)
    counts, recall, tokens = audit(parser.parse_args().folder)
    print('Checked 10 queries and 20 saved Qwen selections')
    print(f'First match {counts[0]}/10 | top-5 coverage {recall}/10')
    print(f'Qwen with 5 choices {counts[1]}/10 | all 10 choices {counts[2]}/10')
    print(f'Qwen input tokens {tokens[1]} -> {tokens[0]} ({1-tokens[0]/tokens[1]:.1%} reduction)')
