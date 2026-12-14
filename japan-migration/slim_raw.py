"""OSMの生データから、集計に使う項目(位置・名前・種別タグ)だけを残す。連絡先などは公開しない。"""
import glob
import json

KEEP = {"name", "natural", "bath:type", "amenity", "tourism", "onsen", "shop"}
for f in glob.glob("*_raw/*.json"):
    d = json.load(open(f, encoding="utf-8"))
    d["elements"] = [{**{k: e[k] for k in ("type", "id", "lat", "lon", "center") if k in e},
                      "tags": {k: v for k, v in e.get("tags", {}).items() if k in KEEP}} for e in d["elements"]]
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
