# OpenStreetMapから温泉の位置を地方ごとに取得して onsen_raw/on1..6.json に保存する(Overpass APIは混雑すると502になるので再試行する)。要: 出力先を onsen_raw/ にして実行
# 使い方: cd onsen_raw && bash ../onsen_fetch.sh
# bbox: south,west,north,east
i=0
for bb in "30,129,34,132.5" "32.5,130.8,35,135" "33.5,134,36.5,138" "35,136,38,141" "36.5,138,41.7,142.5" "41.2,139.3,45.6,146"; do
  i=$((i+1)); ok=0
  for try in 1 2 3; do
    cat > qq.txt <<EOF
[out:json][timeout:120][bbox:$bb];
(nwr["natural"="hot_spring"];nwr["bath:type"="onsen"];nwr["amenity"="public_bath"]["onsen"="yes"];nwr["tourism"="hotel"]["onsen"="yes"];);
out center tags;
EOF
    code=$(curl -sS -m 150 -H "User-Agent: personal-migration-map/1.0" --data-urlencode "data@qq.txt" https://overpass-api.de/api/interpreter -o on$i.json -w "%{http_code}")
    echo "region $i try $try: $code $(wc -c < on$i.json)"
    if [ "$code" = 200 ]; then ok=1; break; fi; sleep 20
  done
done
