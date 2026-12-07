"""
Editable assumptions: where graduates of each ISCED-F 2013 field typically work.

ETER gives each institution's graduates by broad field (11 groups). Eurostat gives each country's graduates by
detailed field (about 150 codes). Each detailed field gets a job mix: most reuse the mix of the nearest UK subject
(CAH2) from the UK edition (universities/scripts/subjects.py), so both editions share one set of assumptions; fields
with no UK counterpart (hospitality, transport, forestry, military and so on) get their own mix below. Jobs are
linked to US 2018 SOC codes and scored with Microsoft's AI applicability score and physical-task share, exactly as
in the UK edition. These mixes are judgement calls made with Claude, not survey data. Weights are normalised.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "universities" / "scripts"))
import subjects as uk  # noqa: E402

OCC = dict(uk.OCC)
OCC.update({
    "tax": ("Tax adviser", ["13-2082"]),
    "bookkeeper": ("Bookkeeper / accounts clerk", ["43-3031"]),
    "fin_adv": ("Financial adviser", ["13-2052"]),
    "receptionist": ("Receptionist", ["43-4171"]),
    "food_mgr": ("Restaurant / catering manager", ["11-9051"]),
    "lodging_mgr": ("Hotel manager", ["11-9081"]),
    "chef": ("Chef", ["35-1011"]),
    "event": ("Event planner", ["13-1121"]),
    "travel_agent": ("Travel agent", ["41-3041"]),
    "rec_mgr": ("Leisure / recreation manager", ["11-9072"]),
    "pilot": ("Pilot", ["53-2011"]),
    "ship_officer": ("Ship's officer", ["53-5021"]),
    "transport_mgr": ("Transport / logistics manager", ["11-3071"]),
    "transport_super": ("Transport supervisor", ["53-1047"]),
    "forester": ("Forester", ["19-1032"]),
    "forest_worker": ("Forestry worker", ["45-4011"]),
    "fisher": ("Fisher", ["45-3031"]),
    "ag_tech": ("Agricultural technician", ["19-4012"]),
    "mining_eng": ("Mining engineer", ["17-2151"]),
    "food_worker": ("Food production worker", ["51-3092"]),
    "inspector": ("Quality inspector", ["51-9061"]),
    "tailor": ("Tailor / garment maker", ["51-6052"]),
    "hw_eng": ("Computer hardware engineer", ["17-2061"]),
    "mech_tech": ("Engineering technician", ["17-3027"]),
    "prod_super": ("Production supervisor", ["51-1011"]),
    "hs_spec": ("Health and safety specialist", ["19-5011"]),
    "hs_eng": ("Safety engineer", ["17-2111"]),
    "cleaner": ("Cleaner / domestic worker", ["37-2011"]),
    "hairdresser": ("Hairdresser / beautician", ["39-5012", "39-5092"]),
    "massage": ("Massage / complementary therapist", ["31-9011"]),
    "security": ("Security officer", ["33-9032"]),
    "firefighter": ("Firefighter", ["33-2011"]),
    "detective": ("Investigator", ["33-3021"]),
    "police_super": ("Police supervisor", ["33-1012"]),
    "childcare": ("Childcare worker", ["39-9011"]),
})

# detailed (or leaf) ISCED-F code -> a UK CAH2 subject (reuse its mix) or a mix of jobs
FIELD = {
    # 00 generic
    "F000": "CAH23-01", "F001": "CAH23-01", "F002": "CAH23-01", "F003": "CAH23-01", "F009": "CAH23-01",
    # 01 education
    "F0110": "CAH22-01", "F0111": "CAH22-01", "F0113": "CAH22-01", "F0119": "CAH22-01", "F018": "CAH22-01",
    "F0112": dict(early_years=.55, childcare=.10, primary_teacher=.10, ta=.10, care_worker=.08, admin=.07),
    "F0114": dict(teacher=.60, primary_teacher=.10, ta=.08, lecturer=.04, admin=.08, retail=.05, youth_worker=.05),
    # 02 arts and humanities
    "F0210": "CAH25-01", "F0211": "CAH24-01", "F0212": "CAH25-01", "F0213": "CAH25-01", "F0214": "CAH25-01",
    "F0215": "CAH25-02", "F0219": "CAH25-01",
    "F0220": "CAH20-01", "F0221": "CAH20-02", "F0222": "CAH20-01", "F0223": "CAH20-02", "F0229": "CAH20-01",
    "F0230": "CAH19-04", "F0231": "CAH19-04", "F0232": "CAH19-01", "F0239": "CAH19-04",
    "F028": "CAH20-01", "F029": "CAH20-01", "F020": "CAH20-01",
    # 03 social sciences, journalism and information
    "F0310": "CAH15-01", "F0311": "CAH15-02", "F0312": "CAH15-03", "F0313": "CAH04-01", "F0314": "CAH15-01",
    "F0319": "CAH15-01", "F0320": "CAH24-01", "F0321": "CAH24-01", "F0329": "CAH24-01",
    "F0322": dict(librarian=.35, archivist=.25, admin=.15, data_an=.08, teacher=.05, retail=.06, it_support=.06),
    "F038": "CAH15-01", "F039": "CAH15-01", "F030": "CAH15-01",
    # 04 business, administration and law
    "F0410": "CAH17-01", "F0413": "CAH17-01", "F0417": "CAH17-01", "F0419": "CAH17-01", "F048": "CAH17-01",
    "F049": "CAH17-01", "F040": "CAH17-01",
    "F0411": dict(accountant=.45, tax=.15, bookkeeper=.12, fin_an=.08, admin=.08, consultant=.05, risk=.04, customer_service=.03),
    "F0412": dict(fin_an=.25, fin_adv=.12, risk=.10, accountant=.10, trader=.05, actuary=.05, customer_service=.10,
                  admin=.10, data_an=.05, consultant=.08),
    "F0414": dict(marketing=.25, marketing_mgr=.10, pr=.10, bizdev=.12, graphic=.05, product_mgr=.05, admin=.10,
                  retail=.12, customer_service=.06, data_an=.05),
    "F0415": dict(admin=.55, receptionist=.15, bookkeeper=.10, customer_service=.10, hr=.05, retail=.05),
    "F0416": dict(retail=.30, bizdev=.20, supply=.15, marketing=.10, customer_service=.10, admin=.08, founder=.07),
    "F042": "CAH16-01",
    # 05 natural sciences, mathematics and statistics
    "F0510": "CAH03-01", "F0511": "CAH03-01", "F0512": "CAH03-01", "F0519": "CAH03-01",
    "F0520": "CAH26-01", "F0521": "CAH26-01", "F0529": "CAH26-01",
    "F0522": dict(ecologist=.20, conservation=.20, env_sci=.15, forester=.05, teacher=.08, admin=.10, retail=.10,
                  farm=.05, policy=.07),
    "F0530": "CAH07-04", "F0531": "CAH07-02", "F0533": "CAH07-01", "F0539": "CAH07-04",
    "F0532": dict(geosci=.30, env_sci=.15, mining_eng=.05, data_an=.08, teacher=.08, consultant=.06, surveyor=.06,
                  admin=.08, retail=.06, civil=.04, climate=.04),
    "F0540": "CAH09-01", "F0541": "CAH09-01",
    "F0542": dict(statistician=.25, data_sci=.15, data_an=.20, actuary=.08, fin_an=.10, swe=.07, risk=.05, admin=.05, teacher=.05),
    "F058": "CAH07-04", "F059": "CAH07-04", "F050": "CAH07-04",
    # 06 information and communication technologies
    "F0610": "CAH11-01", "F0619": "CAH11-01", "F068": "CAH11-01",
    "F0611": dict(it_support=.30, admin=.20, data_an=.10, swe=.15, customer_service=.10, ux=.05, retail=.10),
    "F0612": dict(sys_arch=.30, it_support=.20, cyber=.15, swe=.20, data_an=.10, consultant=.05),
    "F0613": dict(swe=.60, sys_arch=.08, ml_eng=.07, data_sci=.05, ux=.05, product_mgr=.05, it_support=.05, cyber=.05),
    # 07 engineering, manufacturing and construction
    "F0710": "CAH10-01", "F0719": "CAH10-01", "F078": "CAH10-01", "F079": "CAH10-01", "F070": "CAH10-01",
    "F0711": dict(chem_eng=.45, chemist=.10, materials_eng=.08, eng_mgr=.07, industrial=.10, energy_eng=.05,
                  lab_tech=.07, consultant=.04, admin=.04),
    "F0712": dict(env_sci=.30, energy_eng=.10, civil=.10, chem_eng=.10, hs_spec=.10, consultant=.10, admin=.10, lab_tech=.10),
    "F0713": dict(elec_eng=.45, energy_eng=.20, electronics=.10, eng_mgr=.07, consultant=.04, mech_tech=.07, admin=.03, swe=.04),
    "F0714": dict(electronics=.35, robotics=.15, elec_eng=.15, hw_eng=.10, swe=.12, eng_mgr=.05, mech_tech=.05, admin=.03),
    "F0715": dict(mech=.45, industrial=.15, mech_tech=.12, materials_eng=.06, eng_mgr=.07, prod_super=.07, admin=.04, consultant=.04),
    "F0716": dict(mech=.30, aero=.30, mech_tech=.12, eng_mgr=.08, industrial=.08, admin=.05, inspector=.07),
    "F0720": "CAH10-03", "F0722": "CAH10-03", "F0729": "CAH10-03",
    "F0721": dict(food_sci=.35, food_worker=.10, industrial=.12, inspector=.10, lab_tech=.10, supply=.08, admin=.08, retail=.07),
    "F0723": dict(fashion=.30, tailor=.10, industrial=.10, retail=.20, product_design=.10, admin=.10, supply=.10),
    "F0724": dict(mining_eng=.40, geosci=.15, civil=.08, eng_mgr=.10, hs_eng=.07, mech=.07, admin=.05, env_sci=.08),
    "F0730": "CAH13-01", "F0731": "CAH13-01",
    "F0732": dict(civil=.45, construction_pm=.20, qs=.08, surveyor=.07, cad_tech=.07, eng_mgr=.05, consultant=.04, admin=.04),
    # 08 agriculture, forestry, fisheries and veterinary
    "F0810": "CAH06-01", "F0811": "CAH06-01", "F0819": "CAH06-01", "F080": "CAH06-01", "F088": "CAH06-01", "F089": "CAH06-01",
    "F0812": dict(plant_sci=.25, farm=.20, ag_tech=.10, ecologist=.05, env_sci=.05, supply=.05, admin=.10, retail=.15, consultant=.05),
    "F082": dict(forester=.35, forest_worker=.15, conservation=.15, env_sci=.10, ag_tech=.08, admin=.07, retail=.05, supply=.05),
    "F083": dict(fisher=.20, ship_officer=.10, biologist=.15, food_sci=.10, env_sci=.10, farm=.10, admin=.10, retail=.05, lab_tech=.10),
    "F084": "CAH05-01",
    # 09 health and welfare
    "F0910": "CAH02-06", "F0919": "CAH02-06", "F098": "CAH02-06", "F099": "CAH02-06", "F090": "CAH02-06",
    "F0911": dict(dentist=.85, gp=.03, health_mgr=.04, med_sci=.03, lecturer=.05),
    "F0912": dict(gp=.50, specialist=.32, surgeon=.13, med_sci=.05),
    "F0913": "CAH02-04",
    "F0914": dict(radiographer=.35, sonographer=.20, lab_tech=.20, med_sci=.10, paramedic=.10, health_mgr=.05),
    "F0915": dict(physio=.50, ot=.20, speech=.15, exercise_phys=.05, care_worker=.05, health_mgr=.05),
    "F0916": "CAH02-02",
    "F0917": dict(massage=.40, physio=.20, care_worker=.15, retail=.15, admin=.10),
    "F0920": "CAH15-04", "F0929": "CAH15-04",
    "F0921": dict(care_worker=.45, care_manager=.15, social_worker=.15, nurse=.05, admin=.10, retail=.10),
    "F0922": dict(early_years=.25, childcare=.15, youth_worker=.20, ta=.15, social_worker=.10, care_worker=.05, admin=.05, retail=.05),
    "F0923": dict(social_worker=.50, counsellor=.15, youth_worker=.10, care_manager=.08, care_worker=.07, admin=.05, policy=.05),
    # 10 services
    "F1010": "CAH17-01", "F1019": "CAH17-01", "F100": "CAH17-01", "F108": "CAH17-01", "F109": "CAH17-01",
    "F1011": dict(cleaner=.30, care_worker=.30, retail=.20, admin=.20),
    "F1012": dict(hairdresser=.75, retail=.15, founder=.10),
    "F1013": dict(food_mgr=.20, lodging_mgr=.15, chef=.20, event=.08, retail=.15, customer_service=.10, admin=.07, marketing=.05),
    "F1014": "CAH03-02",
    "F1015": dict(travel_agent=.15, event=.12, lodging_mgr=.10, marketing=.12, rec_mgr=.08, customer_service=.12,
                  retail=.12, admin=.12, bizdev=.07),
    "F1020": dict(hs_spec=.50, hs_eng=.15, env_sci=.10, regulatory=.10, admin=.10, consultant=.05),
    "F1021": dict(hs_spec=.40, env_sci=.20, cleaner=.20, admin=.20),
    "F1022": dict(hs_spec=.55, hs_eng=.20, regulatory=.10, admin=.10, consultant=.05),
    "F1029": dict(hs_spec=.50, hs_eng=.15, env_sci=.10, regulatory=.10, admin=.10, consultant=.05),
    # military jobs are not in O*NET: officers are scored by the nearest civilian jobs
    "F1031": dict(police=.25, police_super=.10, eng_mgr=.10, exec=.10, pilot=.10, security=.10, admin=.10, mech=.10, firefighter=.05),
    "F1030": dict(police=.35, security=.20, firefighter=.15, detective=.10, police_super=.10, admin=.10),
    "F1032": dict(police=.35, security=.20, firefighter=.15, detective=.10, police_super=.10, admin=.10),
    "F1039": dict(police=.35, security=.20, firefighter=.15, detective=.10, police_super=.10, admin=.10),
    "F104": dict(pilot=.25, ship_officer=.15, transport_mgr=.20, supply=.15, transport_super=.10, admin=.10, customer_service=.05),
}

BROAD = {
    "00": "Generic programmes", "01": "Education", "02": "Arts and humanities",
    "03": "Social sciences, journalism and information", "04": "Business, administration and law",
    "05": "Natural sciences, mathematics and statistics", "06": "ICT", "07": "Engineering, manufacturing and construction",
    "08": "Agriculture, forestry, fisheries and veterinary", "09": "Health and welfare", "10": "Services",
}
STEM = {"05", "06", "07", "08"}       # ISCED-F STEM plus agriculture, as ETER's own STEM share is narrower
HEALTH = {"09"}
ARTS_HUMS = {"02"}


def mix(code):
    m = FIELD[code]
    m = uk.M[m] if isinstance(m, str) else m
    s = sum(m.values())
    return {k: v / s for k, v in m.items()}


def broad_of(code):
    return code[1:3]
