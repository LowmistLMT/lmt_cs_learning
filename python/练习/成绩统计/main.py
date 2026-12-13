from pathlib import Path
from scores import save_results, summarize


def main():
    base = Path(__file__).resolve().parent
    source = base / "scores.csv"
    target = base / "output" / "summary.csv"
    try:
        rows, warnings = summarize(source)
        save_results(rows, target)
    except (OSError, ValueError) as error:
        print(f"处理失败：{error}")
        raise SystemExit(1)
    for warning in warnings:
        print(warning)
    print(f"已保存 {len(rows)} 条记录：{target}")


if __name__ == "__main__":
    main()
