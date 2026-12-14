# OpenStreetMapから百貨店・モール・大型スーパー(GMS系チェーン)の位置を地方ごとに取得する(Overpassが混雑したら再試行)
# 使い方: cd shops_raw && bash ../shops_fetch.sh
i=0
for bb in "30,129,34,132.5" "32.5,130.8,35,135" "33.5,134,36.5,138" "35,136,38,141" "36.5,138,41.7,142.5" "41.2,139.3,45.6,146"; do
  i=$((i+1))
  for try in 1 2 3 4; do
    cat > qq.txt <<EOF
[out:json][timeout:120][bbox:$bb];
(nwr["shop"="department_store"];nwr["shop"="mall"];nwr["shop"="supermarket"]["name"~"イオン|イトーヨーカドー|ヨーカドー|アピタ|ピアゴ|ユニー|西友|ダイエー|ゆめタウン|サンリブ|フジグラン|平和堂|ベイシア|トライアル|イズミ"];);
out center tags qt;
EOF
    code=$(curl -sS -m 150 -H "User-Agent: personal-migration-map/1.0" --data-urlencode "data@qq.txt" https://overpass-api.de/api/interpreter -o sh$i.json -w "%{http_code}")
    echo "region $i try $try: $code $(wc -c < sh$i.json)"
    if [ "$code" = 200 ]; then break; fi; sleep 20
  done
done
