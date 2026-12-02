#!/usr/bin/env python3
"""猫药剂量计算脚本（仅使用 Python 标准库）。

用法：
    python3 scripts/calc_dose.py 药名 体重公斤数
示例：
    python3 scripts/calc_dose.py 多西环素 4
"""

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

REF_DIR = Path(__file__).resolve().parent.parent / "references"

UNIT_ZH = {
    "mg": "毫克",
    "g": "克",
    "ml": "毫升",
}

COMMON_FRACTIONS: List[Tuple[float, str]] = [
    (1 / 8, "1/8"),
    (1 / 6, "1/6"),
    (1 / 5, "1/5"),
    (1 / 4, "1/4"),
    (1 / 3, "1/3"),
    (2 / 5, "2/5"),
    (1 / 2, "1/2"),
    (2 / 3, "2/3"),
    (3 / 4, "3/4"),
    (4 / 5, "4/5"),
]


def load_json(filename: str) -> Any:
    path = REF_DIR / filename
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def fmt_num(val: float) -> str:
    """格式化数字，去掉多余的小数位尾零。"""
    if abs(val - round(val)) < 1e-9:
        return str(int(round(val)))
    s = f"{val:.4f}".rstrip("0").rstrip(".")
    return s


def fmt_unit(unit: str) -> str:
    zh = UNIT_ZH.get(unit)
    return f"{zh}（{unit}）" if zh else unit


def fmt_unit_short(unit: str) -> str:
    return UNIT_ZH.get(unit, unit)


def fmt_fraction_count(val: float, unit_word: str) -> str:
    """把片/粒/袋数格式化为通俗分数说法。"""
    if val <= 0:
        return f"0 {unit_word}"

    whole = int(val)
    rem = val - whole

    # 接近整数
    if rem < 0.02:
        prefix = "" if abs(val - whole) < 1e-6 else "约 "
        return f"{prefix}{whole} {unit_word}"
    if 1.0 - rem < 0.02:
        target = whole + 1
        prefix = "" if abs(val - target) < 1e-6 else "约 "
        return f"{prefix}{target} {unit_word}"

    # 不足 1 片/袋时优先用常见分数表达
    if whole == 0:
        best_val, best_label = min(COMMON_FRACTIONS, key=lambda x: abs(val - x[0]))
        diff = abs(val - best_val)
        if diff < 1e-6:
            return f"约 {best_label} {unit_word}（{fmt_num(round(val, 2))} {unit_word}）"
        if diff <= 0.035:
            return f"约 {best_label} {unit_word}（精确值 {fmt_num(round(val, 2))} {unit_word}）"
        return f"约 {fmt_num(round(val, 2))} {unit_word}"

    # 大于 1 片/袋，若小数部分接近常用分数则写“几又几分之几”
    simple_fracs = [(1 / 4, "1/4"), (1 / 3, "1/3"), (1 / 2, "1/2"), (2 / 3, "2/3"), (3 / 4, "3/4")]
    best_val, best_label = min(simple_fracs, key=lambda x: abs(rem - x[0]))
    if abs(rem - best_val) < 1e-6:
        return f"{whole} 又 {best_label} {unit_word}"
    if abs(rem - best_val) <= 0.035:
        return f"约 {whole} 又 {best_label} {unit_word}（精确值 {fmt_num(round(val, 2))} {unit_word}）"
    return f"约 {fmt_num(round(val, 2))} {unit_word}"


