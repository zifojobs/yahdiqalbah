import io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _assemble import page

ICI = os.path.dirname(os.path.abspath(__file__))
corps = lambda n: io.open(os.path.join(ICI, "%s.corps.html" % n), encoding="utf-8").read()

page("004",
     titre="Une lettre qui attend que tu grandisses — Sourate Al-Kahf 18 : 82",
     desc="Le mur d'Al-Kahf ne tenait pas : il attendait. Et le trésor change de nom entre le début et la fin du verset — une seule lettre sépare « pour eux » de « le leur ».",
     og_desc="Le mur ne tenait pas. Il attendait.",
     sourate="@@CH:18@@",
     h1="Une lettre qui attend que tu grandisses",
     ref="Sourate Al-Kahf, 18 : 82",
     kicker="Tadabbur · Verset 4",
     corps=corps("004"), prev="003", nxt="005")

page("005",
     titre="Habite — Sourate Al-Baqarah 2 : 35",
     desc="Le premier ordre donné au premier homme n'est pas un ordre de faire, c'est un ordre d'habiter. Et le mot employé porte la même racine que la tranquillité.",
     og_desc="Le premier ordre donné à l'homme n'est pas de faire. C'est d'habiter.",
     sourate="@@CH:2@@",
     h1="Habite",
     ref="Sourate Al-Baqarah, 2 : 35",
     kicker="Tadabbur · Verset 5",
     corps=corps("005"), prev="004", nxt="006")

page("006",
     titre="Le désir et la chute portent le même mot — Sourate Al-Jâthiyah 45 : 23",
     desc="Le verset ne parle pas de l'intensité d'une passion, il parle de sa place. Et le mot arabe pour le désir est bâti sur la racine qui dit tomber.",
     og_desc="Le verset ne parle pas de la passion. Il parle de la place.",
     sourate="@@CH:45@@",
     h1="Le désir et la chute portent le même mot",
     ref="Sourate Al-Jâthiyah, 45 : 23",
     kicker="Tadabbur · Verset 6",
     corps=corps("006"), prev="005", nxt="007")

page("007",
     titre="Des années pour comprendre un verset — Sourate Al-Baqarah 2 : 216",
     desc="On aime de toutes ses forces ce qui n'est pas à sa place, on laisse à contrecœur ce qui allait devenir un bien. Certains versets se lisent en une minute, et se comprennent en dix ans.",
     og_desc="Certains versets se lisent en une minute, et se comprennent en dix ans.",
     sourate="@@CH:2@@",
     h1="Des années pour comprendre un verset",
     ref="Sourate Al-Baqarah, 2 : 216",
     kicker="Tadabbur · Verset 7",
     corps=corps("007"), prev="006", nxt="008")

page("008",
     titre="Le souffle qu'on ne programme pas — Sourate Al-Isrâ' 17 : 85",
     desc="Un personnage pleure à l'écran, une machine répond avec chaleur. Les signes de l'émotion s'imitent ; le verset ne décrit pas l'âme, il dit de quoi elle relève — et combien peu nous en savons.",
     og_desc="On imite les larmes. On ne programme pas le souffle.",
     sourate="@@CH:17@@",
     h1="Le souffle qu'on ne programme pas",
     ref="Sourate Al-Isrâ', 17 : 85",
     kicker="Tadabbur · Verset 8",
     corps=corps("008"), prev="007", nxt="009")

page("009",
     titre="Le cri qui disait : viens — Sourate Yûnus 10 : 25",
     desc="Une mère crie le nom de son enfant qui marche vers le feu. Le verset dit d'Allah ce geste : Il appelle — vers une demeure, et sans dire qui.",
     og_desc="Allah appelle à la Demeure de la paix : un appel qui nomme une destination, et ne dit pas qui est appelé.",
     sourate="@@CH:10@@",
     h1="Le cri qui disait : viens",
     ref="Sourate Yûnus, 10 : 25",
     kicker="Tadabbur · Verset 9",
     corps=corps("009"), prev="008", nxt="010")

