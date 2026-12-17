#!/usr/bin/env python3
"""Annual domestic bachelor's tuition for the Middle East universities (REGION = me).

Run:  TUITION_WORK=DIR python3 -I world/scripts/tuition_me.py [--fetch]

DIR holds input_me.csv (id, name, short, country, where, sector, ror of the Middle East universities in world.csv)
and gets the raw download in DIR/raw_me/.

--fetch downloads the 2026 YKS preference-guide snapshot from the YÖK Atlas public API (one request) into the
raw directory; without it the cached snapshot is used.  All other figures are typed in below from
sources opened during the task (URL kept per row).  Writes world/data/sources/tuition/me.csv.
"""
import csv
import json
import os
import re
import statistics
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SCRATCH = os.environ.get('TUITION_WORK', '.')  # a working directory holding input_me.csv and raw_me/
INPUT = os.path.join(SCRATCH, 'input_me.csv')
RAW = os.path.join(SCRATCH, 'raw_me')
YOK_JSON = os.path.join(RAW, 'yokatlas', 'search_2026.json')
OUT = os.path.join(REPO, 'world', 'data', 'sources', 'tuition', 'me.csv')
UA = 'cooked-whatif-site/1.0'
YOK_API = 'https://yokatlas.yok.gov.tr/api/tercih-kilavuz/search'

COLS = ['id', 'tuition_local', 'currency', 'year', 'basis', 'sector', 'source', 'source_url', 'note']


