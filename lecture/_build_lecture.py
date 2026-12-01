# Fabrique lecture/data/<NNN>.json (Al-Fatiha + juz' 30) pour la page /lecture/ (lecteur de verset, pilote privé).
#
#   python lecture/_build_lecture.py            (utilise .coran-cache/lecture/, sinon interroge quran.com)
#   python lecture/_build_lecture.py --refresh  (ignore le cache)
#
# L'ARABE N'EST JAMAIS TAPÉ ICI : chaque mot vient de l'API quran.com v4 (text_uthmani, mot par mot).
# Traduction française = Hamidullah (resource 31). Audio = Husary « Muallim » (récitation d'enseignement, resource 12),
# fichier de la sourate hébergé par quranicaudio.com ; minutage mot à mot = `segments` de l'API (ms dans le fichier de la sourate).
#
# Règle du minutage : la page suit les SEGMENTS dans l'ordre du temps (un mot peut s'allumer deux fois si le récitant le répète).
# Anomalies signalées dans lecture/_rapport.json (jamais corrigées en silence) :
#   - "mot sans segment" : un mot n'a aucun minutage ;  - "segments hors ordre" ;  - "durée nulle ou négative".
import io, json, os, re, sys, time, unicodedata, urllib.request

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.dirname(ICI)
CACHE = os.path.join(SITE, ".coran-cache", "lecture")
DATA = os.path.join(ICI, "data")
os.makedirs(CACHE, exist_ok=True); os.makedirs(DATA, exist_ok=True)

RECITANT = 12           # Husary « Muallim »
TRADUCTION = 31         # Hamidullah (français)
SOURATES = [1] + list(range(78, 115))
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept": "application/json"}
REFRESH = "--refresh" in sys.argv


def get(nom, url):
    f = os.path.join(CACHE, nom + ".json")
    if os.path.exists(f) and not REFRESH:
        return json.load(io.open(f, encoding="utf-8"))
    for essai in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=40))
            io.open(f, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False))
            return d
        except Exception as e:
            err = e; time.sleep(1.5 * (essai + 1))
    sys.exit("échec réseau : %s (%s)" % (url, err))


def sans_balises(t):
    t = re.sub(r"<sup[^>]*>.*?</sup>", "", t, flags=re.S)       # numéros de notes de bas de page (Hamidullah) : retirés du texte
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", t)).strip()


chapitres = {c["id"]: c for c in get("chapitres", "https://api.quran.com/api/v4/chapters?language=fr")["chapters"]}
rapport, index = {}, []

for s in SOURATES:
    vs = get("versets-%d" % s, "https://api.quran.com/api/v4/verses/by_chapter/%d?words=true&word_fields=text_uthmani"
             "&fields=text_uthmani&translations=%d&per_page=300" % (s, TRADUCTION))["verses"]
    rec = get("minutage-%d-%d" % (RECITANT, s), "https://api.quran.com/api/v4/chapter_recitations/%d/%d?segments=true" % (RECITANT, s))["audio_file"]
    ts = {t["verse_key"]: t for t in rec["timestamps"]}
    versets, pb = [], []
    for v in vs:
        k = v["verse_key"]
        # L'affichage vient du TEXTE DU VERSET de quran.com (text_uthmani), pas du texte « mot à mot » de l'API, qui écrit parfois autrement
        # (ex. 80:25 : « اَنَّا » sans hamza au lieu de « أَنَّا »). Les signes de pause isolés (ۖ ۗ ۚ ۩ …) sont collés au mot précédent,
        # comme le fait l'API pour compter ses mots ; on exige ensuite que le décompte soit égal à celui de l'API.
        a_verset = v["text_uthmani"]
        mots = []
        for tok in a_verset.split():
            if mots and not any(unicodedata.category(c).startswith("L") for c in tok):
                mots[-1] += tok
            else:
                mots.append(tok)
        assert "".join(mots) == a_verset.replace(" ", ""), "arabe altéré en %s" % k
        n_api = sum(1 for w in v["words"] if w["char_type_name"] == "word")
        if n_api != len(mots):
            pb.append([k, "décompte de mots différent de l'API", len(mots), n_api])
        t = ts.get(k)
        if not t:
            pb.append([k, "verset sans minutage"]); continue
        seg = [[int(x[0]) - 1, round(x[1] / 1000, 3), round(x[2] / 1000, 3)] for x in t["segments"]]   # indices de mots à partir de 0
        seg.sort(key=lambda x: (x[1], x[2]))
        couverts = {x[0] for x in seg}
        manque = [i for i in range(len(mots)) if i not in couverts]
        hors = [x[0] for x in seg if x[0] >= len(mots)]
        if manque: pb.append([k, "mot sans segment", [mots[i] for i in manque], manque])
        if hors: pb.append([k, "segment hors du verset", hors])
        if any(x[2] <= x[1] for x in seg): pb.append([k, "durée nulle ou négative"])
        ordre = [x[0] for x in seg]
        # « hors ordre » = un mot réapparaît après un mot suivant (répétition du récitant ou erreur de la source)
        if any(ordre[i] < max(ordre[:i]) for i in range(1, len(ordre))): pb.append([k, "segments hors ordre", ordre])
        versets.append({"k": k, "n": v["verse_number"], "t0": round(t["timestamp_from"] / 1000, 3), "t1": round(t["timestamp_to"] / 1000, 3),
                        "mots": mots, "fr": sans_balises(v["translations"][0]["text"]) if v.get("translations") else "", "seg": seg,
                        "ecouter": any(p[0] == k and not p[1].startswith("variante") for p in pb)})
    c = chapitres[s]
    out = {"n": s, "ar": c["name_arabic"], "nom": c["name_simple"], "fr": c["translated_name"]["name"],
           "audio": rec["audio_url"], "recitant": "Husary (Muallim)", "versets": versets}
    io.open(os.path.join(DATA, "%03d.json" % s), "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, separators=(",", ":")))
    index.append({"n": s, "ar": c["name_arabic"], "nom": c["name_simple"], "fr": c["translated_name"]["name"], "versets": len(versets),
                  "a_ecouter": sum(1 for x in versets if x["ecouter"])})
    if pb: rapport[str(s)] = pb
    print("%3d %-16s %3d versets  %d à écouter" % (s, c["name_simple"], len(versets), index[-1]["a_ecouter"]))

io.open(os.path.join(DATA, "index.json"), "w", encoding="utf-8").write(json.dumps(index, ensure_ascii=False, separators=(",", ":")))
io.open(os.path.join(ICI, "_rapport.json"), "w", encoding="utf-8").write(json.dumps(rapport, ensure_ascii=False, indent=1))
tot = sum(i["versets"] for i in index); ec = sum(i["a_ecouter"] for i in index)
print("\n%d sourates, %d versets, %d versets à écouter (rapport : lecture/_rapport.json)" % (len(index), tot, ec))
