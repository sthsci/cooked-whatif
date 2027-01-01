"""The entries of build.py for company money and the foundations added with it. The same fields; SUMS are totals of a survey or a register, not one funder."""
OA = lambda what: [f"{what}, as read by OpenAlex", "https://openalex.org", "CC0"]
OP = ["Open Payments, Centers for Medicare & Medicaid Services", "https://openpaymentsdata.cms.gov", "public domain"]
HERD = ["Higher Education Research and Development Survey, National Science Foundation", "https://ncses.nsf.gov/surveys/higher-education-research-development", "public domain"]
REF = ["Research Excellence Framework 2021, research income", "https://2021.ref.ac.uk", "CC BY 4.0"]
SCB = ["Statistics Sweden, R&D at higher education institutions", "https://www.statistikdatabasen.scb.se/pxweb/en/ssd/START__UF__UF0301__UF0301U/UoHUtgLaroAmneFina/", "CC0"]
DBH = ["DBH, Norway's database for statistics on higher education", "https://dbh.hkdir.no", ""]
AUS = ["Department of Education, research and development income", "https://www.education.gov.au/research-block-grants/consolidated-time-series-data", "CC BY 4.0"]
DKP = ["Research Portal Denmark, grants", "https://forskningsportal.dk", ""]
EACH = "Each grant counts for the organisation that hosts it, in the year of the award."
PEOPLE = "People, not money: each counts once for the host named in the list."
NOSUM = "The list gives no amounts."
HOSP = " A university's own hospital counts with it."
PAID = "Money the company reported to the US government as paid for research, mostly for running trials. One trial can bring many payments."
PNOTE = "Most of it goes to companies that run trials, clinics and independent hospitals, which are not ranked. A hospital counts with a university when it belongs to it or carries its name."


def company(key, fid, chip, full, names=""):
    return ("b", key, fid, chip, full, "United States", "$", "payments", PAID, OP, (names + " " if names else "") + PNOTE)


def us(key, fid, chip, full, cur, noun, what, src, note):
    return ("c", key, fid, chip, full, "United States", cur, noun, what, OA(src), note)


JSPS = ("p", "JSPS fellowships", "jsps-fellows", "JSPS fellowships", "Research Fellowships for Young Scientists, Japan Society for the Promotion of Science (日本学術振興会)", "Japan", "", "fellows",
        "Doctoral students and postdocs adopted as JSPS Research Fellows (PD, DC1 and DC2), by the university or institute that hosts them, for the fiscal years 2023 to 2026.",
        ["JSPS, lists of fellows adopted", "https://www.jsps.go.jp/j-pd/pd_saiyoichiran.html", ""],
        "People, not money. The host could not be read for one in twenty, most of them at national research institutes.")

