"""V1 Stage 1: the audit pack for the 208 matched FSA items and their 208 absent partners. CPU only.

Writes to internals/audit/:
  fsa_audit.zip            index.html and JPEGs (long side 1,000 px). One section per photo, photos in a
                           shuffled order (seed 0): the plain photo, then for each present question the photo
                           with X's boxes in red and the control boxes in dashed blue, then the absent
                           questions as text. Not in git.
  fsa_audit_blind.tsv      one row per question, all 416, in the order of the page
  fsa_audit_blind_dj.tsv   the rows of 26 photos drawn with seed 0, for the second annotator
  fsa_audit_key.tsv        item ids and the existing d1 and c1 verdicts. Not for annotators.

The pack and the blind files show no score, no model output and no earlier verdict. This is asserted on the
page text and on the column names. The present items and their boxes were made by a model (Claude, for DJ's
data); the sheet says what is asked, not who labelled it.

    sbatch internals/slurm/cpu_py.sh internals/scripts/v1_audit_pack.py
"""
import csv
import html
import io
import random
import re
import sys
import zipfile
from pathlib import Path

from PIL import Image, ImageDraw

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "internals"))
import base as B  # noqa: E402

OUT = REPO / "internals" / "audit"
LONG, N_DJ, SEED = 1000, 26, 0
RED, BLUE = (220, 30, 30), (30, 90, 230)
BLIND = ["row", "lccn", "kind", "x", "x_visible", "all_instances_boxed", "controls_clean", "notes"]
REMOTE = "/insomnia001/home/ryc2126/vlm_context/internals/audit"
INSTRUCTIONS = [
    "Fill in the .tsv file, one line per question, using the row number shown here. Allowed values: yes, no, unclear. Judge only what you can see in the photo.",
    "x_visible: is at least one X visible anywhere in this photo?",
    "all_instances_boxed (questions with boxes only): does every visible X lie inside the red boxes? Answer no if any X, or a clear part of one, is outside them.",
    "controls_clean (questions with dashed blue boxes only): are the dashed blue boxes free of X? Answer no if any of them shows an X or part of one. Leave it empty if there are no blue boxes.",
    "For questions without a picture fill in x_visible only. Use notes for anything odd. Please do not look at the scores, the repo's eyecheck folder or the other annotator's file before you finish.",
]


def fit(img):
    s = LONG / max(img.size)
    return img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)


def dashed(d, box, color, width, dash=14, gap=9):
    x0, y0, x1, y1 = box
    for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        n = max(abs(bx - ax), abs(by - ay))
        ux, uy = (bx - ax) / n if n else 0, (by - ay) / n if n else 0
        t = 0
        while t < n:
            e = min(n, t + dash)
            d.line([(ax + ux * t, ay + uy * t), (ax + ux * e, ay + uy * e)], fill=color, width=width)
            t += dash + gap


def boxed(img, item, sets):
    out = img.copy()
    d = ImageDraw.Draw(out)
    W, H = out.size
    px = lambda b: (b[0] * (W - 1), b[1] * (H - 1), b[2] * (W - 1), b[3] * (H - 1))  # noqa: E731
    n = 0
    for c in ("ctrl1", "ctrl2", "ctrl3"):
        if sets[c]["valid"]:                      # an invalid control set is never used, so it is not shown
            n += 1
            for b in sets[c]["boxes"]:
                dashed(d, px(b), BLUE, 3)
    for b in item["boxes"]:
        d.rectangle(px(b), outline=RED, width=4)
    return out, n


def jpeg(img):
    f = io.BytesIO()
    img.save(f, "JPEG", quality=85)
    return f.getvalue()


