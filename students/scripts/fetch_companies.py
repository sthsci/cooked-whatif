"""
Who works at the technology companies now, by the universities in their past: ORCID (public data, CC0; keyless).

    python3 -I scripts/fetch_companies.py RAW_DIR            # downloads what RAW_DIR lacks, then counts
    -> data/sources/company_people.csv, company_totals.csv

For each company in CO, every public ORCID record that lists it as a current institution. The search is asked for two fields only,
the names of current and past institutions: no names, addresses or ORCID iDs are downloaded, and only counts are kept.
A person counts for a university when it is among their past institutions, whether they studied or worked there (ORCID's
search does not separate the two), once per university and company. Records that list three or more of the companies as
current are left out as unreliable. Counts of 1 or 2 are written "<3".
University names are matched on ROR's names for it, alone or followed by a school or department, plus the EXTRA list below.
"""
import csv, json, re, sys, time, unicodedata, urllib.error, urllib.parse, urllib.request
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data" / "sources"
UA = {"User-Agent": "cooked-whatif-site/1.0"}
# key: (label, group, search phrases, pattern an institution's name must match: lower case, punctuation as spaces)
_ = lambda w: rf"^{w}\b"
CO = dict(
    openai=("OpenAI", "ai", ["OpenAI", "Open AI"], r"^open ?ai\b"), anthropic=("Anthropic", "ai", ["Anthropic"], r"^anthropic( pbc| united states| inc| ireland| uk)?$"),
    deepmind=("Google DeepMind", "ai", ["DeepMind"], r"\bdeepmind\b"), xai=("xAI", "ai", ["xAI"], r"^xai( corp| corporation| inc| llc)?$"), mistral=("Mistral AI", "ai", ["Mistral AI"], r"^mistral ai\b"),
    cohere=("Cohere", "ai", ["Cohere"], r"^cohere( inc| ai| canada| labs| for ai| technologies)?$"), huggingface=("Hugging Face", "ai", ["Hugging Face"], r"^hugging ?face\b"), scale=("Scale AI", "ai", ["Scale AI"], r"^scale ai\b"),
    databricks=("Databricks", "ai", ["Databricks"], _("databricks")), waymo=("Waymo", "ai", ["Waymo"], _("waymo")), sakana=("Sakana AI", "ai", ["Sakana AI"], _("sakana ai")), perplexity=("Perplexity", "ai", ["Perplexity AI", "Perplexity"], r"^perplexity( ai)?( inc)?$"),
    ai2=("Allen Institute for AI", "ai", ["Allen Institute for Artificial Intelligence", "Allen Institute for AI"], r"^allen institute for (ai|artificial intelligence)\b"),
    deepseek=("DeepSeek", "ai", ["DeepSeek"], _("deepseek")), moonshot=("Moonshot AI", "ai", ["Moonshot AI"], _("moonshot ai")), zhipu=("Zhipu AI", "ai", ["Zhipu"], r"\bzhipu\b"),
    sensetime=("SenseTime", "ai", ["SenseTime"], r"\bsensetime\b"), megvii=("Megvii", "ai", ["Megvii"], r"\bmegvii\b"), iflytek=("iFlytek", "ai", ["iFlytek"], r"\biflytek\b"),
    shlab=("Shanghai AI Laboratory", "ai", ["Shanghai Artificial Intelligence Laboratory", "Shanghai AI Laboratory", "Shanghai AI Lab"], r"^shanghai (artificial intelligence|ai) lab"), baai=("Beijing Academy of AI", "ai", ["Beijing Academy of Artificial Intelligence", "BAAI"], r"^beijing academy of artificial intelligence|^baai\b"),
    google=("Google", "big", ["Google", "DeepMind"], r"^google\b(?!.*(scholar|certificate|digital garage|coursera|deepmind))|\bgoogle (research|brain)\b"), microsoft=("Microsoft", "big", ["Microsoft"], r"\bmicrosoft\b(?!.*(certif|academy|learn))"),
    meta=("Meta", "big", ["Meta Platforms", "Meta", "Facebook"], r"^(meta|fair meta)$|^meta (platforms|united|israel|uk|canada|france|switzerland|ireland|research|ai|reality|fair|inc|facebook|superintelligence)\b|\bfacebook\b"),
    amazon=("Amazon", "big", ["Amazon"], r"^amazon$|^amazon (united states|germany|united kingdom|canada|india|web|com|lab ?126|services|robotics|alexa|science|research|prime|inc|corporate|development|aws|uk|agi|music|ads|search|spain|luxembourg)\b|\baws\b"),
    apple=("Apple", "big", ["Apple"], r"^apple( inc| united| germany| israel| uk| computers?| canada| china| switzerland| france)?( .*)?$(?<!hotel)(?<!academy)"), ibm=("IBM", "big", ["IBM"], r"\bibm\b"),
    oracle=("Oracle", "big", ["Oracle"], r"^oracle( (corporation|corp|united|america|labs|health|india|cloud|germany|uk|financial|cerner|inc|switzerland|canada|brazil|mexico|spain|romania|netherlands|australia|israel|japan|china)\b.*)?$"), salesforce=("Salesforce", "big", ["Salesforce"], r"^salesforce\b(?!.*(trailhead|certif))"),
    adobe=("Adobe", "big", ["Adobe"], r"^adobe( (systems|research|inc|united|india|germany|france|romania)\b.*)?$"), sap=("SAP", "big", ["SAP"], r"^sap( (se|ag|labs|germany|united|france|america|canada|india|research|innovation|signavio|switzerland|brazil|israel|ireland|hungary)\b.*)?$"),
    uber=("Uber", "big", ["Uber"], r"^uber( (technologies|ai|inc|united|advanced|atg|freight|netherlands)\b.*)?$"), netflix=("Netflix", "big", ["Netflix"], _("netflix")), linkedin=("LinkedIn", "big", ["LinkedIn"], r"^linkedin( (corporation|corp|inc|united|ireland|india|singapore)\b.*)?$"),
    bloomberg=("Bloomberg", "big", ["Bloomberg"], r"^bloomberg( (lp|l p|united|inc|ai|news|finance|industry|uk|bna|intelligence|law|nef|engineering)\b.*)?$"), spotify=("Spotify", "big", ["Spotify"], _("spotify")), servicenow=("ServiceNow", "big", ["ServiceNow"], _("servicenow")), airbnb=("Airbnb", "big", ["Airbnb"], _("airbnb")),
    cisco=("Cisco", "big", ["Cisco"], r"^cisco( (systems|united|inc|canada|india|meraki|research|switzerland|germany|belgium|norway|talos|china|france|israel|poland|netherlands)\b.*)?$"),
    nvidia=("Nvidia", "chips", ["NVIDIA"], r"\bnvidia\b(?!.*(certif|institute))"), intel=("Intel", "chips", ["Intel"], r"^intel( (corporation|corp|united|labs|mobile|germany|israel|ireland|india|poland|mexico|costa|malaysia|china|foundry|deutschland|technology|technologies|inc|uk|canada|spain|france|finland|russia|programmable|product)\b.*)?$"),
    amd=("AMD", "chips", ["Advanced Micro Devices", "AMD", "Xilinx"], r"^advanced micro devices\b|^amd( (inc|research|united|canada|germany|india|xilinx)\b.*)?$|^xilinx\b"), qualcomm=("Qualcomm", "chips", ["Qualcomm"], _("qualcomm")), broadcom=("Broadcom", "chips", ["Broadcom"], _("broadcom")),
    arm=("Arm", "chips", ["Arm", "ARM Holdings", "ARM Ltd"], r"^arm( (ltd|limited|holdings|inc|research|united|germany|norway|france|sweden)\b.*)?$"), tsmc=("TSMC", "chips", ["TSMC", "Taiwan Semiconductor"], r"^tsmc\b|^taiwan semiconductor"), asml=("ASML", "chips", ["ASML"], _("asml")), micron=("Micron", "chips", ["Micron"], r"^micron( (technology|united|semiconductor|memory|japan|singapore|taiwan|inc|germany|italy)\b.*)?$"),
    hynix=("SK hynix", "chips", ["SK hynix"], r"\bhynix\b"), mediatek=("MediaTek", "chips", ["MediaTek"], _("mediatek")), ti=("Texas Instruments", "chips", ["Texas Instruments"], _("texas instruments")), infineon=("Infineon", "chips", ["Infineon"], _("infineon")), st=("STMicroelectronics", "chips", ["STMicroelectronics"], r"^st ?microelectronics\b"),
    nxp=("NXP", "chips", ["NXP"], _("nxp")), adi=("Analog Devices", "chips", ["Analog Devices"], _("analog devices")), marvell=("Marvell", "chips", ["Marvell"], r"^marvell( (technology|semiconductor|united|inc|india|israel)\b.*)?$"), synopsys=("Synopsys", "chips", ["Synopsys"], _("synopsys")), cadence=("Cadence", "chips", ["Cadence Design"], r"^cadence design\b"),
    amat=("Applied Materials", "chips", ["Applied Materials"], r"^applied materials( (inc|united|israel|italy|germany|singapore|india|taiwan|france)\b.*)?$"), renesas=("Renesas", "chips", ["Renesas"], _("renesas")), cerebras=("Cerebras", "chips", ["Cerebras"], _("cerebras")),
    samsung=("Samsung", "asia", ["Samsung"], r"^samsung$|^samsung (electronics|research|sds|semiconductor|advanced institute|r d|austin|south korea|india|brazil|poland|china|united|israel|russia|display|ai)\b"), huawei=("Huawei", "asia", ["Huawei"], r"\bhuawei\b"), tencent=("Tencent", "asia", ["Tencent"], r"\btencent\b"), alibaba=("Alibaba", "asia", ["Alibaba"], r"\balibaba\b"),
    bytedance=("ByteDance", "asia", ["ByteDance", "TikTok"], r"\b(bytedance|tiktok)\b"), baidu=("Baidu", "asia", ["Baidu"], r"\bbaidu\b"), xiaomi=("Xiaomi", "asia", ["Xiaomi"], r"\bxiaomi\b"), meituan=("Meituan", "asia", ["Meituan"], r"\bmeituan\b"), jd=("JD.com", "asia", ["JD.com", "Jingdong"], r"^jd (com|group|logistics|explore|ai|health|china)\b|^jingdong\b"),
    naver=("Naver", "asia", ["Naver"], r"^naver\b"), lg=("LG", "asia", ["LG Electronics", "LG AI Research", "LG Display"], r"^lg (electronics|ai|display|cns|innotek|uplus)\b"), sony=("Sony", "asia", ["Sony"], r"^sony\b(?!.*(music|pictures))"), fujitsu=("Fujitsu", "asia", ["Fujitsu"], _("fujitsu")), nec=("NEC", "asia", ["NEC"], r"^nec( (corporation|corp|laborator\w+|labs|japan|germany|united|solution|platforms|europe)\b.*)?$"),
    tcs=("Tata Consultancy Services", "asia", ["Tata Consultancy"], r"^tata consultancy|^tcs( research.*)?$"), infosys=("Infosys", "asia", ["Infosys"], r"^infosys\b"), wipro=("Wipro", "asia", ["Wipro"], r"^wipro\b"), yandex=("Yandex", "asia", ["Yandex"], r"^yandex\b(?!.*(practic|school|lyceum))"), rakuten=("Rakuten", "asia", ["Rakuten"], r"^rakuten\b"),
    ericsson=("Ericsson", "telecom", ["Ericsson"], r"^ericsson\b|^telefonaktiebolaget l ?m ericsson"), nokia=("Nokia", "telecom", ["Nokia"], r"^nokia\b|^bell labs\b"), ntt=("NTT", "telecom", ["NTT", "Nippon Telegraph"], r"^ntt( (japan|corporation|docomo|data|communication|communications|basic|research|device|network|social|access|software|computer|human|space|media|east|west|inc|laborator\w+)\b.*)?$|^nippon telegraph"), att=("AT&T", "telecom", ["AT&T"], r"^at t( (labs|united|inc|corporation|bell)\b.*)?$"),
    vodafone=("Vodafone", "telecom", ["Vodafone"], r"^vodafone\b"), bt=("BT", "telecom", ["BT Group", "British Telecom", "BT Research"], r"^bt (group|research|plc|united)\b|^british telecom"), orange=("Orange", "telecom", ["Orange Labs", "Orange (France)", "Orange S.A."], r"^orange (labs|france|s a|sa|innovation|business)\b"), zte=("ZTE", "telecom", ["ZTE"], r"^zte\b"), chinamobile=("China Mobile", "telecom", ["China Mobile"], r"^china mobile\b"), telefonica=("Telefónica", "telecom", ["Telefonica"], r"^telefonica\b"),
    siemens=("Siemens", "power", ["Siemens"], r"^siemens\b(?!.*(stiftung|gymnasium|healthineers))"), abb=("ABB", "power", ["ABB"], r"^abb( (switzerland|sweden|germany|group|ltd|ag|ab|corporate|india|norway|finland|united|poland|power|robotics|china|italy|spain|inc|oy|e mobility)\b.*)?$"), schneider=("Schneider Electric", "power", ["Schneider Electric"], _("schneider electric")), ge=("General Electric", "power", ["General Electric", "GE Vernova", "GE Global Research", "GE Research", "GE Aerospace"], r"^general electric\b|^ge (vernova|global|research|aerospace|power|renewable|grid|aviation|digital)\b"),
    hitachi=("Hitachi", "power", ["Hitachi"], r"^hitachi\b"), mitsubishi=("Mitsubishi Electric", "power", ["Mitsubishi Electric"], _("mitsubishi electric")), toshiba=("Toshiba", "power", ["Toshiba"], _("toshiba")), panasonic=("Panasonic", "power", ["Panasonic"], _("panasonic")), bosch=("Bosch", "power", ["Bosch"], r"^(robert )?bosch\b(?!.*(hospital|krankenhaus|stiftung|gesellschaft fur medi|kolleg|gymnasium))"),
    philips=("Philips", "power", ["Philips"], r"^(royal )?philips( (netherlands|research|healthcare|united|germany|lighting|india|france|medical|electronics|innovation|design|respironics)\b.*)?$"), tesla=("Tesla", "power", ["Tesla"], r"^tesla( (inc|motors|united|germany|energy|netherlands|autopilot|ai)\b.*)?$"), byd=("BYD", "power", ["BYD"], r"^byd\b"), stategrid=("State Grid (China)", "power", ["State Grid"], r"^state grid\b"),
    nationalgrid=("National Grid", "power", ["National Grid"], r"^national grid\b"), edf=("EDF", "power", ["EDF", "Electricite de France"], r"^edf( (france|r d|energy|lab|group|renewables|recherche|united)\b.*)?$|^electricite de france"),
    airbus=("Airbus", "aero", ["Airbus"], r"^airbus\b"), thales=("Thales", "aero", ["Thales"], r"^thales\b"), bae=("BAE Systems", "aero", ["BAE Systems"], r"^bae systems\b"), lockheed=("Lockheed Martin", "aero", ["Lockheed Martin"], r"^lockheed martin\b"), northrop=("Northrop Grumman", "aero", ["Northrop Grumman"], r"^northrop grumman\b"), raytheon=("RTX (Raytheon)", "aero", ["Raytheon", "RTX"], r"^raytheon\b|^rtx( .*)?$"),
    boeing=("Boeing", "aero", ["Boeing"], r"^boeing\b"), spacex=("SpaceX", "aero", ["SpaceX"], r"^space ?x\b|^space exploration tech"),
    citadel=("Citadel", "quant", ["Citadel"], r"^citadel( (securities|llc|enterprise|investment|group|united|americas)\b.*)?$"), janestreet=("Jane Street", "quant", ["Jane Street"], r"^jane street\b"), twosigma=("Two Sigma", "quant", ["Two Sigma"], r"^two sigma\b"), deshaw=("D. E. Shaw", "quant", ["D. E. Shaw", "D.E. Shaw", "DE Shaw"], r"^d ?e shaw\b"),
    jump=("Jump Trading", "quant", ["Jump Trading"], r"^jump trading\b"), optiver=("Optiver", "quant", ["Optiver"], r"^optiver\b"), sig=("Susquehanna", "quant", ["Susquehanna International Group"], r"^susquehanna international"), rentec=("Renaissance Technologies", "quant", ["Renaissance Technologies"], r"^renaissance technologies"),
    # for the sciences and mathematics
    pfizer=("Pfizer", "pharma", ["Pfizer"], r"^pfizer\b(?!.*foundation)"), roche=("Roche and Genentech", "pharma", ["Roche", "Hoffmann-La Roche", "Genentech"], r"^(f )?hoffmann la roche\b|^roche\b|^genentech\b"), novartis=("Novartis", "pharma", ["Novartis"], r"^novartis\b(?!.*foundation)"),
    astrazeneca=("AstraZeneca", "pharma", ["AstraZeneca", "Astra Zeneca", "MedImmune"], r"^astra ?zeneca\b|^medimmune\b"), gsk=("GSK", "pharma", ["GlaxoSmithKline", "GSK"], r"^glaxo ?smith ?kline\b|^gsk\b"),
    merck=("Merck & Co. and Merck KGaA", "pharma", ["Merck", "MSD", "Merck Sharp & Dohme", "EMD Serono"], r"^merck\b(?!.*foundation)|^emd serono\b|^msd( (r d|research|animal|uk|innovation|korea|japan|china|france|italy|italia|germany|switzerland|merck|sharp|pharma).*)?$"), sanofi=("Sanofi", "pharma", ["Sanofi"], r"^sanofi\b"),
    novonordisk=("Novo Nordisk", "pharma", ["Novo Nordisk"], r"^novo nordisk\b(?!.*(foundation|cent|fonden))"), jnj=("Johnson & Johnson", "pharma", ["Johnson & Johnson", "Janssen"], r"^johnson (and )?johnson\b|^janssen\b"),
    lilly=("Eli Lilly", "pharma", ["Eli Lilly", "Lilly"], r"^(eli )?lilly( (and|co|research|uk|corporate|de|france|deutschland|company|del|nederland|usa).*)?$"), bms=("Bristol Myers Squibb", "pharma", ["Bristol-Myers Squibb", "Bristol Myers Squibb"], r"^bristol myers\b"),
    bayer=("Bayer", "pharma", ["Bayer"], r"^bayer\b(?!.*(college|univers|foundation))"), abbvie=("AbbVie", "pharma", ["AbbVie"], r"^abbvie\b"), amgen=("Amgen", "pharma", ["Amgen"], r"^amgen\b"), gilead=("Gilead", "pharma", ["Gilead Sciences", "Gilead"], r"^gilead( science.*)?$|^kite pharma"),
    boehringer=("Boehringer Ingelheim", "pharma", ["Boehringer Ingelheim"], r"^boehringer ingelheim\b(?!.*(fonds|foundation))"), takeda=("Takeda", "pharma", ["Takeda"], r"^takeda( (pharma|development|california|oncology|vaccines|austria|belgium|gmbh|research).*)?$"),
    moderna=("Moderna", "pharma", ["Moderna"], r"^moderna( (inc|therapeutics|tx).*)?$"), biontech=("BioNTech", "pharma", ["BioNTech"], r"^biontech\b"), regeneron=("Regeneron", "pharma", ["Regeneron"], r"^regeneron\b"), vertex=("Vertex", "pharma", ["Vertex Pharmaceuticals"], r"^vertex pharma"),
    biogen=("Biogen", "pharma", ["Biogen"], r"^biogen\b"), novonesis=("Novonesis (Novozymes)", "pharma", ["Novozymes", "Novonesis"], r"^novozymes\b|^novonesis\b"), lonza=("Lonza", "pharma", ["Lonza"], r"^lonza\b"),
    csl=("CSL", "pharma", ["CSL Behring", "CSL Limited", "Seqirus"], r"^csl (behring|limited|ltd|seqirus|innovation|plasma)\b|^seqirus\b"), wuxi=("WuXi AppTec", "pharma", ["WuXi AppTec", "WuXi Biologics"], r"^wuxi (apptec|biologics)\b"),
    basf=("BASF", "chem", ["BASF"], r"^basf\b"), dow=("Dow", "chem", ["Dow Chemical", "Dow"], r"^dow( (chemical|inc|corning|silicones|benelux|europe|deutschland).*)?$"),
    dupont=("DuPont", "chem", ["DuPont"], r"^(e i )?du ?pont( (de nemours|nutrition|pioneer|company|industrial|electronics|central|experimental|crop|water|international|industrial).*)?$"), evonik=("Evonik", "chem", ["Evonik"], r"^evonik\b"),
    solvay=("Solvay and Syensqo", "chem", ["Solvay", "Syensqo"], r"^solvay( (s a|sa|research|specialty|group|silica|novecare).*)?$|^syensqo\b"), covestro=("Covestro", "chem", ["Covestro"], r"^covestro\b"), jmatthey=("Johnson Matthey", "chem", ["Johnson Matthey"], r"^johnson matthey\b"),
    arkema=("Arkema", "chem", ["Arkema"], r"^arkema\b"), sabic=("SABIC", "chem", ["SABIC", "Saudi Basic Industries"], r"^sabic\b(?!.*chair)|^saudi basic industries\b"), lgchem=("LG Chem", "chem", ["LG Chem"], r"^lg chem\b"), syngenta=("Syngenta", "chem", ["Syngenta"], r"^syngenta\b(?!.*foundation)"),
    corteva=("Corteva", "chem", ["Corteva", "DuPont Pioneer"], r"^corteva\b"), unilever=("Unilever", "chem", ["Unilever"], r"^unilever\b"), pg=("Procter & Gamble", "chem", ["Procter & Gamble", "Procter and Gamble"], r"^procter (and )?gamble\b"), loreal=("L'Oréal", "chem", ["L'Oreal", "L'Oréal"], r"^l ?oreal\b"),
    airliquide=("Air Liquide", "chem", ["Air Liquide"], r"^air liquide\b"), linde=("Linde", "chem", ["Linde", "Praxair"], r"^linde( (plc|ag|gas|group|engineering|inc|llc|gmbh|kryotechnik).*)?$|^praxair\b"),
    arcelormittal=("ArcelorMittal", "metals", ["ArcelorMittal"], r"^arcelor ?mittal\b"), posco=("POSCO", "metals", ["POSCO"], r"^posco\b(?!.*(univers|foundation))"), tatasteel=("Tata Steel", "metals", ["Tata Steel"], r"^tata steel\b"),
    baowu=("Baowu Steel", "metals", ["Baosteel", "Baowu", "Baoshan Iron"], r"^baosteel\b|^(china )?baowu\b|^baoshan iron"), nipponsteel=("Nippon Steel", "metals", ["Nippon Steel"], r"^nippon steel\b"), thyssenkrupp=("thyssenkrupp", "metals", ["thyssenkrupp"], r"^thyssen ?krupp\b"),
    sandvik=("Sandvik", "metals", ["Sandvik"], r"^sandvik\b"), corning=("Corning", "metals", ["Corning Incorporated", "Corning Inc", "Corning"], r"^corning( (inc|incorporated|gmbh|research|glass|european|sas|technologies|optical).*)?$"),
    m3=("3M", "metals", ["3M"], r"^3m( (company|deutschland|corporate|health|espe|center|uk|india|co).*)?$"), saintgobain=("Saint-Gobain", "metals", ["Saint-Gobain"], r"^(cie de |compagnie de )?saint gobain\b"), umicore=("Umicore", "metals", ["Umicore"], r"^umicore\b"), kyocera=("Kyocera", "metals", ["Kyocera"], r"^kyocera\b"),
    shell=("Shell", "energy", ["Shell", "Royal Dutch Shell"], r"^(royal dutch )?shell( (plc|global|international|oil|research|technology|exploration|uk|nederland|projects|india|chemicals).*)?$"),
    bp=("BP", "energy", ["BP plc", "BP America", "BP Exploration", "British Petroleum"], r"^bp( (plc|p l c|america|exploration|oil|international|uk|energy|amoco).*)?$|^british petroleum\b"), exxon=("ExxonMobil", "energy", ["ExxonMobil", "Exxon Mobil"], r"^exxon ?mobil\b"),
    chevron=("Chevron", "energy", ["Chevron"], r"^chevron( (corporation|energy|phillips|north|oronite|u s a|usa|australia|technical).*)?$"), total=("TotalEnergies", "energy", ["TotalEnergies", "Total S.A.", "Total E&P"], r"^total ?energies\b|^total (s a|sa|e p)\b"),
    aramco=("Saudi Aramco", "energy", ["Saudi Aramco", "Aramco"], r"^(saudi )?aramco\b(?!.*(health|chair))"), equinor=("Equinor", "energy", ["Equinor", "Statoil"], r"^equinor\b|^statoil\b"), petrobras=("Petrobras", "energy", ["Petrobras"], r"^petrobras\b|^petroleo brasileiro"),
    sinopec=("Sinopec", "energy", ["Sinopec", "China Petroleum & Chemical"], r"^sinopec\b|^china petroleum (and )?chemical\b"), cnpc=("PetroChina and CNPC", "energy", ["PetroChina", "China National Petroleum Corporation", "CNPC"], r"^petrochina\b|^cnpc\b|^china national petroleum corp"),
    catl=("CATL", "energy", ["Contemporary Amperex Technology", "CATL"], r"^contemporary amperex\b|^catl\b"), lges=("LG Energy Solution", "energy", ["LG Energy Solution"], r"^lg energy solution\b"), samsungsdi=("Samsung SDI", "energy", ["Samsung SDI"], r"^samsung sdi\b"),
    northvolt=("Northvolt", "energy", ["Northvolt"], r"^northvolt\b"), vestas=("Vestas", "energy", ["Vestas"], r"^vestas\b"),
    quantinuum=("Quantinuum", "instr", ["Quantinuum", "Cambridge Quantum"], r"^quantinuum\b|^cambridge quantum\b"), ionq=("IonQ", "instr", ["IonQ"], r"^ionq\b"), rigetti=("Rigetti", "instr", ["Rigetti"], r"^rigetti\b"), psiquantum=("PsiQuantum", "instr", ["PsiQuantum"], r"^psi ?quantum\b"),
    iqm=("IQM", "instr", ["IQM Quantum Computers", "IQM Finland", "IQM"], r"^iqm( (quantum|finland|germany|oy).*)?$"), pasqal=("Pasqal", "instr", ["Pasqal"], r"^pasqal\b"), dwave=("D-Wave", "instr", ["D-Wave", "D-Wave Systems"], r"^d ?wave( (systems|quantum|government).*)?$"),
    zeiss=("Zeiss", "instr", ["Zeiss", "Carl Zeiss"], r"^(carl )?zeiss\b(?!.*(foundation|stiftung))"), bruker=("Bruker", "instr", ["Bruker"], r"^bruker\b"), thermo=("Thermo Fisher Scientific", "instr", ["Thermo Fisher Scientific", "Thermo Fisher"], r"^thermo ?fisher\b|^thermo scientific\b"),
    agilent=("Agilent", "instr", ["Agilent"], r"^agilent\b"), oxinst=("Oxford Instruments", "instr", ["Oxford Instruments"], r"^oxford instruments\b"), keysight=("Keysight", "instr", ["Keysight"], r"^keysight\b"), hamamatsu=("Hamamatsu Photonics", "instr", ["Hamamatsu Photonics"], r"^hamamatsu photonics\b"),
    shimadzu=("Shimadzu", "instr", ["Shimadzu"], r"^shimadzu\b"), jeol=("JEOL", "instr", ["JEOL"], r"^jeol\b"), illumina=("Illumina", "instr", ["Illumina"], r"^illumina\b"), tenx=("10x Genomics", "instr", ["10x Genomics"], r"^10x genomics\b"), nanopore=("Oxford Nanopore", "instr", ["Oxford Nanopore"], r"^oxford nanopore\b"),
    goldman=("Goldman Sachs", "finance", ["Goldman Sachs"], r"^goldman sachs\b"), jpmorgan=("JPMorgan Chase", "finance", ["JPMorgan", "J.P. Morgan", "JP Morgan"], r"^j ?p ?morgan\b"), morganstanley=("Morgan Stanley", "finance", ["Morgan Stanley"], r"^morgan stanley\b"),
    blackrock=("BlackRock", "finance", ["BlackRock"], r"^blackrock\b"), hsbc=("HSBC", "finance", ["HSBC"], r"^hsbc\b(?!.*(school|peking))"), barclays=("Barclays", "finance", ["Barclays"], r"^barclays\b"),
    ubs=("UBS", "finance", ["UBS AG", "UBS Group", "UBS Investment Bank"], r"^ubs (ag|group|investment|switzerland|asset|securities|financial|bank|business)\b"), deutschebank=("Deutsche Bank", "finance", ["Deutsche Bank"], r"^deutsche bank\b"), bnp=("BNP Paribas", "finance", ["BNP Paribas"], r"^bnp paribas\b"),
    socgen=("Société Générale", "finance", ["Societe Generale", "Société Générale"], r"^societe generale( (cib|corporate|sa|bank|group).*)?$"), swissre=("Swiss Re", "finance", ["Swiss Re", "Swiss Reinsurance"], r"^swiss re( .*)?$|^swiss reinsurance\b"),
    munichre=("Munich Re", "finance", ["Munich Re", "Münchener Rück"], r"^munich re( .*)?$|^munich reinsurance|^munchener ruck"), allianz=("Allianz", "finance", ["Allianz"], r"^allianz\b"),
    axa=("AXA", "finance", ["AXA"], r"^axa( (sa|s a|group|insurance|konzern|xl|uk|france|versicherungen|switzerland|winterthur|germany|assistance|climate).*)?$"), mckinsey=("McKinsey", "finance", ["McKinsey"], r"^mckinsey\b"),
    bcg=("BCG", "finance", ["Boston Consulting Group"], r"^(the )?boston consulting group\b|^bcg( (x|gamma|digital|platinion|henderson).*)?$"), bain=("Bain & Company", "finance", ["Bain & Company", "Bain and Company"], r"^bain (and )?(company|co|capital)\b"),
    # added on 29 December 2026 for the rest of science and engineering
    toyota=("Toyota", "cars", ["Toyota Motor", "Toyota Research Institute", "Toyota Central R&D", "Toyota"], r"^toyota( (motor|research|central|boshoku|industries|technical|corporation|group|united|japan).*)?$"), vw=("Volkswagen, Audi and Porsche", "cars", ["Volkswagen", "Audi AG", "Porsche AG"], r"^volkswagen\b(?!.*(stiftung|foundation))|^audi( (ag|hungaria|sport|brussels|electronics).*)?$|^(dr ing h c f )?porsche( (ag|engineering|motorsport|consulting|digital).*)?$|^cariad\b"),
    bmw=("BMW", "cars", ["BMW", "BMW Group"], r"^bmw\b(?!.*(foundation|stiftung))"), mercedes=("Mercedes-Benz and Daimler", "cars", ["Mercedes-Benz", "Daimler"], r"^mercedes benz\b|^daimler\b(?!.*stiftung)"), ford=("Ford", "cars", ["Ford Motor Company", "Ford Motor"], r"^ford( (motor|werke|otosan|research).*)?$"),
    gm=("General Motors", "cars", ["General Motors"], r"^general motors\b"), stellantis=("Stellantis (Fiat, Peugeot, Chrysler)", "cars", ["Stellantis", "Fiat Chrysler", "PSA Peugeot", "Groupe PSA", "Centro Ricerche Fiat"], r"^stellantis\b|^fiat( (chrysler|research|auto|group|spa).*)?$|^centro ricerche fiat|^(groupe )?psa( (peugeot|groupe|group|citroen).*)?$|^fca (us|italy|group|fiat)"),
    renault=("Renault", "cars", ["Renault"], r"^(technocentre |groupe )?renault( (sa|do brasil|united states|spain|group|sas|s a s|software|trucks|france|technocentre|korea|digital|sport).*)?$|^ampere (software|sas)"), honda=("Honda", "cars", ["Honda R&D", "Honda Research Institute", "Honda Motor", "Honda"], r"^honda( (r d|research|motor|of|aircraft|japan|germany|united|performance|development).*)?$"), nissan=("Nissan", "cars", ["Nissan Motor", "Nissan"], r"^nissan( (motor|research|technical|north|japan|united).*)?$"),
    hyundai=("Hyundai and Kia", "cars", ["Hyundai Motor", "Kia Motors", "Hyundai Mobis", "Hyundai"], r"^hyundai( (motor|mobis|kefico|autron|kia|motors|research|america|rotem|transys).*)?$|^kia( (motors|corporation).*)?$"), volvo=("Volvo", "cars", ["Volvo", "Volvo Cars", "Volvo Group"], r"^(ab )?volvo( (cars?|group|trucks?|construction|technology|penta|ab|personvagnar|sweden|autonomous|buses|powertrain).*)?$"),
    jlr=("Jaguar Land Rover", "cars", ["Jaguar Land Rover"], r"^jaguar land rover\b|^jaguar cars|^jlr\b"), continental=("Continental", "cars", ["Continental AG", "Continental Automotive", "Continental Teves"], r"^continental( (ag|automotive|teves|reifen|tires?|corporation|engineering|autonomous).*)?$|^contitech\b"), zf=("ZF", "cars", ["ZF Friedrichshafen", "ZF Group"], r"^zf\b"),
    denso=("Denso", "cars", ["Denso"], r"^denso\b"), valeo=("Valeo", "cars", ["Valeo"], r"^valeo\b"), michelin=("Michelin", "cars", ["Michelin"], r"^(manufacture francaise des pneumatiques )?michelin\b"), alstom=("Alstom and Bombardier", "cars", ["Alstom", "Bombardier Transportation", "Bombardier"], r"^alstom\b|^bombardier\b"),
    rolls=("Rolls-Royce", "machines", ["Rolls-Royce"], r"^rolls royce\b(?!.*(univers|utc))"), safran=("Safran", "machines", ["Safran"], r"^safran\b|^snecma\b"), honeywell=("Honeywell", "machines", ["Honeywell"], r"^honeywell\b"), caterpillar=("Caterpillar", "machines", ["Caterpillar Inc", "Caterpillar"], r"^caterpillar( .*)?$"), cummins=("Cummins", "machines", ["Cummins"], r"^cummins( (inc|engine|emission|united|india|technologies|turbo|power|filtration|ltd|china).*)?$"),
    danfoss=("Danfoss", "machines", ["Danfoss"], r"^danfoss\b"), atlascopco=("Atlas Copco and Epiroc", "machines", ["Atlas Copco", "Epiroc"], r"^atlas copco\b|^epiroc\b"), skf=("SKF", "machines", ["SKF"], r"^skf\b"), schaeffler=("Schaeffler", "machines", ["Schaeffler"], r"^schaeffler\b"), komatsu=("Komatsu", "machines", ["Komatsu Ltd", "Komatsu"], r"^komatsu( (ltd|limited|mining|america|germany|japan|forest).*)?$"),
    wartsila=("Wärtsilä", "machines", ["Wartsila", "Wärtsilä"], r"^wartsila\b"), emerson=("Emerson", "machines", ["Emerson Electric", "Emerson Automation", "Emerson Process"], r"^emerson (electric|automation|process|climate|commercial)\b"), mhi=("Mitsubishi Heavy Industries", "machines", ["Mitsubishi Heavy Industries"], r"^mitsubishi heavy\b"), kawasaki=("Kawasaki Heavy Industries", "machines", ["Kawasaki Heavy Industries"], r"^kawasaki heavy\b"),
    trumpf=("Trumpf", "machines", ["TRUMPF"], r"^trumpf\b"), voith=("Voith and Andritz", "machines", ["Voith", "Andritz"], r"^voith\b|^andritz\b"), dassault=("Dassault", "machines", ["Dassault Systemes", "Dassault Aviation"], r"^dassault\b"), ansys=("Ansys", "machines", ["ANSYS"], r"^ansys\b"),
    arup=("Arup", "build", ["Arup", "Ove Arup"], r"^(ove )?arup\b"), aecom=("AECOM", "build", ["AECOM"], r"^aecom\b"), jacobs=("Jacobs", "build", ["Jacobs Engineering", "Jacobs Solutions", "Jacobs Technology", "CH2M"], r"^jacobs( (engineering|solutions|technology|group|clean|consultancy|space).*)?$|^ch2m\b"), wsp=("WSP", "build", ["WSP", "Parsons Brinckerhoff", "Golder"], r"^wsp\b|^parsons brinckerhoff\b|^golder( associates.*)?$"),
    mottmac=("Mott MacDonald", "build", ["Mott MacDonald"], r"^mott macdonald\b"), atkins=("AtkinsRéalis", "build", ["Atkins", "AtkinsRealis", "SNC-Lavalin"], r"^(ws )?atkins( (united kingdom|united states|ltd|limited|global|uk|china|north).*)?$|^atkinsrealis\b|^atkins realis\b|^snc lavalin\b"), arcadis=("Arcadis", "build", ["Arcadis"], r"^arcadis\b"), ramboll=("Ramboll", "build", ["Ramboll", "Rambøll"], r"^ramboll\b(?!.*fonden)"),
    cowi=("COWI", "build", ["COWI"], r"^cowi\b(?!.*fonden)"), sweco=("Sweco", "build", ["Sweco"], r"^sweco\b"), stantec=("Stantec", "build", ["Stantec", "MWH Global"], r"^stantec\b|^mwh( (global|americas|uk).*)?$"), tetratech=("Tetra Tech", "build", ["Tetra Tech"], r"^tetra ?tech\b"), haskoning=("Royal HaskoningDHV", "build", ["Royal HaskoningDHV", "Haskoning"], r"^(royal )?haskoning\b|^haskoningdhv\b|^royal haskoningdhv\b"),
    dhi=("DHI", "build", ["DHI Group", "DHI Water", "DHI"], r"^dhi( (group|water|a s|as|denmark|wasy|singapore|china).*)?$"), erm=("ERM", "build", ["Environmental Resources Management"], r"^environmental resources management( (united kingdom|united states|ltd|limited|inc|erm|group|uk|australia).*)?$"), veolia=("Veolia and Suez", "build", ["Veolia", "Suez Environnement", "Suez Group"], r"^veolia\b|^suez( (environnement|environment|group|water|eau|international|france|recycling).*)?$"),
    bechtel=("Bechtel", "build", ["Bechtel"], r"^bechtel\b"), vinci=("Vinci", "build", ["Vinci Construction", "Vinci Energies", "Vinci Autoroutes"], r"^vinci (construction|energies|autoroutes|concessions|facilities)\b|^soletanche bachy|^eurovia\b"), skanska=("Skanska", "build", ["Skanska"], r"^skanska\b"), lnt=("Larsen & Toubro", "build", ["Larsen & Toubro", "Larsen and Toubro"], r"^larsen (and )?toubro\b"),
    holcim=("Holcim and Cemex", "build", ["Holcim", "LafargeHolcim", "Lafarge", "Cemex"], r"^(lafarge ?)?holcim\b|^lafarge( (centre|research|canada|france|sa|s a|ciments).*)?$|^cemex\b"), chinabuild=("China's state builders", "build", ["China State Construction", "China Railway", "China Communications Construction"], r"^china state construction\b|^china railway\b(?!.*(univers|college))|^china communications construction\b"),
    riotinto=("Rio Tinto", "geo", ["Rio Tinto"], r"^rio tinto\b"), bhp=("BHP", "geo", ["BHP", "BHP Billiton"], r"^bhp\b"), vale=("Vale", "geo", ["Vale S.A.", "Instituto Tecnológico Vale", "Vale Institute of Technology"], r"^vale( (s a|sa|canada|inco|base|institute|brazil|brasil|technology|technological).*)?$|^instituto tecnologico vale\b"), anglo=("Anglo American", "geo", ["Anglo American"], r"^anglo american( (south africa|united kingdom|plc|platinum|chile|brazil|brasil|australia|quellaveco|sur|canada|peru|minerio|corporation|metallurgical|coal|group|research|kumba|technical|crop|operations|s a|ltd|limited).*)?$|^de beers\b"),
    glencore=("Glencore", "geo", ["Glencore"], r"^glencore\b"), slb=("SLB (Schlumberger)", "geo", ["Schlumberger", "SLB"], r"^schlumberger\b(?!.*foundation)|^slb\b"), halliburton=("Halliburton", "geo", ["Halliburton"], r"^halliburton\b"), bakerhughes=("Baker Hughes", "geo", ["Baker Hughes"], r"^baker hughes\b"), fugro=("Fugro", "geo", ["Fugro"], r"^fugro\b"), viridien=("Viridien (CGG)", "geo", ["CGG", "Viridien", "CGGVeritas"], r"^cgg( (services|canada|geoconsulting|uk|geosoftware|veritas|singapore|sa|france|robertson).*)?$|^cggveritas\b|^viridien\b"),
    newmont=("Newmont and Barrick", "geo", ["Newmont", "Barrick Gold"], r"^newmont\b|^barrick\b"), srk=("SRK Consulting", "geo", ["SRK Consulting"], r"^srk consulting\b"),
    framatome=("Framatome and Orano", "util", ["Framatome", "Orano", "AREVA"], r"^framatome\b|^orano\b|^areva\b"), westinghouse=("Westinghouse", "util", ["Westinghouse"], r"^westinghouse( (electric|nuclear).*)?$"), rosatom=("Rosatom", "util", ["Rosatom", "TVEL", "Rosenergoatom"], r"^(state (atomic energy )?corporation )?rosatom\b|^tvel\b|^rosenergoatom\b"),
    cnnc=("China's nuclear companies", "util", ["China National Nuclear Corporation", "China General Nuclear", "CNNC"], r"^china (national|general) nuclear\b|^cnnc\b|^cgn\b"), kepco=("Korea Electric Power", "util", ["Korea Electric Power Corporation", "KEPCO", "Korea Hydro & Nuclear Power"], r"^korea electric power corp|^kepco\b(?!.*(graduate|univers|international nuclear))|^korea hydro\b"), enel=("Enel", "util", ["Enel"], r"^enel( (green|spa|s p a|x|group|produzione|distribuzione|italy).*)?$"),
    iberdrola=("Iberdrola", "util", ["Iberdrola"], r"^iberdrola\b"), engie=("Engie", "util", ["ENGIE", "GDF Suez", "Tractebel"], r"^engie\b|^gdf suez\b|^tractebel\b"), rwe=("RWE and E.ON", "util", ["RWE", "E.ON"], r"^rwe\b(?!.*stiftung)|^e on( (germany|united kingdom|sweden|se|energy|energie|uk|climate|sverige|group|digital|ag|kernkraft|new build).*)?$"), orsted=("Ørsted", "util", ["Ørsted", "Orsted", "DONG Energy"], r"^orsted( (a s|as|wind|offshore|denmark|uk|energy).*)?$|^dong energy\b"),
    vattenfall=("Vattenfall", "util", ["Vattenfall"], r"^vattenfall\b"), eskom=("Eskom", "util", ["Eskom"], r"^eskom\b"), goldwind=("Goldwind and Envision", "util", ["Goldwind", "Envision Energy"], r"\bgoldwind\b|^envision energy\b"), sgre=("Siemens Energy and Siemens Gamesa", "util", ["Siemens Energy", "Siemens Gamesa"], r"^siemens (energy|gamesa|wind)\b|^gamesa\b"),
    medtronic=("Medtronic", "med", ["Medtronic", "Covidien"], r"^medtronic\b(?!.*foundation)|^covidien\b"), healthineers=("Siemens Healthineers", "med", ["Siemens Healthineers", "Siemens Healthcare", "Varian Medical Systems"], r"^siemens (healthineers|healthcare|medical)\b|^varian( medical.*)?$"), gehealth=("GE HealthCare", "med", ["GE Healthcare", "GE HealthCare"], r"^ge health ?care\b|^general electric health ?care\b"), stryker=("Stryker", "med", ["Stryker"], r"^stryker\b"),
    bostonsci=("Boston Scientific", "med", ["Boston Scientific"], r"^boston scientific\b"), abbott=("Abbott", "med", ["Abbott Laboratories", "Abbott", "St. Jude Medical"], r"^abbott( (united states|united kingdom|germany|netherlands|india|canada|switzerland|brazil|japan|china|laboratories|labs|vascular|diabetes|nutrition|diagnostics|molecular|medical|point|rapid|gmbh|healthcare|neuromodulation|structural|ireland).*)?$|^st jude medical\b"), bd=("Becton Dickinson", "med", ["Becton Dickinson", "BD Biosciences"], r"^becton\b|^bd (biosciences|medical|life|technologies|rowa|diagnostics|bard)\b"),
    smithneph=("Smith+Nephew", "med", ["Smith & Nephew", "Smith and Nephew"], r"^smith (and )?nephew\b"), zimmer=("Zimmer Biomet", "med", ["Zimmer Biomet", "Zimmer Inc", "Biomet"], r"^zimmer( (biomet|inc|gmbh|holdings|orthopaedics).*)?$|^biomet\b"), edwards=("Edwards Lifesciences", "med", ["Edwards Lifesciences"], r"^edwards lifesciences\b"), intuitive=("Intuitive Surgical", "med", ["Intuitive Surgical"], r"^intuitive surgical\b"),
    baxter=("Baxter", "med", ["Baxter Healthcare", "Baxter International"], r"^baxter( (healthcare|international|inc|novum|innovations|ag|bioscience).*)?$"), fresenius=("Fresenius", "med", ["Fresenius"], r"^fresenius\b(?!.*(stiftung|hochschule|univers))"), cochlear=("Cochlear", "med", ["Cochlear Limited", "Cochlear Ltd", "Cochlear Bone Anchored", "Cochlear Technology Centre"], r"^cochlear( (limited|ltd|americas|bone|research|technology|ag).*)?$"),
    mindray=("Mindray and United Imaging", "med", ["Mindray", "United Imaging"], r"\bmindray\b|\bunited imaging\b"), neuralink=("Neuralink and Synchron", "med", ["Neuralink", "Synchron", "Blackrock Neurotech"], r"^neuralink\b|^synchron( inc)?$|^blackrock (neurotech|microsystems)\b"),
    nestle=("Nestlé", "food", ["Nestle", "Nestlé", "Nestlé Research"], r"^(societe des produits )?nestle\b(?!.*foundation)"), danone=("Danone", "food", ["Danone", "Nutricia"], r"^danone\b(?!.*(institut|foundation))|^nutricia\b"), cargill=("Cargill", "food", ["Cargill"], r"^cargill\b"), mars=("Mars", "food", ["Mars Incorporated", "Mars Wrigley", "Mars Petcare", "Waltham Petcare"], r"^mars( (inc|incorporated|petcare|wrigley|chocolate|global food|food).*)?$|^waltham (petcare|centre)"),
    pepsico=("PepsiCo and Coca-Cola", "food", ["PepsiCo", "Coca-Cola"], r"^pepsico\b|^(the )?coca cola\b(?!.*foundation)"), deere=("John Deere", "food", ["John Deere", "Deere & Company"], r"^john deere\b|^deere (and )?company\b"), kws=("KWS", "food", ["KWS SAAT", "KWS"], r"^kws( (saat|lochow|seeds|uk|se|group|cereals|landwirtschaft).*)?$"), limagrain=("Limagrain", "food", ["Limagrain", "Vilmorin"], r"^(groupe )?limagrain\b|^vilmorin\b"),
    yara=("Yara", "food", ["Yara International", "Yara"], r"^yara( (norway|germany|united kingdom|international|gmbh|uk|norge|asa|north|brasil|technology).*)?$"), dsm=("dsm-firmenich", "food", ["DSM", "dsm-firmenich", "Firmenich"], r"^(royal )?dsm( (firmenich|nutritional|food|biotechnology|materials|biomedical|netherlands|switzerland|united states|germany|coating|china|innovation).*)?$|^firmenich\b"), givaudan=("Givaudan and IFF", "food", ["Givaudan", "International Flavors & Fragrances"], r"^givaudan\b|^international flavors\b|^iff\b"),
    arla=("Arla and FrieslandCampina", "food", ["Arla Foods", "FrieslandCampina"], r"^arla( foods.*)?$|^(royal )?friesland ?campina\b"), kraft=("Kraft Heinz, General Mills and Kellogg", "food", ["Kraft Heinz", "Kraft Foods", "General Mills", "Kellogg Company", "Mondelez"], r"^kraft (heinz|foods)\b|^general mills\b|^kellogg (company|co)\b|^kellanova\b|^mondelez\b"), adm=("ADM and Bunge", "food", ["Archer Daniels Midland", "Bunge"], r"^archer daniels\b|^bunge\b"),
    cpfoods=("Charoen Pokphand", "food", ["Charoen Pokphand", "CP Foods"], r"^charoen pokphand\b|^cp foods\b"), chrhansen=("Chr. Hansen", "food", ["Chr. Hansen"], r"^chr hansen\b"), tyson=("JBS, BRF and Tyson", "food", ["Tyson Foods", "BRF S.A.", "JBS S.A.", "BRF Brasil Foods"], r"^tyson foods\b|^brf( (s a|sa|brasil|brazil).*)?$|^jbs( (s a|sa|foods|usa|brazil|brasil).*)?$"),
)
GROUPS = dict(ai="AI labs and AI companies", big="Big tech and software", chips="Chips and computing hardware", asia="Asia's tech giants", quant="Trading firms", telecom="Telecoms", power="Electrical and energy", aero="Aerospace and defence",
              pharma="Pharma and biotech", chem="Chemicals and consumer goods", metals="Steel, glass and ceramics", energy="Oil, gas and batteries", instr="Instruments and quantum hardware", finance="Banks, insurers and consultancies",
              cars="Cars, trains and their parts", machines="Engines, machines and simulation", build="Engineering, building and environment firms", geo="Mining and oilfield services", util="Nuclear and electricity companies", med="Medical devices", food="Food and farming")
