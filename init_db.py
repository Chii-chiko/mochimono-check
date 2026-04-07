"""
旅行持ち物チェックリスト DB 初期化スクリプト
使い方: python init_db.py
"""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "checklist.db"


def main() -> None:
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")

    with con:
        _create_tables(con)
        _seed(con)

    # 確認クエリ
    rows = con.execute(
        """
        SELECT c.name AS category, i.name AS item,
               p.name AS pairs_with
        FROM items i
        JOIN categories c ON c.id = i.category_id
        LEFT JOIN items p ON p.id = i.paired_with
        ORDER BY c.sort_order, i.id
        """
    ).fetchall()

    print(f"DB: {DB_PATH}\n")
    print(f"{'カテゴリ':<12} {'アイテム':<20} {'ペア'}")
    print("-" * 45)
    for category, item, pair in rows:
        print(f"{category:<12} {item:<20} {pair or ''}")

    con.close()


def _create_tables(con: sqlite3.Connection) -> None:
    con.executescript(Path("schema.sql").read_text(encoding="utf-8"))


def _seed(con: sqlite3.Connection) -> None:
    con.executescript(Path("seed.sql").read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