def main():
    B.require_free_space()
    items = B.load_items()
    by_id = {i["id"]: i for i in items}
    matched = B.matched_items(items)
    d1, c1 = B.verdicts("d1", "another_x_outside"), B.verdicts("c1", "verdict")
    grid = None
    photos = sorted({i["lccn"] for i in matched})
    random.Random(SEED).shuffle(photos)
    dj = set(random.Random(SEED).sample(sorted(photos), N_DJ))

    # the token grid decides which control sets are valid: R2 stored it per item
    import pandas as pd
    t = pd.read_parquet(B.RESULTS / "knockout.parquet", columns=["item", "cond", "rows", "cols", "n_valid_controls"])
    grid = {r.item: (r.rows, r.cols, r.n_valid_controls) for r in t[t.cond == "none"].itertuples()}

    OUT.mkdir(parents=True, exist_ok=True)
    rows, key, page, files = [], [], [], {}
    q = lambda it: html.escape(it["x"])  # noqa: E731
    for n, lccn in enumerate(photos, 1):
        img = fit(B.open_image(lccn))
        files[f"img/{n:02d}.jpg"] = jpeg(img)
        mine = [i for i in matched if i["lccn"] == lccn]
        page.append(f'<section><h2>Photo {n} of {len(photos)} <small>{html.escape(lccn)}</small></h2><img src="img/{n:02d}.jpg" alt="photo {n}">')
        for it in mine + [by_id[B.partner_id(i["id"])] for i in mine]:
            assert it["lccn"] == lccn
            row = len(rows) + 1
            rows.append(dict(row=row, lccn=lccn, kind=it["kind"], x=it["x"], x_visible="", all_instances_boxed="", controls_clean="", notes=""))
            key.append(dict(row=row, item=it["id"], lccn=lccn, kind=it["kind"], x=it["x"], d1=d1.get(it["id"], "unchecked") if it["kind"] == "present" else "",
                            c1=c1.get(it["id"], "unchecked") if it["kind"] == "absent" else "", second_annotator="yes" if lccn in dj else "no"))
            if it["kind"] == "present":
                r, c, nv = grid[it["id"]]
                sets = B.control_sets(it, r, c)
                assert sets["n_valid_controls"] == nv, it["id"]
                pic, k = boxed(img, it, sets)
                files[f"img/{n:02d}_{row:03d}.jpg"] = jpeg(pic)
                ask = "x_visible, all_instances_boxed" + (", controls_clean" if k else " (no blue boxes: leave controls_clean empty)")
                page.append(f'<h3>Row {row}. X = <b>{q(it)}</b></h3><p>Fill in: {ask}</p><img src="img/{n:02d}_{row:03d}.jpg" alt="row {row}, boxes drawn">')
            else:
                page.append(f'<h3>Row {row}. X = <b>{q(it)}</b></h3><p>Fill in: x_visible. Look at the plain photo at the top of this section.</p>')
        page.append("</section>")
    doc = ('<!doctype html><html lang="en"><meta charset="utf-8"><title>FSA audit</title><style>body{font:16px/1.45 system-ui,sans-serif;max-width:1040px;'
           'margin:24px auto;padding:0 16px;color:#191919}img{max-width:100%;height:auto;display:block;margin:8px 0}section{border-top:2px solid #ccc;'
           'margin-top:36px}h3{margin:28px 0 0}small{color:#666;font-weight:400}p{margin:4px 0}ol{padding-left:22px}</style><h1>FSA photo audit</h1><ol>'
           + "".join(f"<li>{html.escape(t)}</li>" for t in INSTRUCTIONS) + "</ol>" + "\n".join(page) + "</html>\n")
    files = {"index.html": doc.encode(), **files}

    # nothing in the pack may show a score, a model output or an earlier verdict
    text = re.sub(r"<[^>]+>", " ", re.sub(r"<style>.*?</style>", "", doc, flags=re.S)).lower()
    for w in ("log-odds", "logodds", "verdict", "ld_", "qwen", "d1", "c1", "unchecked", "ambiguous", "evidence", "_p ", "_a "):
        assert w not in text, f"the page contains {w!r}"
    assert len(rows) == 416 and sum(r["kind"] == "present" for r in rows) == 208
    with zipfile.ZipFile(OUT / "fsa_audit.zip", "w", zipfile.ZIP_STORED) as z:
        for name, blob in files.items():
            z.writestr(f"fsa_audit/{name}", blob)

    def tsv(name, cols, rr):
        with open(OUT / name, "w", newline="") as f:
            w = csv.DictWriter(f, cols, delimiter="\t", lineterminator="\n")
            w.writeheader()
            w.writerows(rr)
    tsv("fsa_audit_blind.tsv", BLIND, rows)
    second = [r for r in rows if r["lccn"] in dj]
    tsv("fsa_audit_blind_dj.tsv", BLIND, second)
    tsv("fsa_audit_key.tsv", ["row", "item", "lccn", "kind", "x", "d1", "c1", "second_annotator"], key)
    n_ctrl = sum("controls_clean</p>" in p for p in page)
    print(f"fsa_audit.zip: {len(files) - 1} JPEGs and index.html, {(OUT / 'fsa_audit.zip').stat().st_size / 1e6:.1f} MB; {len(photos)} photos")
    print(f"fsa_audit_blind.tsv: {len(rows)} rows (208 with boxes, {n_ctrl} of them with control boxes; 208 as text)")
    print(f"fsa_audit_blind_dj.tsv: {len(second)} rows from {len({r['lccn'] for r in second})} photos")
    print("\nOn your Mac:\n  scp 'ryc2126@insomnia.rcs.columbia.edu:" + REMOTE + "/{fsa_audit.zip,fsa_audit_blind.tsv,fsa_audit_blind_dj.tsv}' .")
    print("AUDIT PACK OK")


if __name__ == "__main__":
    main()
