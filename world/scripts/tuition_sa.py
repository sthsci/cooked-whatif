"""
Tuition for the South & Southeast Asia ("sa") universities of the world pool.

    python3 -I scripts/tuition_sa.py input_sa.csv        # writes data/sources/tuition/sa.csv

input_sa.csv: id,name,short,country,where,sector,ror (the Leiden-ranked list handed out for the tuition task).

Every figure below was read from the source named next to it (fee notices, regulations and university fee pages, opened
in December 2026); nothing is estimated. Universities not covered by a rule or an individual entry are left blank.

Category rules (basis "regulated"):
  - IITs: B.Tech tuition Rs 1,00,000 per semester for every IIT (General/OBC-NCL/EWS, family income > Rs 5 lakh), as printed
    in the IIT Delhi and IIT (BHU) 2025-26 fee notices; tuition only.
  - NITs: B.Tech tuition Rs 62,500 per semester for every NIT, as printed in the NIT Tiruchirappalli and NIT Rourkela 2025-26
    fee notices; tuition only.
  - Sri Lanka state universities: free (UGC admissions handbook 2025/26).
  - University of the Philippines campuses: free tuition and other school fees at SUCs (RA 10931, Sec. 4).
Individual entries (basis "institution") use the university's own notice; Indonesian UKT (income-based bands) is reduced
to one figure as the median across programmes of each programme's middle band, x2 semesters.
Sector is assigned from the institution's legal type (Wikidata was rate-limiting during this run): institutes of
national importance, central/state/federal universities, state universities and colleges are public; private and
private deemed universities, trusts and foundations are private.
"""
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "sources" / "tuition" / "sa.csv"

