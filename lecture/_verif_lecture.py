# Contrôle de lecture/data/*.json contre le cache quran.com (.coran-cache/lecture) : arabe identique, minutage cohérent, aucun arabe dans le code de la page.
import io, json, os, re, sys, unicodedata
sys.stdout.reconfigure(encoding="utf-8")
ICI = os.path.dirname(os.path.abspath(__file__)); CACHE = os.path.join(os.path.dirname(ICI), ".coran-cache", "lecture")
ko = []; nv = nm = nseg = a_ecouter = 0
for f in sorted(os.listdir(os.path.join(ICI, "data"))):
    if not (f[:3].isdigit() and f.endswith(".json")): continue          # index.json, mushaf.json, dossier pages/
    d = json.load(io.open(os.path.join(ICI, "data", f), encoding="utf-8"))
    ref = {v["verse_key"]: v for v in json.load(io.open(os.path.join(CACHE, "versets-%d.json" % d["n"]), encoding="utf-8"))["verses"]}
    for v in d["versets"]:
        nv += 1; nm += len(v["mots"]); nseg += len(v["seg"]); a_ecouter += v["ecouter"]
        if "".join(v["mots"]) != ref[v["k"]]["text_uthmani"].replace(" ", ""): ko.append((v["k"], "arabe différent de quran.com"))
        if re.search(r"<|>|&[a-z]+;", v["fr"]) or re.search(r"\s\d+$", v["fr"]): ko.append((v["k"], "traduction : balise ou numéro de note restant : " + v["fr"][-20:]))
        if not v["ecouter"]:
            if {x[0] for x in v["seg"]} != set(range(len(v["mots"]))): ko.append((v["k"], "mot sans segment non signalé"))
            if any(x[2] <= x[1] for x in v["seg"]): ko.append((v["k"], "durée nulle"))
        for x in v["seg"]:
            if not (v["t0"] - 0.6 <= x[1] and x[2] <= v["t1"] + 0.6): ko.append((v["k"], "segment hors du verset %s" % x)); break
    if not d["audio"].startswith("https://download.quranicaudio.com/qdc/khalil_al_husary/muallim/"): ko.append((d["n"], "audio inattendu"))
code = "".join(io.open(os.path.join(ICI, n), encoding="utf-8").read() for n in ("index.html", "lecture.js", "lecture.css"))
arabe_code = re.findall(r"[\u0600-\u06FF]+", code)
if arabe_code: ko.append(("code", "arabe écrit dans le code de la page : %s" % arabe_code[:5]))
print("%d versets, %d mots, %d segments, %d versets à écouter" % (nv, nm, nseg, a_ecouter))
print("ARABE ET MINUTAGE : OK" if not ko else "ÉCARTS (%d) :\n  " % len(ko) + "\n  ".join(map(str, ko[:20])))
sys.exit(1 if ko else 0)