SUBJECTS = dict(cs=["ai", "big", "chips", "asia", "quant"], eee=["chips", "power", "telecom", "asia", "aero", "big", "ai"],
                biology=["pharma", "instr", "chem", "ai"], biochemistry=["pharma", "instr", "chem"], chemistry=["pharma", "chem", "energy", "metals", "instr", "chips"], physics=["instr", "chips", "aero", "quant", "big", "ai"],
                materials=["metals", "chem", "energy", "chips", "aero", "power", "instr"], pure_maths=["quant", "finance", "big", "ai"], applied_maths=["quant", "finance", "big", "ai", "aero"],
                mechanical=["cars", "machines", "aero", "power", "energy", "big"], aerospace=["aero", "machines", "cars", "big"], civil=["build", "geo", "util", "energy"], chemical_eng=["chem", "energy", "pharma", "food", "metals"],
                biomedical_eng=["med", "pharma", "instr", "big"], industrial=["cars", "machines", "power", "finance", "food", "big"], energy=["util", "energy", "power", "geo"], earth=["geo", "energy", "build"], environment=["build", "util", "chem", "energy"],
                astronomy=["aero", "instr", "big", "ai"], statistics=["finance", "quant", "pharma", "big", "ai"], neuroscience=["pharma", "med", "instr", "ai"], pharmacology=["pharma", "med", "chem"], agriculture=["food", "chem"])