# ---------------------------------------------------------------------------------------------------------------- sector
PRIVATE_NAMES = {
    # India: private universities, private deemed universities, private (incl. aided) colleges
    "Amity University Noida", "Amrita University", "B.S. Abdur Rahman Crescent Institute of Science and Technology",
    "Banasthali University", "Bennett University", "Bharath University", "Bharati Vidyapeeth (Deemed to be University)",
    "Birla Institute of Technology and Science", "Birla Institute of Technology, Mesra", "CHRIST (Deemed to be University)",
    "CMR University", "Centurion University of Technology and Management", "Chandigarh University",
    "Charotar University of Science and Technology", "Chennai Mathematical Institute", "Chettinad Academy of Research and Education",
    "Chitkara University", "Christian Medical College Vellore", "Christian Medical College, Ludhiana", "D.Y. Patil University",
    "DIT University", "Datta Meghe Institute of Higher Education & Research", "Dr. D.Y. Patil Vidyapeeth, Pune",
    "Dr. M.G.R. Educational and Research Institute", "G.S. Science, Arts And Commerce College", "GLA University",
    "Galgotias University", "Gandhi Institute of Technology and Management", "Graphic Era (Deemed to be University)",
    "Hindustan Institute of Technology and Science", "Integral University, Lucknow",
    "International Institute of Information Technology Bangalore", "Jain University", "Jamia Hamdard",
    "Jaypee Institute of Information Technology", "JSS Academy of Higher Education and Research",
    "KLE Academy of Higher Education and Research, Belagavi", "KLE Technological University",
    "Kalasalingam Academy of Research and Education", "Kalinga Institute of Industrial Technology",
    "Karunya Institute of Technology and Sciences", "Koneru Lakshmaiah Education Foundation", "Lovely Professional University",
    "MIT World Peace University", "MS Ramaiah University of Applied Sciences", "Maharishi Markandeshwar University, Mullana",
    "Mahaveer University", "Manav Rachna University", "Manipal Academy of Higher Education", "Manipal University Jaipur",
    "Narsee Monjee College of Commerce & Economics", "Narsee Monjee Institute of Management Studies", "Nirma University",
    "Nitte University", "O. P. Jindal Global University", "PES University", "Pandit Deendayal Energy University",
    "Parul University", "Politecnica Salesiana University", "REVA University",
    "Ramakrishna Mission Vivekananda Educational and Research Institute", "SRM Institute of Science and Technology",
    "Sathyabama Institute of Science and Technology", "Saveetha University",
    "Shanmugha Arts, Science, Technology & Research Academy", "Sharda University", "Shiv Nadar University",
    "Shoolini University", "Shri Venkateshwara University", "Siksha ‘O’ Anusandhan",
    "Sri Ramachandra Institute of Higher Education and Research", "Sri Sivasubramaniya Nadar College of Engineering",
    "St. John's National Academy of Health Sciences", "St. Joseph's College of Engineering",
    "Swami Vivekanand College of Pharmacy", "Symbiosis International (Deemed University)", "Teerthanker Mahaveer University",
    "Thapar Institute of Engineering and Technology", "University of Engineering & Management, Kolkata",
    "University of Petroleum and Energy Studies", "Uttaranchal University",
    "Vel Tech Rangarajan Dr Sagunthala R&D Institute of Science and Technology", "Vellore Institute of Technology",
    "Vels University", "Vignan's Foundation for Science, Technology & Research", "Vinayaka Missions University",
    "Vivekananda Global University", "Yenepoya University",
    # Pakistan
    "Aga Khan University", "Ghulam Ishaq Khan Institute of Engineering Sciences and Technology",
    "Lahore University of Management Sciences", "National University of Computer and Emerging Sciences",
    "Riphah International University", "Superior University", "University of Central Punjab", "University of Faisalabad",
    "University of Lahore", "University of Management and Technology, Lahore", "Ziauddin University",
    # Bangladesh
    "BRAC University",
    # Malaysia
    "INTI International University", "International Medical University Malaysia", "Lincoln University College",
    "Multimedia University", "Sunway University", "Taylors University", "UCSI University", "Universiti Teknologi Petronas",
    "Universiti Tenaga Nasional", "Universiti Tunku Abdul Rahman", "University of Kuala Lumpur",
    # Philippines
    "De La Salle University (DLSU )", "Pontifical and Royal University of Santo Tomas (UST)",
    # Thailand
    "Asian Institute of Technology",
    # Vietnam
    "Duy Tan University", "Nguyen Tat Thanh University", "Van Lang University",
}
ID_PUBLIC_NAMES = {  # Indonesia: PTN / PTN-BH / PTKIN / state polytechnic / defence university; everything else is PTS (private)
    "Andalas University", "Bandung Institute of Technology", "Cenderawasih University", "Hasanuddin University",
    "Indonesia Defense University", "Indonesia Open University", "Indonesia University of Education", "Institut Pertanian Bogor",
    "Institut Teknologi Sepuluh Nopember (ITS)", "Jambi University", "Jember University", "Jenderal Soedirman University",
    "Khairun University", "Lambung Mangkurat University", "Lampung University", "Malikussaleh University",
    "Mulawarman University", "Riau University", "Sam Ratulangi University", "Sebelas Maret University", "Siliwangi University",
    "Sriwijaya University", "Sultan Ageng Tirtayasa University", "Syiah Kuala University", "Tadulako University",
    "Tanjungpura University", "Trunojoyo University", "Udayana University", "Universitas Airlangga",
    "Universitas Brawijaya (UB)", "Universitas Diponegoro (UNDIP)", "Universitas Gadjah Mada", "Universitas Halu Oleo",
    "Universitas Padjadjaran", "Universitas Pendidikan Ganesha", "Universitas Sumatera Utara", "Universitas Teuku Umar",
    "University of Bengkulu", "University of Indonesia", "University of Mataram", "University of Nusa Cendana",
    "University of Palangka Raya", "University of Pattimura", "Yogyakarta State University", "Manado State University",
    "Jakarta State Polytechnic",
}
ID_PUBLIC_PAT = re.compile(r"State University|Islam Negeri|State Islamic|Agama Islam Negeri|^UIN |Pembangunan Nasional Veteran")


