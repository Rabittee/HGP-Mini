# 实验指南

## 先选一种运行方式

**只看结果**。在仓库根目录运行 `python main.py`。它重新计算命中数量并汇总已存的 token 数，不会启动 Jan。原始文本和对照表保存在 [results](../results)。

**本机重新推理**。以下脚本按 Windows 和 Jan 的本地运行程序编写。使用 Python 3.10+，脚本直接启动本地进程，无需打开 Jan 界面。需自行准备 GGUF 权重和 Jan 自带的模型，不会自动下载。以下为 PowerShell 示例，按本机位置调整。

```powershell
$env:QWEN_GGUF = "C:\models\Qwen3-1.7B-origin.gguf"
# 以下两项是默认路径，安装位置不同时再改
$env:JAN_WORKER = "$HOME\AppData\Local\Programs\Jan\resources\bin\jan-llama-worker.exe"
$env:JAN_EMBED = "$env:APPDATA\Jan\data\llamacpp\models\sentence-transformer-mini\model.gguf"
python -X utf8 experiments/demo.py
```

结果写进本机的 `runs/`，有些步骤重跑会覆盖上次的练习文件。模型参数为 temperature 0，关闭思考，单次回答上限通常为 80 个 token。不同版本的 Jan 后台程序、模型量化和模板可能改变输出。模型格式不符时先看该步的文本记录。

## 重跑十题检索对照

```powershell
python -X utf8 experiments/rerank.py
# 把 RUN_ID 换成上一步打印的时间戳目录名
python -X utf8 experiments/select_rules.py RUN_ID
python -X utf8 main.py runs/rerank_test/RUN_ID
```

1. [建库脚本](../experiments/rerank.py) 读取保存的饮料规则，搭配九条手写规则，重新生成本地向量。测试时关闭了语义去重，因为默认行为曾将洗衣服规则误合并。调用上游搜索时将最低分设为 −1，以便比较十条完整排名。
2. [选择脚本](../experiments/select_rules.py) 分别给 Qwen 全部十条名称和排名前五的名称。每次只发送一个问题。目标编号来自测试集的对应顺序，未写进提示词。样本只有一个固定顺序，未排除位置偏好。
3. [核对脚本](../main.py) 从模型回答读出选择，逐题比对。前五条漏掉的目标不能被选中。实际测试使用 Jan 的 sentence-transformer-mini 替换上游默认编码器，因此结果只适用于这个配置。

## 按顺序探索其他实验

以下各行均在根目录执行 `python -X utf8 experiments/脚本名.py`。同一行从左到右执行。这里只模拟聊天和决策，不会购买商品。

| 顺序 | 脚本与参数 | 检查什么 |
|---|---|---|
| 1 | `learn.py` → `classify.py` → `choose.py` | 保存、分类和按类别读取笔记 |
| 2 | `graph.py` → `route.py` → `walk.py` | 建立人物关系，比较固定路线和模型选路 |
| 3 | `split.py` → `split_lookup.py` | 引导模型先查人，再把名字用作下一问的起点 |
| 4 | `change.py` → `check_change.py` | 为明确的替换语句保留旧值和新值 |
| 5 | `working.py` → `working.py strict` → `working.py filtered` | 对照三种提醒方式，最后用程序跳过已送达任务 |
| 6 | `procedure.py` → `procedure_test_run.py RUN_ID` | 用本行第一步的时间戳重读规则，比较提供和省略规则的效果 |

这些是独立的小实验。朋友关系按双向查找，时间阶段、任务状态选项和部分查找步骤由程序规定。提示词里出现的偏好不代表实际购买事实。分步查找失败时不要把缺失的记录当成成功回答。

## 来源

[上游 HGP 固定版本](https://github.com/Ouan6/HGP-/tree/265c7c28137e583bf79a15295b74720feece50e6) 中的 `memory/procedural_memory/store.py` 和 `memory/working_memory/state_trajectory.py` 放在 [vendor/hgp](../vendor/hgp)，保留上游 MIT 声明并整理行尾空白。实验脚本仅在进程内替换编码函数。默认离线测试不需要安装 sentence-transformers。
