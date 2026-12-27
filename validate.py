"""data/kousoku_items.csv の値が、data/columns.csv の決まりどおりかを確かめる。 python validate.py"""
import csv, json, pathlib, re, sys

HERE = pathlib.Path(__file__).parent / "data"
read = lambda name: list(csv.DictReader(open(HERE / name, encoding="utf-8-sig")))
columns, rows = read("columns.csv"), read("kousoku_items.csv")
allowed = {c["column"]: set(c["values"].split("/")) for c in columns if c["values"]}
errors, seen = [], set()

if list(rows[0]) != [c["column"] for c in columns]:
    errors.append("列の並びが columns.csv とちがう")
for i, r in enumerate(rows, 2):
    key = (r["school_code"], r["course"])
    if key in seen:
        errors.append(f"{i}行目：学校と課程が重なっている {key}")
    seen.add(key)
    if not re.fullmatch(r"[A-Z]\d{12}", r["school_code"]):
        errors.append(f"{i}行目：学校コードの形がちがう {r['school_code']}")
    for col, ok in allowed.items():
        for v in filter(None, r[col].split(";") if col == "off_campus_kinds" else [r[col]]):
            if v not in ok:
                errors.append(f"{i}行目：{col} に決まりに無い値 {v}")
    for part in filter(None, r["evidence"].split(";")):
        name, _, place = part.partition("=")
        if name not in r or not place:
            errors.append(f"{i}行目：根拠の形がちがう {part}")
if len(json.loads((HERE / "kousoku_items.json").read_text(encoding="utf-8"))) != len(rows):
    errors.append("CSV と JSON の行の数がちがう")

print("\n".join(errors[:50]))
print(f"{len(rows)}行を確かめました。エラー {len(errors)}件")
sys.exit(bool(errors))
