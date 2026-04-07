-- シーズン
INSERT INTO seasons (name) VALUES ('冬');

-- カテゴリ（sort_orderで表示順を制御）
INSERT INTO categories (name, sort_order) VALUES
    ('衣類',     10),
    ('小物',     20),
    ('ガジェット', 30),
    ('衛生用品', 40),
    ('その他',   50);

-- アイテム（カテゴリIDはカテゴリの挿入順に対応）
-- 衣類 (category_id=1)
INSERT INTO items (name, category_id) VALUES
    ('上着',     1),
    ('ズボン',   1),
    ('靴下',     1),
    ('下着',     1),
    ('タイツ',   1),  -- 冬特有
    ('パジャマ', 1);

-- 小物 (category_id=2)
INSERT INTO items (name, category_id) VALUES
    ('ハンカチ', 2),
    ('手袋',     2),  -- 冬特有
    ('財布',     2);

-- ガジェット (category_id=3)
-- 充電器はpairedデバイスのIDと紐付ける
INSERT INTO items (name, category_id) VALUES
    ('スマホ',            3),   -- id=10
    ('スマホ充電器',      3),   -- id=11
    ('Apple Watch',       3),   -- id=12
    ('Apple Watch充電器', 3),   -- id=13
    ('AirPods',           3),   -- id=14
    ('PC',                3),   -- id=15
    ('PC充電器',          3);   -- id=16

-- paired_withを設定（充電器 → 本体）
UPDATE items SET paired_with = (SELECT id FROM items WHERE name = 'スマホ')
    WHERE name = 'スマホ充電器';
UPDATE items SET paired_with = (SELECT id FROM items WHERE name = 'Apple Watch')
    WHERE name = 'Apple Watch充電器';
UPDATE items SET paired_with = (SELECT id FROM items WHERE name = 'PC')
    WHERE name = 'PC充電器';

-- 衛生用品 (category_id=4)
INSERT INTO items (name, category_id) VALUES
    ('歯ブラシ',   4),
    ('歯磨き粉',   4),
    ('日焼け止め', 4),
    ('薬',         4);

-- 冬シーズンの全アイテムを season_items に登録
INSERT INTO season_items (season_id, item_id)
SELECT 1, id FROM items;
