"""e-Stat から市区町村別の家賃(令和5年住調)と人口(令和2年国勢調査)を取得して stats.json を作る。

appId は環境変数 APPID で渡す(ファイルには書かない)。
  月額家賃: 表0004021480 / ㎡単価: 表0004021492 (どちらも 総数・家賃0円を含まない)
"""
import json
import os
import urllib.parse
import urllib.request

TABLES = {"rent": ("0004021480", "cat01"), "sqm": ("0004021492", "cat01")}
out = {}
for key, (table, cat) in TABLES.items():
    q = urllib.parse.urlencode({"appId": os.environ["APPID"], "statsDataId": table, "limit": 100000,
                                "cdCat01": "0", "cdCat02": "2"})
    d = json.load(urllib.request.urlopen("https://api.e-stat.go.jp/rest/3.0/app/json/getStatsData?" + q))
    for v in d["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]:
        try:
            out.setdefault(v["@area"], {})[key] = int(v["$"])
        except ValueError:
            pass  # 「-」「***」など秘匿・該当なし
# 人口(2020年国勢調査、男女総数)。政令市は区単位でも取れる
q = urllib.parse.urlencode({"appId": os.environ["APPID"], "statsDataId": "0003445078", "limit": 100000, "cdCat01": "0"})
d = json.load(urllib.request.urlopen("https://api.e-stat.go.jp/rest/3.0/app/json/getStatsData?" + q))
for v in d["GET_STATS_DATA"]["STATISTICAL_DATA"]["DATA_INF"]["VALUE"]:
    try:
        out.setdefault(v["@area"], {})["pop"] = int(v["$"])
    except ValueError:
        pass
json.dump(out, open("stats.json", "w"), ensure_ascii=False, separators=(",", ":"))
print(len(out), "地域")
