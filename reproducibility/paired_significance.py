#!/usr/bin/env python3
"""Reproduce paired exact-accuracy tests for the TREAT 960-item panel.

The embedded vectors contain one exact-correctness bit per public panel item,
ordered by ascending item_id. They reproduce scoring outcomes, not raw model
responses or API calls.
"""

from __future__ import annotations

import csv
import hashlib
from collections import defaultdict
from itertools import combinations
from math import comb, exp, lgamma, log
from pathlib import Path


PANEL_SHA256 = "c36dbe980f2a9759c3ca93dad6e16b67e4a137fabd0bed6b14b828e0fa0728a1"
OUTCOME_HEX = {
    "GPT-5.4 Pro": "0f000003e77fffe007c7fffc3dfc1f3c00787fc7fff0063ff863fe7ffff7fe1fff87fff9fc3fdfff0c3cc7ffcf83fff0ffd8701e1ff801e0007e07fe0180fc07f0e0ffffc03f8ffcc1ffc21fe19ff007fff03ff1fff00ffc7fc3fffe0cffcb0039ff83e01e7f878f87ffff7fe7efe0f00ff8300ff0003003",
    "Gemma 3 12B": "4fd00053ffc2cf001c0bf9fbc7ae202c512000407fddce3fea5a2f7fcaf5c801f7c7f011f83ac0766c3d07e0dd7effd05ff81fbe67ffb1ffa00e67c005b9084679fff1f9237a58eb3fd1ae13bf968001f50436d190a51fc4e9da05680c3fbf70c16681b17e77c017c73fffd7c68fe2f10ec3d3010b643f77",
    "Gemini 3.1 Pro": "0f18000067e3e01f1bc1ff03c2fc1f3c007fffc07bf1e60381a00e7f03f7c01fff87ffffffffc0ff3c3c07ff0800fff0f8e0701e1fff8fe1807e0000018ffc00f0fff1fc23c187033e0fc21fe1fff00183fc3ff07000f07c01c3e07e08ffcfffffff81e1fe7f800807c03f07e7f1ff000ff8300ffc01f3c0",
    "Gemma 3 27B": "51d80c03d7c3ae5f0401ffbbdd1c0834015000d16f7c063e80574a091ff2c215fb4781d9f03ec45eedbf07e5c4d2ffd07fdc8fbe66fe817a807606000188034eb1e978d9823805f783518217a1d8800573f036f1d0a000df678041f00c3e1ca0c7ff0328ffffd007879f7a1782df37f5048200b52ec03a41",
    "Qwen3 Coder 480B": "dfd0345244164f4005a15fb2edfc102c05f000c78976c02ee9aa6a4017f58a058f57e046a07faf796dbc24b555524330e7781fae76d5a1e0181c039a04880818f977dfbb406a056c58ee822301fcb002f0f01790ddc000c2434181ec0c7dbc53d7bdeaacef6fe047c1376db1cf67fdf808b9510f6a602143",
    "GPT-OSS 120B": "00000000090026400040880800100e040020000100000400001000000280000802c0000840b2c020000804484000188011000018000001200000008001000000008810d080000a080110000404980001400010110080000001801010000c3810006a00001422800100302004c08982800000100100000000",
}
EXPECTED_EXACT = {
    "GPT-5.4 Pro": 583,
    "Gemma 3 12B": 507,
    "Gemini 3.1 Pro": 504,
    "Gemma 3 27B": 451,
    "Qwen3 Coder 480B": 450,
    "GPT-OSS 120B": 107,
}


def unpack(hex_string: str) -> list[int]:
    bits = f"{int(hex_string, 16):0960b}"
    if len(bits) != 960:
        raise ValueError("Outcome vector must contain exactly 960 bits")
    return [int(bit) for bit in bits]


def exact_binomial_two_sided(successes: int, trials: int) -> float:
    if trials == 0:
        return 1.0
    tail = min(successes, trials - successes)
    return min(1.0, 2.0 * sum(comb(trials, value) for value in range(tail + 1)) / (2**trials))


def holm_adjust(pvalues: list[float]) -> list[float]:
    adjusted = [0.0] * len(pvalues)
    running = 0.0
    for rank, index in enumerate(sorted(range(len(pvalues)), key=pvalues.__getitem__)):
        running = max(running, (len(pvalues) - rank) * pvalues[index])
        adjusted[index] = min(1.0, running)
    return adjusted


