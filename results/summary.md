# Results

## Accuracy

| Model | English | Urdu | Roman Urdu | Arabic |
|---|---|---|---|---|
| gemma2:9b | 97% (29/30) | 97% (29/30) | 60% (18/30) | 93% (28/30) |
| llama3.1:8b | 97% (29/30) | 87% (26/30) | 80% (24/30) | 90% (27/30) |
| qwen2.5:7b | 97% (29/30) | 70% (21/30) | 50% (15/30) | 93% (28/30) |

## Answered in the same script as the question

| Model | English | Urdu | Roman Urdu | Arabic |
|---|---|---|---|---|
| gemma2:9b | 100% (30/30) | 97% (29/30) | 87% (26/30) | 93% (28/30) |
| llama3.1:8b | 100% (30/30) | 97% (29/30) | 100% (30/30) | 100% (30/30) |
| qwen2.5:7b | 100% (30/30) | 97% (29/30) | 100% (30/30) | 97% (29/30) |

Scoring is automatic and lenient (see README), with manual corrections from results/overrides.jsonl. Check results/scored/ for individual answers.
