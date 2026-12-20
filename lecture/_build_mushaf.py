# Fabrique la vue « mushaf » de la page /lecture/ : lecture/data/pages/PPP.json + lecture/data/mushaf.json + lecture/polices/.
#
#   python lecture/_build_mushaf.py            (utilise .coran-cache/lecture/, sinon interroge quran.com)
#   python lecture/_build_mushaf.py --refresh  (ignore le cache)
#
# La page est celle du mushaf de Médine (15 lignes) : quran.com donne pour chaque mot sa page, sa ligne et son glyphe dans la
# police QPC V2 de cette page (une police par page, King Fahd Complex). On recopie ces glyphes tels quels :
# L'ARABE N'EST JAMAIS TAPÉ ICI, ni dans la page — chaque glyphe vient de l'API (code_v2), chaque police de static.qurancdn.com.
# Les lignes sans mot sont le bandeau du nom de sourate et la basmala : on les attribue dans l'ordre à la sourate qui commence
# ensuite (bandeau puis basmala ; bandeau seul pour Al-Fatiha, dont la basmala est le verset 1). La basmala est dessinée avec les
# glyphes des 4 mots de 1:1 (police de la page 1). Le bandeau utilise la police « sura_names » de quran.com (ligatures surah + NNN).
# À lancer APRÈS _build_lecture.py : on vérifie que chaque mot tombe sur un mot de data/NNN.json (même nombre de mots par verset).
import io, json, os, sys, time, urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(ICI)
CACHE = os.path.join(SITE, ".coran-cache", "lecture")
DATA = os.path.join(ICI, "data")
PAGES = os.path.join(DATA, "pages")
POLICES = os.path.join(ICI, "polices")
for d in (CACHE, PAGES, POLICES): os.makedirs(d, exist_ok=True)

LISTE_PAGES = [1] + list(range(582, 605))      # Al-Fatiha + juz' 30, comme _build_lecture.py
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept": "application/json"}
REFRESH = "--refresh" in sys.argv
CDN = "https://static.qurancdn.com/fonts/quran/"


def telecharge(url, accept=None):
    err = None
    for essai in range(4):
        try:
            h = dict(H)
            if accept: h["Accept"] = accept
            return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=60).read()
        except Exception as e:
            err = e; time.sleep(1.5 * (essai + 1))
    sys.exit("échec réseau : %s (%s)" % (url, err))


def get(nom, url):
    f = os.path.join(CACHE, nom + ".json")
    if os.path.exists(f) and not REFRESH:
        return json.load(io.open(f, encoding="utf-8"))
    d = json.loads(telecharge(url).decode("utf-8"))
    io.open(f, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False))
    return d


# 1) tous les mots des pages voulues (un verset à cheval sur deux pages a des mots sur chacune : on range par MOT, pas par verset)
mots = {}
for p in LISTE_PAGES:
    d = get("page-%d" % p, "https://api.quran.com/api/v4/verses/by_page/%d?words=true&per_page=50"
            "&word_fields=code_v2,page_number,line_number,v2_page" % p)
    assert d["pagination"]["total_records"] <= 50, "page %d : plus de 50 versets" % p
    for v in d["verses"]:
        rang = 0
        for w in v["words"]:
            est_mot = w["char_type_name"] == "word"
            mots[w["id"]] = {"id": w["id"], "k": v["verse_key"], "p": w["page_number"], "fp": w["v2_page"], "l": w["line_number"],
                             "g": w["code_v2"], "i": rang if est_mot else -1, "type": w["char_type_name"]}
            if est_mot: rang += 1

# 2) contrôle contre data/NNN.json (les mots allumés par le minutage)
ko, sourates = [], {}
nmots, a_ecouter, notes = {}, set(), []
for f in os.listdir(DATA):
    if f[:3].isdigit() and f.endswith(".json"):
        d = json.load(io.open(os.path.join(DATA, f), encoding="utf-8"))
        for v in d["versets"]:
            nmots[v["k"]] = len(v["mots"])
            if v["ecouter"]: a_ecouter.add(v["k"])
compte = {}
for m in mots.values():
    if m["i"] >= 0: compte[m["k"]] = compte.get(m["k"], 0) + 1
