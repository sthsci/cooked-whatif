"""
The subjects of the students channel. To add one: a rating brief and ratings in <key>/data/, its papers through
fetch_openalex.py (MEASURES), its alumni through fetch_wikidata.py, its companies through fetch_companies.py (SUBJECTS),
an entry here and a page in <key>/index.html; then run build.py <key>.
"""
from pathlib import Path
import numpy as np, pandas as pd

LOG, SHARE, PLAIN = "log", "share", "plain"


def shares(num, den, k=50):
    return (num + k * num.sum() / den.sum()) / (den + k)          # small counts are pulled to the overall share


def cs_record(o, al, src):
    ic = pd.read_csv(src / "icpc_finals.csv").set_index("id").loc[o.index]; n = o.papers
    raw = pd.DataFrame(dict(volume=n, top10=o.top10 / n, focus=n / o.all_fields, ai_top=o.ai_top10, ai_share=o.ai / n, compute_papers=o.compute, theory_share=o.theory / n, systems_share=o.systems / n,
                            company=o.company / n, intl=o.intl / n, icpc=ic.score, alumni=al.cs))
    fit = pd.DataFrame(dict(volume=np.log10(n), top10=shares(o.top10, n), focus=raw.focus, ai_top=np.log1p(o.ai_top10), ai_share=shares(o.ai, n), compute_papers=np.log1p(o.compute), theory_share=shares(o.theory, n),
                            systems_share=shares(o.systems, n), company=shares(o.company, n), intl=shares(o.intl, n), icpc=ic.score, alumni=np.log1p(al.cs)))
    return raw, fit, {"icpc": [[int(f), int(m)] for f, m in zip(ic.finals, ic.medals)]}


def eee_record(o, al, src):
    n = o[["chips", "devices", "power", "comms", "control"]].sum(axis=1)
    raw = pd.DataFrame(dict(volume=n, top10=o.top10 / n, chips_share=o.chips / n, devices_share=o.devices / n, power_share=o.power / n, comms_share=o.comms / n, control_share=o.control / n, chip_journals=o.chip_journals,
                            company=o.company / n, intl=o.intl / n, alumni=al.eee))
    fit = pd.DataFrame(dict(volume=np.log10(n + 1), top10=shares(o.top10, n), **{f"{a}_share": shares(o[a], n) for a in ("chips", "devices", "power", "comms", "control")}, chip_journals=np.log1p(o.chip_journals),
                            company=shares(o.company, n), intl=shares(o.intl, n), alumni=np.log1p(al.eee)))
    return raw, fit, {}


def science_record(parts, sub=None, base=None, company=True, ai=True):
    """The record of a science: its papers, how highly cited, how large a part of the university, what they are on, with whom, and
    known alumni. parts: the parts that add up to the subject. sub: a smaller strand inside them. base: the parts over which highly
    cited papers, companies, countries and AI were counted, where that is not all of them (see fetch_openalex.py)."""
    def fn(o, al, src):
        n = o[parts].sum(axis=1); m = o[base].sum(axis=1) if base else n; every = pd.read_csv(src.parent.parent.parent / "data" / "sources" / "openalex_all.csv").set_index("id").loc[o.index].all_fields
        key = src.parent.parent.name; a = al[key]; raw = pd.DataFrame(dict(volume=n, top10=o.top10 / m, focus=n / every)); fit = pd.DataFrame(dict(volume=np.log10(n + 1), top10=shares(o.top10, m), focus=raw.focus))
        for k in parts:
            raw[k + "_share"], fit[k + "_share"] = o[k] / n, shares(o[k], n)
        for k, col, d in [(sub, sub, n)] * bool(sub) + [("ai", "ai", m)] * ai + [("company", "company", m)] * company + [("intl", "intl", m)]:
            name = k if k in ("company", "intl") else k + "_share"; raw[name], fit[name] = o[col] / d, shares(o[col], d)
        raw["alumni"], fit["alumni"] = a, np.log1p(a)
        return raw, fit, {}
    return fn