def sector(name, country):
    if country == "Indonesia":
        return "public" if (name in ID_PUBLIC_NAMES or ID_PUBLIC_PAT.search(name)) else "private"
    return "private" if name in PRIVATE_NAMES else "public"


# ------------------------------------------------------------------------------------------------------------- tuition
# Each entry: (tuition_local, currency, year, basis, source, source_url, note)
IITD = "https://home.iitd.ac.in/uploads/ug/25-26/Fee%20Structure_2025-26_UG%20Entry%20Students.pdf"
IITBHU = "https://iitbhu.ac.in/sites/default/files/institute/academics/fresher/doc/fee_structure_2025-26.pdf"
NITT = "https://www.nitt.edu/home/admissions/btech/B.Tech._Fee%20Structure_2025.pdf"
NITRKL = "https://nitrkl.ac.in/docs/Announcement/16062025162017354.pdf"

IIT_RULE = (200000, "INR", "2025/26", "regulated", "IIT tuition fee (IIT Delhi and IIT (BHU) 2025-26 fee notices)", IITD,
            "B.Tech tuition Rs 1,00,000 per semester x2, the same at every IIT for General/OBC-NCL/EWS students with family "
            "income above Rs 5 lakh (lower incomes and SC/ST/PwD get remission); tuition only, institute semester fees "
            "(roughly Rs 3,000-7,000 per semester) extra")
NIT_RULE = (125000, "INR", "2025/26", "regulated", "NIT tuition fee (NIT Tiruchirappalli and NIT Rourkela 2025-26 fee notices)", NITT,
            "B.Tech tuition Rs 62,500 per semester x2, the same at every NIT for Open/EWS/OBC-NCL students with family "
            "income above Rs 5 lakh (remission below that); tuition only, institute annual fees (about Rs 13,000-25,000) extra")

LK_RULE = (0, "LKR", "2025/26", "regulated", "UGC Sri Lanka admissions handbook 2025/26",
           "https://www.ugc.ac.lk/downloads/admissions/Handbook_2025_26/student_handbook_english.pdf",
           "state universities: 'Within the government policy on Higher Education, all courses are offered free' (first degree, once)")
PH_SUC_RULE = (0, "PHP", "2025/26", "regulated", "Republic Act No. 10931 (Universal Access to Quality Tertiary Education Act), Sec. 4",
               "https://lawphil.net/statutes/repacts/ra2017/ra_10931_2017.html",
               "free tuition and other school fees for Filipino undergraduates at state universities and colleges (UP is a SUC); "
               "students may voluntarily opt out/contribute")

RULES = [  # (regex on name or country, entry) -- first match wins; individual entries in BY_NAME take precedence
    (r"^Indian Institute of Technology", IIT_RULE),
    (r"National Institute of Technology", NIT_RULE),
    (r"^University of the Philippines", PH_SUC_RULE),
    (r"^country:Sri Lanka$", LK_RULE),
]