def format_spec_conversion(
    dose_lo: float,
    dose_hi: float,
    unit: str,
    spec: Optional[Dict[str, Any]],
) -> List[str]:
    """根据 spec 换算为片/粒、毫升或克/袋，返回输出行。"""
    lines: List[str] = []
    if not spec:
        if unit == "ml":
            lines.append("按规格换算：单次剂量已直接以毫升（ml）给出，核对所购药品包装浓度即可。")
        else:
            lines.append("按规格换算：数据中未设统一商品规格，请按手头药品包装标注的实际含量换算。")
        return lines

    spec_type = spec.get("t")
    label = spec.get("label", "")

    if spec_type == "tab":
        per_tab = spec["mg"]
        unit_word = "粒" if "粒" in label else "片"
        c_lo = dose_lo / per_tab
        c_hi = dose_hi / per_tab
        if abs(c_lo - c_hi) < 1e-9:
            conv = fmt_fraction_count(c_lo, unit_word)
        else:
            conv = f"{fmt_fraction_count(c_lo, unit_word)} – {fmt_fraction_count(c_hi, unit_word)}"
        lines.append(f"按常见规格（{label}）折算：{conv}")
        lines.append("分片提醒：以上按常见规格估算，不同厂家规格可能不同，且掰片易有误差，请以毫克数为准。")

    elif spec_type == "liq":
        mg_per_ml = spec["mgml"]
        ml_lo = dose_lo / mg_per_ml
        ml_hi = dose_hi / mg_per_ml
        if abs(ml_lo - ml_hi) < 1e-9:
            conv = f"{fmt_num(round(ml_lo, 2))} 毫升（ml）"
        else:
            conv = f"{fmt_num(round(ml_lo, 2))}–{fmt_num(round(ml_hi, 2))} 毫升（ml）"
        lines.append(f"按常见规格（{label}）折算：{conv}")

    elif spec_type == "bag":
        g_per_bag = spec["g"]
        # 袋装按要求给出克数，并附带袋数参考
        if unit == "g":
            g_lo, g_hi = dose_lo, dose_hi
        elif unit == "mg":
            g_lo, g_hi = dose_lo / 1000.0, dose_hi / 1000.0
        else:
            g_lo, g_hi = dose_lo, dose_hi

        b_lo = g_lo / g_per_bag
        b_hi = g_hi / g_per_bag
        if abs(g_lo - g_hi) < 1e-9:
            gram_str = f"{fmt_num(round(g_lo, 3))} 克"
            bag_str = fmt_fraction_count(b_lo, "袋")
        else:
            gram_str = f"{fmt_num(round(g_lo, 3))}–{fmt_num(round(g_hi, 3))} 克"
            bag_str = f"{fmt_fraction_count(b_lo, '袋')} – {fmt_fraction_count(b_hi, '袋')}"
        lines.append(f"按常见规格（{label}）折算：{gram_str}，{bag_str}（请以克数为准）")

    else:
        lines.append(f"按常见规格（{label}）：暂不支持该规格类型自动换算，请以剂量数值为准。")

    return lines


def check_red_list(query: str, red_list: List[Dict[str, str]]) -> List[Dict[str, str]]:
    """包含匹配红榜。"""
    q = query.strip()
    hits: List[Dict[str, str]] = []
    for item in red_list:
        name = item["n"]
        base = name.split("（")[0]
        if q in name or name in q or (len(base) >= 2 and base in q):
            hits.append(item)
    return hits


def find_calculator_drug(
    query: str, calc_list: List[Dict[str, Any]]
) -> Tuple[Optional[Dict[str, Any]], List[Dict[str, Any]]]:
    """精确名优先，其次包含匹配。返回 (唯一命中项, 候选列表)。"""
    q = query.strip()

    # 1. 精确匹配全名或括号前主名
    for item in calc_list:
        name = item["n"]
        base = name.split("（")[0]
        if q == name or q == base:
            return item, [item]

    # 2. 包含匹配
    contained = [item for item in calc_list if q in item["n"] or item["n"] in q]
    if len(contained) == 1:
        return contained[0], contained
    if len(contained) > 1:
        return None, contained

    return None, []


def find_similar_names(query: str, calc_list: List[Dict[str, Any]]) -> List[str]:
    """无直接包含命中时，找共享至少 2 个连续字符或单字重名的计算器药名作为参考。"""
    q = query.strip()
    if not q:
        return []
    bigrams = {q[i : i + 2] for i in range(len(q) - 1)} if len(q) >= 2 else set()
    scored: List[Tuple[int, str]] = []
    for item in calc_list:
        name = item["n"]
        score = sum(1 for bg in bigrams if bg in name)
        if score == 0 and len(q) >= 2:
            common_chars = sum(1 for ch in set(q) if ch in name)
            if common_chars >= 2:
                score = 1
        if score > 0:
            scored.append((score, name))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [name for _, name in scored[:10]]


