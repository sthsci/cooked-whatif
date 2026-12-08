"""
Fields of study in Taiwan, South Korea and Hong Kong, put onto ISCED-F 2013 so that the EU edition's job mixes
(eu/scripts/fields.py) can score them.

Taiwan's Ministry of Education codes departments with the 5th revision of its standard classification of fields of
study (學科標準分類), whose first four digits are the ISCED-F detailed field: no mapping is needed. Korea's KEDI
classification (소계열, 121 fields) and Hong Kong's UGC academic programme categories (17) are mapped here by hand;
where a field spans several ISCED-F fields it gets a weighted mix. These are judgement calls made with Claude.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "eu" / "scripts"))
import fields as eu  # noqa: E402

LANG = {"F0231": .6, "F0232": .4}   # a foreign-language department: the language itself, plus its literature
KR = {
    # 공학 engineering
    "건축ㆍ설비공학": "F0732", "건축학": "F0731", "조경학": "F0731", "지상교통공학": "F0716",
    "항공학": {"F0716": .4, "F104": .3, "F1015": .3},   # aeronautics, pilots and cabin-crew (항공서비스) programmes
    "해양공학": {"F0716": .5, "F104": .5},               # naval architecture and navigation (maritime universities)
    "금속공학": "F0715", "기계공학": "F0715", "자동차공학": "F0716", "교양공학": "F0710", "기전공학": "F0714",
    "응용공학": "F0710", "산업공학": "F0710", "반도체ㆍ세라믹공학": {"F0714": .5, "F0722": .5}, "섬유공학": "F0723",
    "신소재공학": "F0722", "재료공학": "F0722", "전기공학": "F0713", "전자공학": "F0714", "제어계측공학": "F0714",
    "광학공학": "F0714", "에너지공학": "F0713", "응용소프트웨어공학": "F0613", "전산학ㆍ컴퓨터공학": "F0610",
    "정보ㆍ통신공학": {"F0612": .5, "F0714": .5}, "도시공학": "F0731", "토목공학": "F0732", "화학공학": "F0711",
    # 교육 education
    "교육학": "F0111", "유아교육학": "F0112", "초등교육학": "F0113", "특수교육학": "F0113", "공학교육": "F0114",
    "사회교육": "F0114", "언어교육": "F0114", "예체능교육": "F0114", "인문교육": "F0114", "자연계교육": "F0114",
    "무전공": "F000",
    # 사회 social sciences, business and law
    "경영학": "F0413", "경제학": "F0311", "관광학": "F1015", "광고ㆍ홍보학": "F0414", "교양경상학": "F0410",
    "금융ㆍ회계ㆍ세무학": {"F0411": .5, "F0412": .5}, "무역ㆍ유통학": "F0416", "법학": "F042",
    "가족ㆍ사회ㆍ복지학": "F0923", "교양사회과학": "F0310", "국제학": "F0312", "도시ㆍ지역학": {"F0731": .5, "F0314": .5},
    "사회학": "F0314", "언론ㆍ방송ㆍ매체학": "F0321", "정치외교학": "F0312", "행정학": "F0413",
    # 예체능 arts and sport
    "기타디자인": "F0212", "디자인일반": "F0212", "산업디자인": "F0212", "시각디자인": "F0211", "패션디자인": "F0212",
    "무용": "F0215", "체육": "F1014", "순수미술": "F0213", "응용미술": "F0214", "조형": "F0213",
    "연극ㆍ영화": {"F0215": .5, "F0211": .5}, "국악": "F0215", "기악": "F0215", "기타음악": "F0215", "성악": "F0215",
    "음악학": "F0215", "작곡": "F0215", "공예": "F0214", "사진ㆍ만화": "F0211", "영상ㆍ예술": "F0211",
    # 의약 medicine and health
    "간호학": "F0913", "약학": "F0916", "의학": "F0912", "치의학": "F0911", "한의학": "F0912", "보건학": "F0919",
    "의료공학": "F0914", "재활학": "F0915",
    # 인문 humanities
    "교양어ㆍ문학": "F0230", "국어ㆍ국문학": "F0232", "언어학": "F0232", "기타아시아어ㆍ문학": LANG, "기타유럽어ㆍ문학": LANG,
    "독일어ㆍ문학": LANG, "러시아어ㆍ문학": LANG, "스페인어ㆍ문학": LANG, "영미어ㆍ문학": LANG, "일본어ㆍ문학": LANG,
    "중국어ㆍ문학": LANG, "프랑스어ㆍ문학": LANG, "교양인문학": "F0220", "국제지역학": {"F0231": .5, "F0314": .5},
    "문헌정보학": "F0322", "문화ㆍ민속ㆍ미술사학": "F0222", "심리학": "F0313", "역사ㆍ고고학": "F0222", "종교학": "F0221",
    "철학ㆍ윤리학": "F0223",
    # 자연 natural sciences, agriculture and human ecology
    "농업학": "F0811", "산림ㆍ원예학": {"F082": .5, "F0812": .5}, "수산학": "F083", "동물ㆍ수의학": {"F084": .5, "F0811": .5},
    "생명과학": "F0511", "생물학": "F0511", "자원학": {"F0724": .5, "F0532": .5}, "화학": "F0531",
    "환경학": {"F0521": .5, "F0712": .5}, "가정관리학": "F1010", "교양생활과학": "F1010",
    "식품영양학": {"F0915": .5, "F0721": .5},             # dietitians and food science
    "의류ㆍ의상학": {"F0723": .5, "F0212": .5}, "교양자연과학": "F050", "물리ㆍ과학": "F0533", "수학": "F0541",
    "지구ㆍ지리학": "F0532", "천문ㆍ기상학": "F0533", "통계학": "F0542",
}
HK = {
    "Architecture and Town Planning": "F0731",
    "Arts, Design and Performing Arts": {"F0212": .4, "F0213": .2, "F0215": .2, "F0211": .2},
    "Biological Sciences": "F0511",
    "Business and Management Studies": {"F0413": .5, "F0411": .2, "F0412": .2, "F0414": .1},
    "Computer Science and Information Technology": {"F0613": .5, "F0610": .5},
    "Engineering and Technology": {"F0710": .4, "F0713": .15, "F0714": .2, "F0715": .15, "F0732": .1},
    "Humanities": {"F0222": .4, "F0223": .2, "F0221": .1, "F0232": .3},
    "Languages and Related Studies": {"F0231": .6, "F0232": .4},
    "Law": "F042",
    "Mathematical Sciences": {"F0541": .6, "F0542": .4},
    "Physical Sciences": {"F0531": .4, "F0533": .4, "F0532": .2},
    "Social Sciences": {"F0311": .25, "F0312": .2, "F0313": .2, "F0314": .25, "F0923": .1},
    "Studies Allied to Medicine and Health": {"F0913": .4, "F0915": .2, "F0914": .2, "F0916": .1, "F0919": .1},
    "Media, Journalism and Communications": "F0321",
    "Medicine": "F0912",
    "Education": {"F0114": .6, "F0113": .2, "F0112": .2},
    "Dentistry": "F0911",
}
GENERIC = {"00": "F000", "01": "F0110", "02": "F020", "03": "F030", "04": "F040", "05": "F050", "06": "F0610",
           "07": "F070", "08": "F080", "09": "F090", "10": "F100"}
NARROW = {"000": "Generic programmes", "001": "Generic programmes", "002": "Generic programmes", "003": "Generic programmes",
          "009": "Other or unknown", "011": "Education", "018": "Education", "021": "Arts", "022": "Humanities",
          "023": "Languages", "028": "Arts and humanities", "031": "Social and behavioural sciences",
          "032": "Journalism and information", "041": "Business and administration", "042": "Law",
          "051": "Biological sciences", "052": "Environment", "053": "Physical sciences", "054": "Mathematics and statistics",
          "061": "ICT", "068": "ICT", "071": "Engineering", "072": "Manufacturing and processing",
          "073": "Architecture and construction", "078": "Engineering", "081": "Agriculture", "082": "Forestry",
          "083": "Fisheries", "084": "Veterinary", "091": "Health", "092": "Welfare", "101": "Personal services",
          "102": "Hygiene and occupational health", "103": "Security services", "104": "Transport services"}


def tw_code(dept):
    """Taiwan MOE department code (leading zero dropped) to an ISCED-F code that has a job mix."""
    d = str(dept).zfill(8)
    if d.startswith("99"):
        return "F009"
    for c in ("F" + d[:4], "F" + d[:3], "F" + d[:3] + "0"):
        if c in eu.FIELD:
            return c
    return GENERIC[d[:2]]


def as_mix(spec):
    """A field spec (one ISCED-F code or {code: weight}) as a normalised {code: weight}."""
    if isinstance(spec, str):
        return {spec: 1.0}
    t = sum(spec.values())
    return {k: v / t for k, v in spec.items()}


def narrow_of(code):
    return code[1:4]


def narrow_name(n):
    if n in NARROW:
        return NARROW[n]
    return eu.BROAD[n[:2]] + (" (general)" if n.endswith("0") else "")


for _spec in list(KR.values()) + list(HK.values()):
    for _c in as_mix(_spec):
        assert _c in eu.FIELD, _c