SUBJECTS = {k.replace("_", "-"): v for k, v in SUBJECTS.items()}
UNIT = r"(faculdade|instituto|institut|dipartimento|departement|departamento|scuola|facultad|faculte|technische|institute for|information sciences|guanghua|shenzhen|health|school|college|department|dept|faculty|institute of|graduate|medical|medicine|center|centre|division|laborator|business|law|engineering|computer|computing|main|hospital|library|press|cs|eecs|department of)"
EXTRA = {"mit": r"^mit\b(?!.*(world peace|art design|pune|manipal|muzaffarpur))|^massachusetts institute of technology\b", "harvard": r"^harvard\b", "stanford": r"^(leland )?stanford\b", "cambridge": r"\buniversity of cambridge\b|^cambridge university$|\bcollege cambridge\b",
         "oxford": r"\buniversity of oxford\b|^oxford university$|\bcollege oxford\b", "carnegie-mellon": r"^carnegie mellon\b(?!.*(qatar|africa|rwanda))", "georgia-tech": r"^georgia (institute of technology|tech)\b", "uc-berkeley": r"^(university of california|uc)( at)? berkeley\b|^berkeley university",
         "ucla": r"^ucla\b|^university of california( at)? los angeles\b", "uc-san-diego": r"^ucsd\b|^(university of california|uc)( at)? san diego\b", "illinois": r"^university of illinois( at)? urbana|^uiuc\b", "columbia": r"^columbia university\b|^columbia business school|^columbia engineering",
         "cornell": r"^cornell\b", "yale": r"^yale\b", "princeton": r"^princeton university\b", "nyu": r"^nyu\b(?!.*(shanghai|abu dhabi))|^new york university\b(?!.*(shanghai|abu dhabi))", "penn": r"^university of pennsylvania\b|^the wharton school|^wharton\b", "michigan": r"^university of michigan\b(?!.*(dearborn|flint))",
         "ut-austin": r"^university of texas( at)? austin\b", "washington": r"^university of washington\b(?!.*(bothell|tacoma))", "wisconsin": r"^university of wisconsin( at)? madison\b", "umass-amherst": r"^university of massachusetts( at)? amherst\b", "purdue": r"^purdue university\b(?!.*(fort wayne|northwest|calumet|global))",
         "tu-munich": r"^(technical university (of )?munich|technische universitat munchen|technische universitaet muenchen|tu munich|tum)\b", "eth-zurich": r"^eth\b|^eidgenossische technische hochschule zurich|^swiss federal institute of technology( in| eth)? zurich", "epfl": r"^epfl\b|^ecole polytechnique federale de lausanne|^swiss federal institute of technology( in)? lausanne",
         "imperial": r"^imperial college\b", "ucl": r"^university college london\b|^ucl\b(?!.*louvain)", "kings-college-london": r"^king s college london\b", "paris-saclay": r"\bparis saclay\b|^universite paris sud\b|^universite paris xi\b", "ens-paris": r"^ecole normale superieure( paris| de paris| psl| ulm)?( departement .*)?$",
         "science-tokyo": r"^tokyo institute of technology\b|^institute of science tokyo\b|^tokyo medical and dental university\b", "latakia": r"^(tishreen|latakia) university\b", "homs": r"^(al ?baath|homs|albaath) university\b", "hse": r"\bhigher school of economics\b|^hse\b", "mipt": r"^moscow institute of physics and technology\b|^mipt\b",
         "bsuir": r"^belarus(ian)? state university of informatics\b", "belarusian-state": r"^belarus(ian)? state university( department.*| faculty.*)?$", "moscow-state": r"^(lomonosov )?moscow state university( department.*| faculty.*| named after .*)?$|^mv lomonosov moscow state university|^m v lomonosov moscow state university",
         "iit-bombay": r"^(indian institute of technology|iit)( at)? bombay\b", "iit-kanpur": r"^(indian institute of technology|iit)( at)? kanpur\b", "iit-roorkee": r"^(indian institute of technology|iit)( at)? roorkee\b", "vit": r"^vellore institute of technology\b|^vit (university|vellore)\b", "srm": r"^srm (institute|university)\b",
         "maryland": r"^university of maryland( college park)?$|^university of maryland( at)? college park\b", "minnesota": r"^university of minnesota\b(?!.*(duluth|morris|crookston|rochester))", "penn-state": r"^pennsylvania state university\b|^penn state\b", "ohio-state": r"^ohio state university\b",
         "texas-a-m": r"^texas a m university\b(?!.*(qatar|kingsville|corpus|commerce|international|central|san antonio|texarkana))", "northeastern-us": r"^northeastern university\b(?!.*(china|shenyang|qinhuangdao|illinois))", "northwestern": r"^northwestern university\b(?!.*(qatar|philippines))|^kellogg school", "virginia-tech": r"^virginia tech\b|^virginia polytechnic institute",
         "iisc-bangalore": r"^indian institute of science( bangalore| bengaluru| iisc.*| department.*)?$|^iisc\b", "bits-pilani": r"^birla institute of technology (and )?science\b|^bits pilani\b", **{f"iit-{c}": rf"^(indian institute of technology|iit)( at)? {c}\b" for c in ("delhi", "madras", "kharagpur")}, "technion": r"^technion\b", "kaust": r"^king abdullah university\b|^kaust\b",
         "ut-dallas": r"^university of texas( at)? dallas\b", "uc-irvine": r"^(university of california|uc)( at)? irvine\b|^uci\b", "uc-santa-barbara": r"^(university of california|uc)( at)? santa barbara\b|^ucsb\b", "colorado-boulder": r"^university of colorado( at)? boulder\b|^cu boulder\b", "kit-karlsruhe": r"^karlsruhe institute of technology|^karlsruher institut fur technologie|^universitat karlsruhe|^kit\b",
         "tu-berlin": r"^technische universitat berlin|^tu berlin\b|^technical university (of )?berlin", "nycu-taiwan": r"^national (yang ming )?chiao tung university\b|^national yang ming\b", "ip-paris": r"^institut polytechnique de paris|^telecom paris(tech)?\b|^ecole polytechnique( paris| palaiseau)?$|^ensta paris", "sorbonne": r"^sorbonne universi|^universite pierre et marie curie|^pierre and marie curie university",
         "grenoble-alpes": r"^universite grenoble alpes|^grenoble inp\b|^institut polytechnique de grenoble|^universite joseph fourier|^grenoble institute of technology", "tu-wien": r"^tu wien\b|^technische universitat wien|^vienna university of technology|^technical university of vienna", "vnu-hcmc": r"^vietnam national university ho chi minh|^ho chi minh city university of (technology|science)\b|^vnu ?hcm", "ustc": r"^university of science and technology of china\b",
         "sun-yat-sen": r"^sun yat sen university\b", "anna-university": r"^anna university\b|^college of engineering guindy", "bologna": r"^university of bologna|^universita di bologna|^universita degli studi di bologna|^alma mater studiorum", "upc-barcelona": r"^universitat politecnica de catalunya|^universidad politecnica de cataluna|^polytechnic university of catalonia|^technical university of catalonia",
         "upv-valencia": r"^universitat politecnica de valencia|^universidad politecnica de valencia|^polytechnic university of valencia|^technical university of valencia", "istanbul-tech": r"^istanbul tech|^istanbul teknik", "duke": r"^duke university\b|^fuqua school", "rice": r"^(william marsh )?rice university\b", "amirkabir": r"^amirkabir\b|^tehran polytechnic", "nc-state": r"^north carolina state university\b|^nc state\b",
         "hbku-qatar": r"^hamad bin khalifa", "stony-brook": r"^stony brook university\b|^suny( at)? stony brook|^state university of new york( at)? stony brook",
         "unsw": r"^(university of new south wales|unsw)\b", "vnu-hanoi": r"^vietnam national university hanoi\b|^vnu university of engineering", "nus": r"^national university of singapore\b", "ntu-singapore": r"^nanyang technological university\b", "ntnu": r"^norwegian university of science and technology|^ntnu\b"}


