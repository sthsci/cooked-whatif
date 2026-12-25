"""Sort ORCID employment entries into kinds, by rule: what kind of employer, and what kind of post. Used by build_fields.py.

The employer's kind comes from ROR's own type where the entry carries a ROR id or its name is found in ROR
(ror.py), and otherwise from words in the name. The post comes from the job title. Nothing here looks at papers.
"""
import re
import unicodedata

# ---- employers ---------------------------------------------------------------------------------------------------
# the first rule that matches decides
EMPLOYER = [
    ("institute", r"\bIMDEA\b|\bCNRS\b|\bCSIC\b|\bCSIRO\b|investigaciones cient|nazionale delle ricerche|national research council|commissariat [aà] l|atomic energy|recherche scientifique|\bCONICET\b|\bINAF\b|\bimec\b|nanoGUNE|\bREQUIMTE\b|\bINESC\b|\bIPATIMUP\b|\bAMOLF\b|\bESRF\b|"
                  r"\bICREA\b|instituci[oó] catalana de recerca|complexity science hub|\bHEPHY\b|\bteagasc\b|\bKALRO\b|\bCIBER\b|\bUMR ?\d|\bRISE\b|euro-bioimaging|osservatori|bell labs|helmholtz|max[- ]planck|fraunhofer|max perutz|"
                  r"foundation center for|academy of sciences?\b|joint research cent|technology facilities council|council (for|of) scientific|agency for science, technology"),
    ("school", r"school system|agrupamento de escolas|\b(high|secondary|primary|grammar|middle|elementary|upper|preparatory|public|girls'?|boys'?|community|international) school\b|\bsixth form\b|"
               r"\blyc[ée]e\b|\bliceo\b|\bgymnasium\b|\bgimnazij|school district|public schools|\bcol[eé]gio\b|\bescuela secundaria\b|\binstituto de educaci[oó]n secundaria\b|\bIES\b"),
    ("university", r"niversi|univeristy|\begyetem|\bUPMC\b|\bKU Leuven\b|\bUCSD\b|\bUNC\b|vidyapith|\bVIT\b|unicesumar|\bUFMS\b|\bISEN\b|\bNOVA (IMS|school)\b|univ\b|\bunivers|universidad|universit|\buniwersytet|college|\bcoll[eè]ge\b|\b[eé]cole\b|polyt[eé]ch|politec|polytechn|politech|"
                   r"institute? of tech|institute of science and tech|\bhochschule\b|h[øo]gskol|h[öo]gskol|\bETH\b|\bEPFL\b|\bMIT\b|\bUCLA\b|\bIIT\b|\bNIT\b|\bKAIST\b|"
                   r"indian institute of|\bfaculdade\b|\bfacultad\b|\bacademy of music\b|business school|graduate school|medical school|school of|instituto tecnol[oó]gico|"
                   r"institut teknologi|instituto superior|instituto federal|instituto polit|escuela|\bSUNY\b|\bCUNY\b|\brutgers\b|\bcaltech\b|virginia tech|georgia tech|paristech|\bHEC\b|\bHES[- ]SO\b|vishwavidyal|vidyapeeth|vysok[aá] [sš]kola|\bvyso|"
                   r"\bTU (berlin|dresden|delft|wien|graz|m[uü]nchen|dortmund|eindhoven|darmstadt)|[uü]niversitesi|sveu[cč]ili[sš]te|\btecnol[oó]gico de monterrey|\bINSA\b|supa[eé]ro|centralesup|kolegija|ensino superior|\bfaculties\b|\bfaculty of\b|\bNITK\b|\bTU Dublin\b|\bRCSI\b|\bUNSW\b|\bUSNA\b|zewail city|unidistance|大学|대학교|\bescola\b"),
    ("health", r"hospital|clinic\b|clinique|cl[ií]nica|klinik|\bNHS\b|medical cent(er|re)|health (trust|board|service)|sjukhus|krankenhaus|\bcharit[eé]\b|ospedale"),
    ("company", r"\blabs\.?\s*(\(|/|$)|life sciences$|\blda\.?$|\bseguros\b|\b(abb|gilead|centocor|eurofins|vodafone|aviva|credit suisse|bertelsmann|abengoa|veolia|smithkline|charles river|alcon)\b|"
                r"\b(inc|ltd|llc|llp|gmbh|corp|corporation|co|plc|limited|pvt|ag|kk|oy|ab|bv|b\.v|s\.?a\.?s?|s\.?r\.?l|s\.?p\.?a|s\.l)\b\.?\s*(\(|$|,)|\b(gmbh|incorporated|"
                r"software|consulting|consultants|consultancy|solutions|bank|banque|banco|capital|insurance|ventures|holdings|pharma(ceuticals?)?|therapeutics|biotech|"
                r"biosciences|diagnostics|semiconductors?|motors|airlines|analytics|studios?|start-?up|self[ -]employed|freelance)\b|"
                r"\b(google|microsoft|ibm|amazon|facebook|meta platforms|apple|intel|nvidia|samsung|huawei|alibaba|tencent|baidu|siemens|bosch|novartis|roche|genentech|pfizer|merck|"
                r"astrazeneca|glaxosmithkline|gsk|sanofi|bayer|illumina|thermo fisher|amgen|novo nordisk|eli lilly|boehringer|johnson & johnson|abbvie|takeda|deepmind|openai|yahoo|"
                r"linkedin|twitter|uber|oracle|sap|cisco|nokia|ericsson|qualcomm|asml|philips|hitachi|toshiba|ntt|nec|sony|fujitsu|panasonic|toyota|airbus|boeing|thales|"
                r"schlumberger|shell|bp|exxonmobil|accenture|deloitte|mckinsey|kpmg|pwc|goldman sachs|morgan stanley|jpmorgan|deutsche bank|barclays|hsbc|bnp paribas|bloomberg|elsevier|"
                r"schneider electric|wipro|infosys|tata consultancy|genpact|shopify|springer nature|wiley|adobe|salesforce|netflix|spotify|zeiss|lockheed|raytheon|northrop|general electric|ge healthcare|ge global|dow|basf|dupont|3m|wolfram|mathworks)\b"),
    ("government", r"\bminist|\bgovernment|\bbureau\b|\bfederal (agency|office|reserve|ministry)|\bagency\b|\bagence\b|\bagencia\b|\boffice\b|\barmy\b|\bnavy\b|\bair force\b|"
                   r"department of (defen|energy|health|agri|educ|commerce|the)|\bstatistics (canada|netherlands|norway|sweden)|census|\bcouncil\b|\bcommission\b|\bcity of\b|"
                   r"met office|world bank|united nations|\bWHO\b|patent|public health england|centers for disease|food and drug|\bparliament"),
    ("institute", r"institut|istitut|instytut|\binst\b|nikhef|sincrotrone|laborat[oó]r|laboratoire|\bcent(re|er)\b|\bcentro\b|\bzentrum\b|laborator|\blabs?\b|observator|academ|\bakadem|\bCERN\b|\bCNRS\b|\bCEA\b|\bINFN\b|\bCNR\b|\bCSIC\b|\bCSIR\b|\bDESY\b|"
                  r"\bINRIA\b|\bINSERM\b|\bINRAE?\b|\bRIKEN\b|\bJAXA\b|\bNASA\b|\bNIST\b|\bNIH\b|national institutes|\bEMBL\b|synchrotron|facility|max[- ]planck|fraunhofer|helmholtz|leibniz|"
                  r"forschung|research|foundation|fundaci|\bSRON\b|\bTNO\b|\bVTT\b|\bPSI\b|\bITER\b|museu|society"),
    # weaker words for a company, only where nothing above applies
    ("company", r"technologies|robotics|telecom|\bsystems\b|bioscience\b|\bbio$|\bproducts?\b|optics$|imaging$|sofware|own firm|\bfusion$|\benerg(y|ies)$|innovat|\bnetworks?$|\bgames?\b|\bmedia\b|\bpharma"),
]
EMPLOYER = [(k, re.compile(r, re.I)) for k, r in EMPLOYER]
INSTITUTE = re.compile("|".join(r.pattern for k, r in EMPLOYER if k == "institute"), re.I)
ROR_KIND = {"company": "company", "government": "government", "healthcare": "health", "facility": "institute"}


