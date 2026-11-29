"""
Editable assumptions for the "How cooked is your Imperial degree?" map.

Two tables live here:

1. OCCUPATIONS - the destination jobs. Each one is linked to
   * one or more US 2018 SOC codes, whose Microsoft "AI applicability" scores
     are averaged to give the job's x position, and
   * one UK SOC 2020 unit group, whose ONS ASHE full-time median annual pay
     gives the job's y position.

2. MIXES - for every programme, the share of graduates assumed to go into each
   destination job. These shares are judgement calls (made with Claude), not
   survey data. Weights are normalised by the build script, so they only need
   to be roughly right. Please open a pull request if you know better.

Programme keys are the slug at the end of the course's imperial.ac.uk URL
(UG and PGT) or the "phd-..." ids defined in DOCTORAL below.
"""

# key: (label, [US SOC 2018 codes], UK SOC 2020 code)
OCCUPATIONS = {
    # --- software, data, AI
    "swe":          ("Software developer",                 ["15-1252"], "2134"),
    "ml_eng":       ("Machine-learning engineer",          ["15-1252", "15-2051"], "2134"),
    "ai_res":       ("AI / computer-science researcher",   ["15-1221"], "2139"),
    "data_sci":     ("Data scientist",                     ["15-2051"], "2433"),
    "data_an":      ("Data analyst",                       ["15-2051"], "3544"),
    "cyber":        ("Cyber-security specialist",          ["15-1212"], "2135"),
    "sys_arch":     ("IT systems analyst / architect",     ["15-1211", "15-1241"], "2133"),
    "ux":           ("UX / digital product designer",      ["15-1255"], "2141"),
    "product_mgr":  ("Product / project manager",          ["13-1082"], "2440"),
    # --- finance, business, policy
    "quant":        ("Quantitative analyst",               ["13-2099"], "2422"),
    "fin_an":       ("Financial / investment analyst",     ["13-2051"], "2422"),
    "risk":         ("Financial risk analyst",             ["13-2054"], "2422"),
    "trader":       ("Trader / securities sales",          ["41-3031"], "3531"),
    "wealth":       ("Wealth / financial adviser",         ["13-2052"], "2422"),
    "actuary":      ("Actuary",                            ["15-2011"], "2433"),
    "statistician": ("Statistician",                       ["15-2041"], "2433"),
    "economist":    ("Economist",                          ["19-3011"], "2433"),
    "accountant":   ("Accountant / auditor",               ["13-2011"], "2421"),
    "consultant":   ("Management consultant",              ["13-1111"], "2431"),
    "fin_mgr":      ("Finance manager / director",         ["11-3031"], "1131"),
    "exec":         ("Senior manager",                     ["11-1021"], "1139"),
    "ceo":          ("Chief executive",                    ["11-1011"], "1111"),
    "marketing_mgr":("Marketing manager",                  ["11-2021"], "2432"),
    "marketing":    ("Marketing / market-research specialist", ["13-1161"], "2434"),
    "bizdev":       ("Business development / sales",       ["41-4011", "11-2022"], "3556"),
    "founder":      ("Start-up founder",                   ["11-1011"], "1259"),
    "supply":       ("Supply chain / logistics",           ["13-1081"], "1243"),
    "policy":       ("Policy analyst",                     ["19-3099"], "3560"),
    "patent":       ("Patent attorney",                    ["23-1011"], "2412"),
    "regulatory":   ("Regulatory / quality professional",  ["13-1041"], "2482"),
    # --- engineering
    "aero":         ("Aerospace engineer",                 ["17-2011"], "2126"),
    "mech":         ("Mechanical engineer",                ["17-2141"], "2122"),
    "civil":        ("Civil / structural engineer",        ["17-2051"], "2121"),
    "env_eng":      ("Environmental engineer",             ["17-2081"], "2129"),
    "water":        ("Hydrologist / water engineer",       ["19-2043", "17-2081"], "2129"),
    "transport_eng":("Transport planner",                  ["19-3051"], "2452"),
    "construction_pm": ("Construction project manager",    ["11-9021"], "2455"),
    "chem_eng":     ("Chemical / process engineer",        ["17-2041"], "2125"),
    "materials_eng":("Materials engineer",                 ["17-2131"], "2129"),
    "biomed_eng":   ("Biomedical engineer",                ["17-2031"], "2129"),
    "nuclear":      ("Nuclear engineer",                   ["17-2161"], "2129"),
    "energy_eng":   ("Energy / renewables engineer",       ["17-2199"], "2129"),
    "robotics":     ("Robotics / control engineer",        ["17-2199", "17-3024"], "2129"),
    "mining":       ("Mining / geological engineer",       ["17-2151"], "2129"),
    "petroleum":    ("Subsurface / petroleum engineer",    ["17-2171"], "2129"),
    "elec_eng":     ("Electrical / power engineer",        ["17-2071"], "2123"),
    "electronics":  ("Electronics engineer",               ["17-2072"], "2124"),
    "hw_eng":       ("Chip / hardware engineer",           ["17-2061"], "2124"),
    "industrial":   ("Industrial / operations engineer",   ["17-2112"], "2125"),
    "design":       ("Product / industrial designer",      ["27-1021"], "3429"),
    "eng_mgr":      ("Engineering manager",                ["11-9041"], "2127"),
    "rnd_mgr":      ("R&D manager",                        ["11-9121"], "2161"),
    # --- science
    "chemist":      ("Chemist",                            ["19-2031"], "2111"),
    "biochemist":   ("Biochemist / biophysicist",          ["19-1021"], "2113"),
    "biologist":    ("Biological scientist",               ["19-1029"], "2112"),
    "microbio":     ("Microbiologist",                     ["19-1022"], "2112"),
    "ecologist":    ("Ecologist / wildlife biologist",     ["19-1023"], "2112"),
    "conservation": ("Conservation scientist",             ["19-1031"], "2151"),
    "env_sci":      ("Environmental scientist / consultant", ["19-2041"], "2152"),
    "plant_sci":    ("Plant / soil scientist",             ["19-1013"], "2112"),
    "food_sci":     ("Food scientist",                     ["19-1012"], "2112"),
    "physicist":    ("Physicist",                          ["19-2012"], "2114"),
    "astro":        ("Astronomer / space scientist",       ["19-2011"], "2114"),
    "climate":      ("Climate / atmospheric scientist",    ["19-2021"], "2114"),
    "geosci":       ("Geoscientist",                       ["19-2042"], "2114"),
    "materials_sci":("Materials scientist",                ["19-2032"], "2114"),
    "mathematician":("Mathematician",                      ["15-2021"], "2433"),
    "med_sci":      ("Medical / biomedical scientist",     ["19-1042"], "2113"),
    "epi":          ("Epidemiologist",                     ["19-1041"], "2113"),
    "lab_tech":     ("Laboratory technician",              ["19-4021"], "3111"),
    "clin_res":     ("Clinical research / trials",         ["11-9121", "19-1042"], "2119"),
    "psych":        ("Psychologist",                       ["19-3033"], "2225"),
    # --- health
    "gp":           ("GP / junior doctor",                 ["29-1215", "29-1216"], "2211"),
    "specialist":   ("Hospital specialist doctor",         ["29-1211", "29-1212", "29-1213", "29-1214", "29-1217",
                                                            "29-1218", "29-1221", "29-1222", "29-1223", "29-1224",
                                                            "29-1229"], "2212"),
    "surgeon":      ("Surgeon",                            ["29-1241", "29-1242", "29-1243"], "2212"),
    "sonographer":  ("Sonographer / clinical physiologist", ["29-2032", "29-2031"], "2254"),
    "med_physicist":("Medical physicist / clinical scientist", ["29-2036", "19-2012"], "2119"),
    "nurse_spec":   ("Specialist nurse",                   ["29-1171", "29-1141"], "2233"),
    "health_mgr":   ("Healthcare manager",                 ["11-9111"], "1171"),
    "public_health":("Public-health specialist",           ["19-1041", "21-1091"], "2259"),
    "dietitian":    ("Dietitian / nutritionist",           ["29-1031"], "2229"),
    # --- media, education
    "sci_writer":   ("Science writer",                     ["27-3043", "27-3042"], "3412"),
    "journalist":   ("Journalist",                         ["27-3023"], "2492"),
    "editor":       ("Editor",                             ["27-3041"], "2491"),
    "pr":           ("PR / communications",                ["27-3031"], "2493"),
    "producer":     ("Media producer",                     ["27-2012"], "3416"),
    "museum":       ("Museum curator / outreach",          ["25-4012"], "2472"),
    "translator":   ("Translator / interpreter",           ["27-3091"], "3412"),
    "teacher":      ("Secondary-school teacher",           ["25-2031"], "2313"),
    # --- academia (UK pay: higher-education teaching professionals)
    "lect_eng":     ("Lecturer / academic (engineering)",  ["25-1032"], "2311"),
    "lect_cs":      ("Lecturer / academic (computing)",    ["25-1021"], "2311"),
    "lect_math":    ("Lecturer / academic (maths)",        ["25-1022"], "2311"),
    "lect_bio":     ("Lecturer / academic (biology)",      ["25-1042"], "2311"),
    "lect_chem":    ("Lecturer / academic (chemistry)",    ["25-1052"], "2311"),
    "lect_phys":    ("Lecturer / academic (physics)",      ["25-1054"], "2311"),
    "lect_earth":   ("Lecturer / academic (earth science)", ["25-1051"], "2311"),
    "lect_env":     ("Lecturer / academic (environment)",  ["25-1053"], "2311"),
    "lect_health":  ("Lecturer / academic (medicine)",     ["25-1071"], "2311"),
    "lect_bus":     ("Lecturer / academic (business)",     ["25-1011"], "2311"),
    "lect_econ":    ("Lecturer / academic (economics)",    ["25-1063"], "2311"),
    "lect_comm":    ("Lecturer / academic (communication)", ["25-1122"], "2311"),
    "lect_lang":    ("Lecturer / academic (languages)",    ["25-1124"], "2311"),
}