SUBJECTS = dict(
    cs=dict(name="Computer science", short="CS", raters=4, record_fn=cs_record, jobs="big_tech", charts=True,
            aspects=[("cracked", "Technical brilliance"), ("insufferable", "Hard to sit next to"), ("theory", "Theory & maths"), ("systems", "Building systems"), ("ai", "AI & machine learning"), ("ai_build", "Building with AI"),
                     ("compute", "Large-scale computing"), ("contests", "Programming contests"), ("research", "Heading for research"), ("startups", "Founding companies"), ("big_tech", "Top tech & trading jobs"), ("ai_labs", "Heading for AI labs"),
                     ("breadth", "Interests beyond computing"), ("teamwork", "Teamwork"), ("pressure", "Workload & pressure")],
            record=[("volume", "CS papers", LOG), ("top10", "Highly cited CS papers", SHARE), ("focus", "CS share of all papers", SHARE), ("ai_top", "Highly cited AI papers", LOG), ("ai_share", "AI share of CS papers", SHARE), ("compute_papers", "Computing papers", LOG),
                    ("theory_share", "Theory share", SHARE), ("systems_share", "Systems share", SHARE), ("company", "Papers with companies", SHARE), ("intl", "Papers with other countries", SHARE), ("icpc", "ICPC World Finals record", PLAIN), ("alumni", "Computing alumni on Wikipedia", LOG)],
            companies=["ai", "big", "chips", "asia", "quant"], axes=dict(claude=["cracked", "breadth", "teamwork"], character=["breadth", "teamwork", "startups"], record=["volume", "icpc", "alumni"])),
    eee=dict(name="Electrical and electronic engineering", short="EEE", raters=4, record_fn=eee_record, jobs="top_jobs", charts=False,
             aspects=[("cracked", "Technical brilliance"), ("insufferable", "Hard to sit next to"), ("theory", "Maths, signals & fields"), ("hands_on", "Building real hardware"), ("chips", "Chip design"), ("devices", "Devices & photonics"), ("power", "Power & energy"),
                      ("comms", "Communications & signals"), ("control", "Control & robotics"), ("ai", "AI & its hardware"), ("research", "Heading for research"), ("startups", "Founding companies"), ("top_jobs", "Top chip & tech jobs"),
                      ("breadth", "Interests beyond engineering"), ("teamwork", "Teamwork"), ("pressure", "Workload & pressure")],
             record=[("volume", "EEE papers", LOG), ("top10", "Highly cited EEE papers", SHARE), ("chips_share", "Chips & circuits share", SHARE), ("devices_share", "Devices & photonics share", SHARE), ("power_share", "Power & energy share", SHARE), ("comms_share", "Communications share", SHARE),
                     ("control_share", "Control & robotics share", SHARE), ("chip_journals", "Papers in core chip journals", LOG), ("company", "Papers with companies", SHARE), ("intl", "Papers with other countries", SHARE), ("alumni", "Engineers & IEEE Fellows on Wikipedia", LOG)],
             companies=["chips", "power", "telecom", "asia", "aero", "big", "ai"], axes=dict(claude=["cracked", "breadth", "teamwork"], character=["breadth", "teamwork", "startups"], record=["volume", "chips_share", "alumni"])))

# each group is named after what its universities score highest or lowest on once the overall level is removed, in this order
SUBJECTS["cs"]["groups"] = [("theory", 1, "Theory and contests"), ("systems", 1, "Systems builders"), ("ai_build", 1, "AI product makers"), ("breadth", 1, "Broad and research-minded")]
SUBJECTS["eee"]["groups"] = [("research", 1, "Close to physics"), ("teamwork", 1, "Hands-on team players"), ("startups", 1, "Careers and start-ups"), ("pressure", 1, "Rigorous and classical")]
# a closer look at one strand: Claude's aspects against the facts nearest to them ("co:" = people at a group of companies)
SUBJECTS["cs"]["facts"], SUBJECTS["eee"]["facts"] = {}, dict(n_chips="Chip and circuit papers", n_devices="Device and photonics papers", n_power="Power and energy papers", n_comms="Communications papers", n_control="Control and robotics papers")
SUBJECTS["cs"]["focus"] = dict(aspects=["ai", "ai_build", "compute", "ai_labs"], facts=["ai_top", "ai_share", "compute_papers", "co:ai", "co:chips"], pairs=[("ai", "ai_top"), ("compute", "compute_papers"), ("ai_labs", "co:ai")])
SUBJECTS["eee"]["focus"] = dict(aspects=["chips", "devices", "power", "comms", "control", "ai"], facts=["chip_journals", "n_chips", "n_devices", "n_power", "n_comms", "n_control", "co:chips", "co:power"],
                                pairs=[("chips", "chip_journals"), ("devices", "n_devices"), ("power", "n_power"), ("comms", "n_comms"), ("control", "n_control")])

