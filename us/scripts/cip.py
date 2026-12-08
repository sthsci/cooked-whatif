"""
Editable assumptions: where graduates of each US field of study (CIP 2020) typically work.

IPEDS reports each institution's graduates by six-digit CIP code. Each code is mapped, by its two-digit series
with four-digit exceptions, to an ISCED-F 2013 detailed field of the EU edition (eu/scripts/fields.py), and so to
the same job mix: most reuse a UK subject's mix (universities/scripts/subjects.py), so all three editions share one
set of assumptions. A few US programmes with no close ISCED counterpart (public health, health administration,
theology and ministry, real estate...) get their own mix below. Jobs are US 2018 SOC codes scored with Microsoft's
AI applicability score and physical-task share. These are judgement calls made with Claude, not survey data.
build_table.py checks them against the official NCES CIP-to-SOC crosswalk.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "eu" / "scripts"))
import fields as eu  # noqa: E402

OCC = dict(eu.OCC)
OCC.update({
    "clergy": ("Clergy / minister", ["21-2011"]),
    "religious_ed": ("Director of religious education", ["21-2021"]),
    "optometrist": ("Optometrist", ["29-1041"]),
    "chiropractor": ("Chiropractor", ["29-1011"]),
    "physician_asst": ("Physician assistant", ["29-1071"]),
    "dental_hyg": ("Dental hygienist", ["29-1292"]),
    "med_assistant": ("Medical assistant", ["31-9092"]),
    "athletic_trainer": ("Athletic trainer", ["29-9091"]),
    "audiologist": ("Audiologist", ["29-1181"]),
    "real_estate": ("Real estate agent / broker", ["41-9022", "41-9021"]),
    "property_mgr": ("Property manager", ["11-9141"]),
    "insurance": ("Insurance underwriter / agent", ["13-2053", "41-3021"]),
    "claims": ("Claims adjuster", ["13-1031"]),
    "paralegal_us": ("Paralegal / legal assistant", ["23-2011"]),
    "health_info": ("Health information technologist", ["29-9021"]),
    "ops_analyst": ("Operations research analyst", ["15-2031"]),
    "mgmt_analyst": ("Management analyst", ["13-1111"]),
    "logistician": ("Logistician", ["13-1081"]),
    "mis_mgr": ("IT manager", ["11-3021"]),
})

# CIP two-digit series -> ISCED-F detailed field (eu.FIELD key)
SERIES = {
    "01": "F0811", "03": "F0522", "04": "F0731", "05": "F0314", "09": "F0321", "10": "F0211", "11": "F0610",
    "12": "F1013", "13": "F0114", "14": "F0710", "15": "F0715", "16": "F0231", "19": "F0922", "22": "F042",
    "23": "F0232", "24": "F009", "25": "F0322", "26": "F0511", "27": "F0541", "28": "F1031", "29": "F1031",
    "30": "F009", "31": "F1014", "38": "F0223", "39": "F0221", "40": "F0533", "41": "F0510", "42": "F0313",
    "43": "F1032", "44": "F0923", "45": "F0314", "46": "F0732", "47": "F0715", "48": "F0715", "49": "F104",
    "50": "F0213", "51": "F0910", "52": "F0413", "54": "F0222", "60": "F0912", "61": "F0912",
}
# four-digit exceptions -> ISCED-F detailed field
FOUR = {
    "01.10": "F0721", "01.11": "F0812", "01.80": "F084", "03.05": "F082", "03.06": "F0522",
    "05.01": "F0231",
    "09.04": "F0321", "09.09": "F0414",
    "11.02": "F0613", "11.04": "F0612", "11.05": "F0612", "11.07": "F0613", "11.08": "F0613", "11.09": "F0612", "11.10": "F0612",
    "13.01": "F0111", "13.03": "F0111", "13.04": "F0111", "13.05": "F0111", "13.06": "F0111", "13.10": "F0113",
    "13.12": "F0113", "13.13": "F0114", "13.14": "F0114",
    "14.02": "F0716", "14.07": "F0711", "14.08": "F0732", "14.09": "F0714", "14.10": "F0713", "14.14": "F0712",
    "14.18": "F0722", "14.19": "F0715", "14.33": "F0732", "14.42": "F0714", "14.47": "F0714",
    "15.03": "F0713", "15.10": "F0732",
    "19.05": "F0915", "19.09": "F0723",
    "26.02": "F0512", "26.13": "F0522",
    "27.05": "F0542",
    "30.01": "F058", "30.08": "F0541", "30.17": "F0313", "30.19": "F0915", "30.20": "F0312", "30.25": "F0313",
    "30.27": "F0511", "30.30": "F0541", "30.31": "F0613", "30.33": "F0522", "30.70": "F0542", "30.71": "F0542",
    "31.01": "F1015", "31.03": "F1015",
    "40.04": "F0532", "40.05": "F0531", "40.06": "F0532",
    "44.04": "F0312", "44.05": "F0312",
    "45.06": "F0311", "45.07": "F0532", "45.09": "F0312", "45.10": "F0312", "45.12": "F0731",
    "50.03": "F0215", "50.04": "F0212", "50.05": "F0215", "50.06": "F0211", "50.09": "F0215",
    "51.02": "F0915", "51.04": "F0911", "51.09": "F0914", "51.10": "F0914", "51.12": "F0912", "51.20": "F0916",
    "51.23": "F0915", "51.31": "F0915", "51.38": "F0913",
    "52.03": "F0411", "52.06": "F0311", "52.07": "F0416", "52.08": "F0412", "52.09": "F1013", "52.14": "F0414",
    "52.18": "F0416", "52.19": "F0416", "52.20": "F0732",
}
# US programmes with their own mix: four-digit CIP -> (ISCED-F field for its broad group, job mix)
OWN = {
    "22.03": ("F042", dict(paralegal_us=.55, admin=.20, lawyer=.05, customer_service=.10, retail=.10)),
    "39.06": ("F0221", dict(clergy=.50, religious_ed=.10, counsellor=.10, youth_worker=.10, teacher=.08, admin=.07, social_worker=.05)),
    "39.07": ("F0221", dict(clergy=.45, counsellor=.25, religious_ed=.10, social_worker=.10, admin=.10)),
    "39.04": ("F0221", dict(religious_ed=.45, clergy=.15, teacher=.15, youth_worker=.15, admin=.10)),
    "51.06": ("F0911", dict(dental_hyg=.70, med_assistant=.10, admin=.10, retail=.10)),
    "51.07": ("F0910", dict(health_mgr=.40, admin=.25, health_info=.10, data_an=.10, hr=.05, customer_service=.10)),
    "51.08": ("F0910", dict(med_assistant=.60, admin=.20, care_worker=.10, retail=.10)),
    "51.15": ("F0923", dict(counsellor=.45, social_worker=.20, psych=.10, care_worker=.10, admin=.10, youth_worker=.05)),
    "51.17": ("F0912", dict(optometrist=.90, health_mgr=.05, retail=.05)),
    "51.01": ("F0912", dict(chiropractor=.90, physio=.05, health_mgr=.05)),
    "51.22": ("F0910", dict(public_health=.30, health_mgr=.15, data_an=.10, policy=.10, admin=.15, lab_tech=.05,
                            social_worker=.10, care_worker=.05)),
    "51.27": ("F0910", dict(health_info=.40, data_an=.25, health_mgr=.15, it_support=.10, admin=.10)),
    "51.09": ("F0914", dict(radiographer=.30, sonographer=.15, lab_tech=.15, physician_asst=.15, paramedic=.10,
                            med_sci=.05, health_mgr=.10)),
    "51.00": ("F0910", dict(physician_asst=.10, nurse=.10, physio=.08, athletic_trainer=.07, lab_tech=.10, health_mgr=.15,
                            admin=.15, care_worker=.10, retail=.10, med_sci=.05)),
    "51.02": ("F0915", dict(speech=.55, audiologist=.15, teacher=.10, ta=.10, care_worker=.05, admin=.05)),
    "31.05": ("F1014", dict(athletic_trainer=.15, fitness=.20, sports_coach=.15, physio=.10, teacher=.15, exercise_phys=.05,
                            retail=.10, admin=.10)),
    "52.10": ("F0413", dict(hr=.55, admin=.20, consultant=.10, customer_service=.05, retail=.05, bizdev=.05)),
    "52.12": ("F0413", dict(mis_mgr=.20, sys_arch=.15, data_an=.20, it_support=.15, consultant=.10, swe=.10, admin=.10)),
    "52.13": ("F0413", dict(ops_analyst=.25, mgmt_analyst=.20, logistician=.15, supply=.10, data_an=.15, consultant=.05, admin=.10)),
    "52.15": ("F0413", dict(real_estate=.50, property_mgr=.20, fin_an=.10, admin=.10, customer_service=.10)),
    "52.17": ("F0412", dict(insurance=.45, claims=.20, actuary=.10, risk=.10, customer_service=.10, admin=.05)),
    "52.02": ("F0413", dict(mgmt_analyst=.10, bizdev=.15, hr=.05, marketing=.10, fin_an=.08, supply=.07, admin=.15,
                            retail=.15, customer_service=.10, founder=.05)),
}
# broad group names (ISCED-F 2013), as in the EU edition
BROAD = eu.BROAD
STEM, HEALTH, ARTS_HUMS = eu.STEM, eu.HEALTH, eu.ARTS_HUMS
BUSINESS = {"04"}


def resolve(cip):
    """'52.0201' -> (ISCED-F field code, job mix normalised to 1)."""
    c4, c2 = cip[:5], cip[:2]
    if c4 in OWN:
        code, m = OWN[c4]
    else:
        code = FOUR.get(c4) or SERIES.get(c2) or "F009"
        m = eu.FIELD[code]
        m = eu.uk.M[m] if isinstance(m, str) else m
    s = sum(m.values())
    return code, {k: v / s for k, v in m.items()}


def broad_of(code):
    return code[1:3]
