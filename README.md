# lab

思いつきを形にした静的サイトの置き場。1フォルダ = 1つのサイトで、フォルダ名がそのままURLになる(`/japan-migration/`)。サーバーは使わない。

- [japan-migration](japan-migration/) — 日本全国移住計画マップ

## 新しいサイトを足すとき

1. 直下にフォルダを作り、`index.html` を置く(リンクは相対パスで書く)
2. ルートの `index.html` に1行足す
3. 外部データを使うなら、出典を画面に書く

## japan-migration の再ビルド

```
cd japan-migration
bash fetch_data.sh                       # 境界・豪雪地帯を取得
APPID=<e-StatのappId> python stats.py    # 家賃・人口(stats.json)。appIdはe-Statで無料発行
python build.py a22                      # index.html を生成
```

温泉・店舗は OpenStreetMap から `onsen_fetch.sh` / `shops_fetch.sh` で取得済み(`*_raw/`)。取得し直したら `python slim_raw.py` で連絡先などを落としてからコミットする。