# the seven sciences: aspects from briefs.py; here what they are checked against
def science(key, what, parts, alumni, companies, pairs, sub=None, base=None, company=True, ai=True):
    from briefs import SCIENCES, aspects
    d = SCIENCES[key]; label = dict(aspects(key)); rec = [("volume", f"{what} papers", LOG), ("top10", f"Highly cited {what.lower()} papers", SHARE), ("focus", f"{what} share of all papers", SHARE)]
    rec += [(k + "_share", f"{v} share", SHARE) for k, v in parts.items()] + [(k + "_share", f"{v} share", SHARE) for k, v in (sub or {}).items()] + [("ai_share", "Papers using machine learning", SHARE)] * ai
    rec += [("company", "Papers with companies", SHARE)] * company + [("intl", "Papers with other countries", SHARE), ("alumni", alumni, LOG)]
    SUBJECTS[key] = dict(name=d["name"], short=d["short"], raters=4, record_fn=science_record(list(parts), next(iter(sub or {}), None), base, company, ai), jobs="top_jobs", charts=False, aspects=[(a, l) for a, l in label.items()], record=rec, companies=companies, facts={"n_" + k: v + ": papers" for k, v in {**parts, **(sub or {})}.items()},
                         axes=dict(claude=["cracked", "breadth", "teamwork"], character=["breadth", "teamwork", "startups"], record=["volume", next(iter(parts)) + "_share", "alumni"]), focus=dict(aspects=[a for a, _ in pairs], facts=[f for _, f in pairs], pairs=pairs))


science("biology", "Biology", dict(cells="Molecules & cells", ecology="Evolution & ecology", neuro="Brains & behaviour", microbes="Microbes & immunity"), "Biologists on Wikipedia", ["pharma", "instr", "chem", "ai"],
        [("cells", "n_cells"), ("ecology", "n_ecology"), ("neuro", "n_neuro"), ("microbes", "n_microbes"), ("ai", "n_genomes"), ("top_jobs", "co:pharma")], sub=dict(genomes="Genomics & bioinformatics"))
science("biochemistry", "Biochemistry", dict(structure="Protein structure", enzymes="Enzymes & metabolism", genes="DNA & RNA", drugs="Drugs & receptors", synbio="Engineering & methods"), "Biochemists on Wikipedia", ["pharma", "instr", "chem"],
        [("structure", "n_structure"), ("enzymes", "n_enzymes"), ("genes", "n_genes"), ("drugs", "n_drugs"), ("synbio", "n_synbio"), ("top_jobs", "co:pharma")])
science("chemistry", "Chemistry", dict(physical="Physical chemistry", organic="Organic chemistry", inorganic="Inorganic chemistry & catalysis", analytical="Analytical chemistry", electro="Electrochemistry"), "Chemists on Wikipedia", ["pharma", "chem", "energy", "metals", "instr", "chips"],
        [("theory", "n_physical"), ("organic", "n_organic"), ("inorganic", "n_inorganic"), ("analytical", "n_analytical"), ("green", "n_electro"), ("medicinal", "co:pharma"), ("top_jobs", "co:chem")])
science("physics", "Physics", dict(particles="Particles & nuclei", astro="Astronomy", matter="Condensed matter", quantum="Atoms, light & quantum", stat="Statistical physics", instruments="Instruments"), "Physicists and astronomers on Wikipedia", ["instr", "chips", "aero", "quant", "big", "ai"],
        [("particles", "n_particles"), ("astro", "n_astro"), ("matter", "n_matter"), ("quantum", "n_quantum"), ("experiment", "co:instr"), ("top_jobs", "co:chips")])
science("materials", "Materials", dict(metals="Metals & ceramics", polymers="Polymers", electronic="Electronic materials", chemistry="Materials chemistry", bio="Biomaterials", surfaces="Surfaces & coatings", energy="Batteries, fuel & solar cells"), "Materials scientists on Wikipedia",
        ["metals", "chem", "energy", "chips", "aero", "power", "instr"], [("metals", "n_metals"), ("polymers", "n_polymers"), ("electronic", "n_electronic"), ("energy", "n_energy"), ("bio", "n_bio"), ("top_jobs", "co:chips")], base=["metals", "polymers", "electronic", "chemistry", "bio", "surfaces"])
