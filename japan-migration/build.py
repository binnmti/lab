"""移住マップのビルド: 市区町村境界(TopoJSON)に豪雪地帯の指定を載せ、index.html を作る。

使い方: python build.py a22   (データの用意は fetch_data.sh)
  境界: t.json (smartnews-smri/japan-topography の N03-21 TopoJSON)
  豪雪: 国土数値情報 A22 の各都道府県 *_HeavySnowfallArea.dbf
"""
import glob
import math
import json
import struct
import sys


import shapefile
from shapely.geometry import Point, shape
from shapely.ops import unary_union
from shapely.strtree import STRtree

# A22の指定区域(ポリゴン)を区分ごとに結合。旧市町村コードは境界とコードで結べないので面積で判定する
parts = {1: [], 2: []}
for f in glob.glob(sys.argv[1] + "/*HeavySnowfallArea.shp"):
    with shapefile.Reader(f, encoding="cp932") as r:
        for sh, rec in zip(r.shapes(), r.records()):
            g = shape(sh.__geo_interface__)
            if not g.is_valid:
                g = g.buffer(0)
            parts[int(rec[6])].append(g)
assert parts[1] and parts[2], "豪雪地帯のデータが見つからない(fetch_data.sh を実行したか)"
u2 = unary_union(parts[2])
u12 = unary_union(parts[1] + parts[2])

rent = json.load(open("stats.json"))
topo = json.load(open("t.json", encoding="utf-8"))
geoms = list(topo["objects"].values())[0]["geometries"]
topo["objects"] = {"m": list(topo["objects"].values())[0]}
feats = json.load(open("muni.geojson", encoding="utf-8"))["features"]
assert [f["properties"]["N03_007"] for f in feats] == [g["properties"]["N03_007"] for g in geoms]

stat = {0: 0, 1: 0, 2: 0}
prefs = {}
ms = []
for g, f in zip(geoms, feats):
    p = g["properties"]
    name = p["N03_004"] or ""
    if p["N03_003"] and not p["N03_003"].endswith("郡"):
        name = p["N03_003"] + name
    m = shape(f["geometry"])
    if not m.is_valid:
        m = m.buffer(0)
    f2 = m.intersection(u2).area / m.area
    f12 = m.intersection(u12).area / m.area
    s = 2 if f2 >= 0.5 else 1 if f12 >= 0.5 else 0
    stat[s] += 1
    code = p["N03_007"] or ""
    rr = rent.get(code) or rent.get(code[:3] + "00") or {}
    km2 = m.area * 111.32 * math.cos(math.radians(m.centroid.y)) * 110.57
    ms.append(m)
    pop = (rent.get(code) or {}).get("pop")
    prefs.setdefault(p["N03_001"], []).append(m)
    g["properties"] = {"p": p["N03_001"], "n": name, "s": s, "r": round(f12 * 100),
                       "m": rr.get("rent"), "u": rr.get("sqm"),
                       "q": pop, "d": round(pop / km2) if pop else None,
                       "o": 0,
                       "x": 1 if code >= "01695" and code <= "01700" else 0}  # 北方領土
# 温泉: OpenStreetMapの温泉タグ付き地物(点・中心点)を市区町村ごとに数える。タグ付けは網羅的でないので目安
tree = STRtree(ms)
seen = {}
for f in glob.glob("onsen_raw/on*.json"):
    for e in json.load(open(f, encoding="utf-8"))["elements"]:
        c = e.get("center") or e
        if "lat" in c:
            seen[(e["type"], e["id"])] = (c["lon"], c["lat"], e["tags"].get("name"))
for g in geoms:
    g["properties"].update(on=[])
for x, y, nm in seen.values():
    pt = Point(x, y)
    for i in tree.query(pt):
        if ms[i].contains(pt):
            geoms[i]["properties"]["o"] += 1
            if nm and nm not in geoms[i]["properties"]["on"]:
                geoms[i]["properties"]["on"].append(nm)
            break
print("温泉点", len(seen), "/ 温泉のある市区町村", sum(g["properties"]["o"] > 0 for g in geoms))
# 百貨店・モール(dp)と大型スーパー(g: GMS系チェーン)。OSMの登録ベースなので目安
import re
DEPT = re.compile("百貨店|デパート|高島屋|大丸|松坂屋|三越|伊勢丹|阪急|阪神|そごう|西武|東急|丸井|天満屋|井筒屋|岩田屋|パルコ|PARCO|ルミネ|イオンモール|ららぽーと|アウトレット|モール|ショッピングセンター|ショッピングタウン|ゆめタウン|リバーウォーク|フォレオ|サクラマチ")
shops = {}
for f in glob.glob("shops_raw/sh*.json"):
    for e in json.load(open(f, encoding="utf-8"))["elements"]:
        c = e.get("center") or e
        if "lat" in c:
            t = e["tags"]
            if t.get("shop") == "supermarket":
                kind = "g"
            elif DEPT.search(t.get("name", "")):
                kind = "dp"  # 小さな商店も shop=mall/department_store で登録されているので、名前で百貨店・モールに絞る
            else:
                continue
            shops[(e["type"], e["id"])] = (c["lon"], c["lat"], kind, t.get("name", ""))
for g in geoms:
    g["properties"].update(dp=0, g=0, dn=[], gn=[])
for x, y, kind, nm in shops.values():
    pt = Point(x, y)
    for i in tree.query(pt):
        if ms[i].contains(pt):
            pr = geoms[i]["properties"]
            pr[kind] += 1
            if nm and nm not in pr["dn" if kind == "dp" else "gn"]:
                pr["dn" if kind == "dp" else "gn"].append(nm)
            break
print("店舗点", len(shops), "百貨店・モールのある市区町村", sum(g["properties"]["dp"] > 0 for g in geoms),
      "大型スーパーのある市区町村", sum(g["properties"]["g"] > 0 for g in geoms))
print("判定", stat, "/", len(geoms))
print("人口あり", sum(g["properties"]["q"] is not None for g in geoms))

# 県名ラベルは、その県で最大のひと塊(本土)の重心に置く
topo["prefs"] = []
for name, ms in prefs.items():
    u = unary_union(ms)
    big = max(u.geoms, key=lambda x: x.area) if hasattr(u, "geoms") else u
    c = big.representative_point()
    topo["prefs"].append({"n": name if name == "北海道" else name[:-1], "y": c.y, "x": c.x})

html = open("template.html", encoding="utf-8").read()
html = html.replace("__TOPO__", json.dumps(topo, ensure_ascii=False, separators=(",", ":")))
open("index.html", "w", encoding="utf-8").write(html)
