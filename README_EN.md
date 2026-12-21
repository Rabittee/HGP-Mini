# HGP-Mini

[中文主页](README.md) · [Experiment guide](docs/experiments.md)

How does a local assistant remember a friend's changing preferences? Follow a fictional milk tea order through saved notes, graph traversal, state updates and rule selection. The Chinese prompts and original outputs include failed attempts.

This independent teaching project uses two modules from [HGP](https://aclanthology.org/2026.findings-emnlp.406/). It does not reproduce the paper's full pipeline, trained router or benchmark results.

## Audit the saved results

Run from the project root with Python 3.10+ and the standard library.

```bash
python main.py
python -m unittest discover -s tests -v
```

The audit compares saved rankings, candidate menus and 20 Qwen selections against the [summary](results/retrieval/对照.json). Token counts come from recorded model usage. No inference runs during the audit.

## What happened?

Across ten handwritten Chinese queries, one per rule, the embedding model alone picked 5 correct rules. Qwen3-1.7B picked 7 from five candidates and 10 from the full menu. Shortlisting reduced recorded Qwen prompt tokens from 1,415 to 978. Three correct rules never reached Qwen. The count excludes embedding costs. Fixed ordering and the small sample limit generalization.

## Run live on Windows

Install Jan with its local worker and sentence-transformer-mini, supply a Qwen3-1.7B GGUF, and use PowerShell. Adjust the paths in the [guide](docs/experiments.md) if needed.

```powershell
$env:QWEN_GGUF = "C:\models\Qwen3-1.7B-origin.gguf"
python -X utf8 experiments/rerank.py
# Replace RUN_ID with the timestamp printed above.
python -X utf8 experiments/select_rules.py RUN_ID
python -X utf8 main.py runs/rerank_test/RUN_ID
```

The demo substitutes Jan's embedding model, disables semantic deduplication for the ten distinct test cases and ranks every rule before taking five. Local inference can vary by model and worker build. See [upstream code](https://github.com/Ouan6/HGP-/tree/265c7c28137e583bf79a15295b74720feece50e6), [third-party notice](vendor/hgp/LICENSE) and [project license](LICENSE).