science("pure-maths", "Pure mathematics", dict(algebra="Algebra & number theory", geometry="Geometry & topology", analysis="Analysis", discrete="Combinatorics & codes"), "Mathematicians on Wikipedia", ["quant", "finance", "big", "ai"],
        [("algebra", "n_algebra"), ("geometry", "n_geometry"), ("analysis", "n_analysis"), ("discrete", "n_discrete"), ("top_jobs", "co:quant")], company=False, ai=False)
science("applied-maths", "Applied mathematics", dict(modelling="Mathematical models", equations="Equations & fluids", numerics="Numerical methods", stats="Statistics", decisions="Decisions & operations"), "Statisticians and applied mathematicians on Wikipedia", ["quant", "finance", "big", "ai", "aero"],
        [("modelling", "n_modelling"), ("mechanics", "n_equations"), ("numerics", "n_numerics"), ("stats", "n_stats"), ("decisions", "n_decisions"), ("top_jobs", "co:finance")])

# added on 29 December 2026: the rest of science and engineering
science("mechanical", "Mechanical engineering", dict(design="Machines & vehicles", solids="Strength & materials", fluids="Heat & fluids", making="Manufacturing", robots="Robots & control"), "Mechanical engineers on Wikipedia", ["cars", "machines", "aero", "power", "energy", "big"],
        [("design", "n_design"), ("solids", "n_solids"), ("fluids", "n_fluids"), ("making", "n_making"), ("robots", "n_robots"), ("top_jobs", "co:cars")])
science("aerospace", "Aerospace engineering", dict(aero="Aerodynamics", propulsion="Engines & rockets", space="Spacecraft & satellites", flight="Aircraft, control & air traffic"), "Aerospace engineers and astronauts on Wikipedia", ["aero", "machines", "cars", "big"],
        [("aero", "n_aero"), ("propulsion", "n_propulsion"), ("space", "n_space"), ("flight", "n_flight"), ("top_jobs", "co:aero")])
science("civil", "Civil engineering", dict(structures="Structures & earthquakes", materials="Concrete & asphalt", ground="Soil, rock & tunnels", water="Water & coasts", transport="Transport", building="Construction & buildings"), "Civil engineers on Wikipedia", ["build", "geo", "util", "energy"],
        [("structures", "n_structures"), ("materials", "n_materials"), ("ground", "n_ground"), ("water", "n_water"), ("transport", "n_transport"), ("top_jobs", "co:build")])
science("chemical-eng", "Chemical engineering", dict(reactions="Reactions & catalysis", separation="Separation & capture", process="Processes & flow", energy="Fuels, hydrogen & batteries"), "Chemical engineers on Wikipedia", ["chem", "energy", "pharma", "food", "metals"],
        [("reactions", "n_reactions"), ("separation", "n_separation"), ("process", "n_process"), ("energy", "n_energy"), ("bio", "co:pharma"), ("top_jobs", "co:chem")])
science("biomedical-eng", "Biomedical engineering", dict(tissue="Tissue & biomaterials", imaging="Medical imaging", movement="Movement & prosthetics", devices="Sensors & devices", neural="Brain interfaces"), "Biomedical engineers on Wikipedia", ["med", "pharma", "instr", "big"],
        [("tissue", "n_tissue"), ("imaging", "n_imaging"), ("movement", "n_movement"), ("devices", "n_devices"), ("neural", "n_neural"), ("top_jobs", "co:med")])
science("industrial", "Industrial engineering", dict(production="Production & factories", supply="Supply chains & logistics", operations="Operations research", quality="Quality & reliability", people="Ergonomics & safety"), "Industrial and systems engineers on Wikipedia", ["cars", "machines", "power", "finance", "food", "big"],
        [("production", "n_production"), ("supply", "n_supply"), ("operations", "n_operations"), ("quality", "n_quality"), ("people", "n_people"), ("top_jobs", "co:finance")])
science("energy", "Energy", dict(nuclear="Nuclear", petroleum="Oil, gas & mining", renewables="Renewables & biofuels", storage="Batteries & hydrogen", systems="Energy systems"), "Nuclear, petroleum, mining and energy engineers on Wikipedia", ["util", "energy", "power", "geo"],
        [("nuclear", "n_nuclear"), ("petroleum", "n_petroleum"), ("renewables", "n_renewables"), ("storage", "n_storage"), ("systems", "n_systems"), ("top_jobs", "co:energy")])