# not jobs: courses, certificates, user groups, student programmes; and unrelated places with the same name
NOTJOB = re.compile(r"\b(developers? (group|student|academy|institute|program|community|expert)|student (club|ambassador|partner)|academy|certif\w*|coursera|udacity|scholar|scholarship|digital garage|skillshop|hostel|hotel|international school|apple tree|apple violet|partners in learning|learn|office|innovative educator|medical cent\w+|hospital|health sciences)\b")


ALSO = {"tampere": ["tampere university of technology"], "aalto": ["helsinki university of technology"], "unicamp": ["state university of campinas"], "tsinghua": ["tsinghua shenzhen international graduate school", "tsinghua berkeley shenzhen institute"]}   # added to ROR's names


def norm(s):
    s = "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c)).lower().replace("ł", "l").replace("ß", "ss").replace("ø", "o")
    return re.sub(r"^the ", "", " ".join(re.sub(r"[^\w]+", " ", s).split()))


def get(url, accept):
    for k in range(5):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA | {"Accept": accept}), timeout=90 if "orcid" in url else 12).read().decode()
        except (urllib.error.URLError, TimeoutError) as e:
            if getattr(e, "code", 0) in (400, 404):
                raise
        time.sleep(1 + 3 * k)
    raise RuntimeError(url)