page("010",
     titre="Celui qui marche ne choisit pas sa monture — Sourate Al-Qasas 28 : 24",
     desc="Mûsâ, seul à Madyan, abreuve les bêtes de deux inconnues puis retourne à l'ombre. Sa prière ne demande rien de précis : elle dit un besoin, et laisse la forme du bien à Celui qui donne.",
     og_desc="« J'ai grand besoin du bien que Tu feras descendre vers moi » : une prière qui ne dicte pas la réponse.",
     sourate="@@CH:28@@",
     h1="Celui qui marche ne choisit pas sa monture",
     ref="Sourate Al-Qasas, 28 : 24",
     kicker="Tadabbur · Verset 10",
     corps=corps("010"), prev="009", nxt="011")

page("011",
     titre="Personne ne l'aurait su — Sourate Al-Baqarah 2 : 30",
     desc="Les anges annoncent le désordre et le sang. La réponse ne nie rien : « Je sais ce que vous ne savez pas. » Un verset médité, Al-Baqarah 2 : 30.",
     og_desc="Le verset ne nie pas le sang. Il dit : Je sais.",
     sourate="@@CH:2@@",
     h1="Personne ne l'aurait su",
     ref="Sourate Al-Baqarah, 2 : 30",
     kicker="Tadabbur · Verset 11",
     corps=corps("011"), prev="010", nxt="012")

page("012",
     titre="Le confort qui endort — Sourate Al-Wâqi'ah 56 : 45",
     desc="Une ombre ni fraîche ni douce, puis une ligne : « Ils vivaient auparavant dans le luxe. » Le mot dit une aisance reçue. Un verset médité, Al-Wâqi'ah 56 : 45.",
     og_desc="Il ne dit pas : ils étaient riches. Il dit : on les avait mis dans l'aisance.",
     sourate="@@CH:56@@",
     h1="Le confort qui endort",
     ref="Sourate Al-Wâqi'ah, 56 : 45",
     kicker="Tadabbur · Verset 12",
     corps=corps("012"), prev="011", nxt="013")

page("013",
     titre="Une réponse sans « Dis » — Sourate Al-Baqarah 2 : 186 — Tadabbur",
     desc="Treize fois, une question posée au Prophète reçoit sa réponse par « Dis ». Une seule fois, on l'interroge sur Allah, et la réponse commence par « Je ». Un verset médité, Al-Baqarah 2 : 186.",
     og_desc="On parlait d'Allah. Le verset fait passer à parler à Allah.",
     sourate="@@CH:2@@",
     h1="Une réponse sans « Dis »",
     ref="Sourate Al-Baqarah, 2 : 186",
     kicker="Tadabbur · Verset 13",
     corps=corps("013"), prev="012", nxt="014")

page("014",
     titre="L'ordonnance dans la poche — Sourate Yûnus 10 : 57 — Tadabbur",
     desc="Une exhortation, une guérison, un guide, une miséricorde : le verset décrit un traitement complet. Et la racine du mot « guérison » ne revient que six fois dans le Coran. Un verset médité, Yûnus 10 : 57.",
     og_desc="Le remède est déjà venu. Reste à le prendre jusqu'au bout.",
     sourate="@@CH:10@@",
     h1="L'ordonnance dans la poche",
     ref="Sourate Yûnus, 10 : 57",
     kicker="Tadabbur · Verset 14",
     corps=corps("014"), prev="013", nxt="015")

page("015",
     titre="Ils tenaient un trésor — Sourate Yûsuf 12 : 20 — Tadabbur",
     desc="Un prophète vendu pour quelques pièces. Méditation sur Yûsuf 12 : 20 : le prix que les gens posent sur une personne, et ce qu'elle vaut auprès d'Allah.",
     og_desc="Ils le vendirent pour quelques pièces. Le prix parlait des vendeurs, pas de lui.",
     sourate="@@CH:12@@",
     h1="Ils tenaient un trésor",
     ref="Sourate Yûsuf, 12 : 20",
     kicker="Tadabbur · Verset 15",
     corps=corps("015"), prev="014", nxt=None)