# the registry names a company's national branch "Nokia (Germany)"; universities and institutes are caught by the rules before
BRANCH = re.compile(r"\((United States|United Kingdom|Germany|France|Italy|Spain|Netherlands|Switzerland|Sweden|Norway|Denmark|Finland|Belgium|Austria|Ireland|Portugal|Poland|"
                    r"Israel|India|China|Japan|South Korea|Singapore|Taiwan|Canada|Australia|Brazil|Mexico|Russia|Turkey|Czechia|Hungary|Greece)\)$", re.I)


def employer(name, ror_types=None):
    """university | institute | health | company | government | school | other | None (no rule applies)."""
    n = name or ""
    if ror_types:
        t = set(ror_types) - {"funder"}
        if "company" in t:
            return "company"
        if "education" in t:   # ROR calls some schools education too
            return "school" if dict(EMPLOYER)["school"].search(n) and not re.search(r"universi|college", n, re.I) else "university"
        for k in ("healthcare", "facility", "government"):
            if k in t:
                # government research bodies (CNRS, INFN, national laboratories) do research as institutes do
                return "institute" if k == "government" and INSTITUTE.search(n) else ROR_KIND[k]
        if t:
            return "institute" if INSTITUTE.search(n) else "other"
    for k, r in EMPLOYER:
        if k == "government" and BRANCH.search(n):
            return "company"
        if r.search(n):
            return k
    return None