def fetch_yokatlas():
    os.makedirs(os.path.dirname(YOK_JSON), exist_ok=True)
    body = json.dumps({"puanTuru": None, "universiteId": [], "birimGrupId": [], "ilKodu": [], "birimTuruId": None,
                       "universiteTuru": None, "bursOraniId": None, "ogrenimTuruId": None, "kilavuzKodu": None,
                       "minBasariSirasi": None, "maxBasariSirasi": None}).encode()
    req = urllib.request.Request(YOK_API, data=body, method='POST',
                                 headers={'User-Agent': UA, 'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
    with open(YOK_JSON, 'wb') as f:
        f.write(data)


# ---------------------------------------------------------------- Turkey, foundation universities (YÖK Atlas 2026)
# input id -> substring of the YÖK Atlas university name (universiteTuru == 'VAKIF')
TR_FOUNDATION = {
    'me:TR-01rp2a061': 'ACIBADEM', 'me:TR-04pd3v454': 'ATILIM ÜNİVERSİTESİ', 'me:TR-00yze4d93': 'BAHÇEŞEHİR',
    'me:TR-02v9bqx10': 'BAŞKENT ÜNİVERSİTESİ', 'me:TR-04z60tq39': 'BEZM-İ ÂLEM', 'me:TR-02vh8a032': 'BİLKENT',
    'me:TR-056wqre19': 'ÇANKAYA ÜNİVERSİTESİ', 'me:TR-00qsyw664': 'İSTANBUL AYDIN', 'me:TR-02v3kkq53': 'İSTANBUL TİCARET',
    'me:TR-0188hvh39': 'İSTANBUL GELİŞİM', 'me:TR-037jwzz50': 'İSTANBUL MEDİPOL', 'me:TR-03081nz23': 'İSTİNYE',
    'me:TR-04hjr4202': 'İZMİR EKONOMİ', 'me:TR-00jzwgz36': 'KOÇ ÜNİVERSİTESİ', 'me:TR-004dg2369': 'MALTEPE ÜNİVERSİTESİ',
    'me:TR-04tah3159': 'NİŞANTAŞI', 'me:TR-049asqa32': 'SABANCI', 'me:TR-02dzjmc73': 'ÜSKÜDAR',
    'me:TR-025mx2575': 'YEDİTEPE',
}
SUFFIX = re.compile(r'\s*\((Burslu|Ücretli|%\d+ İndirimli)\)\s*$')


def foundation_fees():
    """Median annual list fee over a university's distinct bachelor's programmes in the 2026 YKS guide."""
    rows = json.load(open(YOK_JSON, encoding='utf-8'))['content']
    out = {}
    for uid, key in TR_FOUNDATION.items():
        progs = {}
        names = set()
        for x in rows:
            if x.get('universiteTuru') != 'VAKIF' or x.get('birimTuruAdi') != 'LISANS':
                continue
            if key not in x.get('universiteAdi', ''):
                continue
            if x.get('ogrenimTuruAdi') != 'Örgün Öğretim' or not x.get('ucret'):
                continue
            names.add(x['universiteAdi'])
            base = SUFFIX.sub('', x.get('birimAdi', ''))
            progs[(x.get('fymkId'), base)] = x['ucret']   # same list price across Burslu/Ücretli/İndirimli lines
        if len(names) != 1:
            raise SystemExit('ambiguous/missing YÖK Atlas match for %s: %s' % (uid, names))
        fees = sorted(progs.values())
        out[uid] = (statistics.median(fees), len(fees), fees[0], fees[-1], names.pop())
    return out


# ---------------------------------------------------------------- rules and sources
SBB_TR = ('SBB 2026-27 Usul ve Esaslar (Presidential Decision 11625)',
          'https://www.sbb.gov.tr/wp-content/uploads/2026/08/Ogrenci-Katki-Paylarinin-Devletce-Karsilanmasina-Iliskin-Uygulama-Usul-ve-Esaslari-2026.pdf')
PEER = 'https://education-profiles.org/northern-africa-and-western-asia/%s/~financing-for-equity-in-higher-education'
PEER_IR = 'https://education-profiles.org/central-and-southern-asia/iran-islamic-republic-of/~financing-for-equity-in-higher-education'

# (country, sector) -> default row for public institutions covered by a national rule
RULES = {
    ('Turkey', 'public'): dict(
        tuition_local=0, currency='TRY', year='2026/27', basis='regulated', source=SBB_TR[0], source_url=SBB_TR[1],
        note='State pays the katki payi of first-education (daytime) students within normal duration (Law 2547 '
             'art. 46); evening (ikinci ogretim) programmes, over-duration and international students pay'),
    ('Iraq', 'public'): dict(
        tuition_local=0, currency='IQD', year='2025/26', basis='regulated', source='UNESCO GEM PEER profile (Iraq)',
        source_url=PEER % 'iraq',
        note='Constitution art. 34 and National Education Strategy 2022-2031: public universities free for Iraqi '
             'citizens in regular daytime programmes; evening programmes charge fees'),
    ('Saudi Arabia', 'public'): dict(
        tuition_local=0, currency='SAR', year='2025/26', basis='regulated',
        source='UNESCO GEM PEER profile (Saudi Arabia)', source_url=PEER % 'saudi-arabia',
        note='Public universities provide undergraduate programmes free of charge to Saudi citizens; students also '
             'receive a monthly allowance (SAR 850-1,000)'),
    ('Egypt', 'public'): dict(
        tuition_local=0, currency='EGP', year='2025/26', basis='regulated', source='UNESCO GEM PEER profile (Egypt)',
        source_url=PEER % 'egypt',
        note='Constitution (2014) arts. 19 and 21: free education in state universities; small administrative fees '
             'not included; regulated fee-charging tracks (e.g. foreign-language programmes) not counted'),
    ('Iran', 'public'): dict(
        tuition_local=0, currency='IRR', year='2026/27', basis='regulated',
        source='Sanjesh 1405 national exam guide, as reported by Mehr News', source_url='https://mehrnews.com/news/6967873/',
        note='Daytime (rooz-aneh) courses at state universities are listed as free courses (with a service '
             'obligation; Constitution art. 30); evening (nobat-e dovom), pardis and virtual courses charge fees'),
    ('Israel', 'public'): dict(
        tuition_local=12203, currency='ILS', year='2026/27', basis='regulated',
        source='Council for Higher Education base tuition (Bar-Ilan tuition page)',
        source_url='https://www.biu.ac.il/en/registration-and-admission/tuition/undergraduate-tuition',
        note='National undergraduate base tuition set by the CHE, CPI-linked; university-specific compulsory '
             'ancillary fees not included (Bar-Ilan 2026/27: welfare 359 + security 730 + union 10 = 1,099 ILS)'),
    ('Yemen', 'public'): dict(
        tuition_local=0, currency='YER', year='2025/26', basis='regulated', source='UNESCO GEM PEER profile (Yemen)',
        source_url=PEER % 'yemen',
        note='National Education Law 1992 art. 8: public tertiary education free of cost; parallel/fee-paying '
             'tracks not counted'),
}

JO_PUBLIC_NOTE = ('Public but not tuition-free: per-credit fees for the regular (Jordanian) programme are set by '
                  'each university\'s board of trustees (UNESCO PEER Jordan); fee table not retrieved; left blank. '
                  'For scale, Al al-Bayt University charges JD 20-50 per credit')

# institution-specific rows (override the rules)
INST = {
    'me:KW-021e5j056': dict(  # Kuwait University
        tuition_local=0, currency='KWD', year='2025/26', basis='regulated', source='UNESCO GEM PEER profile (Kuwait)',
        source_url=PEER % 'kuwait',
        note='Undergraduate study at the public university is tuition-free for Kuwaiti nationals (national policy, '
             'Constitution art. 40 explanatory note; not enshrined in law)'),
    'me:AE-01km6p862': dict(  # UAE University
        tuition_local=0, currency='AED', year='2025/26', basis='regulated',
        source='UNESCO GEM PEER profile (UAE)', source_url=PEER % 'united-arab-emirates',
        note='UAE citizens attend federal public higher education institutions (incl. UAEU) free of charge'),
    'me:JO-028jh2126': dict(  # Al al-Bayt University
        tuition_local=25 * 33 + 2 * 40, currency='JOD', year='2026/27', basis='institution',
        source='Al al-Bayt University credit-hour fee page',
        source_url='https://aabu.edu.jo/EN/Departments/finance/Pages/hourfeesforundergraduate.aspx',
        note='Regular (Jordanian) programme: median per-credit fee across 43 majors (JD 25; range 20-50) x 33 '
             'credits (132-credit degree / 4 years) + service fee JD 40 per semester x 2; one-time admission fee '
             'JD 140 excluded; page undated, current at access (Dec 2026)'),
    # Islamic Azad University (non-governmental): figures announced by IAU's deputy for resources, Mehr News 2025
    'me:IR-03187yj51': dict(  # Science and Research Branch
        tuition_local=2 * 122000000, currency='IRR', year='2025/26', basis='institution',
        source='Islamic Azad University deputy, as reported by Mehr News',
        source_url='https://www.mehrnews.com/news/6579019/',
        note='Bachelor\'s Law at the Science and Research unit: 12.2 million toman (122,000,000 rial) per semester '
             'for 19 theory + 1 practical credits, x 2 semesters; fees vary by field'),
    'me:EG-0176yqn58': dict(  # American University in Cairo
        tuition_local=700 * 12 * 2 + 246, currency='USD', year='2026/27', basis='institution',
        source='AUC tuition page and 2026-27 cost of attendance',
        source_url='https://www.aucegypt.edu/admissions/tuition-and-financial-assistance',
        note='Egyptian undergraduate rate USD 700 per credit x 12 credits per semester x 2 (full-time load from '
             'https://www.aucegypt.edu/students/consumer-information/cost-attendance, which budgets USD 16,800 '
             'tuition + USD 246 fees for 2026-27); AUC prices in USD, Egyptians may pay in EGP at the bank rate'),
    'me:EG-0066fxv63': dict(  # British University in Egypt
        tuition_local=230000, currency='EGP', year='2026/27', basis='institution',
        source='BUE tuition fees for Egyptian students', source_url='https://www.bue.edu.eg/tuition-fees-for-egyptian-students',
        note='Median annual fee over 18 programmes at the base (C-grade, no scholarship) level (range EGP 85,000 '
             'nursing to 350,000 dentistry); one-off first-year insurance fees excluded'),
    'me:EG-03s8c2x09': dict(  # Future University in Egypt
        tuition_local=115000, currency='EGP', year='2026/27', basis='institution',
        source='FUE undergraduate tuition fees 2026/2027',
        source_url='https://www.fue.edu.eg/admissions/undergraduate_applicants/tuition_fees',
        note='Median annual fee over 7 programmes (EGP 100,000-230,000). FUE ALSO charges Egyptians USD 1,800 per '
             'year on top of the EGP fee; not included here (different currency): add after conversion'),
    'me:LB-04pznsd21': dict(  # American University of Beirut
        tuition_local=924 * 30 + 2 * 218 + 37, currency='USD', year='2026/27', basis='institution',
        source='AUB Comptroller, Tuition and Fees 2026-2027',
        source_url='https://www.aub.edu.lb/comptroller/Documents/Students/Tuition%20Fees.pdf',
        note='Median undergraduate per-credit rate over 9 faculty lines (USD 924; 732-1,044) x 30 credits (15 '
             'charged per semester max) + technology fee 218 per semester x 2 + social activity fee 37; health '
             'insurance and LBP NSSF fee excluded; one rate for all nationalities'),
    'me:LB-00hqkan37': dict(  # Lebanese American University
        tuition_local=10815 * 2, currency='USD', year='2026/27', basis='institution',
        source='LAU tuition for 2026-2027', source_url='https://www.lau.edu.lb/fees/2026-2027/',
        note='Median flat per-term undergraduate tuition over 35 programmes (USD 10,815; 8,295-12,590) x 2 terms; '
             'other compulsory fees not listed on the page; no nationality difference stated'),
    'me:LB-02jya5567': dict(  # Beirut Arab University
        tuition_local=2675 * 2 + 200 * 2, currency='USD', year='2026/27', basis='institution',
        source='BAU undergraduate tuition fees (new students 2026-2027)',
        source_url='https://www.bau.edu.lb/Undergraduate/Tuition-Fees',
        note='Median "average tuition per semester" over 15 programmes (USD 2,675) x 2 + services fee USD 200 per '
             'semester x 2. BAU ALSO charges a Lebanese-pound part (median about LBP 128,963,000 per semester, '
             'about LBP 258 million a year) not included here (different currency): add after conversion'),
    'me:LB-05x6qnc69': dict(note='Public university charging only registration/exam fees (UNESCO PEER Lebanon); the '
                                 'only official fee page found dates from 2020 (LBP 195,000-245,000, pre-crisis '
                                 'values); left blank'),
    'me:LB-044fxjq88': dict(note='Private; official 2026-27 tariff not retrievable (guide PDF returned 404); left '
                                 'blank'),
    'me:QA-00yhnba62': dict(  # Qatar University
        tuition_local=0, currency='QAR', year='2026/27', basis='institution', source='Qatar University tuition fees page',
        source_url='https://www.qu.edu.qa/sites/en_US/students/registration/student-class-registration/tuition-fees',
        note='"Qatari and tuition-exempted students are relieved from the Foundation Program and Undergraduate '
             'tuition fees" (charged only for credits beyond the graduation limit); non-Qatari rate QAR 1,200-1,600 '
             'per credit'),
    'me:OM-04wq8zb47': dict(  # Sultan Qaboos University
        tuition_local=0, currency='OMR', year='2025/26', basis='institution',
        source='FIBAA accreditation decision hosted by SQU',
        source_url='https://www.squ.edu.om/Portals/21/DNNGalleryPro/uploads/2025/12/17/Fibaa.pdf',
        note='"Education at SQU is free for all Omani citizens, SQU is completely state financed" (HEAC admission); '
             'the separate fee-paying Afaaq admission route is not counted'),
    'me:BH-0317ekv86': dict(  # University of Bahrain
        tuition_local=8 * 15 * 2, currency='BHD', year='2025/26', basis='institution',
        source='University of Bahrain studying fees page',
        source_url='https://www.uob.edu.bh/study/undergraduate-programs/studying-fees2025/',
        note='Bahraini students BD 8 per credit hour in the first eight semesters x 15 credits per semester (the '
             'page\'s five-course example) x 2; higher rates after the supported period; non-Bahrainis BD 80'),
    'me:AE-001g2fj96': dict(  # American University of Sharjah
        tuition_local=110876 + 2 * 443, currency='AED', year='2026/27', basis='institution',
        source='AUS undergraduate tuition and fees',
        source_url='https://www.aus.edu/admissions/bachelors-degrees/undergraduate-tuition-and-fees',
        note='Flat full-time fee AED 55,438 per semester (12-16 credits, all majors) x 2 + student activities fee '
             'AED 422 + 5% VAT per semester x 2; per-course lab/technology fees excluded'),
    'me:AE-05hffr360': dict(  # Khalifa University
        tuition_local=2500 * 32.5, currency='AED', year='2026/27', basis='institution',
        source='Khalifa University undergraduate tuition fees page',
        source_url='https://www.ku.ac.ae/admissions/undergraduate-admissions/tuition-fees',
        note='Sticker price: AED 2,500 per credit x 32.5 credits (130-credit degree / 4 years). UAE nationals are '
             'widely reported to receive full-tuition scholarships (not stated on the fee page), so most domestic '
             'students may pay nothing'),
    'me:AE-01r3kjq03': dict(  # Abu Dhabi University
        tuition_local=1800 * 30 + 2 * 350, currency='AED', year='2026/27', basis='institution',
        source='ADU undergraduate tuition and fee rates',
        source_url='https://cdn.adu.ac.ae/images-container/docs/default-source/admissions-financials/all-tuition-fees-english.pdf',
        note='Abu Dhabi campus: median college per-credit rate (Business, AED 1,800; range 1,620-2,085) x 30 credits '
             '+ student service fee AED 350 per term x 2; one-time registration fee AED 2,850 and 5% VAT excluded; '
             'Al Ain campus is cheaper'),
    'me:AE-01j1rma10': dict(  # Ajman University
        tuition_local=1531 * 30, currency='AED', year='2026/27', basis='institution',
        source='Ajman University undergraduate catalog 2026-2027',
        source_url='https://www.ajman.ac.ae/upload/docs/Undergraduate_Student_Catalog_2026-2027.pdf',
        note='Median per-credit rate over 11 listed bachelor\'s programmes (AED 1,531; 1,320-2,668) x 30 credits; '
             'other applicable fees not included'),
    'me:AE-023abrt21': dict(  # Al Ain University
        tuition_local=1400 * 30, currency='AED', year='2025/26', basis='institution',
        source='Al Ain University financial information',
        source_url='https://aau.ac.ae/en/admission/financial-info/financial-information',
        note='Al Ain campus bachelor\'s rates AED 1,200-1,700 per credit; mid-range rate (Law, AED 1,400) x 30 '
             'credits; GPA-based 50% discounts are common'),
    'me:AE-00engpz63': dict(  # University of Sharjah
        tuition_local=63740, currency='AED', year='2026/27', basis='institution',
        source='University of Sharjah undergraduate tuition schedule',
        source_url='https://www.sharjah.ac.ae/-/media/project/uos/sites/uos/admission/tuition-fees/ug--after-w-ch.pdf',
        note='Median annual fee over 31 programme fee lines (AED 47,300-97,820; medicine/dentistry not included) in '
             'the schedule for students admitted from 2022/23 onwards (current on the admissions site); no separate '
             'rate for UAE nationals shown'),
    'me:KW-02gqgne03': dict(  # American University of the Middle East
        tuition_local=250 * 30 + 2 * 110, currency='KWD', year='2026/27', basis='institution',
        source='AUM undergraduate tuition fees page',
        source_url='https://www.aum.edu.kw/english/admission/undergraduate-admission/tuition-fees',
        note='Median per-credit rate over 14 bachelor\'s programmes (7 business/IT at KWD 240, 7 engineering at 260 '
             '-> 250) x 30 credits + digital library/internet/activity fee KWD 110 per semester x 2; page undated, '
             'current at access (Dec 2026)'),
    'me:OM-01pxe3r04': dict(  # University of Nizwa
        tuition_local=88 * 30, currency='OMR', year='2026/27', basis='institution',
        source='University of Nizwa programme pages',
        source_url='https://www.unizwa.edu.om/lange.php?page=%2Fprogram_details.php%3Fcomingfrom%3D1079',
        note='Bachelor\'s rates OMR 83-125 per credit (business 83, arts/education 84, sciences 88, engineering and '
             'most health 107); mid-range rate 88 x 30 credits (15 per semester); foundation year (OMR 2,240) '
             'excluded; pages undated'),
    'me:SA-05tcr1n44': dict(  # University of Business and Technology
        tuition_local=1600 * 30 + 2 * 500, currency='SAR', year='2026/27', basis='institution',
        source='UBT type of fees per semester', source_url='https://www.ubt.edu.sa/files/fees/english.pdf',
        note='Business/Law rate SAR 1,600 per credit (advertising 1,700; later engineering courses 2,300) x 30 '
             'credits + semester registration SAR 500 x 2; one-time admission fee excluded; undated fee sheet'),
    'me:QA-03eyq4y97': dict(note='Qatar Foundation university offering mainly graduate programmes; no undergraduate '
                                 'fee found; left blank'),
    'me:SY-03m098d13': dict(note='Regular (non-parallel) students pay only registration fees (UNESCO PEER Syria); '
                                 'current amount not found; left blank'),
    # remaining fee-charging institutions without a retrieved figure
    'me:EG-05y06tg49': dict(note='Private; official fee table not retrieved; left blank'),
    'me:EG-02pyw9g57': dict(note='Private higher institute; official fee table not retrieved; left blank'),
    'me:EG-0004vyj87': dict(note='Arab League institution outside the state university system (treated as '
                                 'private); fees not retrieved; left blank'),
    'me:YE-05bj7sh33': dict(note='Private; official fee table not retrieved; left blank'),
    'me:PS-0046mja08': dict(note='Public (non-governmental) university charging per-credit fees (no tuition-free '
                                 'rule, UNESCO PEER Palestine); fee table not retrieved; left blank'),
    'me:JO-04a5b0p13': dict(note='Private; per-credit fees not retrieved; left blank'),
    'me:JO-01ah6nb52': dict(note='Private; per-credit fees not retrieved; left blank'),
    'me:JO-00qedmt22': dict(note=JO_PUBLIC_NOTE),
    'me:JO-03y8mtb59': dict(note=JO_PUBLIC_NOTE),
    'me:JO-008g9ns82': dict(note=JO_PUBLIC_NOTE),
    'me:JO-04a1r5z94': dict(note=JO_PUBLIC_NOTE),
    'me:JO-05k89ew48': dict(note=JO_PUBLIC_NOTE),
    'me:JO-004mbaj56': dict(note=JO_PUBLIC_NOTE),
    # graduate-only or special institutions: no bachelor's price
    'me:IL-0316ej306': dict(note='Graduate-only institute (Feinberg Graduate School); no bachelor\'s programme, so '
                                 'the CHE undergraduate tuition does not apply; left blank'),
    'me:SA-01q3tbs38': dict(note='Graduate-only university; no bachelor\'s programme; left blank'),
    'me:IR-03mwgfy56': dict(note='Graduate-only university (no bachelor\'s programme); daytime study at state '
                                 'universities is fee-free under the national rule; left blank'),
    'me:IR-00wqczk30': dict(note='Medical research institute with graduate programmes only; left blank'),
    'me:IR-0126z4b94': dict(note='ACECR is a public research organisation; its higher-education institutes are '
                                 'non-governmental and charge tuition; no figure found; left blank'),
    'me:IR-031699d98': dict(note='Payame Noor is a state university that charges tuition to all students (fixed '
                                 'fee per semester + per-credit fee set by its board of trustees); the official '
                                 'table could not be retrieved (source site behind a bot check); left blank'),
    'me:EG-02x66tk73': dict(note='E-JUST charges tuition (not covered by the free state-university rule); no '
                                 'figure retrieved; left blank'),
    'me:IR-00eaebe27': dict(note='Islamic Azad medical branch: fees for medical fields differ from the general '
                                 'IAU examples and no figure was found; left blank'),
}
AZAD_EST = dict(
    tuition_local=(122000000 + 61500000), currency='IRR', year='2025/26', basis='country',
    source='Islamic Azad University deputy, as reported by Mehr News', source_url='https://www.mehrnews.com/news/6579019/',
    note='Estimate for an IAU branch: bachelor\'s Law, 20 credits per semester, cost 12.2 million toman at the '
         'top-ranked Science and Research unit and 6.15 million toman at a rank-26 unit; midpoint (91,750,000 '
         'rial) x 2 semesters; branch rank and field change the fee')
for _uid in ('me:IR-03a11m818', 'me:IR-00sb1nr29', 'me:IR-015j7c446', 'me:IR-02xc21a77', 'me:IR-039zhhm92',
             'me:IR-00bvysh61', 'me:IR-04hnf9a51'):
    INST[_uid] = AZAD_EST

PRIVATE = {
    # Iran: Islamic Azad University branches (non-governmental)
    'me:IR-03a11m818', 'me:IR-00eaebe27', 'me:IR-00sb1nr29', 'me:IR-015j7c446', 'me:IR-02xc21a77', 'me:IR-039zhhm92',
    'me:IR-00bvysh61', 'me:IR-03187yj51', 'me:IR-04hnf9a51',
    # Egypt
    'me:EG-0176yqn58', 'me:EG-0066fxv63', 'me:EG-03s8c2x09', 'me:EG-05y06tg49', 'me:EG-02pyw9g57', 'me:EG-0004vyj87',
    # Lebanon, Jordan
    'me:LB-04pznsd21', 'me:LB-00hqkan37', 'me:LB-044fxjq88', 'me:LB-02jya5567', 'me:JO-04a5b0p13', 'me:JO-01ah6nb52',
    # Gulf, Yemen
    'me:AE-01r3kjq03', 'me:AE-01j1rma10', 'me:AE-023abrt21', 'me:AE-001g2fj96', 'me:KW-02gqgne03', 'me:AE-00engpz63',
    'me:OM-01pxe3r04', 'me:YE-05bj7sh33', 'me:SA-05tcr1n44', 'me:SA-01q3tbs38',
}


def sector_of(rec):
    if rec['sector']:
        return 'private' if rec['sector'] == 'foundation' else rec['sector']
    return 'private' if rec['id'] in PRIVATE else 'public'


def build():
    recs = list(csv.DictReader(open(INPUT, encoding='utf-8')))
    tr = foundation_fees()
    out = []
    for rec in recs:
        uid, country = rec['id'], rec['country']
        sector = sector_of(rec)
        row = {c: '' for c in COLS}
        row.update(id=uid, sector=sector)
        if uid in tr:
            med, n, lo, hi, name = tr[uid]
            row.update(tuition_local=int(round(med)), currency='TRY', year='2026/27', basis='institution',
                       source='YÖK Atlas / ÖSYM 2026 YKS preference guide', source_url=YOK_API,
                       note='Median annual list fee over %d distinct bachelor\'s programmes (range %s-%s TRY); '
                            'scholarship/discount places pay less' % (n, format(lo, ','), format(hi, ',')))
        elif uid in INST:
            row.update(INST[uid])
        elif (country, sector) in RULES:
            row.update(RULES[(country, sector)])
        v = row['tuition_local']
        if isinstance(v, float) and v.is_integer():
            row['tuition_local'] = int(v)
        out.append(row)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=COLS)
        w.writeheader()
        w.writerows(out)
    return out


if __name__ == '__main__':
    if '--fetch' in sys.argv:
        fetch_yokatlas()
    rows = build()
    from collections import Counter
    print('rows', len(rows), Counter(r['basis'] or 'blank' for r in rows))