def regularized_gamma_q(shape: float, value: float) -> float:
    epsilon, tiny = 1e-14, 1e-300
    log_term = -value + shape * log(value) - lgamma(shape)
    if value < shape + 1.0:
        term = total = 1.0 / shape
        ap = shape
        for _ in range(10_000):
            ap += 1.0
            term *= value / ap
            total += term
            if abs(term) < abs(total) * epsilon:
                break
        return max(0.0, min(1.0, 1.0 - total * exp(log_term)))
    b = value + 1.0 - shape
    c, d = 1.0 / tiny, 1.0 / b
    result = d
    for iteration in range(1, 10_001):
        coefficient = -iteration * (iteration - shape)
        b += 2.0
        d = coefficient * d + b
        c = b + coefficient / c
        if abs(d) < tiny:
            d = tiny
        if abs(c) < tiny:
            c = tiny
        d = 1.0 / d
        delta = d * c
        result *= delta
        if abs(delta - 1.0) < epsilon:
            break
    return max(0.0, min(1.0, result * exp(log_term)))


def exact_cluster_signflip(differences: list[int]) -> float:
    weights = [abs(value) for value in differences if value]
    if not weights:
        return 1.0
    distribution = {0: 1.0}
    for weight in weights:
        updated: dict[int, float] = defaultdict(float)
        for total, probability in distribution.items():
            updated[total + weight] += probability / 2.0
            updated[total - weight] += probability / 2.0
        distribution = updated
    observed = abs(sum(differences))
    return min(1.0, sum(probability for total, probability in distribution.items() if abs(total) >= observed))


root = Path(__file__).resolve().parents[1]
panel_path = root / "evaluation_panels/shared_known_intersection_all4_960.csv"
if hashlib.sha256(panel_path.read_bytes()).hexdigest() != PANEL_SHA256:
    raise ValueError("Public panel SHA-256 does not match the recorded release")

with panel_path.open(newline="", encoding="utf-8-sig") as stream:
    panel = sorted(csv.DictReader(stream), key=lambda row: row["item_id"])
item_ids = [row["item_id"] for row in panel]
theorems = [row["canonical_name"] for row in panel]
if len(panel) != 960 or len(set(item_ids)) != 960:
    raise ValueError("Expected 960 unique public-panel item IDs")
theorem_counts = {name: theorems.count(name) for name in set(theorems)}
if len(theorem_counts) != 160 or set(theorem_counts.values()) != {6}:
    raise ValueError("Expected 160 theorem identities with six rows each")

outcomes = {name: unpack(value) for name, value in OUTCOME_HEX.items()}
for name, vector in outcomes.items():
    if sum(vector) != EXPECTED_EXACT[name]:
        raise ValueError(f"{name}: outcome vector does not match the published exact count")

models = list(outcomes)
k = len(models)
column_totals = [sum(outcomes[name]) for name in models]
row_totals = [sum(outcomes[name][row] for name in models) for row in range(960)]
grand_total = sum(column_totals)
q_numerator = (k - 1) * (k * sum(value * value for value in column_totals) - grand_total**2)
q_denominator = k * sum(row_totals) - sum(value * value for value in row_totals)
cochran_q = q_numerator / q_denominator
cochran_p = regularized_gamma_q((k - 1) / 2.0, cochran_q / 2.0)

records = []
for model_a, model_b in combinations(models, 2):
    vector_a, vector_b = outcomes[model_a], outcomes[model_b]
    a_only = sum(a == 1 and b == 0 for a, b in zip(vector_a, vector_b))
    b_only = sum(a == 0 and b == 1 for a, b in zip(vector_a, vector_b))
    item_p = exact_binomial_two_sided(a_only, a_only + b_only)
    by_theorem: dict[str, int] = defaultdict(int)
    for theorem, a, b in zip(theorems, vector_a, vector_b):
        by_theorem[theorem] += a - b
    cluster_p = exact_cluster_signflip(list(by_theorem.values()))
    records.append([model_a, model_b, a_only, b_only, item_p, cluster_p])

item_adjusted = holm_adjust([record[4] for record in records])
cluster_adjusted = holm_adjust([record[5] for record in records])

print("RECONCILIATION")
for model in models:
    print(f"{model}: {sum(outcomes[model])}/960 = {100 * sum(outcomes[model]) / 960:.2f}%")
print(f"Cochran Q(5) = {cochran_q:.6f}; p = {cochran_p:.12g}")
print()
print("model_a\tmodel_b\ta_only\tb_only\tmcnemar_exact_p\tmcnemar_holm_p\tcluster_signflip_p\tcluster_holm_p")
for record, item_holm, cluster_holm in zip(records, item_adjusted, cluster_adjusted):
    print(
        f"{record[0]}\t{record[1]}\t{record[2]}\t{record[3]}\t"
        f"{record[4]:.12g}\t{item_holm:.12g}\t{record[5]:.12g}\t{cluster_holm:.12g}"
    )
