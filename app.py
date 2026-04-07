"""
旅行持ち物チェックリスト Flask アプリ
起動: flask run  または  python app.py
"""

import sqlite3
from pathlib import Path
from flask import Flask, g, jsonify, render_template, request

app = Flask(__name__)

DB_PATH = Path(__file__).parent / "checklist.db"


# ---------------------------------------------------------------------------
# DB ヘルパー
# ---------------------------------------------------------------------------

def get_db() -> sqlite3.Connection:
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(_: Exception | None = None) -> None:
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db() -> None:
    """DBが存在しない場合はスキーマを作成してシードを投入する。"""
    if DB_PATH.exists():
        return
    con = sqlite3.connect(DB_PATH)
    con.execute("PRAGMA foreign_keys = ON")
    base = Path(__file__).parent
    with con:
        con.executescript((base / "schema.sql").read_text(encoding="utf-8"))
        con.executescript((base / "seed.sql").read_text(encoding="utf-8"))
    con.close()


def get_or_create_trip(db: sqlite3.Connection, season_name: str = "冬") -> int:
    """シーズンに対応するデフォルト旅行レコードを返す（なければ作成）。"""
    row = db.execute(
        """
        SELECT t.id FROM trips t
        JOIN seasons s ON s.id = t.season_id
        WHERE s.name = ? ORDER BY t.created_at DESC LIMIT 1
        """,
        (season_name,),
    ).fetchone()
    if row:
        return row["id"]

    season = db.execute(
        "SELECT id FROM seasons WHERE name = ?", (season_name,)
    ).fetchone()
    cur = db.execute(
        "INSERT INTO trips (name, season_id) VALUES (?, ?)",
        (f"{season_name}旅行チェックリスト", season["id"]),
    )
    trip_id = cur.lastrowid

    # trip_checks を season_items から初期化
    db.execute(
        """
        INSERT INTO trip_checks (trip_id, item_id, is_checked)
        SELECT ?, si.item_id, 0
        FROM season_items si
        JOIN seasons s ON s.id = si.season_id
        WHERE s.name = ?
        """,
        (trip_id, season_name),
    )
    return trip_id


# ---------------------------------------------------------------------------
# ルート
# ---------------------------------------------------------------------------

@app.get("/")
def index():
    db = get_db()
    trip_id = get_or_create_trip(db)

    rows = db.execute(
        """
        SELECT
            c.id   AS cat_id,
            c.name AS cat_name,
            i.id   AS item_id,
            i.name AS item_name,
            p.name AS paired_with,
            COALESCE(tc.is_checked, 0) AS is_checked
        FROM categories c
        JOIN items i ON i.category_id = c.id
        JOIN season_items si ON si.item_id = i.id
        JOIN seasons s ON s.id = si.season_id
        LEFT JOIN items p ON p.id = i.paired_with
        LEFT JOIN trip_checks tc ON tc.item_id = i.id AND tc.trip_id = ?
        WHERE s.name = '冬'
        ORDER BY c.sort_order, i.id
        """,
        (trip_id,),
    ).fetchall()

    # カテゴリごとにグループ化
    categories: dict[str, list] = {}
    for row in rows:
        cat = row["cat_name"]
        if cat not in categories:
            categories[cat] = []
        categories[cat].append(dict(row))

    total = len(rows)
    checked = sum(1 for r in rows if r["is_checked"])

    return render_template(
        "index.html",
        categories=categories,
        trip_id=trip_id,
        total=total,
        checked=checked,
    )


@app.post("/check/<int:trip_id>/<int:item_id>")
def toggle_check(trip_id: int, item_id: int):
    db = get_db()
    current = db.execute(
        "SELECT is_checked FROM trip_checks WHERE trip_id=? AND item_id=?",
        (trip_id, item_id),
    ).fetchone()

    if current is None:
        return jsonify({"error": "not found"}), 404

    new_state = 0 if current["is_checked"] else 1
    with db:
        db.execute(
            "UPDATE trip_checks SET is_checked=? WHERE trip_id=? AND item_id=?",
            (new_state, trip_id, item_id),
        )
    return jsonify({"is_checked": bool(new_state)})


@app.post("/reset/<int:trip_id>")
def reset(trip_id: int):
    db = get_db()
    with db:
        db.execute(
            "UPDATE trip_checks SET is_checked=0 WHERE trip_id=?", (trip_id,)
        )
    return jsonify({"ok": True})


# ---------------------------------------------------------------------------
# 起動
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=5000)