science("earth", "Earth science", dict(rocks="Rocks & geochemistry", quakes="Geophysics", oceans="Oceans", climate="Atmosphere", fossils="Landscapes & fossils"), "Geologists, meteorologists and other earth scientists on Wikipedia", ["geo", "energy", "build"],
        [("rocks", "n_rocks"), ("quakes", "n_quakes"), ("oceans", "n_oceans"), ("climate", "n_climate"), ("fossils", "n_fossils"), ("top_jobs", "co:geo")])
science("environment", "Environmental science", dict(water="Water", pollution="Pollution & waste", climate="Climate change", nature="Ecology & conservation", policy="Policy & management"), "Environmental scientists and ecologists on Wikipedia", ["build", "util", "chem", "energy"],
        [("water", "n_water"), ("pollution", "n_pollution"), ("climate", "n_climate"), ("nature", "n_nature"), ("policy", "n_policy"), ("top_jobs", "co:build")])
science("astronomy", "Astronomy", dict(stars="Stars & galaxies", cosmos="Cosmology & gravity", planets="The Sun & planets", extremes="Black holes & explosions", observing="Telescopes"), "Astronomers on Wikipedia", ["aero", "instr", "big", "ai"],
        [("stars", "n_stars"), ("cosmos", "n_cosmos"), ("planets", "n_planets"), ("extremes", "n_extremes"), ("observing", "n_observing"), ("top_jobs", "co:aero")])
science("statistics", "Statistics", dict(inference="Statistical methods", medical="Medical statistics", society="Surveys & teaching", learning="Statistical learning", money="Forecasting & finance"), "Statisticians on Wikipedia", ["finance", "quant", "pharma", "big", "ai"],
        [("inference", "n_inference"), ("medical", "n_medical"), ("society", "n_society"), ("ai", "n_learning"), ("money", "n_money"), ("top_jobs", "co:finance")])
science("neuroscience", "Neuroscience", dict(molecules="Cells & development", circuits="Senses & hormones", mind="Cognition & behaviour", disease="Brain diseases"), "Neuroscientists and neurologists on Wikipedia", ["pharma", "med", "instr", "ai"],
        [("molecules", "n_molecules"), ("circuits", "n_circuits"), ("mind", "n_mind"), ("disease", "n_disease"), ("neurotech", "co:med"), ("top_jobs", "co:pharma")])
science("pharmacology", "Pharmacology", dict(discovery="Drug discovery", delivery="Drug delivery", action="How drugs work", safety="Toxicology"), "Pharmacologists and pharmacists on Wikipedia", ["pharma", "med", "chem"],
        [("discovery", "n_discovery"), ("delivery", "n_delivery"), ("theory", "n_action"), ("safety", "n_safety"), ("top_jobs", "co:pharma")])
science("agriculture", "Agricultural and food science", dict(crops="Crops & plants", animals="Animals", food="Food science", soil="Soil", forests="Forests & fisheries"), "Agronomists, foresters and food scientists on Wikipedia", ["food", "chem"],
        [("crops", "n_crops"), ("animals", "n_animals"), ("food", "n_food"), ("soil", "n_soil"), ("forests", "n_forests"), ("top_jobs", "co:food")])

