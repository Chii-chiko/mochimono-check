-- 旅行持ち物チェックリスト データベーススキーマ

-- シーズン（冬・夏など）
CREATE TABLE seasons (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE  -- 例: '冬', '夏', 'オールシーズン'
);

-- カテゴリ（衣類・ガジェット・衛生用品など）
CREATE TABLE categories (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    name      TEXT NOT NULL UNIQUE,
    sort_order INTEGER NOT NULL DEFAULT 0
);

-- アイテムマスタ
CREATE TABLE items (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT NOT NULL,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    -- ガジェット同士のペアリング（例: Apple Watch → Apple Watch充電器）
    paired_with INTEGER REFERENCES items(id)
);

-- シーズン × アイテム の対応（どのシーズンに何が必要か）
CREATE TABLE season_items (
    season_id  INTEGER NOT NULL REFERENCES seasons(id),
    item_id    INTEGER NOT NULL REFERENCES items(id),
    is_default BOOLEAN NOT NULL DEFAULT 1,  -- デフォルトでチェック対象か
    PRIMARY KEY (season_id, item_id)
);

-- 旅行ごとのチェックリスト
CREATE TABLE trips (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    name       TEXT NOT NULL,          -- 例: '2024冬 札幌旅行'
    season_id  INTEGER NOT NULL REFERENCES seasons(id),
    started_at DATE,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- 旅行ごとの持ち物チェック状態
CREATE TABLE trip_checks (
    trip_id    INTEGER NOT NULL REFERENCES trips(id),
    item_id    INTEGER NOT NULL REFERENCES items(id),
    is_checked BOOLEAN NOT NULL DEFAULT 0,
    note       TEXT,
    PRIMARY KEY (trip_id, item_id)
);