def download(key, words, raw):
    out = raw / f"{key}.csv"
    if out.exists():
        return
    q = " OR ".join(f'current-institution-affiliation-name:"{w}"' for w in words); text = ""
    for start in range(0, 10000, 1000):
        t = get("https://pub.orcid.org/v3.0/csv-search/?" + urllib.parse.urlencode({"q": q, "fl": "current-institution-affiliation-name,past-institution-affiliation-name", "rows": 1000, "start": start}), "text/csv")
        body = t.split("\n", 1)[1] if "\n" in t else ""; text += body if body.endswith("\n") or not body else body + "\n"
        if len(list(csv.reader(body.splitlines()))) < 1000:
            break
    out.write_text(text)


def matchers(unis, raw):
    def ror(u):
        f = raw / "ror" / f"{u['ror']}.json"
        if not f.exists():
            f.write_text(json.dumps(json.loads(get("https://api.ror.org/v2/organizations/" + u["ror"], "application/json"))["names"]))
        return json.loads(f.read_text())
    (raw / "ror").mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as p:
        names = list(p.map(ror, unis))
    M = []
    for u, ns in zip(unis, names):
        if u["id"] in EXTRA:
            M.append((u["id"], re.compile(EXTRA[u["id"]]))); continue
        full = {norm(n["value"]) for n in ns if "acronym" not in n["types"]} | {norm(u["name"])}
        full |= set(ALSO.get(u["id"], []))
        full = {f for f in full if " " in f}       # one-word names (cities) say too little
        M.append((u["id"], re.compile("^(" + "|".join(sorted(map(re.escape, full), key=len, reverse=True)) + rf")( {UNIT}.*)?$")))
    return M


