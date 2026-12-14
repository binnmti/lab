# 再ビルドに必要な外部データを取得する(境界データと豪雪地帯)。このリポジトリには入れていない。
set -e
curl -sL -o muni.geojson "https://raw.githubusercontent.com/smartnews-smri/japan-topography/main/data/municipality/geojson/s0010/N03-21_210101.json"
mkdir -p a22
for n in $(seq -w 1 47); do
  f="A22-001001_${n}_GML.zip"
  curl -sf -o "a22/$f" "https://nlftp.mlit.go.jp/ksj/gml/data/A22/A22-00/$f" && unzip -oq "a22/$f" -d a22 || rm -f "a22/$f"  # 指定のない県はファイルがない
done
