# HGP-Mini

**小满想给小林买奶茶，为什么助手查到了出差流程？** 这个项目用本地 Qwen3-1.7B 和一组虚构的中文对话，逐步记录助手如何保存记忆、查找关系、更新偏好与选择做事规则。每个例子都能看到发给模型的文字和它的原始回答。

[English](README_EN.md) · [实验指南](docs/experiments.md) · [上游论文](https://aclanthology.org/2026.findings-emnlp.406/) · [上游代码](https://github.com/Ouan6/HGP-/tree/265c7c28137e583bf79a15295b74720feece50e6)

这是独立的学习项目，复用了 HGP 的程序记忆和工作记忆模块。实验没有训练论文中的分类器，也没有复现完整系统或论文的基准分数。

## 一分钟核对结果

下载仓库或克隆后，在项目根目录使用 Python 3.10+。以下两条命令只用标准库，不需要模型、网络或 API 密钥。

```bash
python main.py
python -m unittest discover -s tests -v
```

第一条命令核对 10 组排名、20 份选项和模型原始回答，汇总已保存的输入量。第二条还会检查规则顺序、状态保存和错误记录检测。[实际调用 Jan 重跑的方法](docs/experiments.md)

## 一杯奶茶，三种查找办法

用户说“我是小满，今天想给朋友小林买一杯奶茶”。Jan 的小模型将出差排第一，给朋友买饮料排第四。把前五条交给 Qwen 后，它选中了第 4 项。[查看原始提问和选择](results/retrieval/02_前五.txt)

| 方法 | 选对规则 | Qwen 输入 token 总数 |
|---|---:|---:|
| 直接用小模型排名第一的规则 | 5/10 | 未调用 Qwen |
| 保留前五条，让 Qwen 选择 | 7/10 | 978 |
| 让 Qwen 从全部十条中选择 | 10/10 | 1,415 |

**筛选让 Qwen 少读了 30.9% 的输入，也漏掉了三条正确规则。** 订餐厅、寄快递、洗衣服的目标分别排第 8、10、8 位。前五条里只要有正确选项，这次 Qwen 都选对了。[逐题数据](results/retrieval/对照.json) · [完整排名](results/retrieval/排名.json)

十条规则各配一道手写问题，选项顺序固定，只有一次记录的对照。输入量不含小模型搜索开销。这个数字不能推算总运行成本或其他任务上的准确率。

## 从原始对话追到答案

| 研究问题 | 观察与记录 |
|---|---|
| 关掉模型后还能找回信息吗？ | [首次提问](results/basic/before.txt) → [读取保存的笔记后](results/basic/after.txt) |
| 能区分谁喜欢什么吗？ | [图中五条关系](results/graph/03_记忆图.json) → [错误路线](results/routes/4_查找.txt) → [引导拆题后的答案](results/split/09_最终回答.txt) |
| 小林改喝无糖后还能查到过去吗？ | [保留两个版本](results/history/02_带历史的图.json) → [比较变化](results/history/05_问答.txt) |
| 答应买等于买好了吗？ | [最初的误判](results/working/163258.txt) → [调整后的进度](results/working/实验记录.txt) |
| 记住规则就会照做吗？ | [保存的动作顺序](results/procedure/02_规则.json) → [重复确认口味的错误](results/procedure/08_选动作2.txt) |

## 来源与许可

参考 Zhou 等，*HGP: An on-device personalized agent memory via hybrid graph storage*，Findings of EMNLP 2026，[DOI](https://doi.org/10.18653/2026.findings-emnlp.406)。[本项目许可](LICENSE) · [上游版权与许可](vendor/hgp/LICENSE) · [代码来源与改动](docs/experiments.md#来源)。不附带模型权重、真实聊天或上游数据集。
