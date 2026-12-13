"""CSV 成绩统计：缺失或非法分数忽略，全无有效分数的记录跳过。"""
import csv
import math
from pathlib import Path


def parse_score(text: str) -> float:
    value = float(text.strip())
    if not math.isfinite(value) or not 0 <= value <= 100:
        raise ValueError("成绩必须是 0 到 100 的有限数值")
    return value


def mean(values: list[float]) -> float:
    if not values:
        raise ValueError("空成绩列表")
    return sum(values) / len(values)


def summarize(source: Path) -> tuple[list[dict], list[str]]:
    results = []
    warnings = []
    with source.open(encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        headers = reader.fieldnames
        if not headers or "姓名" not in headers or len(headers) < 2:
            raise ValueError("表头必须包含姓名和至少一门成绩")
        if len(set(headers)) != len(headers) or any(not h.strip() for h in headers):
            raise ValueError("表头不能重名或为空")
        subjects = [h for h in headers if h != "姓名"]
        for record_no, row in enumerate(reader, start=1):
            # CSV 字段可含换行，因此这里报告数据记录序号，而非物理行号。
            if None in row:
                warnings.append(f"记录{record_no}：字段过多，跳过")
                continue
            name = (row.get("姓名") or "").strip()
            if not name:
                warnings.append(f"记录{record_no}：姓名为空，跳过")
                continue
            values = []
            for subject in subjects:
                try:
                    values.append(parse_score(row.get(subject) or ""))
                except ValueError:
                    warnings.append(f"记录{record_no} {name} {subject}：缺失或非法成绩，忽略")
            if not values:
                warnings.append(f"记录{record_no} {name}：无有效成绩，跳过")
                continue
            results.append({"姓名": name, "平均分": mean(values), "有效科目数": len(values)})
    # 使用未舍入平均分排序；同分时按姓名排序。
    results.sort(key=lambda row: (-row["平均分"], row["姓名"]))
    return results, warnings


def save_results(rows: list[dict], target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["姓名", "平均分", "有效科目数"])
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "平均分": f'{row["平均分"]:.2f}'})
