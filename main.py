#!/usr/bin/env python3
"""Inspect common RS-274X Gerber commands without external packages."""
import argparse, json, re, sys
from pathlib import Path

def inspect(path):
    text=Path(path).read_text(encoding="ascii",errors="replace").upper()
    fmt=re.search(r"%FS([LT])([AI])X(\d)(\d)Y(\d)(\d)\*%",text)
    unit_match=re.search(r"%MO(IN|MM)\*%",text)
    unit="inch" if unit_match and unit_match.group(1)=="IN" else "mm" if unit_match else None
    apertures=re.findall(r"%ADD\d+[A-Z][^%]*\*%",text)
    ops={"draw":len(re.findall(r"D0?1\*",text)),"move":len(re.findall(r"D0?2\*",text)),"flash":len(re.findall(r"D0?3\*",text))}
    coords=[]; issues=[]
    if not fmt: issues.append("coordinate format (%FS) is missing")
    if not unit: issues.append("unit declaration (%MO) is missing")
    if fmt:
        mode,notation,xi,xf,yi,yf=fmt.groups(); nx=int(xi)+int(xf); ny=int(yi)+int(yf)
        def cv(raw,total,frac):
            if not raw: return None
            sign=-1 if raw.startswith("-") else 1; raw=raw.lstrip("+-")
            if "." in raw: return sign*float(raw)
            if len(raw)>total: raise ValueError("coordinate exceeds declared format")
            if mode=="L": raw=raw.rjust(total,"0")
            else: raw=raw.ljust(total,"0")
            return sign*int(raw)/(10**frac)
        for m in re.finditer(r"X([+-]?\d+(?:\.\d+)?)Y([+-]?\d+(?:\.\d+)?)D0?[123]\*",text):
            try: coords.append((cv(m.group(1),nx,int(xf)),cv(m.group(2),ny,int(yf))))
            except ValueError as e: issues.append(str(e))
    bounds=None
    if coords:
        xs=[x for x,y in coords]; ys=[y for x,y in coords]
        bounds={"min_x":min(xs),"min_y":min(ys),"max_x":max(xs),"max_y":max(ys),"unit":unit}
    return {"unit":unit,"format":None if not fmt else {"zero_suppression":fmt.group(1),"notation":fmt.group(2),"x":fmt.group(3)+fmt.group(4),"y":fmt.group(5)+fmt.group(6)},
            "apertures":len(apertures),"operations":ops,"coordinate_pairs":len(coords),"approx_bounds":bounds,"issues":issues}

def self_test():
    s="%FSLAX24Y24*%\n%MOMM*%\n%ADD10C,0.250*%\nX010000Y020000D02*\nX030000Y040000D01*\nX050000Y060000D03*\nM02*\n"
    import tempfile
    with tempfile.NamedTemporaryFile(mode="w",suffix=".gbr") as f:
        f.write(s); f.flush(); r=inspect(f.name)
    assert r["unit"]=="mm" and r["apertures"]==1 and r["operations"]["draw"]==1 and r["coordinate_pairs"]==2
    print("self-test: PASS")

def main():
    ap=argparse.ArgumentParser(description=__doc__); ap.add_argument("file",nargs="?"); ap.add_argument("--json",action="store_true"); ap.add_argument("--self-test",action="store_true"); a=ap.parse_args()
    if a.self_test: self_test(); return
    if not a.file: ap.error("provide a Gerber file or use --self-test")
    try: r=inspect(a.file)
    except (OSError,ValueError) as e: print(f"gerber-peek: error: {e}",file=sys.stderr); raise SystemExit(2)
    if a.json: print(json.dumps(r,indent=2))
    else:
        print(f"unit={r['unit'] or 'unknown'} · apertures={r['apertures']} · coordinates={r['coordinate_pairs']}")
        print("operations:",r["operations"]); print("approx bounds:",r["approx_bounds"] or "not available")
        for issue in r["issues"]: print("WARN:",issue)
if __name__=="__main__": main()
