"""
Editable assumptions: where graduates of each Australian / New Zealand field of education typically work.

Australia classifies courses by ASCED (Australian Standard Classification of Education, 2001) and New Zealand by
NZSCED, which shares ASCED's broad (2-digit) and narrow (4-digit) codes. Each narrow field is mapped to an ISCED-F
2013 detailed field of the EU edition (eu/scripts/fields.py), and so to the same job mix, most of which reuse a UK
subject's mix (universities/scripts/subjects.py): all editions share one set of assumptions. A few narrow fields
borrow the US edition's mix (us/scripts/cip.py) for the same field (optometry, public health). Jobs are US 2018 SOC
codes scored with Microsoft's AI applicability score and physical-task share. These are judgement calls made with
Claude, not survey data.

Where only a broad field is known, it stands for a typical mix of its narrow fields (BROAD_MIX), so a university
reporting "Health" is scored as a blend of medicine, nursing, pharmacy and so on rather than as one of them.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "us" / "scripts"))
import cip  # noqa: E402  (imports eu/scripts/fields.py as cip.eu)

eu = cip.eu
OCC = cip.OCC

BROAD = {
    "01": "Natural and physical sciences", "02": "Information technology", "03": "Engineering and related technologies",
    "04": "Architecture and building", "05": "Agriculture, environmental and related studies", "06": "Health",
    "07": "Education", "08": "Management and commerce", "09": "Society and culture", "10": "Creative arts",
    "11": "Food, hospitality and personal services", "12": "Mixed field programmes",
}

# narrow ASCED / NZSCED field -> ISCED-F detailed field (its mix), or (ISCED-F field for the broad group, own mix)
NARROW = {
    "0101": "F0541", "0103": "F0533", "0105": "F0531", "0107": "F0532", "0109": "F0511", "0199": "F0530",
    "0201": "F0613", "0203": "F0610", "0299": "F0610",
    "0301": "F0715", "0303": "F0711", "0305": "F0716", "0307": "F0715", "0309": "F0732", "0311": "F0732",
    "0313": "F0713", "0315": "F0716", "0317": "F0716", "0399": "F0710",
    "0401": "F0731", "0403": "F0732",
    "0501": "F0811", "0503": "F0812", "0505": "F082", "0507": "F083", "0509": "F0522", "0599": "F0810",
    "0601": "F0912", "0603": "F0913", "0605": "F0916", "0607": "F0911", "0609": ("F0914", cip.OWN["51.17"][1]),
    "0611": "F084", "0613": ("F0910", cip.OWN["51.22"][1]), "0615": "F0914", "0617": "F0915", "0619": "F0917", "0699": "F0910",
    "0701": "F0110", "0703": "F0111", "0799": "F0110",
    "0801": "F0411", "0803": "F0413", "0805": "F0414", "0807": "F1015", "0809": "F0415", "0811": "F0412", "0899": "F0410",
    "0901": "F0312", "0903": "F0314", "0905": "F0923", "0907": "F0313", "0909": "F042", "0911": "F1032",
    "0913": "F0322", "0915": "F0230", "0917": "F0223", "0919": "F0311", "0921": "F1014", "0999": "F0310",
    "1001": "F0215", "1003": "F0213", "1005": "F0212", "1007": "F0320", "1099": "F0210",
    "1101": "F1013", "1103": "F1012",
    "1201": "F000", "1203": "F000", "1205": "F000", "1299": "F000",
}
NARROW_NAME = {
    "0101": "Mathematical sciences", "0103": "Physics and astronomy", "0105": "Chemical sciences", "0107": "Earth sciences",
    "0109": "Biological sciences", "0199": "Other natural and physical sciences", "0201": "Computer science",
    "0203": "Information systems", "0299": "Other information technology", "0301": "Manufacturing engineering",
    "0303": "Process and resources engineering", "0305": "Automotive engineering", "0307": "Mechanical and industrial engineering",
    "0309": "Civil engineering", "0311": "Geomatic engineering", "0313": "Electrical and electronic engineering",
    "0315": "Aerospace engineering", "0317": "Maritime engineering", "0399": "Other engineering",
    "0401": "Architecture and urban environment", "0403": "Building", "0501": "Agriculture", "0503": "Horticulture and viticulture",
    "0505": "Forestry studies", "0507": "Fisheries studies", "0509": "Environmental studies", "0599": "Other agriculture and environment",
    "0601": "Medical studies", "0603": "Nursing", "0605": "Pharmacy", "0607": "Dental studies", "0609": "Optical science",
    "0611": "Veterinary studies", "0613": "Public health", "0615": "Radiography", "0617": "Rehabilitation therapies",
    "0619": "Complementary therapies", "0699": "Other health", "0701": "Teacher education", "0703": "Curriculum and education studies",
    "0799": "Other education", "0801": "Accountancy", "0803": "Business and management", "0805": "Sales and marketing",
    "0807": "Tourism", "0809": "Office studies", "0811": "Banking and finance", "0899": "Other management and commerce",
    "0901": "Political science and policy", "0903": "Studies in human society", "0905": "Human welfare studies and services",
    "0907": "Behavioural science", "0909": "Law", "0911": "Justice and law enforcement", "0913": "Librarianship and curatorial studies",
    "0915": "Language and literature", "0917": "Philosophy and religious studies", "0919": "Economics and econometrics",
    "0921": "Sport and recreation", "0999": "Other society and culture", "1001": "Performing arts", "1003": "Visual arts and crafts",
    "1005": "Graphic and design studies", "1007": "Communication and media studies", "1099": "Other creative arts",
    "1101": "Food and hospitality", "1103": "Personal services", "1201": "General education", "1203": "Social skills",
    "1205": "Employment skills", "1299": "Other mixed field",
}
# a broad field alone stands for this mix of its narrow fields (rough shares of Australian university completions)
BROAD_MIX = {
    "01": {"0109": .45, "0101": .12, "0105": .10, "0103": .06, "0107": .07, "0199": .20},
    "02": {"0201": .55, "0203": .35, "0299": .10},
    "03": {"0309": .25, "0313": .20, "0307": .20, "0303": .12, "0399": .13, "0315": .05, "0311": .05},
    "04": {"0401": .65, "0403": .35},
    "05": {"0509": .55, "0501": .30, "0503": .08, "0599": .07},
    "06": {"0603": .38, "0601": .12, "0617": .14, "0613": .14, "0605": .05, "0607": .03, "0615": .04, "0699": .10},
    "07": {"0701": .85, "0703": .10, "0799": .05},
    "08": {"0803": .45, "0801": .18, "0811": .10, "0805": .12, "0899": .10, "0807": .05},
    "09": {"0907": .20, "0909": .20, "0903": .15, "0905": .12, "0915": .06, "0901": .06, "0919": .06, "0921": .05,
           "0917": .03, "0911": .04, "0999": .03},
    "10": {"1007": .40, "1005": .25, "1001": .20, "1003": .12, "1099": .03},
    "11": {"1101": .80, "1103": .20},
    "12": {"1299": 1.0},
}


def resolve(code):
    """'0603' or '060301' -> (ISCED-F field code, job mix normalised to 1); a 2-digit code -> a blend (BROAD_MIX)."""
    code = str(code).strip()
    if len(code) == 2:
        mixes = [(w, resolve(n)) for n, w in BROAD_MIX[code].items()]
        m = {}
        for w, (_, mm) in mixes:
            for k, v in mm.items():
                m[k] = m.get(k, 0) + w * v
        # the ISCED-F broad group of the blend is that of its largest narrow field
        return max(mixes, key=lambda t: t[0])[1][0], m
    n = code[:4]
    v = NARROW.get(n) or NARROW.get(n[:2] + "99")
    if v is None:
        return resolve(n[:2])
    if isinstance(v, tuple):
        isced, m = v
    else:
        isced, m = v, eu.FIELD[v]
        m = eu.uk.M[m] if isinstance(m, str) else m
    s = sum(m.values())
    return isced, {k: w / s for k, w in m.items()}


def broad_of(isced):
    return eu.broad_of(isced)


if __name__ == "__main__":
    # every code resolves and every job is known
    for c in list(NARROW) + list(BROAD_MIX):
        isced, m = resolve(c)
        assert abs(sum(m.values()) - 1) < 1e-9 and all(k in OCC for k in m), c
    print(len(NARROW), "narrow and", len(BROAD_MIX), "broad codes resolve")
