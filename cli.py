"""
Dummy Data Generator CLI
사용법:
  python cli.py                          # 대화형 메뉴
  python cli.py --schema users --count 20
  python cli.py --schema products --count 5
  python cli.py --list-schemas
  python cli.py --reset users
"""

from __future__ import annotations

import argparse
import json
import sys

import json_store
from dummy_generator import SCHEMAS, bulk_insert


def print_table(records: list[dict], max_rows: int = 5) -> None:
    if not records:
        print("  (데이터 없음)")
        return
    sample = records[:max_rows]
    keys = [k for k in sample[0] if k not in ("id", "created_at", "updated_at")]
    col_width = 22
    header = " | ".join(k[:col_width].ljust(col_width) for k in keys)
    separator = "-+-".join("-" * col_width for _ in keys)
    print(f"\n  {header}")
    print(f"  {separator}")
    for row in sample:
        line = " | ".join(str(row.get(k, ""))[:col_width].ljust(col_width) for k in keys)
        print(f"  {line}")
    if len(records) > max_rows:
        print(f"  ... 외 {len(records) - max_rows}건")


def interactive_menu() -> None:
    print("\n=== Dummy Data Generator ===")
    print("사용 가능한 스키마:")
    schema_list = list(SCHEMAS.keys())
    for i, name in enumerate(schema_list, 1):
        count_now = len(json_store.read_all(name))
        print(f"  {i}. {name} (현재 {count_now}건)")

    print("\n명령:")
    print("  [숫자] → 해당 스키마로 삽입")
    print("  r[숫자] → 해당 컬렉션 초기화")
    print("  q → 종료")

    choice = input("\n선택 > ").strip().lower()
    if choice == "q":
        return

    if choice.startswith("r"):
        idx_str = choice[1:]
        try:
            idx = int(idx_str) - 1
            col = schema_list[idx]
        except (ValueError, IndexError):
            print("올바른 번호를 입력하세요.")
            return
        confirm = input(f"'{col}' 컬렉션을 초기화하시겠습니까? (y/N) > ").strip().lower()
        if confirm == "y":
            json_store.reset(col)
            print(f"[✓] '{col}' 초기화 완료")
        return

    try:
        idx = int(choice) - 1
        col = schema_list[idx]
    except (ValueError, IndexError):
        print("올바른 번호를 입력하세요.")
        return

    count_str = input(f"'{col}' 에 삽입할 건수 (기본 10) > ").strip()
    count = int(count_str) if count_str.isdigit() else 10

    inserted = bulk_insert(col, SCHEMAS[col], count)
    print_table(inserted)


def main() -> None:
    parser = argparse.ArgumentParser(description="Dummy Data Generator")
    parser.add_argument("--schema", help="삽입할 스키마 이름")
    parser.add_argument("--count", type=int, default=10, help="삽입 건수 (기본 10)")
    parser.add_argument("--list-schemas", action="store_true", help="사용 가능한 스키마 목록 출력")
    parser.add_argument("--reset", metavar="COLLECTION", help="컬렉션 초기화")
    parser.add_argument("--show", metavar="COLLECTION", help="컬렉션 데이터 출력")
    args = parser.parse_args()

    if args.list_schemas:
        print("사용 가능한 스키마:")
        for name, schema in SCHEMAS.items():
            print(f"  {name}: {list(schema.keys())}")
        return

    if args.reset:
        json_store.reset(args.reset)
        print(f"[✓] '{args.reset}' 초기화 완료")
        return

    if args.show:
        records = json_store.read_all(args.show)
        print(f"'{args.show}' 컬렉션: 총 {len(records)}건")
        print_table(records)
        return

    if args.schema:
        if args.schema not in SCHEMAS:
            print(f"알 수 없는 스키마: '{args.schema}'")
            print(f"사용 가능: {list(SCHEMAS.keys())}")
            sys.exit(1)
        inserted = bulk_insert(args.schema, SCHEMAS[args.schema], args.count)
        print_table(inserted)
        return

    interactive_menu()


if __name__ == "__main__":
    main()