def main():
    raw = Path(sys.argv[1]); raw.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as p:
        list(p.map(lambda k: download(k, CO[k][2], raw), CO))
    unis = list(csv.DictReader(open(ROOT / "data" / "universities.csv"))); M = matchers(unis, raw)
    split = lambda s: [norm(x.replace("\\,", ",")) for x in re.split(r"(?<!\\),", s) if x.strip()]
    pat = {k: re.compile(c[3]) for k, c in CO.items()}; table = {u["id"]: Counter() for u in unis}; tot = {}; memo = {}
    cols = [*CO, *["group_" + g for g in GROUPS], *["subject_" + s for s in SUBJECTS]]; people = Counter(); past = Counter(); mixed = Counter()
    # someone at two companies of a group is counted once for the group: at the first of the two in the list
    sets = {"group_" + g: [k for k, c in CO.items() if c[1] == g] for g in GROUPS} | {"subject_" + s: [k for k, c in CO.items() if c[1] in gs] for s, gs in SUBJECTS.items()}
    for key in CO:
        for row in csv.reader((raw / f"{key}.csv").read_text().splitlines()):
            cur, old = [x for x in split(row[0] if row else "") if not NOTJOB.search(x)], split(row[1] if len(row) > 1 else "")
            if not any(pat[key].search(x) for x in cur):
                continue
            at = [k for k in CO if any(pat[k].search(x) for x in cur)]
            if len(at) >= 3:
                mixed[key] += 1; continue
            to = [key] + [s for s, ks in sets.items() if key in ks and key == next(k for k in at if k in ks)]; hit = set()
            for x in set(old):
                if x not in memo:
                    memo[x] = [i for i, m in M if m.search(x)]
                hit.update(memo[x])
            for t in to:
                people[t] += 1; past[t] += bool(old)
                for i in hit:
                    table[i][t] += 1
    two = {x: h for x, h in memo.items() if len(h) > 1}
    assert not two, two
    few = lambda c: c if c == 0 or c >= 3 else "<3"
    with open(SRC / "company_people.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", *cols]); w.writerows([u["id"], *[few(table[u["id"]][k]) for k in cols]] for u in unis)
    with open(SRC / "company_totals.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["key", "label", "group", "people", "with_a_past", "left_out"])
        w.writerows([k, CO[k][0] if k in CO else GROUPS.get(k[6:], k), CO[k][1] if k in CO else "", people[k], past[k], mixed[k]] for k in cols)
    for k in cols:
        print(k, people[k], past[k], mixed[k], sorted(((c[k], i) for i, c in table.items() if c[k]), reverse=True)[:4])
    un = Counter(x for x, h in memo.items() if not h and re.search(r"univ|instit|college|school", x)); print(len(memo), "names;", len(un), "unmatched")
    (raw / "unmatched.txt").write_text("\n".join(sorted(un)))


if __name__ == "__main__":
    main()