def find_in_dictionary(query: str, dict_list: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    q = query.strip()
    exact = [d for d in dict_list if d["n"] == q or d["n"].split("（")[0] == q]
    if exact:
        return exact
    return [d for d in dict_list if q in d["n"] or d["n"] in q]


def parse_weight(raw: str) -> Optional[float]:
    cleaned = raw.strip().lower()
    for suffix in ("公斤", "千克", "kg"):
        if cleaned.endswith(suffix):
            cleaned = cleaned[: -len(suffix)].strip()
            break
    try:
        return float(cleaned)
    except ValueError:
        return None


def main() -> int:
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
        print("用法：python3 scripts/calc_dose.py 药名 体重公斤数")
        print("示例：python3 scripts/calc_dose.py 多西环素 4")
        return 0 if len(sys.argv) >= 2 else 1

    drug_query = sys.argv[1].strip()
    weight_arg = sys.argv[2] if len(sys.argv) >= 3 else None

    if not drug_query:
        print("错误：请提供药名。")
        print("用法：python3 scripts/calc_dose.py 药名 体重公斤数")
        return 1

    red_list = load_json("red-list.json")
    calc_list = load_json("calculator.json")

    # 1. 先查红榜
    red_hits = check_red_list(drug_query, red_list)
    if red_hits:
        print("⛔ 命中猫药禁用红榜！禁用，不计算剂量。")
        print()
        for hit in red_hits:
            print(f"红榜条目：{hit['n']}")
            print(f"禁用原因：{hit['d']}")
        print()
        print("提示：如猫咪已误服有毒或有致死风险的禁用成分，请不要在家等待，立刻送宠物医院急诊。")
        print("数据仅供参考，实际用药请医生结合检查确认。")
        return 0

    # 2. 再查剂量计算器
    drug, candidates = find_calculator_drug(drug_query, calc_list)
    if drug is None:
        if len(candidates) > 1:
            print(f"错误：找到多个包含「{drug_query}」的药物，请用更准确的药名重新运行，本脚本不做猜测：")
            for c in candidates:
                print(f"  - {c['n']}（{c.get('u', '')}）")
            return 1

        print(f"错误：在剂量计算器（70 种药）中未找到「{drug_query}」。")
        similar = find_similar_names(drug_query, calc_list)
        if similar:
            print("计算器里名字相近的药（请确认后再用准确药名查询）：")
            for name in similar:
                print(f"  - {name}")

        dict_list = load_json("dictionary.json")
        dict_hits = find_in_dictionary(drug_query, dict_list)
        if dict_hits:
            print("提示：猫药字典（references/dictionary.json）里有以下相关条目（未收入计算器，请直接查阅字典原文）：")
            for d in dict_hits[:8]:
                tag = f" [{d['flt']}]" if d.get("flt") else ""
                print(f"  - {d['n']}{tag}")
        return 1

    # 3. 按只给药（fx）
    if "fx" in drug and drug["fx"] is not None:
        fx = drug["fx"]
        unit = drug.get("unit", "mg")
        fx_lo, fx_hi = float(fx[0]), float(fx[1])
        print(f"药品名称：{drug['n']}")
        print(f"常见用途：{drug['u']}")
        if weight_arg is not None:
            print("给药方式：按只固定给药（不按体重计算，已忽略传入的体重参数）")
        else:
            print("给药方式：按只固定给药（不按体重计算）")

        if abs(fx_lo - fx_hi) < 1e-9:
            dose_text = f"{fmt_num(fx_lo)} {fmt_unit(unit)}/只"
        else:
            dose_text = f"{fmt_num(fx_lo)}–{fmt_num(fx_hi)} {fmt_unit(unit)}/只"
        print(f"单次剂量：{dose_text}")

        for line in format_spec_conversion(fx_lo, fx_hi, unit, drug.get("spec")):
            print(line)

        print(f"给药频次：{drug['freq']}")
        print(f"建议疗程：{drug['course']}")
        print(f"注意事项：{drug['warn']}")
        print()
        print("提示：数据仅供参考，实际用药请医生结合检查确认。")
        return 0

    # 4. 按体重给药：校验体重参数
    if weight_arg is None:
        print(f"错误：「{drug['n']}」为按体重计算的药物，请提供猫咪体重（公斤）。")
        print(f"用法：python3 scripts/calc_dose.py {drug['n']} 体重公斤数")
        return 1

    weight = parse_weight(weight_arg)
    if weight is None or weight <= 0:
        print(f"错误：体重「{weight_arg}」无效，请输入大于 0 的公斤数（例如 4 或 3.5）。")
        return 1

    # 5. 体重范围检查（0.3–15 公斤）
    if weight < 0.3 or weight > 15:
        print(
            f"⚠️ 警告：输入体重 {fmt_num(weight)} 公斤不在常见猫咪体重范围（0.3–15 公斤）内，"
            "请确认单位是否为公斤（不是斤或克）！以下仍按该数值继续换算："
        )
        print()

    lo = float(drug["lo"])
    hi = float(drug["hi"])
    unit = drug.get("unit", "mg")
    dose_lo = lo * weight
    dose_hi = hi * weight

    print(f"药品名称：{drug['n']}")
    print(f"常见用途：{drug['u']}")
    print(f"猫咪体重：{fmt_num(weight)} 公斤")

    if abs(lo - hi) < 1e-9:
        ref_str = f"{fmt_num(lo)} {fmt_unit_short(unit)}/公斤"
        calc_str = f"{fmt_num(lo)} × {fmt_num(weight)} = {fmt_num(round(dose_lo, 4))} {fmt_unit(unit)}"
    else:
        ref_str = f"{fmt_num(lo)}–{fmt_num(hi)} {fmt_unit_short(unit)}/公斤"
        calc_str = (
            f"{fmt_num(lo)}–{fmt_num(hi)} × {fmt_num(weight)} = "
            f"{fmt_num(round(dose_lo, 4))}–{fmt_num(round(dose_hi, 4))} {fmt_unit(unit)}"
        )

    print(f"参考标准：{ref_str}")
    print(f"单次剂量：{calc_str}")

    for line in format_spec_conversion(dose_lo, dose_hi, unit, drug.get("spec")):
        print(line)

    print(f"给药频次：{drug['freq']}")
    print(f"建议疗程：{drug['course']}")
    print(f"注意事项：{drug['warn']}")
    print()
    print("提示：数据仅供参考，实际用药请医生结合检查确认。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