BY_NAME = {
    "Indian Institute of Technology Delhi": (
        212500, "INR", "2025/26", "institution", "IIT Delhi fee structure 2025 entry (B.Tech)", IITD,
        "tuition Rs 1,00,000 + other charges Rs 6,250 per semester, x2 (General/OBC-NCL/EWS, family income > Rs 5 lakh); "
        "excludes one-time Rs 8,150, caution deposit and residence fee"),
    "Indian Institute of Technology (BHU) Varanasi": (
        205200, "INR", "2025/26", "institution", "IIT (BHU) fee structure 2025-26 (B.Tech)", IITBHU,
        "semester fee Rs 1,06,350 minus hostel items (seat rent, electricity/water, hostel development: Rs 3,750) = "
        "Rs 1,02,600 per semester x2; family income > Rs 5 lakh; excludes one-time Rs 5,750, deposits, mess"),
    "National Institute of Technology, Trichy": (
        150150, "INR", "2025/26", "institution", "NIT Tiruchirappalli B.Tech fee structure, 2025 admission batch", NITT,
        "first year: tuition Rs 62,500 x2 + annual fee Rs 25,150 (Open/EWS/OBC-NCL, family income > Rs 5 lakh); "
        "excludes one-time fees Rs 35,300 incl. deposits"),
    "National Institute of Technology Rourkela": (
        143000, "INR", "2025/26", "institution", "NIT Rourkela fee structure (B.Tech, 2025-26)", NITRKL,
        "per semester tuition Rs 62,500 + other fees 5,000 + student activity 2,000 + medical 2,000, x2; excludes "
        "one-time fees, hostel seat rent, hall establishment fee and mess advance"),
    "Nanyang Technological University": (
        8300, "SGD", "2026/27", "institution", "NTU undergraduate tuition fees AY2026/27",
        "https://www.ntu.edu.sg/admissions/undergraduate/fees-and-funding/tuition-fees",
        "subsidised annual tuition for Singapore Citizens, 'All Programmes' row (Business/Accountancy S$9,500, Medicine "
        "S$36,100); miscellaneous fees not included"),
    "Singapore University of Technology and Design": (
        13830, "SGD", "2026/27", "institution", "SUTD education expenses page (AY2026 intake)", "https://sutd.edu.sg/fees",
        "Singapore Citizen tuition S$13,500 per academic year + compulsory miscellaneous fee S$165 per term x2"),
    "Universitas Gadjah Mada": (
        10000000, "IDR", "2024/25", "institution", "UGM Rector decree 472/UN1.P1/KPT/HUKOR/2024 (UKT sarjana, SNBP/SNBT)",
        "https://hukor.ugm.ac.id/wp-content/uploads/sites/42/download-manager-files/472-2024-UKT-Program-Sarjana-dan-dan-Sarjana-Terapan-Jalur-SNBP-dan-SNBT-2024-SALINAN-WEB.pdf",
        "UKT is income-based (6 groups); median across 71 S1 programmes of the middle group (K4, 'Pendidikan Unggul "
        "Bersubsidi 50%', Rp5,000,000 per semester) x2; full UKT median Rp10,000,000 per semester"),
    "University of Indonesia": (
        12000000, "IDR", "2026/27", "institution", "UI Rector decree 297/SK/R/UI/2026 (UKT sarjana, SNBP/SNBT)",
        "https://feb.ui.ac.id/uploads/2026/07/Sarjana-Reguler-dan-Vokasi.pdf",
        "UKT is income-based (8-11 groups by programme, Rp500,000 up to Rp20,000,000 per semester); median across 65 sarjana "
        "programmes of each programme's middle group (Rp6,000,000 per semester) x2"),
    "Hasanuddin University": (
        6750000, "IDR", "2025/26", "institution", "Unhas Rector decree 03648/UN4.1/KEP/2025 (UKT sarjana 2025/26)",
        "https://ppid.unhas.ac.id/wp-content/uploads/2025/04/3.-UKT-TAHUN-2025.pdf",
        "UKT is income-based (8 groups); median across 70 S1 programmes of the middle (mean of groups IV and V, "
        "Rp3,375,000 per semester) x2"),
    "Syarif Hidayatullah State Islamic University Jakarta": (
        9000000, "IDR", "2026/27", "institution", "UIN Syarif Hidayatullah Jakarta Rector decree 197/2026 (UKT 2026/27)",
        "https://asset.uinjkt.ac.id/uploads/fmXyXwZY/2026/05/skrektor197skrektorukt2026.pdf",
        "UKT is income-based (groups I-VII, plus KIP group VIII), set under the Minister of Religious Affairs' UKT decree for "
        "PTKIN; median across 56 sarjana programmes of the middle group IV (Rp4,500,000 per semester) x2"),
    "National University of Sciences and Technology, Islamabad": (
        443500, "PKR", "2026/27", "institution", "NUST undergraduate financial matters (national students)",
        "https://nust.edu.pk/admissions/fee-structure/undergraduate-financial-matters/",
        "Engineering/Computing/Natural Sciences: tuition PKR 216,750 + miscellaneous PKR 5,000 per semester, x2 "
        "(Business/Social Sciences/Architecture PKR 302,950 tuition); excludes one-time admission fee 35,000 and deposit"),
    "University of Malaya": (
        2475, "MYR", "2025/26", "institution", "Universiti Malaya fee structure, bachelor programme (local, UPU), 2025/26",
        "https://study.um.edu.my/doc/tution-fee/Fee%20Structure%2C%20UG%2C%20UPU%20-%20Updated%2022%20Oct%202025.pdf",
        "fees are totals for the minimum study period; median of the five Bachelor of Engineering programmes (RM9,900) / 4 "
        "years; arts/social science programmes RM8,200-8,400 in total, accommodation excluded"),
    "Chulalongkorn University": (
        51000, "THB", "2020/21", "institution", "Chulalongkorn University tuition fees for students enrolled from AY2020 (2019 announcement)",
        "https://web.reg.chula.ac.th/Fee_Nisit2563_eng.pdf",
        "flat fee for Thai undergraduates, Physical Science group (Science, Engineering, Architecture): THB 25,500 per "
        "regular semester x2 (Social Science/Arts THB 21,000; Medicine THB 34,000); summer session extra"),
    "Vellore Institute of Technology": (
        402000, "INR", "2026/27", "institution", "VIT UG fee structure, Academic Fee 2026-2027 (Vellore campus, B.Tech)",
        "https://vit.ac.in/admission/ug/fee-structure",
        "tuition per annum depends on the entrance-rank fee category (Cat 1 Rs 1,95,000 to Cat 5 'no scholarship' Rs 4,90,000 "
        "for Group B: CSE, ECE, EEE, IT, Mechanical etc.); median category 3 used; one-time caution deposit excluded"),
    "Birla Institute of Technology and Science": (
        583675, "INR", "2026/27", "institution", "BITS Pilani schedule of fees 2026-27, first degree (B.E.)",
        "https://admissions.bits-pilani.ac.in/FD/FD_fee.html",
        "semester tuition Rs 2,91,500 x2 + Student's Union Rs 450 + Student's Aid Fund Rs 225 (domestic, Pilani/Goa/"
        "Hyderabad); excludes admission fee Rs 64,100, caution deposit, hostel, mess and optional summer term"),
    "University of Brunei Darussalam": (
        3060, "BND", "2026/27", "institution", "UBD undergraduate fees & funding page (citizens and PRs)",
        "https://ubd.edu.bn/admission/undergraduate/undergraduate-why-ubd/gennext-degree-programme/undergraduate-fees-funding/",
        "GenBESTARI non-lab bachelor's fee B$12,000 listed per programme (fees charged yearly), annualised over an assumed 4-year "
        "programme = B$3,000 + Students' Association B$60; B.Eng B$36,000 for 4 years; tuition of citizens on the "
        "Government Scholarship is borne by the government; year not stated on the page"),
}

FIELDS = ["id", "tuition_local", "currency", "year", "basis", "sector", "source", "source_url", "note"]


def main(inp):
    rows = list(csv.DictReader(open(inp, encoding="utf-8")))
    out = []
    for r in rows:
        name, country = r["name"], r["country"]
        rec = dict(id=r["id"], sector=r.get("sector") or sector(name, country))
        e = BY_NAME.get(name)
        if e is None:
            for pat, ent in RULES:
                if re.search(pat, name) or re.search(pat, "country:" + country):
                    e = ent
                    break
        if e is not None:
            rec.update(zip(["tuition_local", "currency", "year", "basis", "source", "source_url", "note"], e))
        if name == "Politecnica Salesiana University":
            rec["note"] = "listed under India but is Universidad Politecnica Salesiana (Cuenca, Azuay, Ecuador); left blank"
        out.append(rec)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        for rec in out:
            w.writerow({k: rec.get(k, "") for k in FIELDS})
    filled = [x for x in out if x.get("tuition_local") not in (None, "")]
    print(f"{len(out)} rows, {len(filled)} with tuition -> {OUT}")


if __name__ == "__main__":
    main(sys.argv[1])