for k, n in compte.items():
    if k in nmots and nmots[k] != n:
        # déjà signalé « à écouter » par _build_lecture.py (ex. 100:9 : le signe de quart de hizb compté comme un mot dans data/) : on le note seulement.
        # Le mushaf, lui, numérote les mots comme l'API, donc comme le minutage : l'allumage y est juste.
        (notes if k in a_ecouter else ko).append((k, "mushaf %d mots, data %d mots" % (n, nmots[k])))
    if k not in nmots: ko.append((k, "verset absent de data/ (pas de minutage ?) : affiché sans lien"))
for m in mots.values():
    if m["fp"] != m["p"]: ko.append((m["k"], "glyphe d'une autre page de police", m["p"], m["fp"]))
    if m["type"] not in ("word", "end"): ko.append((m["k"], "type de mot inattendu : " + m["type"]))

# 3) pages : lignes de mots + attribution des lignes vides (bandeau / basmala) à la sourate qui commence ensuite
debuts = sorted({int(m["k"].split(":")[0]) for m in mots.values() if m["k"].split(":")[1] == "1"})
besoins = []                                   # file des lignes vides attendues, dans l'ordre de lecture
for s in debuts:
    besoins.append(("s", s))
    if s not in (1, 9): besoins.append(("b", s))
basmala = [m["g"] for m in sorted(mots.values(), key=lambda m: m["id"]) if m["k"] == "1:1" and m["i"] >= 0]
assert len(basmala) == 4, "basmala : 4 mots attendus en 1:1"
pages_de = {}
for p in LISTE_PAGES:
    lignes = []
    du = sorted((m for m in mots.values() if m["p"] == p), key=lambda m: m["id"])
    nl = max(m["l"] for m in du)
    if p > 2: nl = 15
    for l in range(1, nl + 1):
        sur = [m for m in du if m["l"] == l]
        if sur:
            lignes.append({"m": [[m["g"], int(m["k"].split(":")[0]), int(m["k"].split(":")[1]), m["i"]] for m in sur]})
            for m in sur: pages_de.setdefault(int(m["k"].split(":")[0]), set()).add(p)
        else:
            if not besoins: ko.append((p, "ligne vide %d sans sourate à annoncer" % l)); lignes.append({"t": "vide"}); continue
            t, s = besoins.pop(0)
            lignes.append({"t": t, "n": s} if t == "s" else {"t": "b", "n": s})
            pages_de.setdefault(s, set()).add(p)
    io.open(os.path.join(PAGES, "%03d.json" % p), "w", encoding="utf-8").write(
        json.dumps({"p": p, "lignes": lignes}, ensure_ascii=False, separators=(",", ":")))
if besoins: ko.append(("fin", "bandeaux/basmalas non placés", besoins))

# vérifie que les bandeaux tombent juste avant le premier verset de leur sourate
for p in LISTE_PAGES:
    d = json.load(io.open(os.path.join(PAGES, "%03d.json" % p), encoding="utf-8"))
    for j, ln in enumerate(d["lignes"]):
        if ln.get("t") == "b":
            suiv = next((x for x in d["lignes"][j + 1:] if "m" in x), None)
            if suiv is not None and suiv["m"][0][1:3] != [ln["n"], 1]: ko.append((p, "basmala %d mal placée" % ln["n"]))

io.open(os.path.join(DATA, "mushaf.json"), "w", encoding="utf-8").write(json.dumps(
    {"basmala": basmala, "pages": {str(s): sorted(v) for s, v in sorted(pages_de.items())}}, ensure_ascii=False, separators=(",", ":")))

# 4) polices (copie locale : la page marche même si le CDN de quran.com change d'adresse)
for p in LISTE_PAGES:
    f = os.path.join(POLICES, "p%d.woff2" % p)
    if not os.path.exists(f) or REFRESH: io.open(f, "wb").write(telecharge(CDN + "hafs/v2/woff2/p%d.woff2" % p, "font/woff2"))
f = os.path.join(POLICES, "sura_names.woff2")
if not os.path.exists(f) or REFRESH: io.open(f, "wb").write(telecharge(CDN + "surah-names/v1/sura_names.woff2", "font/woff2"))

print("%d pages, %d mots (dont fins de verset), %d sourates" % (len(LISTE_PAGES), len(mots), len(pages_de)))
for n in notes: print("note (verset déjà « à écouter ») :", n)
print("MUSHAF : OK" if not ko else "ÉCARTS (%d) :\n  " % len(ko) + "\n  ".join(map(str, ko[:30])))
sys.exit(1 if ko else 0)