COMPANIES = [
    ("b", "ClinicalTrials.gov", "company-trials", "Trials with a company", "Clinical trials led by a university or hospital with a company taking part", "Worldwide", "", "trials",
     "Trials registered anywhere in the world that a university or hospital leads and a company takes part in, for example by giving money, a drug or a device, by the year they start.",
     ["ClinicalTrials.gov, December 2026", "https://clinicaltrials.gov", ""],
     "Trials, not money: the register gives no amounts. Trials that a company leads itself are not in here. The register is American, so trials in the United States are better covered than others. A hospital counts with a university when it belongs to it or carries its name; independent ones, such as Memorial Sloan Kettering or the hospitals of Paris, are not ranked."),
    ("b", "HERDC companies", "au-companies", "All companies", "Research income from companies, Australia", "Australia", "A$", "", "Research income from for-profit organisations in Australia and abroad, as universities report it to the government each year.", AUS,
     "This split begins in 2017. Money from Cooperative Research Centres is counted elsewhere in the survey and is not in here."),
    ("b", "MEXT companies", "jp-companies", "All companies", "Joint research, contract research and trials paid by companies, Japan", "Japan", "¥", "projects",
     "Money that companies in Japan and abroad paid universities for joint research, contract research and clinical trials, by fiscal year, with the number of projects.",
     ["Ministry of Education (MEXT), survey of work with industry", "https://www.mext.go.jp/a_menu/shinkou/sangaku/1413730_00014.html", ""],
     "The tables for fiscal year 2021 were not on the ministry's pages, so that year is missing for everyone. Gifts from companies and licence fees are not in here."),
    ("b", "DBH business", "no-companies", "All companies", "Grants and contracts from companies, Norway", "Norway", "NOK ", "", "Income from grants and contracts of companies, from the yearly accounts of universities and colleges.", DBH,
     "It covers all work done for companies, not only research. Institutions that have merged are added together."),
    ("b", "SCB companies", "se-companies", "All companies", "Research paid by companies, Sweden", "Sweden", "SEK ", "", "What universities spent on research with money from companies in Sweden and abroad.", SCB,
     "The survey is made every other year, so each period adds up the odd years only: multiply by two for a rough total."),
    ("b", "UDB companies", "tw-companies", "All companies", "Cooperation projects paid by companies, Taiwan", "Taiwan", "NT$", "",
     "Money that companies, state-owned and private, paid universities for joint and contract research, testing, technical services and advice, by year.",
     ["Ministry of Education, university information platform, table R2 (研2)", "https://udb.moe.edu.tw/udata/DetailReportList/%E7%A0%94%E7%A9%B6%E9%A1%9E", ""],
     "Universities report it to the ministry each March for the year before. It covers more than research."),
    ("b", "REF business", "uk-companies", "All companies", "Research income from industry, United Kingdom", "United Kingdom", "£", "", "Research income from industry, commerce and public corporations in the UK, the EU and the rest of the world, over seven academic years, 2013/14 to 2019/20.", REF,
     "Universities reported it for the REF 2021, for the subjects they entered. Later years are in the tables of the statistics agency HESA, whose site turned our reader away, so they are not here."),
    ("b", "HERD business", "us-companies", "All companies", "Research paid by companies, United States", "United States", "$", "", "What universities spent on research and development with money from companies, as they report it each fiscal year.", HERD,
     "This is money spent from every kind of company, so it is wider than the payments of drug and device makers, and the two must not be added. Hospitals are in it only when the university reports for them."),
    ("b", "Open Payments", "us-pharma", "All drug and device makers", "Research payments of every drug and device maker, United States", "United States", "$", "payments",
     "Money that makers of drugs and medical devices reported to the US government as paid for research, mostly for running trials. One trial can bring many payments.", OP, PNOTE + " Payments to the University of California that name no campus are placed by city."),
    company("AbbVie", "abbvie", "AbbVie", "AbbVie", "With Pharmacyclics, but without Allergan, bought in 2020."),
    company("Amgen", "amgen", "Amgen", "Amgen", "Without Horizon, bought in 2023."),
    company("AstraZeneca", "astrazeneca", "AstraZeneca", "AstraZeneca", "With Acerta, but without Alexion, bought in 2021."),
    company("Boehringer Ingelheim", "boehringer", "Boehringer Ingelheim", "Boehringer Ingelheim"),
    company("Bristol Myers Squibb", "bms", "Bristol Myers Squibb", "Bristol Myers Squibb", "With Celgene."),
    company("Gilead", "gilead", "Gilead", "Gilead Sciences", "With Kite."),
    company("GSK", "gsk", "GSK", "GSK", "With ViiV Healthcare and Tesaro."),
    company("Johnson & Johnson", "jnj", "Johnson & Johnson", "Johnson & Johnson", "With Janssen, Ethicon, Biosense Webster and the group's other names."),
    company("Lilly", "lilly", "Lilly", "Eli Lilly"),
    company("Moderna", "moderna", "Moderna", "Moderna", "Nearly all of it went to companies that run trials: universities got about 3%."),
    company("Merck Sharp & Dohme", "msd", "MSD (Merck & Co.)", "Merck Sharp & Dohme", "Not the same company as Merck in Darmstadt."),
    company("Novartis", "novartis", "Novartis", "Novartis"),
    company("Pfizer", "pfizer", "Pfizer", "Pfizer", "With Array and Medivation, but without Seagen, bought in 2023."),
    company("Regeneron", "regeneron", "Regeneron", "Regeneron"),
    company("Roche", "roche", "Roche", "Roche, with Genentech"),
    company("Sanofi", "sanofi", "Sanofi", "Sanofi", "With Sanofi Pasteur and Genzyme."),
    company("Takeda", "takeda", "Takeda", "Takeda", "With Shire."),
]