# the kinds of reputation, named after what each scores highest on once the overall level is taken out: (aspect, sign, name)
for key, names in {
    "biology": [("ai", 1, "Code and engineering"), ("ecology", 1, "Boots, benches and teamwork"), ("medicine", 1, "On the way to medicine"), ("cells", 1, "Molecular and research-bound")],
    "biochemistry": [("ai", 1, "Numbers and engineering"), ("research", 1, "Research-bound"), ("teamwork", 1, "Team players at the bench"), ("insufferable", 1, "Confident all-rounders")],
    "chemistry": [("insufferable", 1, "Confident all-rounders"), ("green", 1, "Intense, with an eye on energy"), ("organic", 1, "Classical synthesis and research"), ("teamwork", 1, "Team players at the bench")],
    "physics": [("contests", 1, "Theory and olympiads"), ("insufferable", 1, "Confident all-rounders"), ("startups", 1, "Headed for tech"), ("experiment", 1, "Builders and stargazers")],
    "materials": [("theory", 1, "Close to physics"), ("insufferable", 1, "Confident all-rounders"), ("making", 1, "Furnaces and teamwork"), ("pressure", 1, "Metals and long hours")],
    "pure-maths": [("insufferable", 1, "Confident all-rounders"), ("contests", 1, "Contests and computers"), ("theory", 1, "Rigour and research"), ("commonroom", 1, "Chalk and common rooms")],
    "applied-maths": [("top_jobs", 1, "Headed for finance and tech"), ("modelling", 1, "Modellers"), ("pressure", 1, "Contests and long hours"), ("research", 1, "Close to pure maths")],
    "mechanical": [("theory", 1, "Close to physics"), ("startups", 1, "AI and start-ups"), ("solids", 1, "Strength, heat and long hours"), ("workshop", 1, "Workshops and teamwork")],
    "aerospace": [("theory", 1, "Close to physics"), ("startups", 1, "AI and start-ups"), ("pressure", 1, "Engines and long hours"), ("building", 1, "Builders and team players")],
    "civil": [("theory", 1, "Equations and long hours"), ("startups", 1, "Confident all-rounders"), ("ground", 1, "Structures and ground"), ("site", 1, "Sites and teamwork")],
    "chemical-eng": [("startups", 1, "AI and start-ups"), ("breadth", 1, "Close to chemistry"), ("theory", 1, "Equations and long hours"), ("teamwork", 1, "Pilot plants and teamwork")],
    "biomedical-eng": [("pressure", 1, "Algorithms and long hours"), ("breadth", 1, "Broad and research-minded"), ("insufferable", 1, "Confident and entrepreneurial"), ("teamwork", 1, "Builders and team players")],
    "industrial": [("theory", 1, "Close to maths"), ("breadth", 1, "Broad, with AI in mind"), ("teamwork", 1, "Case studies and teamwork"), ("production", 1, "Factories and long hours")],
    "energy": [("theory", 1, "Close to physics"), ("renewables", 1, "Wind, sun and teamwork"), ("startups", 1, "AI and start-ups"), ("petroleum", 1, "Reactors, oil and field work")],
    "earth": [("theory", 1, "Close to physics"), ("rocks", 1, "Rocks, fossils and field work"), ("climate", 1, "Climate and teamwork"), ("startups", 1, "Confident and entrepreneurial")],
    "environment": [("cracked", 1, "Research and long hours"), ("startups", 1, "Clean water and start-ups"), ("policy", 1, "Policy and public life"), ("nature", 1, "Nature and field work")],
    "astronomy": [("pressure", 1, "Theory and long hours"), ("research", 1, "Research and the cosmos"), ("top_jobs", 1, "Headed for tech"), ("observing", 1, "Telescopes and outreach")],
    "statistics": [("theory", 1, "Close to pure maths"), ("contests", 1, "Contests and code"), ("inference", 1, "Methods, medicine and teamwork"), ("money", 1, "Headed for finance")],
    "neuroscience": [("ai", 1, "Models and engineering"), ("research", 1, "Cells, circuits and research"), ("teamwork", 1, "Minds and teamwork"), ("insufferable", 1, "Confident and career-minded")],
    "pharmacology": [("ai", 1, "Numbers and start-ups"), ("biologics", 1, "Biologics and breadth"), ("patients", 1, "Pharmacy and patients"), ("discovery", 1, "Drug discovery at the bench")],
    "agriculture": [("theory", 1, "Theory and research"), ("fieldwork", 1, "Fields and farms"), ("top_jobs", 1, "Headed for the food industry"), ("forests", 1, "Forests and breadth")]}.items():
    SUBJECTS[key]["groups"] = names

# the groups, and the order, in which the menus and the overview list them
GROUPS = [["Computing & maths", "cs", "statistics", "applied-maths", "pure-maths"],
          ["Engineering", "eee", "mechanical", "aerospace", "civil", "chemical-eng", "biomedical-eng", "industrial", "energy", "materials"],
          ["Physical & earth sciences", "physics", "astronomy", "chemistry", "earth", "environment"],
          ["Life sciences", "biology", "biochemistry", "neuroscience", "pharmacology", "agriculture"]]
assert sorted(SUBJECTS) == sorted(k for g in GROUPS for k in g[1:])
SUBJECTS = {k: dict(SUBJECTS[k], group=g[0]) for g in GROUPS for k in g[1:]}


def ready(also=None):
    """The subjects whose page has been built; menus and lists leave out the ones still waiting for data."""
    return [k for k in SUBJECTS if k == also or (Path(__file__).resolve().parents[1] / k / "index.html").exists()]