# Reference jobs from the original chart, drawn as faint context markers.
REFERENCE_JOBS = {
    "Translator": (["27-3091"], "3412"),
    "Customer service": (["43-4051"], "7211"),
    "Writer": (["27-3043"], "3412"),
    "Software developer": (["15-1252"], "2134"),
    "Data scientist": (["15-2051"], "2433"),
    "Pharmacist": (["29-1051"], "2251"),
    "Accountant": (["13-2011"], "2421"),
    "Teacher": (["25-2031"], "2313"),
    "Hospital doctor": (["29-1216"], "2212"),
    "Nurse": (["29-1141"], "2237"),
    "Paramedic": (["29-2043"], "2255"),
    "Electrician": (["47-2111"], "5241"),
    "Nursing assistant": (["31-1131"], "6131"),
    "Cashier": (["41-2011"], "7112"),
}

# Doctoral routes are not in the course finder; these come from Imperial's
# "Choose a course" pages for PhDs, integrated PhDs (CDTs / DTPs) and
# professional doctorates (checked November 2026).
DOCTORAL = [
    # id, title, award, department, url
    ("phd-aeronautics", "Aeronautics PhD", "PhD", "Department of Aeronautics", "https://www.imperial.ac.uk/engineering/departments/aeronautics/study/phd/"),
    ("phd-bioengineering", "Bioengineering PhD", "PhD", "Department of Bioengineering", "https://www.imperial.ac.uk/engineering/departments/bioengineering/study/postgraduate-research/doctoral/"),
    ("phd-chemical-engineering", "Chemical Engineering PhD", "PhD", "Department of Chemical Engineering", "https://www.imperial.ac.uk/engineering/departments/chemical-engineering/courses/postgraduate/phd/"),
    ("phd-civil", "Civil and Environmental Engineering PhD", "PhD", "Department of Civil and Environmental Engineering", "https://www.imperial.ac.uk/engineering/departments/civil-engineering/prospective-students/phd-postgraduate-research/open-phd-opportunities/"),
    ("phd-computing", "Computing PhD", "PhD", "Department of Computing", "https://www.imperial.ac.uk/engineering/departments/computing/prospective-students/phd/"),
    ("phd-design-engineering", "Design Engineering PhD", "PhD", "Dyson School of Design Engineering", "https://www.imperial.ac.uk/engineering/departments/design-engineering/study/phd/"),
    ("phd-earth-science", "Earth Science and Engineering PhD", "PhD", "Department of Earth Science and Engineering", "https://www.imperial.ac.uk/engineering/departments/earth-science/prosp-students/phd-opportunities/"),
    ("phd-eee", "Electrical and Electronic Engineering PhD", "PhD", "Department of Electrical and Electronic Engineering", "https://www.imperial.ac.uk/engineering/departments/electrical-engineering/study/phd/"),
    ("phd-materials", "Materials PhD", "PhD", "Department of Materials", "https://www.imperial.ac.uk/engineering/departments/materials/study/materialsphd/"),
    ("phd-mechanical", "Mechanical Engineering PhD", "PhD", "Department of Mechanical Engineering", "https://www.imperial.ac.uk/engineering/departments/mechanical-engineering/study/phd/"),
    ("phd-brain-sciences", "Brain Sciences PhD", "PhD", "Department of Brain Sciences", "https://www.imperial.ac.uk/medicine/departments/brain-sciences/study/phd-opportunities/"),
    ("phd-immunology", "Immunology and Inflammation PhD", "PhD", "Department of Immunology and Inflammation", "https://www.imperial.ac.uk/medicine/departments/immunology-inflammation/study/phd-opportunities/"),
    ("phd-infectious-disease", "Infectious Disease PhD", "PhD", "Department of Infectious Disease", "https://www.imperial.ac.uk/medicine/departments/infectious-disease/study/phd-opportunities/"),
    ("phd-mdr", "Metabolism, Digestion and Reproduction PhD", "PhD", "Department of Metabolism, Digestion and Reproduction", "https://www.imperial.ac.uk/medicine/departments/metabolism-digestion-reproduction/study/phd-opportunities/"),
    ("phd-surgery-cancer", "Surgery and Cancer PhD / MD(Res)", "PhD", "Department of Surgery and Cancer", "https://www.imperial.ac.uk/medicine/departments/department-surgery-cancer/study/postgraduate-research/applying-for-a-phd-or-mdres/"),
    ("phd-nhli", "National Heart and Lung Institute PhD / MD(Res)", "PhD", "National Heart and Lung Institute", "https://www.imperial.ac.uk/medicine/departments/nhli/study/postgraduate-research/applying-for-a-phd-or-mdres/"),
    ("phd-public-health", "Public Health PhD", "PhD", "School of Public Health", "https://www.imperial.ac.uk/medicine/departments/school-public-health/study/postgraduate/research-degrees/"),
    ("phd-chemistry", "Chemistry PhD", "PhD", "Department of Chemistry", "https://www.imperial.ac.uk/natural-sciences/departments/chemistry/postgraduate/phd/"),
    ("phd-life-sciences", "Life Sciences PhD", "PhD", "Department of Life Sciences", "https://www.imperial.ac.uk/natural-sciences/departments/life-sciences/postgraduate/research/phd-opportunities/"),
    ("phd-mathematics", "Mathematics PhD", "PhD", "Department of Mathematics", "https://www.imperial.ac.uk/natural-sciences/departments/mathematics/postgraduate/doctoral-programme/"),
    ("phd-physics", "Physics PhD", "PhD", "Department of Physics", "https://www.imperial.ac.uk/physics/opportunities/phd-opportunities/"),
    ("phd-environmental-policy", "Environmental Policy PhD", "PhD", "Centre for Environmental Policy", "https://www.imperial.ac.uk/natural-sciences/departments/environmental-policy/phd/"),
    ("phd-business", "Business School Doctoral Programme", "PhD", "Imperial Business School", "https://www.imperial.ac.uk/business-school/phd/"),
    ("phd-languages", "Arabic, German, Italian, Russian and Spanish Studies PhD", "PhD", "Centre for Languages, Culture and Communication", "https://www.imperial.ac.uk/languages"),
    ("phd-science-communication", "Science Communication Studies PhD", "PhD", "Science Communication Unit", "https://www.imperial.ac.uk/admin-services/centre-for-languages-culture-and-communication/science-communication-unit/research/"),
    # Centres for Doctoral Training (integrated MRes + PhD)
    ("cdt-materials-characterisation", "Advanced Characterisation of Materials CDT", "MRes + PhD", "Department of Materials", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    ("cdt-ai-healthcare", "AI for Healthcare CDT", "MRes + PhD", "Department of Computing", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    ("cdt-biodesign", "BioDesign Engineering CDT", "MRes + PhD", "Department of Bioengineering", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    ("cdt-chemical-biology", "Chemical Biology: Innovation for the Life Sciences CDT", "MRes + PhD", "Department of Chemistry", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    ("cdt-statml", "Modern Statistics and Statistical Machine Learning CDT", "MRes + PhD", "Department of Mathematics", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    ("cdt-synthesis", "Next Generation Synthesis and Reaction Technology CDT", "MRes + PhD", "Department of Chemistry", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    ("cdt-nuclear", "Nuclear Energy Futures CDT", "MRes + PhD", "Department of Materials", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    # Doctoral Training Partnerships
    ("dtp-nerc", "Science and Solutions for a Changing Planet DTP (NERC)", "PhD", "Grantham Institute", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    ("dtp-mrc", "MRC Doctoral Training Partnership", "PhD", "School of Medicine", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    ("dtp-photonics", "Photonics PhD (EPSRC DTPs)", "PhD", "Department of Physics", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    ("dtp-liss", "London Interdisciplinary Social Science DTP (ESRC)", "PhD", "Imperial Business School", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/integrated-phd/"),
    # Professional doctorates
    ("mdres-clinical", "MD(Res) Clinical Medicine Research", "MD(Res)", "School of Medicine", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/professional-doctorate/"),
    ("mdres-bioengineering", "MD(Res) in Bioengineering Research", "MD(Res)", "Department of Bioengineering", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/professional-doctorate/"),
    ("mdres-mechanical", "MD(Res) in Mechanical Engineering Research", "MD(Res)", "Department of Mechanical Engineering", "https://www.imperial.ac.uk/study/apply/postgraduate-doctoral/application-process/choose-course/professional-doctorate/"),
]

# Tilts applied on top of a base mix for "with Management", "with Language
# for Science" and so on: (share of the cohort that shifts, destination mix).
TILTS = {
    "management": (0.30, {"consultant": .35, "fin_an": .2, "bizdev": .15, "product_mgr": .15, "marketing": .15}),
    "language":   (0.10, {"consultant": .4, "sci_writer": .2, "teacher": .2, "translator": .2}),
}

M = {}  # programme key -> {occupation: weight}

def mix(keys, d):
    for k in keys.split():
        M[k] = d

# ---------------------------------------------------------------- undergraduate
mix("computing-meng computing-beng computing-international-programme-of-study",
    dict(swe=.50, ml_eng=.10, quant=.12, fin_an=.05, data_sci=.06, consultant=.05, product_mgr=.05, founder=.03, cyber=.02, ai_res=.02))
mix("computing-artificial-intelligence-meng",
    dict(swe=.35, ml_eng=.25, ai_res=.05, data_sci=.10, quant=.12, product_mgr=.05, consultant=.05, founder=.03))
mix("computing-security-reliability-meng",
    dict(swe=.40, cyber=.25, sys_arch=.10, quant=.10, ml_eng=.05, consultant=.05, product_mgr=.05))
mix("computing-software-engineering-meng",
    dict(swe=.60, sys_arch=.05, product_mgr=.08, quant=.10, ml_eng=.07, consultant=.05, founder=.05))
mix("computing-visual-computing-robotics-meng",
    dict(swe=.40, ml_eng=.20, robotics=.10, ai_res=.05, ux=.05, quant=.10, product_mgr=.05, founder=.05))
mix("mathematics-computer-science-meng mathematics-computer-science-beng",
    dict(swe=.35, quant=.25, ml_eng=.10, data_sci=.10, fin_an=.05, ai_res=.05, consultant=.05, actuary=.05))
mix("mathematics-computer-science-ai-meng mathematics-computer-science-ai-beng",
    dict(swe=.25, ml_eng=.25, quant=.20, data_sci=.10, ai_res=.10, fin_an=.05, consultant=.05))
mix("mathematics-msci mathematics-bsc",
    dict(quant=.18, fin_an=.12, actuary=.10, data_sci=.12, swe=.10, consultant=.08, accountant=.05, economist=.05, statistician=.05, teacher=.05, mathematician=.05, risk=.05))
mix("pure-mathematics-bsc",
    dict(mathematician=.15, quant=.15, swe=.12, data_sci=.10, fin_an=.10, actuary=.08, teacher=.10, consultant=.05, statistician=.05, risk=.05, economist=.05))
mix("mathematics-statistics",
    dict(statistician=.18, data_sci=.20, actuary=.12, quant=.12, fin_an=.10, risk=.08, swe=.08, consultant=.07, economist=.05))
mix("mathematics-statistics-finance",
    dict(quant=.25, fin_an=.20, risk=.15, actuary=.10, trader=.08, data_sci=.10, consultant=.07, accountant=.05))
mix("mathematics-computation",
    dict(swe=.25, quant=.20, data_sci=.15, ml_eng=.10, fin_an=.08, actuary=.07, mathematician=.05, consultant=.05, statistician=.05))
mix("mathematics-applied-physics",
    dict(quant=.18, swe=.12, data_sci=.12, physicist=.08, mathematician=.08, fin_an=.12, actuary=.08, consultant=.07, teacher=.05, aero=.05, economist=.05))
mix("economics-finance-data-science",
    dict(fin_an=.25, economist=.15, data_sci=.15, quant=.10, consultant=.12, risk=.08, accountant=.05, trader=.05, policy=.05))
mix("physics-bsc physics-msci",
    dict(quant=.12, fin_an=.10, swe=.15, data_sci=.15, physicist=.12, consultant=.08, aero=.05, electronics=.05, teacher=.05, astro=.03, actuary=.05, ml_eng=.05))
mix("physics-theoretical-msci physics-theoretical-bsc",
    dict(physicist=.15, quant=.15, swe=.15, data_sci=.15, fin_an=.10, mathematician=.05, astro=.05, consultant=.07, teacher=.05, ml_eng=.08))
mix("chemistry-bsc chemistry-msci",
    dict(chemist=.30, consultant=.10, fin_an=.08, patent=.07, regulatory=.07, teacher=.07, data_sci=.08, materials_sci=.05, lab_tech=.05, chem_eng=.05, swe=.04, sci_writer=.04))
mix("chemistry-medicinal",
    dict(chemist=.30, med_sci=.15, regulatory=.10, patent=.08, clin_res=.07, consultant=.08, fin_an=.05, data_sci=.07, lab_tech=.05, teacher=.05))
mix("chemistry-molecular-physics",
    dict(chemist=.25, physicist=.10, materials_sci=.10, data_sci=.12, quant=.08, swe=.08, consultant=.10, patent=.07, fin_an=.05, teacher=.05))
mix("chemistry-management",
    dict(chemist=.20, consultant=.20, fin_an=.12, marketing=.08, regulatory=.08, bizdev=.10, product_mgr=.07, patent=.05, data_an=.05, accountant=.05))
mix("biochemistry-bsc biochemistry-msci",
    dict(biochemist=.25, med_sci=.15, lab_tech=.10, regulatory=.08, clin_res=.07, consultant=.08, patent=.05, sci_writer=.05, data_an=.05, teacher=.05, fin_an=.04, biologist=.03))
mix("biological-sciences biological-sciences-msci",
    dict(biologist=.20, med_sci=.12, lab_tech=.12, ecologist=.08, env_sci=.07, clin_res=.07, teacher=.07, consultant=.07, sci_writer=.05, regulatory=.05, data_an=.05, microbio=.05))
mix("biotechnology biotechnology-msci",
    dict(biochemist=.18, biologist=.12, chem_eng=.07, med_sci=.10, lab_tech=.10, regulatory=.10, consultant=.08, bizdev=.07, patent=.05, data_an=.05, food_sci=.04, clin_res=.04))
mix("microbiology",
    dict(microbio=.30, med_sci=.15, lab_tech=.15, biologist=.08, epi=.05, regulatory=.07, clin_res=.05, teacher=.05, consultant=.05, food_sci=.05))
mix("ecology-environmental-biology",
    dict(ecologist=.25, conservation=.15, env_sci=.20, policy=.07, teacher=.07, sci_writer=.06, data_an=.07, consultant=.05, climate=.04, plant_sci=.04))
mix("medical-biosciences",
    dict(med_sci=.25, gp=.10, lab_tech=.10, clin_res=.10, regulatory=.08, consultant=.08, biochemist=.07, data_an=.05, sci_writer=.05, public_health=.05, health_mgr=.02, patent=.05))
mix("medical-science-innovation",
    dict(med_sci=.20, gp=.15, biomed_eng=.10, clin_res=.10, consultant=.10, founder=.05, bizdev=.05, data_sci=.07, regulatory=.08, product_mgr=.05, patent=.05))
mix("medicine medicine-graduate-entry",
    dict(gp=.40, specialist=.38, surgeon=.17, med_sci=.05))
mix("intercalated-bsc-management",
    dict(gp=.38, specialist=.35, surgeon=.14, health_mgr=.07, consultant=.06))
mix("aeronautical-engineering",
    dict(aero=.40, mech=.10, swe=.10, quant=.08, fin_an=.07, consultant=.08, robotics=.05, data_sci=.05, eng_mgr=.04, energy_eng=.03))
mix("aeronautics-spacecraft-engineering",
    dict(aero=.45, astro=.05, mech=.08, swe=.10, quant=.07, fin_an=.05, consultant=.08, robotics=.05, data_sci=.05, electronics=.02))
mix("mechanical-engineering",
    dict(mech=.35, consultant=.10, fin_an=.08, quant=.05, swe=.08, energy_eng=.07, aero=.05, robotics=.05, eng_mgr=.05, product_mgr=.05, data_sci=.04, design=.03))
mix("mechanical-engineering-nuclear",
    dict(mech=.30, nuclear=.25, energy_eng=.10, consultant=.08, fin_an=.07, swe=.06, eng_mgr=.05, quant=.04, data_sci=.05))
mix("civil-engineering",
    dict(civil=.45, construction_pm=.12, consultant=.10, env_eng=.05, transport_eng=.05, fin_an=.07, data_sci=.04, eng_mgr=.05, energy_eng=.04, quant=.03))
mix("chemical-engineering",
    dict(chem_eng=.35, energy_eng=.08, consultant=.12, fin_an=.10, quant=.05, data_sci=.06, env_eng=.05, industrial=.06, swe=.05, regulatory=.03, materials_eng=.05))
mix("electrical-electronic-engineering-beng electrical-electronic-engineering-meng",
    dict(electronics=.20, elec_eng=.15, hw_eng=.12, swe=.18, quant=.08, fin_an=.05, consultant=.06, robotics=.05, data_sci=.05, ml_eng=.06))
mix("electrical-electronic-engineering-management",
    dict(electronics=.15, elec_eng=.12, hw_eng=.08, swe=.12, consultant=.15, fin_an=.10, product_mgr=.10, bizdev=.08, quant=.05, eng_mgr=.05))
mix("electronic-information-beng electronic-information-meng",
    dict(swe=.30, hw_eng=.12, electronics=.12, ml_eng=.10, quant=.10, data_sci=.06, fin_an=.05, consultant=.05, robotics=.05, cyber=.05))
mix("materials-science-engineering-meng materials-science-engineering-beng",
    dict(materials_eng=.25, materials_sci=.15, consultant=.12, fin_an=.08, chem_eng=.07, mech=.05, data_sci=.06, patent=.05, energy_eng=.05, regulatory=.04, swe=.04, quant=.04))
mix("materials-nuclear-engineering",
    dict(materials_eng=.22, nuclear=.22, materials_sci=.10, energy_eng=.10, consultant=.10, fin_an=.07, data_sci=.06, chem_eng=.05, swe=.04, quant=.04))
mix("biomaterials-tissue-engineering-meng",
    dict(biomed_eng=.25, materials_eng=.15, materials_sci=.10, med_sci=.10, regulatory=.10, consultant=.10, clin_res=.05, biochemist=.05, data_sci=.05, patent=.05))
mix("biomedical-engineering",
    dict(biomed_eng=.35, mech=.05, regulatory=.10, consultant=.12, swe=.08, data_sci=.07, med_sci=.05, fin_an=.05, product_mgr=.05, founder=.03, gp=.05))
mix("molecular-bioengineering",
    dict(biomed_eng=.22, biochemist=.15, chem_eng=.10, med_sci=.10, regulatory=.08, consultant=.10, data_sci=.08, swe=.05, patent=.05, founder=.03, lab_tech=.04))
mix("biomedical-technology-ventures bsc-biomedical-technology-ventures",
    dict(founder=.15, bizdev=.12, product_mgr=.12, consultant=.12, biomed_eng=.12, regulatory=.08, marketing=.07, med_sci=.07, fin_an=.08, data_an=.07))
mix("design-engineering",
    dict(design=.30, ux=.12, product_mgr=.12, mech=.10, consultant=.10, founder=.06, swe=.08, robotics=.04, marketing=.03, eng_mgr=.05))
mix("earth-planetary-science-bsc earth-planetary-science-msci",
    dict(geosci=.30, env_sci=.15, climate=.08, astro=.05, mining=.05, petroleum=.05, consultant=.08, data_sci=.08, fin_an=.06, teacher=.05, conservation=.05))
mix("geology-bsc geology-msci",
    dict(geosci=.38, mining=.10, petroleum=.08, env_sci=.12, civil=.05, consultant=.07, data_sci=.06, fin_an=.05, teacher=.04, water=.05))
mix("geophysics-bsc geophysics-msci",
    dict(geosci=.30, physicist=.08, petroleum=.10, data_sci=.12, swe=.08, quant=.05, energy_eng=.07, env_sci=.08, consultant=.07, fin_an=.05))

# variants built from a base mix plus a tilt
VARIANTS = {
    "biochemistry-language": ("biochemistry-bsc", "language"),
    "biochemistry-management": ("biochemistry-bsc", "management"),
    "biological-sciences-language": ("biological-sciences", "language"),
    "biological-sciences-management": ("biological-sciences", "management"),
    "biotechnology-language": ("biotechnology", "language"),
    "biotechnology-management": ("biotechnology", "management"),
    "medical-biosciences-management": ("medical-biosciences", "management"),
}

# ---------------------------------------------------------------- postgraduate taught
# Aeronautics
mix("advanced-aeronautical-engineering", dict(aero=.55, mech=.10, robotics=.05, swe=.08, consultant=.07, data_sci=.05, eng_mgr=.05, fin_an=.05))
mix("computational-methods", dict(aero=.40, mech=.10, swe=.15, data_sci=.10, ml_eng=.05, energy_eng=.05, quant=.05, physicist=.05, consultant=.05))
mix("aerospace-sciences", dict(aero=.40, astro=.10, physicist=.10, mech=.08, swe=.08, data_sci=.07, lect_eng=.07, consultant=.05, robotics=.05))
mix("composites", dict(materials_eng=.35, aero=.25, mech=.15, materials_sci=.10, consultant=.05, eng_mgr=.05, energy_eng=.05))
# Bioengineering
mix("alternative-protein", dict(food_sci=.35, biochemist=.15, chem_eng=.12, founder=.08, bizdev=.08, regulatory=.07, consultant=.08, plant_sci=.07))
mix("bioengineering-mres", dict(biomed_eng=.35, med_sci=.20, biochemist=.10, lect_eng=.08, data_sci=.07, regulatory=.07, consultant=.08, founder=.05))
mix("biomedical-engineering-biomaterials", dict(biomed_eng=.40, materials_sci=.15, regulatory=.12, med_sci=.10, consultant=.10, clin_res=.05, patent=.04, founder=.04))
mix("biomedical-engineering-biomechanics", dict(biomed_eng=.45, mech=.15, regulatory=.10, med_sci=.08, consultant=.10, data_sci=.07, founder=.05))
mix("biomedical-engineering-computational", dict(biomed_eng=.30, data_sci=.20, swe=.15, ml_eng=.10, med_sci=.08, consultant=.10, regulatory=.07))
mix("biomedical-engineering-medical", dict(med_physicist=.40, biomed_eng=.25, physicist=.05, regulatory=.08, sonographer=.07, data_sci=.07, consultant=.08))
mix("biomedical-engineering-neurotechnology", dict(biomed_eng=.35, electronics=.10, data_sci=.12, ml_eng=.08, med_sci=.10, regulatory=.08, consultant=.07, founder=.05, ai_res=.05))
mix("cancer-technology", dict(biomed_eng=.25, med_sci=.25, biochemist=.10, regulatory=.10, data_sci=.08, clin_res=.07, consultant=.08, founder=.07))
mix("engineering-biomedicine", dict(biomed_eng=.35, med_sci=.15, gp=.05, regulatory=.10, consultant=.10, data_sci=.08, product_mgr=.07, founder=.05, clin_res=.05))
mix("human-biological-robotics", dict(robotics=.35, biomed_eng=.20, ml_eng=.12, swe=.10, ai_res=.05, data_sci=.06, consultant=.07, founder=.05))
mix("medical-device-design", dict(biomed_eng=.25, design=.15, founder=.12, product_mgr=.12, regulatory=.12, bizdev=.08, consultant=.10, ux=.06))
mix("neurotechnology", dict(biomed_eng=.30, med_sci=.20, electronics=.08, data_sci=.12, ai_res=.08, lect_eng=.07, regulatory=.07, founder=.08))
# Chemical Engineering
mix("advanced-chemical-engineering", dict(chem_eng=.45, energy_eng=.10, consultant=.12, fin_an=.07, industrial=.08, data_sci=.06, env_eng=.05, regulatory=.03, materials_eng=.04))
mix("chemical-engineering-biotechnology", dict(chem_eng=.35, biochemist=.15, regulatory=.10, food_sci=.07, consultant=.10, industrial=.08, med_sci=.05, data_sci=.05, fin_an=.05))
mix("process-systems-engineering", dict(chem_eng=.30, data_sci=.20, ml_eng=.15, industrial=.10, swe=.10, consultant=.10, energy_eng=.05))
# Chemistry
mix("molecular-synthesis", dict(chemist=.55, med_sci=.10, patent=.08, regulatory=.07, lect_chem=.07, materials_sci=.05, consultant=.05, lab_tech=.03))
mix("catalysis", dict(chemist=.40, chem_eng=.25, energy_eng=.08, materials_sci=.07, patent=.05, lect_chem=.05, consultant=.05, regulatory=.05))
mix("chemical-biology", dict(chemist=.25, biochemist=.20, founder=.10, bizdev=.08, med_sci=.10, patent=.07, regulatory=.07, consultant=.08, fin_an=.05))
mix("digital-chemistry", dict(chemist=.25, data_sci=.25, ml_eng=.15, swe=.10, materials_sci=.08, robotics=.05, consultant=.07, patent=.05))
mix("drug-discovery-development", dict(chemist=.30, med_sci=.20, biochemist=.10, regulatory=.12, clin_res=.10, patent=.06, consultant=.07, bizdev=.05))
mix("green-chemistry", dict(chemist=.35, chem_eng=.15, env_sci=.12, energy_eng=.10, materials_sci=.08, consultant=.08, policy=.05, patent=.07))
mix("nanomaterials", dict(materials_sci=.40, chemist=.20, materials_eng=.10, physicist=.07, energy_eng=.06, patent=.07, consultant=.05, electronics=.05))
mix("nanomedicine", dict(med_sci=.25, chemist=.20, biomed_eng=.15, materials_sci=.10, data_sci=.08, regulatory=.08, patent=.07, founder=.07))
mix("synthetic-cell-science", dict(biochemist=.30, chemist=.20, biologist=.10, data_sci=.10, lect_chem=.07, med_sci=.08, founder=.05, patent=.05, consultant=.05))
# Civil and Environmental Engineering
mix("advanced-materials-sustainable-infrastructure", dict(civil=.30, materials_eng=.30, construction_pm=.10, consultant=.10, env_eng=.10, materials_sci=.10))
mix("advanced-structural-engineering", dict(civil=.65, construction_pm=.10, consultant=.08, eng_mgr=.07, data_sci=.05, fin_an=.05))
mix("structural-engineering-data-science", dict(civil=.45, data_sci=.20, ml_eng=.08, swe=.07, construction_pm=.07, consultant=.08, eng_mgr=.05))
mix("earthquake-engineering", dict(civil=.60, geosci=.10, construction_pm=.08, consultant=.10, data_sci=.05, eng_mgr=.07))
mix("fluid-mechanics-advanced-modelling-data-science", dict(civil=.25, mech=.15, data_sci=.20, ml_eng=.08, energy_eng=.10, env_eng=.10, swe=.07, consultant=.05))
mix("fluid-mechanics", dict(civil=.40, energy_eng=.20, env_eng=.12, water=.10, consultant=.10, construction_pm=.08))
mix("fluid-mechanics-energy-environment", dict(civil=.30, energy_eng=.20, env_eng=.20, water=.10, mech=.05, consultant=.10, data_sci=.05))
mix("environmental-engineering", dict(env_eng=.45, water=.15, env_sci=.12, civil=.10, consultant=.10, public_health=.03, policy=.05))
mix("environmental-engineering-data-science", dict(env_eng=.35, data_sci=.20, water=.10, env_sci=.10, ml_eng=.07, civil=.08, consultant=.10))
mix("geological-engineering", dict(civil=.35, geosci=.25, mining=.15, consultant=.10, construction_pm=.10, env_eng=.05))
mix("geotechnical-engineering", dict(civil=.65, geosci=.10, construction_pm=.10, consultant=.08, mining=.07))
mix("offshore-renewables", dict(civil=.45, energy_eng=.25, geosci=.07, construction_pm=.10, consultant=.08, eng_mgr=.05))
mix("hydrology", dict(water=.45, env_eng=.15, civil=.12, env_sci=.12, climate=.06, consultant=.07, policy=.03))
mix("transport", dict(transport_eng=.50, civil=.15, consultant=.12, data_an=.08, policy=.08, supply=.07))
mix("transport-data-science", dict(transport_eng=.35, data_sci=.25, ml_eng=.07, civil=.08, consultant=.12, policy=.05, swe=.08))
# Computing
mix("advanced-computing", dict(swe=.40, ml_eng=.15, ai_res=.10, quant=.10, data_sci=.08, sys_arch=.05, cyber=.04, product_mgr=.04, consultant=.04))
mix("artificial-intelligence", dict(ml_eng=.35, swe=.20, data_sci=.20, ai_res=.05, consultant=.07, product_mgr=.08, quant=.05))
mix("artificial-intelligence-machine-learning", dict(ai_res=.35, ml_eng=.30, data_sci=.10, lect_cs=.07, quant=.08, swe=.10))
mix("applications-innovation", dict(ml_eng=.20, product_mgr=.18, consultant=.15, data_sci=.15, founder=.10, swe=.10, bizdev=.07, marketing=.05))
mix("computing", dict(swe=.50, data_sci=.12, ml_eng=.08, sys_arch=.08, consultant=.07, product_mgr=.07, fin_an=.04, cyber=.04))
mix("computing-artificial-intelligence-msc", dict(ml_eng=.40, swe=.25, data_sci=.12, ai_res=.08, quant=.08, product_mgr=.04, consultant=.03))
mix("computing-security-reliability-msc", dict(cyber=.45, swe=.25, sys_arch=.12, consultant=.08, quant=.05, ml_eng=.05))
mix("computing-software-engineering-msc", dict(swe=.65, sys_arch=.08, product_mgr=.08, ml_eng=.07, quant=.07, founder=.05))
mix("computing-visual-computing-robotics-msc", dict(swe=.30, ml_eng=.25, robotics=.20, ai_res=.08, ux=.05, quant=.05, founder=.07))
# Design Engineering
mix("design-engineering-msc", dict(design=.35, product_mgr=.15, ux=.12, mech=.10, consultant=.10, founder=.08, robotics=.05, eng_mgr=.05))
mix("design-engineering-mres", dict(design=.30, lect_eng=.12, ux=.12, product_mgr=.12, robotics=.08, founder=.08, consultant=.08, mech=.10))
mix("design-behaviour", dict(ux=.35, design=.20, product_mgr=.12, marketing=.10, psych=.05, consultant=.10, policy=.08))
mix("innovation-design-engineering", dict(design=.40, ux=.12, founder=.15, product_mgr=.12, consultant=.08, marketing=.05, mech=.08))
mix("cleantech-innovation", dict(founder=.15, energy_eng=.20, consultant=.15, product_mgr=.12, env_sci=.08, bizdev=.10, fin_an=.10, policy=.05, design=.05))
# Earth Science and Engineering
mix("applied-computational-science", dict(swe=.30, data_sci=.20, ml_eng=.15, geosci=.07, quant=.10, physicist=.05, energy_eng=.05, consultant=.08))
mix("environmental-data-science-machine-learning", dict(data_sci=.30, env_sci=.20, ml_eng=.15, climate=.10, swe=.10, consultant=.08, policy=.07))
mix("geo-energy-machine-learning-data-science", dict(petroleum=.25, geosci=.20, data_sci=.20, energy_eng=.10, ml_eng=.08, consultant=.07, swe=.05, fin_an=.05))
mix("renewable-energy", dict(energy_eng=.30, geosci=.20, data_sci=.15, env_sci=.10, consultant=.10, ml_eng=.07, policy=.08))
mix("responsible-mining-metals-finance", dict(fin_an=.30, mining=.20, consultant=.15, geosci=.10, risk=.10, policy=.05, env_sci=.05, trader=.05))
# Electrical and Electronic Engineering
mix("analogue-digital-circuit-design", dict(hw_eng=.50, electronics=.30, swe=.08, eng_mgr=.05, consultant=.03, product_mgr=.04))
mix("applied-machine-learning", dict(ml_eng=.40, data_sci=.20, swe=.15, ai_res=.07, quant=.08, consultant=.05, robotics=.05))
mix("communications-signal-processing", dict(electronics=.35, swe=.20, ml_eng=.10, hw_eng=.10, data_sci=.10, quant=.05, sys_arch=.05, consultant=.05))
mix("control-optimisation", dict(robotics=.40, electronics=.10, ml_eng=.10, swe=.10, aero=.05, mech=.05, quant=.08, data_sci=.07, energy_eng=.05))
mix("future-power-networks", dict(elec_eng=.55, energy_eng=.20, consultant=.10, data_sci=.05, eng_mgr=.05, policy=.05))
mix("sensor-systems", dict(electronics=.40, hw_eng=.20, biomed_eng=.08, robotics=.10, swe=.10, data_sci=.07, product_mgr=.05))
# Materials, Mechanical
mix("advanced-materials", dict(materials_eng=.35, materials_sci=.25, consultant=.10, chem_eng=.07, energy_eng=.06, patent=.05, data_sci=.07, regulatory=.05))
mix("advanced-mechanical-engineering", dict(mech=.55, aero=.08, energy_eng=.08, robotics=.07, consultant=.08, eng_mgr=.06, data_sci=.04, fin_an=.04))
mix("sustainable-energy-futures", dict(energy_eng=.30, consultant=.18, policy=.12, env_sci=.08, fin_an=.10, elec_eng=.08, founder=.05, data_an=.05, env_eng=.04))
# Life Sciences and Centre for Environmental Policy
mix("biosciences-biotechnology", dict(biochemist=.25, lab_tech=.12, regulatory=.10, biologist=.10, bizdev=.07, chem_eng=.07, med_sci=.10, consultant=.08, food_sci=.05, clin_res=.06))
mix("nature-based-solutions", dict(env_sci=.25, conservation=.20, ecologist=.12, consultant=.12, policy=.10, fin_an=.08, climate=.08, data_an=.05))
mix("bioinformatics", dict(data_sci=.30, biologist=.15, ml_eng=.08, swe=.12, med_sci=.10, lect_bio=.08, biochemist=.07, statistician=.10))
mix("biosystematics", dict(biologist=.30, ecologist=.25, conservation=.10, lect_bio=.10, museum=.10, data_an=.08, env_sci=.07))
mix("computational-methods-ecology-evolution-msc", dict(data_sci=.25, ecologist=.20, biologist=.10, swe=.12, env_sci=.10, conservation=.08, statistician=.08, ml_eng=.07))
mix("ecology-evolution-conservation-research", dict(ecologist=.35, conservation=.15, biologist=.12, lect_bio=.10, env_sci=.12, data_an=.08, policy=.03, climate=.05))
mix("ecology-evolution-conservation", dict(ecologist=.30, conservation=.20, env_sci=.18, biologist=.08, policy=.08, data_an=.08, consultant=.08))
mix("ecology-evolution-conservation-ai-methods", dict(ecologist=.20, data_sci=.20, conservation=.12, env_sci=.12, ml_eng=.10, swe=.08, biologist=.08, consultant=.05, policy=.05))
mix("ecology-evolution-conservation-research-ai-methods", dict(ecologist=.25, data_sci=.18, ml_eng=.10, conservation=.10, lect_bio=.08, biologist=.10, env_sci=.10, swe=.09))
mix("molecular-cellular-biosciences", dict(biologist=.25, biochemist=.20, med_sci=.15, lab_tech=.10, lect_bio=.08, data_an=.05, regulatory=.07, consultant=.05, patent=.05))
mix("molecular-plant-microbial-sciences", dict(plant_sci=.30, microbio=.20, biologist=.15, food_sci=.10, lect_bio=.08, lab_tech=.07, env_sci=.05, regulatory=.05))
mix("structural-biology", dict(biochemist=.40, med_sci=.15, chemist=.08, data_sci=.08, lect_bio=.10, lab_tech=.07, patent=.07, consultant=.05))
mix("sustainable-agriculture-technology", dict(plant_sci=.25, food_sci=.12, env_sci=.15, consultant=.10, policy=.10, data_an=.08, bizdev=.08, founder=.07, ecologist=.05))
mix("systems-synthetic-biology", dict(biochemist=.25, biologist=.15, data_sci=.12, biomed_eng=.10, founder=.08, lect_bio=.08, chem_eng=.07, med_sci=.07, patent=.08))
mix("taxonomy-biodiversity", dict(biologist=.30, ecologist=.20, museum=.15, conservation=.12, lect_bio=.08, env_sci=.08, data_an=.07))
mix("conservation-science-practice", dict(conservation=.35, ecologist=.15, env_sci=.15, policy=.15, consultant=.08, data_an=.07, sci_writer=.05))
mix("sustainability-environmental-policy-innovation", dict(policy=.25, env_sci=.20, consultant=.20, energy_eng=.07, fin_an=.08, product_mgr=.05, sci_writer=.05, climate=.05, founder=.05))
# Mathematics
mix("applied-mathematics", dict(quant=.20, data_sci=.15, mathematician=.15, swe=.10, physicist=.05, fin_an=.08, actuary=.07, ml_eng=.08, consultant=.05, aero=.02, statistician=.05))
mix("machine-learning-data-science", dict(data_sci=.35, ml_eng=.25, quant=.12, swe=.10, statistician=.08, ai_res=.05, consultant=.05))
mix("mathematics-finance", dict(quant=.45, fin_an=.15, risk=.15, trader=.12, data_sci=.05, actuary=.05, swe=.03))
mix("pure-mathematics-msc", dict(mathematician=.30, quant=.15, swe=.10, data_sci=.10, teacher=.10, fin_an=.08, cyber=.07, actuary=.05, lect_math=.05))
mix("pure-mathematics-formalisation-msc", dict(mathematician=.25, swe=.25, ai_res=.15, ml_eng=.10, quant=.10, teacher=.05, cyber=.05, data_sci=.05))
mix("statistics", dict(statistician=.30, data_sci=.25, quant=.10, actuary=.08, fin_an=.07, epi=.05, ml_eng=.07, risk=.05, consultant=.03))
mix("statistics-applied-statistics", dict(statistician=.35, data_sci=.25, epi=.07, data_an=.08, actuary=.07, fin_an=.05, consultant=.05, risk=.05, quant=.03))
mix("statistics-data-science", dict(data_sci=.35, ml_eng=.20, statistician=.20, quant=.10, swe=.08, ai_res=.04, consultant=.03))
mix("statistics-statistical-finance", dict(quant=.30, statistician=.15, risk=.15, fin_an=.15, data_sci=.10, actuary=.08, trader=.07))
mix("statistics-theory-methods", dict(statistician=.40, data_sci=.15, mathematician=.10, quant=.10, lect_math=.08, epi=.05, actuary=.05, ml_eng=.07))
# Physics
mix("optics-photonics", dict(electronics=.25, physicist=.25, hw_eng=.10, med_physicist=.05, swe=.08, data_sci=.07, consultant=.05, materials_sci=.05, patent=.05, robotics=.05))
mix("photonics", dict(physicist=.35, electronics=.20, hw_eng=.08, lect_phys=.08, materials_sci=.07, data_sci=.07, patent=.05, swe=.05, quant=.05))
mix("physics", dict(physicist=.25, data_sci=.18, quant=.15, swe=.12, astro=.05, electronics=.05, consultant=.07, teacher=.05, ml_eng=.08))
mix("physics-extended-research", dict(physicist=.35, data_sci=.15, quant=.12, swe=.10, astro=.08, lect_phys=.07, ml_eng=.08, consultant=.05))
mix("fusion-plasma", dict(physicist=.35, nuclear=.25, energy_eng=.10, data_sci=.10, swe=.07, quant=.05, consultant=.08))
mix("physics-quantum-dynamics", dict(physicist=.35, hw_eng=.08, swe=.12, quant=.15, data_sci=.12, ai_res=.05, ml_eng=.05, consultant=.08))
mix("quantum-fields-fundamental-forces", dict(physicist=.35, quant=.20, data_sci=.15, swe=.10, mathematician=.08, lect_phys=.05, astro=.07))
mix("machine-learning-physical-sciences", dict(data_sci=.30, ml_eng=.20, physicist=.15, ai_res=.10, quant=.10, swe=.10, med_physicist=.05))
mix("soft-electronic-materials", dict(materials_sci=.35, electronics=.15, physicist=.12, chemist=.10, energy_eng=.08, lect_phys=.05, patent=.07, hw_eng=.08))
# Faculty of Medicine
mix("applied-multiomics-biomedicine", dict(med_sci=.25, data_sci=.25, biochemist=.12, statistician=.05, clin_res=.08, lab_tech=.08, swe=.07, regulatory=.05, ml_eng=.05))
mix("bacterial-pathogenesis-infection", dict(microbio=.40, med_sci=.25, lab_tech=.10, lect_bio=.07, clin_res=.05, regulatory=.05, epi=.08))
mix("data-science", dict(data_sci=.35, med_sci=.20, statistician=.10, ml_eng=.10, clin_res=.08, swe=.07, epi=.10))
mix("epidemiology-evolution-control-infectious-diseases", dict(epi=.40, med_sci=.15, public_health=.12, data_sci=.12, statistician=.08, microbio=.08, policy=.05))
mix("biomedical-research", dict(med_sci=.40, lab_tech=.12, clin_res=.10, biochemist=.10, regulatory=.07, consultant=.06, data_an=.05, patent=.05, lect_health=.05))
mix("microbiome-health-disease", dict(microbio=.35, med_sci=.25, lab_tech=.10, clin_res=.08, data_sci=.07, regulatory=.05, food_sci=.05, lect_bio=.05))
mix("molecular-basis-of-human-disease", dict(med_sci=.45, biochemist=.12, lab_tech=.10, clin_res=.10, regulatory=.07, data_an=.05, patent=.05, consultant=.06))
mix("respiratory-cardiovascular-science", dict(med_sci=.40, clin_res=.15, sonographer=.08, lab_tech=.10, regulatory=.07, data_an=.07, gp=.05, consultant=.08))
mix("bioscience-futures", dict(sci_writer=.15, pr=.12, founder=.12, bizdev=.15, consultant=.12, journalist=.08, product_mgr=.08, med_sci=.10, marketing=.08))
mix("cancer-biology", dict(med_sci=.45, biochemist=.12, clin_res=.12, lab_tech=.10, regulatory=.07, data_an=.05, lect_health=.04, consultant=.05))
mix("cancer-informatics", dict(data_sci=.30, med_sci=.25, statistician=.10, ml_eng=.08, clin_res=.10, swe=.10, regulatory=.07))
mix("cancer-innovation", dict(med_sci=.25, founder=.12, bizdev=.12, consultant=.15, regulatory=.10, product_mgr=.08, clin_res=.10, fin_an=.08))
mix("cardiovascular-healthcare", dict(nurse_spec=.25, sonographer=.25, health_mgr=.15, clin_res=.10, specialist=.10, med_sci=.08, public_health=.07))
mix("diabetes-obesity", dict(specialist=.30, gp=.20, clin_res=.25, med_sci=.15, dietitian=.05, lect_health=.05))
mix("human-nutrition", dict(dietitian=.30, clin_res=.20, food_sci=.12, med_sci=.15, public_health=.12, gp=.05, regulatory=.06))
mix("multiple-long-term-conditions", dict(gp=.30, specialist=.20, clin_res=.25, public_health=.10, med_sci=.10, health_mgr=.05))
mix("clinical-research", dict(specialist=.30, gp=.15, clin_res=.25, med_sci=.20, regulatory=.05, lect_health=.05))
mix("computational-biomedicine-brain-sciences", dict(data_sci=.30, med_sci=.20, ml_eng=.12, ai_res=.08, psych=.05, swe=.10, clin_res=.08, statistician=.07))
mix("computational-biomedicine-genomics", dict(data_sci=.35, med_sci=.20, biochemist=.05, statistician=.10, ml_eng=.10, swe=.10, clin_res=.10))
mix("digital-health-leadership", dict(health_mgr=.40, product_mgr=.15, specialist=.10, gp=.10, sys_arch=.10, consultant=.10, data_an=.05))
mix("epidemiology", dict(epi=.45, statistician=.15, data_sci=.12, public_health=.15, med_sci=.05, policy=.08))
mix("experimental-biomolecular-sciences", dict(biochemist=.30, med_sci=.25, lab_tech=.12, biologist=.10, lect_bio=.07, regulatory=.06, data_an=.05, patent=.05))
mix("experimental-neuroscience", dict(med_sci=.40, psych=.10, lab_tech=.10, data_sci=.10, clin_res=.10, lect_health=.07, regulatory=.05, sci_writer=.03, biologist=.05))
mix("genes-drugs-stem-cells", dict(med_sci=.40, biochemist=.15, regulatory=.10, clin_res=.10, lab_tech=.10, patent=.05, bizdev=.05, consultant=.05))
mix("genomic-medicine", dict(med_sci=.30, clin_res=.10, data_sci=.12, specialist=.10, gp=.10, statistician=.05, lab_tech=.10, regulatory=.05, public_health=.08))
mix("health-data-analytics", dict(data_sci=.40, statistician=.12, ml_eng=.10, epi=.10, health_mgr=.08, consultant=.08, swe=.07, policy=.05))
mix("health-policy", dict(policy=.40, health_mgr=.20, consultant=.15, public_health=.10, economist=.08, data_an=.07))
mix("human-molecular-genetics", dict(med_sci=.40, biochemist=.15, lab_tech=.12, data_sci=.08, clin_res=.08, regulatory=.07, lect_health=.05, patent=.05))
mix("immunology", dict(med_sci=.45, biochemist=.10, lab_tech=.12, clin_res=.10, regulatory=.07, microbio=.06, consultant=.05, lect_health=.05))
mix("medical-robotics", dict(robotics=.35, biomed_eng=.25, ml_eng=.10, swe=.10, surgeon=.05, ai_res=.07, founder=.08))
mix("clinical-robotics-ai", dict(surgeon=.30, robotics=.20, biomed_eng=.15, ml_eng=.10, ai_res=.08, specialist=.10, founder=.07))
mix("medical-ultrasound-echocardiography", dict(sonographer=.70, nurse_spec=.05, health_mgr=.08, specialist=.07, clin_res=.05, med_physicist=.05))
mix("medical-ultrasound-vascular", dict(sonographer=.72, nurse_spec=.05, health_mgr=.08, surgeon=.05, clin_res=.05, med_physicist=.05))
mix("molecular-biology", dict(microbio=.35, med_sci=.30, lab_tech=.12, epi=.05, regulatory=.06, clin_res=.07, lect_bio=.05))
mix("molecular-medicine", dict(med_sci=.45, gp=.10, clin_res=.12, biochemist=.08, lab_tech=.08, regulatory=.07, consultant=.05, specialist=.05))
mix("public-health-masters", dict(public_health=.30, epi=.20, policy=.15, health_mgr=.12, data_an=.08, consultant=.08, gp=.07))
mix("mph-online", dict(public_health=.28, epi=.15, policy=.12, health_mgr=.20, data_an=.07, consultant=.08, gp=.10))
mix("reproductive-developmental-biology", dict(med_sci=.40, lab_tech=.15, clin_res=.10, biochemist=.08, regulatory=.07, lect_health=.05, gp=.05, biologist=.10))
mix("translational-neuroscience", dict(med_sci=.35, clin_res=.15, psych=.10, data_sci=.10, regulatory=.07, gp=.08, lab_tech=.07, consultant=.08))
mix("translational-research-perioperative", dict(surgeon=.25, specialist=.30, clin_res=.25, med_sci=.15, lect_health=.05))
# Imperial Business School
mix("business-mres", dict(lect_bus=.45, economist=.10, consultant=.15, data_sci=.10, fin_an=.10, marketing=.05, policy=.05))
mix("executive-mba", dict(ceo=.25, exec=.25, consultant=.15, fin_mgr=.10, bizdev=.10, founder=.08, product_mgr=.07))
mix("full-time-mba", dict(consultant=.30, exec=.15, fin_an=.12, product_mgr=.12, bizdev=.08, founder=.08, marketing_mgr=.08, fin_mgr=.07))
mix("global-online-mba", dict(exec=.25, consultant=.15, product_mgr=.12, fin_mgr=.10, bizdev=.12, marketing_mgr=.10, founder=.08, ceo=.08))
mix("weekend-mba", dict(exec=.25, consultant=.18, product_mgr=.12, fin_mgr=.10, bizdev=.12, marketing_mgr=.08, founder=.07, ceo=.08))
mix("ai-economics-policy", dict(policy=.25, economist=.25, data_sci=.15, consultant=.15, ml_eng=.05, fin_an=.10, ai_res=.05))
mix("business-analytics", dict(data_sci=.30, data_an=.15, consultant=.20, product_mgr=.10, ml_eng=.08, fin_an=.07, marketing=.05, swe=.05))
mix("climate-change-management-finance", dict(fin_an=.25, consultant=.25, env_sci=.10, risk=.10, policy=.10, energy_eng=.05, fin_mgr=.05, founder=.05, bizdev=.05))
mix("economics-strategy-business", dict(economist=.25, consultant=.30, fin_an=.15, data_an=.10, policy=.10, marketing=.05, bizdev=.05))
mix("finance", dict(fin_an=.40, trader=.12, risk=.10, consultant=.12, accountant=.06, quant=.08, wealth=.07, fin_mgr=.05))
mix("finance-accounting", dict(accountant=.30, fin_an=.30, consultant=.12, fin_mgr=.10, risk=.08, trader=.05, wealth=.05))
mix("financial-technology", dict(fin_an=.20, product_mgr=.15, swe=.12, data_sci=.12, consultant=.12, quant=.08, founder=.08, risk=.08, bizdev=.05))
mix("global-health-management", dict(health_mgr=.35, consultant=.20, policy=.15, public_health=.10, bizdev=.08, product_mgr=.07, fin_an=.05))
mix("management", dict(consultant=.30, marketing=.10, fin_an=.15, bizdev=.12, product_mgr=.10, marketing_mgr=.08, accountant=.05, supply=.05, founder=.05))
mix("innovation-entrepreneurship-management", dict(founder=.20, product_mgr=.18, consultant=.20, bizdev=.15, marketing=.10, fin_an=.07, marketing_mgr=.05, data_an=.05))
mix("investment-wealth-management", dict(wealth=.35, fin_an=.30, trader=.10, risk=.08, accountant=.05, consultant=.07, fin_mgr=.05))
mix("risk-management", dict(risk=.35, quant=.25, fin_an=.15, trader=.10, actuary=.05, data_sci=.05, consultant=.05))
mix("strategic-marketing", dict(marketing=.30, marketing_mgr=.25, product_mgr=.10, consultant=.10, data_an=.08, pr=.07, bizdev=.10))
mix("strategic-marketing-online", dict(marketing_mgr=.35, marketing=.25, product_mgr=.10, bizdev=.12, consultant=.08, pr=.05, data_an=.05))
# Science Communication Unit
mix("science-communication", dict(sci_writer=.25, pr=.20, journalist=.15, museum=.10, editor=.08, policy=.07, producer=.07, teacher=.05, marketing=.03))
mix("science-media-production", dict(producer=.45, journalist=.15, sci_writer=.10, pr=.08, editor=.07, marketing=.05, museum=.05, ux=.05))

# ---------------------------------------------------------------- doctoral
mix("phd-aeronautics", dict(aero=.30, lect_eng=.15, physicist=.05, data_sci=.10, swe=.08, quant=.10, mech=.07, robotics=.05, consultant=.05, rnd_mgr=.05))
mix("phd-bioengineering", dict(biomed_eng=.30, lect_eng=.12, med_sci=.15, data_sci=.10, ml_eng=.05, regulatory=.05, founder=.07, consultant=.08, rnd_mgr=.05, patent=.03))
mix("phd-chemical-engineering", dict(chem_eng=.30, lect_eng=.12, energy_eng=.08, data_sci=.10, consultant=.10, rnd_mgr=.08, quant=.07, materials_sci=.05, chemist=.05, patent=.05))
mix("phd-civil", dict(civil=.30, env_eng=.12, lect_eng=.15, water=.07, data_sci=.10, consultant=.10, transport_eng=.05, rnd_mgr=.05, energy_eng=.06))
mix("phd-computing", dict(ai_res=.30, ml_eng=.25, swe=.15, lect_cs=.12, quant=.10, data_sci=.05, founder=.03))
mix("phd-design-engineering", dict(design=.20, lect_eng=.15, ux=.15, rnd_mgr=.10, product_mgr=.10, robotics=.10, founder=.10, consultant=.10))
mix("phd-earth-science", dict(geosci=.25, lect_earth=.12, data_sci=.12, energy_eng=.10, petroleum=.07, env_sci=.08, climate=.06, consultant=.07, swe=.07, mining=.06))
mix("phd-eee", dict(electronics=.20, hw_eng=.15, ml_eng=.15, ai_res=.10, lect_eng=.12, swe=.10, quant=.08, robotics=.05, elec_eng=.05))
mix("phd-materials", dict(materials_sci=.35, materials_eng=.12, lect_eng=.12, rnd_mgr=.08, data_sci=.08, patent=.07, consultant=.08, energy_eng=.05, quant=.05))
mix("phd-mechanical", dict(mech=.30, lect_eng=.15, aero=.07, robotics=.08, energy_eng=.08, data_sci=.08, quant=.07, consultant=.07, rnd_mgr=.05, biomed_eng=.05))
mix("phd-brain-sciences", dict(med_sci=.35, lect_health=.12, psych=.10, data_sci=.12, clin_res=.10, ai_res=.05, specialist=.05, regulatory=.05, sci_writer=.03, consultant=.03))
mix("phd-immunology", dict(med_sci=.45, lect_health=.12, biochemist=.08, clin_res=.10, data_sci=.05, regulatory=.07, patent=.05, consultant=.05, bizdev=.03))
mix("phd-infectious-disease", dict(microbio=.25, med_sci=.30, epi=.10, lect_health=.12, clin_res=.08, regulatory=.05, data_sci=.05, patent=.05))
mix("phd-mdr", dict(med_sci=.40, lect_health=.12, clin_res=.12, specialist=.08, data_sci=.08, biochemist=.07, regulatory=.05, consultant=.05, dietitian=.03))
mix("phd-surgery-cancer", dict(med_sci=.35, clin_res=.12, lect_health=.12, surgeon=.08, specialist=.08, data_sci=.10, biomed_eng=.05, regulatory=.05, consultant=.05))
mix("phd-nhli", dict(med_sci=.40, lect_health=.12, clin_res=.12, specialist=.10, data_sci=.08, regulatory=.05, sonographer=.03, consultant=.05, epi=.05))
mix("phd-public-health", dict(epi=.35, statistician=.12, lect_health=.15, data_sci=.12, public_health=.10, policy=.08, med_sci=.05, health_mgr=.03))
mix("phd-chemistry", dict(chemist=.35, lect_chem=.12, materials_sci=.08, rnd_mgr=.07, patent=.08, data_sci=.08, consultant=.08, quant=.05, regulatory=.05, med_sci=.04))
mix("phd-life-sciences", dict(biologist=.20, biochemist=.15, lect_bio=.14, ecologist=.08, med_sci=.10, data_sci=.10, microbio=.05, patent=.05, consultant=.05, sci_writer=.03, plant_sci=.05))
mix("phd-mathematics", dict(mathematician=.20, lect_math=.18, quant=.22, data_sci=.12, ml_eng=.08, swe=.07, statistician=.05, ai_res=.05, actuary=.03))
mix("phd-physics", dict(physicist=.28, lect_phys=.14, quant=.15, data_sci=.15, ml_eng=.08, swe=.07, astro=.05, consultant=.04, rnd_mgr=.04))
mix("phd-environmental-policy", dict(env_sci=.25, policy=.20, lect_env=.15, consultant=.12, economist=.08, conservation=.08, climate=.07, data_an=.05))
mix("phd-business", dict(lect_bus=.55, economist=.12, quant=.08, consultant=.10, data_sci=.08, fin_an=.07))
mix("phd-languages", dict(lect_lang=.45, translator=.25, teacher=.10, editor=.08, sci_writer=.05, policy=.07))
mix("phd-science-communication", dict(lect_comm=.35, sci_writer=.15, pr=.12, journalist=.10, museum=.10, policy=.10, producer=.08))
mix("cdt-materials-characterisation", dict(materials_sci=.40, physicist=.10, lect_eng=.10, rnd_mgr=.08, data_sci=.10, materials_eng=.10, patent=.05, consultant=.07))
mix("cdt-ai-healthcare", dict(ml_eng=.30, ai_res=.25, data_sci=.15, med_sci=.08, lect_cs=.07, founder=.05, swe=.05, product_mgr=.05))
mix("cdt-biodesign", dict(biomed_eng=.20, biochemist=.20, chem_eng=.10, founder=.10, data_sci=.10, lect_eng=.08, rnd_mgr=.07, patent=.05, consultant=.05, biologist=.05))
mix("cdt-chemical-biology", dict(chemist=.25, biochemist=.20, med_sci=.15, lect_chem=.08, founder=.07, patent=.08, rnd_mgr=.07, regulatory=.05, consultant=.05))
mix("cdt-statml", dict(statistician=.25, ml_eng=.20, data_sci=.15, ai_res=.10, quant=.15, lect_math=.12, swe=.03))
mix("cdt-synthesis", dict(chemist=.40, chem_eng=.15, robotics=.05, data_sci=.10, rnd_mgr=.08, lect_chem=.08, patent=.07, consultant=.07))
mix("cdt-nuclear", dict(nuclear=.45, materials_sci=.10, energy_eng=.12, physicist=.08, lect_eng=.08, policy=.05, consultant=.07, rnd_mgr=.05))
mix("dtp-nerc", dict(climate=.20, env_sci=.20, ecologist=.12, geosci=.10, lect_env=.12, data_sci=.10, policy=.08, consultant=.08))
mix("dtp-mrc", dict(med_sci=.40, lect_health=.12, epi=.08, clin_res=.10, data_sci=.12, biochemist=.06, regulatory=.05, consultant=.04, patent=.03))
mix("dtp-photonics", dict(physicist=.30, electronics=.20, hw_eng=.10, lect_phys=.12, rnd_mgr=.08, data_sci=.08, quant=.07, patent=.05))
mix("dtp-liss", dict(economist=.20, policy=.20, lect_econ=.25, data_sci=.12, consultant=.10, statistician=.08, sci_writer=.05))
mix("mdres-clinical", dict(specialist=.50, surgeon=.15, gp=.15, clin_res=.10, lect_health=.10))
mix("mdres-bioengineering", dict(specialist=.35, surgeon=.25, biomed_eng=.15, clin_res=.10, lect_health=.10, founder=.05))
mix("mdres-mechanical", dict(surgeon=.45, specialist=.20, biomed_eng=.15, clin_res=.10, lect_health=.10))
mix("medicine-phd", dict(specialist=.40, gp=.20, surgeon=.10, med_sci=.20, lect_health=.10))

# Course-finder entries that are not degree programmes, or duplicates.
SKIP = {"bpes-modules"}
# Course-finder entries that are really doctoral (the intercalated MBBS/PhD).
MOVE_TO_DOCTORAL = {"medicine-phd"}


# =============================================================================
# Extra dimensions for the explorer (explore.html)
# =============================================================================

# Job families, used for career breadth, the off-curriculum share and the
# finance/consulting and academic shares.
FAMILY = {
    **{k: "Software" for k in ["swe", "ml_eng", "ai_res", "cyber", "sys_arch"]},
    **{k: "Data & maths" for k in ["data_sci", "data_an", "statistician", "mathematician", "actuary"]},
    **{k: "Finance" for k in ["quant", "fin_an", "risk", "trader", "wealth", "accountant", "fin_mgr"]},
    **{k: "Business" for k in ["consultant", "exec", "ceo", "marketing_mgr", "marketing", "bizdev", "founder",
                               "supply", "product_mgr"]},
    **{k: "Policy & economics" for k in ["policy", "economist"]},
    **{k: "Law & regulation" for k in ["patent", "regulatory"]},
    **{k: "Engineering" for k in ["aero", "mech", "civil", "env_eng", "water", "transport_eng", "construction_pm",
                                  "chem_eng", "materials_eng", "biomed_eng", "nuclear", "energy_eng", "robotics",
                                  "mining", "petroleum", "elec_eng", "electronics", "hw_eng", "industrial", "eng_mgr"]},
    **{k: "Design" for k in ["design", "ux"]},
    "rnd_mgr": "R&D management",
    **{k: "Physical science" for k in ["chemist", "physicist", "astro", "geosci", "materials_sci"]},
    **{k: "Life science" for k in ["biochemist", "biologist", "microbio", "plant_sci", "food_sci", "med_sci", "epi",
                                   "lab_tech", "clin_res", "psych"]},
    **{k: "Environment" for k in ["ecologist", "conservation", "env_sci", "climate"]},
    **{k: "Clinical & health" for k in ["gp", "specialist", "surgeon", "sonographer", "med_physicist", "nurse_spec",
                                        "health_mgr", "public_health", "dietitian"]},
    **{k: "Media" for k in ["sci_writer", "journalist", "editor", "pr", "producer", "museum", "translator"]},
    "teacher": "School teaching",
    **{k: "Academia" for k in OCCUPATIONS if k.startswith("lect_")},
}

# Imperial's own course-finder subject tags -> the job families that count as
# "using the degree". Jobs in other families count as off-curriculum.
# Academia, school teaching and (for science/engineering) R&D management always count as on-curriculum.
SUBJECT_FAMILIES = {
    "aerospace engineering": ["Engineering"],
    "artificial intelligence": ["Software", "Data & maths"],
    "biochemistry and biotechnology": ["Life science"],
    "bioengineering": ["Engineering", "Life science"],
    "biological sciences": ["Life science", "Environment"],
    "biomedical sciences": ["Life science", "Clinical & health"],
    "business and management": ["Business"],
    "chemical engineering": ["Engineering"],
    "chemistry": ["Physical science"],
    "civil engineering": ["Engineering"],
    "communication and media studies": ["Media"],
    "computer science": ["Software"],
    "data science": ["Data & maths"],
    "design engineering": ["Engineering", "Design"],
    "ecological and environmental sciences": ["Environment"],
    "electrical and electronic engineering": ["Engineering"],
    "energy": ["Engineering", "Environment"],
    "finance": ["Finance"],
    "geosciences": ["Physical science", "Engineering"],
    "materials science": ["Engineering", "Physical science"],
    "mathematics and statistics": ["Data & maths"],
    "mechanical engineering": ["Engineering"],
    "medicine and healthcare": ["Clinical & health", "Life science"],
    "physics": ["Physical science", "Engineering"],
    "public health": ["Clinical & health", "Life science"],
    "security science and technology": ["Software"],
}
# Title words that add a family to a programme's home families.
TITLE_FAMILIES = [
    (r"polic", ["Policy & economics"]),
    (r"econom", ["Policy & economics", "Finance"]),
    (r"management|business|entrepreneur|innovation|ventures|mba|leadership|marketing|strategy", ["Business"]),
    (r"financ|investment|risk|accounting|wealth", ["Finance"]),
    (r"data science|machine learning|analytics|informatics|artificial intelligence|\bai\b", ["Data & maths", "Software"]),
    (r"robotics|computational|computing|digital", ["Software"]),
    (r"communication(?!s)|media", ["Media"]),
    (r"medicinal|drug|biotechnolog|biolog|biomed|bioscien|\bcell|genetic|genomic|immunolog|neuro", ["Life science"]),
    (r"medicine|medical|clinical|health", ["Clinical & health", "Life science"]),
    (r"social science", ["Policy & economics"]),
    (r"design", ["Design"]),
]
# Subject tags missing from the course finder for a few programmes.
SUBJECT_EXTRA = {
    "molecular-plant-microbial-sciences": ["biological sciences", "biochemistry and biotechnology"],
}
# Subjects for doctoral routes (not in the course finder).
DOCTORAL_SUBJECTS = {
    "phd-aeronautics": ["aerospace engineering"], "phd-bioengineering": ["bioengineering"],
    "phd-chemical-engineering": ["chemical engineering"], "phd-civil": ["civil engineering", "ecological and environmental sciences"],
    "phd-computing": ["computer science", "artificial intelligence"], "phd-design-engineering": ["design engineering"],
    "phd-earth-science": ["geosciences", "energy"], "phd-eee": ["electrical and electronic engineering", "artificial intelligence"],
    "phd-materials": ["materials science"], "phd-mechanical": ["mechanical engineering"],
    "phd-brain-sciences": ["biomedical sciences", "medicine and healthcare"], "phd-immunology": ["biomedical sciences"],
    "phd-infectious-disease": ["biomedical sciences", "public health"], "phd-mdr": ["biomedical sciences", "medicine and healthcare"],
    "phd-surgery-cancer": ["biomedical sciences", "medicine and healthcare"], "phd-nhli": ["biomedical sciences", "medicine and healthcare"],
    "phd-public-health": ["public health", "data science"], "phd-chemistry": ["chemistry"],
    "phd-life-sciences": ["biological sciences", "biochemistry and biotechnology"], "phd-mathematics": ["mathematics and statistics"],
    "phd-physics": ["physics"], "phd-environmental-policy": ["ecological and environmental sciences"],
    "phd-business": ["business and management", "finance"], "phd-languages": ["communication and media studies"],
    "phd-science-communication": ["communication and media studies"],
    "cdt-materials-characterisation": ["materials science", "physics"], "cdt-ai-healthcare": ["artificial intelligence", "computer science", "medicine and healthcare"],
    "cdt-biodesign": ["bioengineering", "biochemistry and biotechnology"], "cdt-chemical-biology": ["chemistry", "biochemistry and biotechnology"],
    "cdt-statml": ["mathematics and statistics", "data science", "artificial intelligence"], "cdt-synthesis": ["chemistry", "chemical engineering"],
    "cdt-nuclear": ["energy", "materials science"], "dtp-nerc": ["ecological and environmental sciences", "geosciences"],
    "dtp-mrc": ["biomedical sciences", "medicine and healthcare", "public health"], "dtp-photonics": ["physics", "electrical and electronic engineering"],
    "dtp-liss": ["business and management", "public health"],
    "mdres-clinical": ["medicine and healthcare"], "mdres-bioengineering": ["medicine and healthcare", "bioengineering"],
    "mdres-mechanical": ["medicine and healthcare", "mechanical engineering"], "medicine-phd": ["medicine and healthcare", "biomedical sciences"],
}

# Typical full-time length in years for doctoral routes (the course finder gives the rest).
DOCTORAL_YEARS = {"PhD": 3.5, "MRes + PhD": 4, "MD(Res)": 2}

# Rule-based ratings, 0-100:
#   applied - 0 = curiosity-driven basic science, 100 = directly vocational / professional
#   maths   - how mathematical the curriculum is
# Start from the department, then adjust by title keywords and level, then apply overrides.
DEPT_RATINGS = {
    "Department of Aeronautics": (75, 82), "Department of Bioengineering": (70, 60),
    "Department of Chemical Engineering": (75, 75), "Department of Civil and Environmental Engineering": (80, 70),
    "Department of Computing": (70, 78), "Dyson School of Design Engineering": (85, 45),
    "Department of Earth Science and Engineering": (60, 62), "Department of Electrical and Electronic Engineering": (75, 85),
    "Department of Materials": (65, 62), "Department of Mechanical Engineering": (78, 78),
    "Department of Chemistry": (40, 55), "Department of Life Sciences": (38, 35),
    "Department of Mathematics": (30, 98), "Department of Physics": (28, 92),
    "Centre for Environmental Policy": (70, 30), "Grantham Institute": (60, 45),
    "Department of Brain Sciences": (50, 38), "Department of Immunology and Inflammation": (48, 32),
    "Department of Infectious Disease": (48, 35), "Department of Metabolism, Digestion and Reproduction": (52, 35),
    "Department of Surgery and Cancer": (58, 35), "National Heart and Lung Institute": (55, 35),
    "School of Public Health": (68, 60), "Department of Infectious Disease Epidemiology": (60, 65),
    "School of Medicine": (88, 30), "Pears Cumbria School of Medicine": (90, 28),
    "Institute of Global Health Innovation": (75, 35), "NHS Digital Academy": (90, 25),
    "Hamlyn Centre for Medical Robotics": (75, 70), "Imperial Business School": (85, 50),
    "Science Communication Unit": (75, 10), "Centre for Languages, Culture and Communication": (25, 5),
    "RCA School of Design": (85, 30),
}
RATING_KEYWORDS = [  # (regex on title, applied change, maths change)
    (r"\bpure\b", -25, 2),
    (r"theoretical", -15, 5),
    (r"quantum fields|fundamental", -20, 5),
    (r"\bapplied\b", 12, 0),
    (r"design", 6, -5),
    (r"management|business|entrepreneur|innovation|ventures|leadership|strategy|marketing|mba", 12, -10),
    (r"clinical|healthcare|ultrasound|device|surgery|perioperative", 10, -5),
    (r"robotics|control|sensor|circuit|power networks|transport|infrastructure|structural eng|geotechnical|earthquake", 6, 3),
    (r"data science|machine learning|analytics|informatics|artificial intelligence|\bai\b|computational|computation|digital", 5, 12),
    (r"statistic|mathemat", 0, 10),
    (r"financ|risk|investment|accounting", 8, 8),
    (r"polic", 8, -10),
    (r"ecology|evolution|taxonomy|biosystematics|biodiversity|structural biology|synthetic cell", -8, 0),
    (r"physics", 0, 10),
    (r"communication|media", 0, -10),
    (r"sustainab|renewable|cleantech|energy|green", 5, 0),
]
LEVEL_RATING = {"PGR": (-12, 0)}
AWARD_RATING = {"MRes": (-6, 0), "MD(Res)": (12, 0)}
RATING_OVERRIDES = {
    "medicine": (92, 25), "medicine-graduate-entry": (92, 25), "intercalated-bsc-management": (85, 35),
    "biomedical-technology-ventures": (85, 40), "science-media-production": (85, 5),
    "executive-mba": (95, 40), "global-health-management": (85, 35), "health-policy": (75, 30),
    "health-data-analytics": (75, 75), "epidemiology": (65, 72), "economics-finance-data-science": (75, 85),
    "medicine-phd": (60, 35), "phd-languages": (15, 5), "phd-science-communication": (35, 10),
    "mdres-clinical": (80, 30), "mdres-bioengineering": (80, 50), "mdres-mechanical": (80, 55),
}

FIELD_OF_FACULTY = {"Engineering": "Engineering", "Natural Sciences": "Science", "Medicine": "Medicine",
                    "Business School": "Business", "Languages & Communication": "Communication"}