# ---- posts ---------------------------------------------------------------------------------------------------------
STUDENT = re.compile(r"ph\.?\s?d\.? *(research )?(student|candidate|researcher|fellow|scholar|position)|^ph\.?\s?d\.?$|doctoral (student|candidate|researcher|fellow|research fellow)|doktorand|doctorante?\b|dottorand|"
                     r"doutorand|ph\.?d\.?[- ]candidate|\bm\.?sc\.? (candidate|student)|^trainee$|graduate (student|research|teaching|assistant|fellow)|\bstudent\b|\bintern(ship)?\b|stagiaire|\bmaster\b|undergraduate|predoctoral|pre-doc|bolsista|becari[oa]|"
                     r"research (scholar|student)|junior research fellow|\bJRF\b|\bSRF\b", re.I)
SECOND = re.compile(r"visit|invited|partial time|adjunct|honorary|emerit|courtesy|\bguest|affiliat|associate member|external|part[- ]time|sessional|reviewer|referee|editor|\bmember of the|board|"
                    r"sabbatical|volunteer|advisory|chair of the .*committee|secondment|consultant to|convidad|invitad", re.I)
POSTDOC = re.compile(r"post[\s\-]*doc|\bPDRA\b|\bPDF\b|p[oó]s[\s\-]*dou?t|posdoc|postdok|post graduate research|marie (sk[lł]odowska[\s\-])?curie|humboldt|(?<!senior )(?<!principal )research fellow|"
                     r"(?<!senior )research associate(?! prof)|wissenschaftliche[rn]? (mitarbeiter|assistent)|assegnist|chercheur post|\bATER\b|\battach[ée]e? temporaire|"
                     r"(early career|jsps|newton|feodor|humboldt|juan de la cierva|temporary) (research )?(fellow|researcher|lecturer)|^fellow$|juan de la cierva|bolseir[oa]|junior researcher|(cern|nsf|nih|dfg|erc|embo|hfsp|nserc|fapesp|inspire) fellow|"
                     r"visiting assistant professor|assistant in research|博士后|特任研究員|박사후", re.I)
LEAD = re.compile(r"\bprof\b|\bprof\.|profess|pro[fv]esor|professeur|docente|docen[tc]|\bdozent|do[cç]ent|dosen\b|教授|講師|讲师|准教授|교수|\blecturer\b|\breader\b|lektor|adjunkt|adiunkt|"
                  r"\blektorat|förste|ma[iî]tre de conf|\bMCF\b|charg[ée]e? de recherche|directeur de recherche|directrice de recherche|\bCNRS researcher|ricercat|universit[aä]tsassistent|"
                  r"(research )?group leader|team leader|junior group|lab(oratory)? (head|leader|director)|head of (the )?(lab|group|research|department|division|section|unit)|"
                  r"principal investigator|principle investigator|\bpi\b|\bp\.i\.|\binvestigador (principal|titular|adjunto|asociado)|"
                  r"cient[ií]fico titular|ram[oó]n y cajal|\bfaculty\b|tenure|\brector\b|\bdean\b|\bprovost\b|\bchair\b|department head|independent (research )?(fellow|group)|"
                  r"royal society (university )?research fellow|ernest rutherford fellow|ambizione|advanced fellow|öğretim üyesi|ma[iî]tre assistant|ayudante doctor|enseignante?[- ]chercheu|cnrs research director|\bRTD-?[ab]\b|\bPDI\b|personal docente|^\W*team[- ]leader|head of (the |our )?[\w&,\- ]{1,60}\b(lab|laboratory|group)\b", re.I)
