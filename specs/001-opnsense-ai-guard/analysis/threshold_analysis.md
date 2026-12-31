# Threshold Impact Analysis
**File**: specs/001-opnsense-ai-guard/tasks.md
**Analyzed**: 2026-12-31T00:57:21.472668
**Current Thresholds**: Complexity ≤ 5, Context ≤ 100,000 tokens

## Complexity Threshold Sweep (Context fixed at 100k)

| Threshold | Delegable | Precision | Recall | F1 | FP | FN | Avg Complexity | Avg Context |
|-----------|-----------|-----------|--------|-----|----|----|----------------|-------------|
| 1 | 3 | N/A | N/A | N/A | 0 | 0 | 1.0 | 0 |
| 2 | 13 | N/A | N/A | N/A | 0 | 0 | 1.8 | 0 |
| 3 | 24 | N/A | N/A | N/A | 0 | 0 | 2.3 | 0 |
| 4 | 31 | N/A | N/A | N/A | 0 | 0 | 2.7 | 0 |
| 5 | 35 | N/A | N/A | N/A | 0 | 0 | 3.0 | 0 |
| 6 | 36 | N/A | N/A | N/A | 0 | 0 | 3.1 | 0 |
| 7 | 36 | N/A | N/A | N/A | 0 | 0 | 3.1 | 0 |
| 8 | 36 | N/A | N/A | N/A | 0 | 0 | 3.1 | 0 |
| 9 | 36 | N/A | N/A | N/A | 0 | 0 | 3.1 | 0 |
| 10 | 36 | N/A | N/A | N/A | 0 | 0 | 3.1 | 0 |

## Context Threshold Sweep (Complexity fixed at 5)

| Threshold | Delegable | Precision | Recall | F1 | FP | FN | Avg Complexity | Avg Context |
|-----------|-----------|-----------|--------|-----|----|----|----------------|-------------|
| 25,000 | 35 | N/A | N/A | N/A | 0 | 0 | 3.0 | 0 |
| 50,000 | 35 | N/A | N/A | N/A | 0 | 0 | 3.0 | 0 |
| 75,000 | 35 | N/A | N/A | N/A | 0 | 0 | 3.0 | 0 |
| 100,000 | 35 | N/A | N/A | N/A | 0 | 0 | 3.0 | 0 |
| 150,000 | 35 | N/A | N/A | N/A | 0 | 0 | 3.0 | 0 |
| 200,000 | 35 | N/A | N/A | N/A | 0 | 0 | 3.0 | 0 |
| 300,000 | 35 | N/A | N/A | N/A | 0 | 0 | 3.0 | 0 |

## Combined Threshold Sweep

| Complexity | Context | Delegable | Precision | Recall | F1 |
|------------|---------|-----------|-----------|--------|-----|
| 3 | 50,000 | 24 | N/A | N/A | N/A |
| 3 | 80,000 | 24 | N/A | N/A | N/A |
| 3 | 100,000 | 24 | N/A | N/A | N/A |
| 3 | 150,000 | 24 | N/A | N/A | N/A |
| 4 | 50,000 | 31 | N/A | N/A | N/A |
| 4 | 80,000 | 31 | N/A | N/A | N/A |
| 4 | 100,000 | 31 | N/A | N/A | N/A |
| 4 | 150,000 | 31 | N/A | N/A | N/A |
| 5 | 50,000 | 35 | N/A | N/A | N/A |
| 5 | 80,000 | 35 | N/A | N/A | N/A |
| 5 | 100,000 | 35 | N/A | N/A | N/A |
| 5 | 150,000 | 35 | N/A | N/A | N/A |
| 6 | 50,000 | 36 | N/A | N/A | N/A |
| 6 | 80,000 | 36 | N/A | N/A | N/A |
| 6 | 100,000 | 36 | N/A | N/A | N/A |
| 6 | 150,000 | 36 | N/A | N/A | N/A |
| 7 | 50,000 | 36 | N/A | N/A | N/A |
| 7 | 80,000 | 36 | N/A | N/A | N/A |
| 7 | 100,000 | 36 | N/A | N/A | N/A |
| 7 | 150,000 | 36 | N/A | N/A | N/A |
## Recommendation

- **Current F1**: N/A
- **Optimal Complexity Threshold**: 1
- **Optimal Context Threshold**: 25000