FOUNDATIONS = [
    ("c", "HERDC philanthropy", "au-gifts", "All philanthropy", "Research income from donations, bequests and foundations, Australia", "Australia", "A$", "", "Research income from philanthropy in Australia and abroad, as universities report it to the government each year.", AUS, "This split begins in 2017."),
    ("c", "Heart Foundation", "heart-au", "Heart Foundation", "National Heart Foundation of Australia", "Australia", "", "grants", EACH, OA("Heart Foundation, lists of grants"), NOSUM),
    ("c", "National Breast Cancer Foundation", "nbcf", "Breast Cancer Foundation", "National Breast Cancer Foundation", "Australia", "", "grants", EACH, OA("National Breast Cancer Foundation, research projects"), NOSUM + " More than half of its grants go to research institutes and hospitals, which are not ranked, so few grants stand behind each place in this list."),
    ("c", "Brain Canada", "brain-canada", "Brain Canada", "Brain Canada Foundation", "Canada", "C$", "grants", EACH, OA("Brain Canada, funded grants"), "The federal government matches what donors give, so part of this is public money." + HOSP),
    ("c", "Canadian Cancer Society", "ccs", "Canadian Cancer Society", "Canadian Cancer Society", "Canada", "C$", "grants", EACH, OA("Canadian Cancer Society, funding results"), "Queen's University stands first in money because it runs the trials group that the society pays for the whole of Canada." + HOSP),
    ("c", "Cancer Research Society", "crs", "Cancer Research Society", "Cancer Research Society", "Canada", "C$", "grants", EACH, OA("Cancer Research Society, operating grants"), "Operating grants only." + HOSP),
    ("c", "Carlsberg Foundation", "carlsberg", "Carlsberg Foundation", "Carlsberg Foundation (Carlsbergfondet)", "Denmark", "DKK ", "grants", EACH, DKP, "The foundation owns the controlling share of the Carlsberg brewery. It gives to all the sciences and the humanities."),
    ("c", "Lundbeck Foundation", "lundbeck", "Lundbeck Foundation", "Lundbeck Foundation (Lundbeckfonden)", "Denmark", "DKK ", "grants", EACH, DKP, "The foundation owns most of the drug company Lundbeck. Much of its money goes to hospitals listed under their region, which are not ranked."),
    ("c", "Novo Nordisk Foundation", "novo", "Novo Nordisk Foundation", "Novo Nordisk Foundation (Novo Nordisk Fonden)", "Denmark", "DKK ", "grants", EACH, DKP, "The foundation controls the drug company Novo Nordisk. Large research centres are in here as single grants. Much of its money goes to hospitals listed under their region, which are not ranked."),
    ("c", "Velux Foundation", "velux", "Velux Foundation", "Velux Foundation (Velux Fonden)", "Denmark", "DKK ", "grants", EACH, DKP, "Only its research grants in the Danish portal."),
    ("c", "Villum Foundation", "villum", "Villum Foundation", "Villum Foundation (Villum Fonden)", "Denmark", "DKK ", "grants", EACH, DKP, "The main shareholder of the group that makes Velux windows. It gives to the technical and natural sciences."),
    ("c", "Jane and Aatos Erkko", "erkko", "Jane and Aatos Erkko", "Jane and Aatos Erkko Foundation", "Finland", "€", "grants", EACH, OA("Jane and Aatos Erkko Foundation, donations granted"), "One grant in seven has no host in the list."),
    ("c", "Sigrid Juselius", "juselius", "Sigrid Jusélius", "Sigrid Jusélius Foundation", "Finland", "", "grants", EACH, OA("Sigrid Jusélius Foundation, lists of grants"), "Medical research. The lists name the host only from 2019." + HOSP),
    ("c", "Carl Zeiss Foundation", "zeiss", "Carl Zeiss Foundation", "Carl Zeiss Foundation (Carl-Zeiss-Stiftung)", "Germany", "€", "grants", EACH, OA("Carl Zeiss Foundation, projects"), "It owns the companies Zeiss and Schott, and supports science in the three German states where they have their roots: Baden-Württemberg, Rhineland-Palatinate and Thuringia."),
    ("c", "Volkswagen Foundation", "volkswagen", "Volkswagen Foundation", "Volkswagen Foundation (VolkswagenStiftung)", "Germany", "€", "grants", EACH, OA("Volkswagen Foundation, project database"), "Independent of the car maker. Part of its money is set aside for universities in Lower Saxony, which stand higher for it. A project with partners counts for the host of the lead applicant."),
    ("c", "Wilhelm Sander", "sander", "Wilhelm Sander", "Wilhelm Sander Foundation (Wilhelm Sander-Stiftung)", "Germany", "€", "grants", EACH, OA("Wilhelm Sander Foundation, projects"), "Cancer research. University hospitals count with their university; the one in Kiel and Lübeck, shared by two, and the Charité in Berlin, also shared by two, are not ranked."),
    ("c", "Croucher", "croucher", "Croucher Foundation", "Croucher Foundation", "Hong Kong", "", "fellows and scholars", PEOPLE, OA("Croucher Foundation, fellows and scholars"), "It sends researchers from Hong Kong to study and work abroad, so universities elsewhere are in the list too."),
    ("c", "India Alliance", "india-alliance", "India Alliance", "DBT/Wellcome Trust India Alliance", "India", "₹", "grants", EACH, OA("India Alliance grants in Europe PMC"), "Paid half by Wellcome and half by the Indian government. The National Centre for Biological Sciences counts with the Tata Institute, which it is part of."),
    ("c", "Telethon", "telethon", "Telethon", "Fondazione Telethon", "Italy", "€", "grants", EACH, OA("Fondazione Telethon, projects"), "Rare genetic diseases. About two thirds of the money goes to its own institutes, the National Research Council and hospitals, which are not ranked."),
    ("c", "Iketani", "iketani", "Iketani", "Iketani Science and Technology Foundation (池谷科学技術振興財団)", "Japan", "", "grants", EACH, OA("Iketani Foundation, search of grants"), NOSUM + " Materials science."),
    ("c", "Mochida", "mochida", "Mochida Memorial", "Mochida Memorial Foundation for Medical and Pharmaceutical Research (持田記念医学薬学振興財団)", "Japan", "", "grants", EACH, OA("Mochida Memorial Foundation, lists of recipients"), "Set up with money from the drug maker Mochida. A fifth of the grants are listed without an amount, so only the grants are ranked."),
    ("c", "Naito", "naito", "Naito", "Naito Foundation (内藤記念科学振興財団)", "Japan", "¥", "grants", EACH, OA("Naito Foundation, grants"), "Set up with money from the founder of the drug maker Eisai."),
    ("c", "Sumitomo Foundation", "sumitomo", "Sumitomo Foundation", "Sumitomo Foundation (住友財団)", "Japan", "¥", "grants", EACH, OA("Sumitomo Foundation, lists of grants"), "Endowed by the Sumitomo group. Its grants to other parts of Asia are in the list under Japanese names, and are not ranked."),
    ("c", "Takeda Science Foundation", "takeda-science", "Takeda Science Foundation", "Takeda Science Foundation (武田科学振興財団)", "Japan", "", "grants", EACH, OA("Takeda Science Foundation, search of grants"), NOSUM + " Endowed by the drug maker Takeda. Its grants to schools are in the total but are not ranked."),
    ("c", "Uehara", "uehara", "Uehara Memorial", "Uehara Memorial Foundation (上原記念生命科学財団)", "Japan", "", "grants", EACH, OA("Uehara Memorial Foundation, research reports"), NOSUM + " These are the grants with a published report. Set up with money from the family behind the drug maker Taisho."),
    ("c", "KWF", "kwf", "KWF", "Dutch Cancer Society (KWF Kankerbestrijding)", "Netherlands", "", "grants", EACH, OA("KWF, funded projects"), NOSUM + " University medical centres count with their university. Amsterdam UMC belongs to two universities, and is ranked only when the list says which one."),
    ("c", "DBH organisations", "no-nonprofit", "All non-profits", "Grants and contracts from organisations and foundations, Norway", "Norway", "NOK ", "", "Income from grants and contracts of organisations and foundations, from the yearly accounts of universities and colleges.", DBH, "It covers all work they pay for, not only research. Institutions that have merged are added together."),
    ("c", "SCB nonprofit", "se-nonprofit", "All non-profits", "Research paid by private non-profit organisations, Sweden", "Sweden", "SEK ", "", "What universities spent on research with money from private foundations and other non-profit organisations in Sweden and abroad.", SCB, "The survey is made every other year, so each period adds up the odd years only: multiply by two for a rough total. Foundations that a university manages itself are not in here."),
    ("c", "Wallenberg", "wallenberg", "Wallenberg", "Knut and Alice Wallenberg Foundation (Knut och Alice Wallenbergs Stiftelse)", "Sweden", "", "projects and people", EACH, OA("Knut and Alice Wallenberg Foundation, projects"), "Most are listed without an amount, so only the number is ranked."),
    ("c", "Riksbankens Jubileumsfond", "rj", "Riksbankens Jubileumsfond", "Riksbankens Jubileumsfond, the Swedish foundation for humanities and social sciences", "Sweden", "SEK ", "grants", EACH, OA("Riksbankens Jubileumsfond, grants"), "An independent foundation, endowed in the 1960s by Sweden's central bank."),
    ("c", "Swedish Childhood Cancer Fund", "barncancer", "Childhood Cancer Fund", "Swedish Childhood Cancer Fund (Barncancerfonden)", "Sweden", "SEK ", "grants", EACH, OA("Barncancerfonden, grants"), HOSP.strip()),
    ("c", "REF charities", "uk-charities", "All charities", "Research income from charities, United Kingdom", "United Kingdom", "£", "", "Research income from charities in the UK, the EU and the rest of the world, over seven academic years, 2013/14 to 2019/20.", REF, "Universities reported it for the REF 2021, for the subjects they entered. Wellcome, Cancer Research UK and the others listed here are part of it, so do not add them."),
    ("c", "HERD nonprofit", "us-nonprofit", "All non-profits", "Research paid by non-profit organisations, United States", "United States", "$", "", "What universities spent on research and development with money from foundations, charities and other non-profit organisations, as they report it each fiscal year.", HERD, "The foundations listed here are part of it, so do not add them."),
    us("Alzheimer's Association", "alz", "Alzheimer's Association", "Alzheimer's Association", "", "grants", EACH, "Alzheimer's Association, grants", NOSUM + HOSP + " One grant in fifty names the University of California without a campus, and is left out."),
    us("American Cancer Society", "acs", "American Cancer Society", "American Cancer Society", "$", "grants", EACH, "American Cancer Society, grants", "MD Anderson is listed apart from the other universities of Texas." + HOSP),
    us("American Heart Association", "aha", "American Heart Association", "American Heart Association", "$", "grants", EACH, "American Heart Association, awards", "From 2015." + HOSP),
    us("Beckman Foundation", "beckman", "Beckman", "Arnold and Mabel Beckman Foundation", "", "scientists and scholars", PEOPLE, "Beckman Foundation, awarded scientists", "Students with a Beckman scholarship count as much as young professors."),
    us("Brain & Behavior Research Foundation", "bbrf", "Brain & Behavior", "Brain & Behavior Research Foundation (formerly NARSAD)", "$", "grants", EACH, "Brain & Behavior Research Foundation, grants", "Hospitals where a university only teaches are not ranked, even when the list names both. Grants to the University of Colorado or of Maryland that name no campus count for the one with the medical school."),
    us("BrightFocus", "brightfocus", "BrightFocus", "BrightFocus Foundation", "$", "grants", EACH, "BrightFocus Foundation, grants", "Alzheimer's disease, macular degeneration and glaucoma."),
    us("Helmsley", "helmsley", "Helmsley", "Leona M. and Harry B. Helmsley Charitable Trust", "$", "grants", EACH, "Helmsley Charitable Trust, grants", "Most of its money goes to hospitals and health organisations. Grants for care are in here too, not only research."),
    us("HHMI", "hhmi", "HHMI", "Howard Hughes Medical Institute", "", "scientists", "Scientists with a page on the institute's site, now or in the past, by host and by the year they were appointed.", "HHMI, pages of its scientists", "People, not money. HHMI employs its investigators at their university instead of giving grants. One in six has no year."),
    us("McDonnell Foundation", "mcdonnell", "McDonnell", "James S. McDonnell Foundation", "$", "grants", EACH, "James S. McDonnell Foundation, grants", "Mostly brain and behaviour, and complex systems."),
    us("Michael J. Fox Foundation", "mjff", "Michael J. Fox", "Michael J. Fox Foundation for Parkinson's Research", "", "grants", EACH, "Michael J. Fox Foundation, funded studies", NOSUM + " A good part goes to companies and research institutes."),
    us("Moore Foundation", "moore", "Moore", "Gordon and Betty Moore Foundation", "$", "grants", EACH, "Gordon and Betty Moore Foundation, grants", "Two thirds of its grants go to others, such as nature conservation. A handful of grants above $20 million weigh heavily in the ranking by money."),
    us("Pew", "pew", "Pew", "Pew biomedical scholars and fellows", "", "scholars", PEOPLE, "Pew Charitable Trusts, directory of scholars", "Biomedical scholars only, not the trust's other programmes."),
    us("Sloan Foundation", "sloan", "Sloan", "Alfred P. Sloan Foundation", "$", "grants", EACH, "Alfred P. Sloan Foundation, grants", "Half of its grants go to others, such as academies and societies. The Sloan Research Fellowships are not in this list."),
    us("Templeton", "templeton", "Templeton", "John Templeton Foundation", "$", "grants", EACH, "John Templeton Foundation, grants", "Science, philosophy and religion."),
]
SUMS = {"ClinicalTrials.gov", "HERDC companies", "MEXT companies", "DBH business", "SCB companies", "UDB companies", "REF business", "HERD business", "Open Payments", "HERDC philanthropy", "DBH organisations", "SCB nonprofit", "REF charities", "HERD nonprofit"}