ASSISTANT = re.compile(r"^\W*(graduate |senior |scientific )?(teaching|research)( and teaching)? assistant\b(?!\W*prof)", re.I)
NOT_LEAD = re.compile(r"assistant to|assistant lecturer|graduate|clinical lecturer|teaching (assistant|fellow)|trainee|lecturer assistant|instructor of record|school teacher|project leader", re.I)


def post(role):
    """student | assistant (research or teaching assistant) | second (visiting, honorary, adjunct ...) | postdoc | lead (faculty or group leader) | other | None (no title)."""
    t = unicodedata.normalize("NFKC", role or "").strip()
    if not t:
        return None
    if re.search(r"visiting assistant professor", t, re.I):   # a fixed-term teaching post in the United States
        return "postdoc"
    if re.search(r"visiting", t, re.I) and not re.search(r"post[\s\-]*doc", t, re.I):
        return "second"
    if re.search(r"ph\.?d\.?[- ]candidate", t, re.I):
        return "student"
    if POSTDOC.search(t) and not re.search(r"supervisor|assistant professor(?!.*visit)|associate professor", t, re.I):
        return "postdoc" if not re.search(r"honorary", t, re.I) else "second"
    if STUDENT.search(t) and not re.search(r"profess|lecturer", t, re.I):
        return "student"
    if ASSISTANT.search(t):
        return "assistant"
    if SECOND.search(t):
        return "second"
    if LEAD.search(t) and not NOT_LEAD.search(t):
        return "lead"
    if re.search(r"\bfellow(ship)?\b", t, re.I) and not re.search(r"senior|principal|teaching|distinguished|technical", t, re.I):
        return "postdoc"   # named fellowships
    return "other"


# ---- what the work outside universities and institutes is -------------------------------------------------------------
WORK = [
    ("teaching", r"teach|lehrer|professeur|profesor|instructor|tutor|school|education|enseignant|maestr"),
    ("finance", r"quant(?!um)|trader|trading|actuar|risk|financ|invest(?!igat)|portfolio|equity|credit|banker|asset|hedge|pricing"),
    ("software", r"software|developer|programmer|data (scien|engineer|analy|architect)|machine learning|\bml\b|\bai\b|artificial|devops|web|full[- ]?stack|backend|algorithm|computer|"
                 r"\bit\b|information|cloud|cyber|security|applied scientist|\bsde\b|member of technical staff|\bmts\b|system(s)? (engineer|analyst|architect|admin)|solution|statistic|analytics|bioinformatic"),
    ("manage", r"\bceo\b|\bcto\b|\bcso\b|\bcoo\b|chief|founder|president|director|head|manager|\bvp\b|partner|owner|lead(er)?\b|management|entrepreneur|supervisor|coordinator"),
    ("research", r"scien|research|investigat|forsch|chercheur|r&d|r ?& ?d|fellow|postdoc|physicist|mathematician|biologist|chemist|immunolog|pharmacolog|toxicolog"),
    ("engineer", r"engineer|ingenieur|ingénieur|ingenier|engenheir|ingegner|technolog|technician|design|architect|hardware|process|test|specialist"),
    ("advice", r"consult|advis|analyst|policy|officer|patent|attorney|examiner|regulat|medical writer|writer|editor|communicat|market|sales|application|affairs|clinical|expert"),
]
WORK = [(k, re.compile(r, re.I)) for k, r in WORK]


def work(role):
    t = (role or "").strip()
    if not t:
        return "untitled"
    for k, r in WORK:
        if r.search(t):
            return k
    return "rest"


def commercial(role):
    """Titles that point to a company when nothing is known about the employer."""
    return work(role) in ("software", "finance", "manage", "engineer") or bool(re.search(r"consult", role or "", re.I))


def norm(s):
    s = unicodedata.normalize("NFKD", s or "").encode("ascii", "ignore").decode().lower()
    return " ".join(w for w in re.sub(r"[^a-z0-9 ]", " ", s).split() if w not in {"the", "of", "and", "at", "in", "de", "la", "di", "du", "des", "der", "fur", "und", "for"})
