"""
The research fields of the students channel: who is rated, on what, and the brief the raters were given.
Each field has twelve aspects of its own, then brilliance, dinner company and how much Claude knows.
    python3 fields.py briefs      writes students/<field>/data/rater_prompt.md
"""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
COMMON = [("cracked", "Technical brilliance"), ("insufferable", "Hard to sit next to")]

# aspect: key, label on the page, what the raters were told it means
FIELDS = {
    "mathematical-biology": dict(
        name="Mathematical biology", who="mathematical biologists", about="mathematical and theoretical biology",
        cracked="proves the theorem on Monday, fits it to the data on Tuesday and talks the biologist round on Wednesday",
        aspects=[
            ("dynamics", "Differential equations", "ordinary, delay and partial differential equations, bifurcations, dynamical systems"),
            ("stochastic", "Chance", "stochastic processes: branching, coalescents, noise in genes and small populations"),
            ("epidemics", "Epidemics", "models of how infections spread and how to stop them"),
            ("evolution", "Evolution & games", "population genetics, phylogenetics, evolutionary game theory"),
            ("ecology", "Ecology", "populations, food webs, movement, conservation"),
            ("cancer", "Cancer & immune models", "tumour growth, treatment schedules, viruses and immune cells inside one body"),
            ("networks", "Networks & control", "gene, reaction and metabolic networks, systems biology, control theory"),
            ("patterns", "Patterns & mechanics", "Turing patterns, morphogenesis, tissue mechanics, biological fluids"),
            ("neuro", "Neurons & rhythms", "theoretical neuroscience, oscillators, heart and body clocks"),
            ("wetlab", "At home in a wet lab", "works side by side with experimenters and with real, messy data"),
            ("impact", "Models people used", "models that governments, clinicians, farmers or conservationists acted on"),
            ("simple", "Spherical cows", "how happily they strip an animal down to one equation: 0 = adds every detail, 100 = one variable is plenty"),
        ]),
    "theoretical-physics": dict(
        name="Theoretical physics", who="theoretical physicists", about="theoretical physics",
        cracked="derives it at the blackboard without notes and spots the sign error in everyone else's paper",
        aspects=[
            ("strings", "Strings & quantum gravity", "string theory, holography, black hole information, quantum gravity"),
            ("particles", "Particles & fields", "the Standard Model and beyond, QCD, scattering amplitudes, lattice field theory"),
            ("cosmology", "Gravity & cosmology", "general relativity, gravitational waves, dark matter, inflation, the early universe"),
            ("matter", "Quantum matter", "condensed matter theory: topological phases, strongly correlated electrons, cold atoms"),
            ("statmech", "Statistical physics", "statistical mechanics, disordered systems, soft and active matter, complexity"),
            ("qinfo", "Quantum information", "entanglement, quantum computing, error correction, foundations"),
            ("maths", "Close to pure maths", "mathematical physics: geometry, conformal field theory, theorems with proofs"),
            ("computation", "Close to the computer", "large simulations, tensor networks, lattice, machine learning"),
            ("experiment", "Close to experiment", "talks to experimenters every week and makes predictions they can test"),
            ("visitors", "A crossroads", "visitors, workshops and schools: how many of the world's theorists pass through each year"),
            ("leavers", "Leaving for finance & AI", "how many of its PhDs and postdocs end up at trading firms, technology companies and AI labs"),
            ("chalk", "Chalk, not code", "how much of the work still happens on a blackboard: 0 = all code, 100 = all chalk"),
        ]),
    "cell-immunology": dict(
        name="Cell immunology", who="cell immunologists", about="cellular immunology: the cells of the immune system and how they work together",
        cracked="gates a forty-colour panel by eye and still breeds a triple knockout on schedule",
        aspects=[
            ("macrophages", "Macrophages", "macrophages and monocytes: where they come from, what they eat, what they turn into"),
            ("dendritic", "Dendritic cells", "the cells that show antigens to T cells"),
            ("neutrophils", "Neutrophils", "neutrophils and the other granulocytes: traps, swarms, eosinophils, mast cells"),
            ("sensing", "Danger sensing", "Toll-like receptors, inflammasomes, cGAS and STING, inflammatory cell death"),
            ("mucosal", "Barriers", "gut, lung and skin immunity, the microbiome, innate lymphoid cells"),
            ("infection", "Infection", "bacteria, viruses, fungi and parasites against immune cells"),
            ("tumour", "Cancer", "immune cells in and around tumours"),
            ("autoimmunity", "Autoimmunity & allergy", "when immune cells attack the body or overreact"),
            ("cytometry", "Counting cells", "flow, spectral and mass cytometry: machines, colours and gating"),
            ("singlecell", "Single cells & code", "single-cell sequencing, atlases and computation"),
            ("mice", "Mouse work", "mouse genetics and experiments in living animals"),
            ("human", "Human work", "patients, volunteers and human tissue"),
        ]),
    "t-cells": dict(
        name="T cell biology", who="T cell biologists", about="T cells",
        cracked="keeps a crystal structure, a mouse colony and a thirty-colour panel going at the same time",
        aspects=[
            ("tcr", "The receptor", "the T cell receptor: its genes, its repertoire and its signals"),
            ("thymus", "The thymus", "how T cells are made and selected"),
            ("structure", "Reading peptides", "how the receptor recognises a peptide on MHC: structures, affinity, forces, models"),
            ("exhaustion", "Exhaustion & checkpoints", "T cells that give up in cancer and long infections, PD-1, CTLA-4 and how to revive them"),
            ("memory", "Memory", "long-lived protection, including T cells that stay in the tissues"),
            ("treg", "Regulatory T cells", "the T cells that keep the peace: Foxp3 and tolerance"),
            ("helper", "Helper T cells", "the CD4 side: Th1, Th2, Th17 and follicular helpers"),
            ("metabolism", "Metabolism", "what T cells eat and how it decides their fate"),
            ("engineering", "Engineered T cells", "CAR-T and TCR-T cells, genome editing"),
            ("trials", "In the clinic", "treating people: trials of T cell therapies, checkpoint drugs and vaccines"),
            ("unconventional", "Unconventional T cells", "gamma-delta T cells, MAIT cells, NKT cells"),
            ("imaging", "Watching them move", "microscopy of T cells crawling, scanning and killing"),
        ]),
    "b-cells": dict(
        name="B cell biology", who="B cell biologists", about="B cells and antibodies",
        cracked="clones an antibody from a single cell by Friday and knows its CDR3 by heart",
        aspects=[
            ("development", "Growing up", "how B cells are made in the bone marrow and fetal liver, and how that goes wrong in leukaemia"),
            ("bcr", "The receptor", "the B cell receptor: its signals, tolerance, BTK"),
            ("germinal", "Germinal centres", "where B cells mutate, compete and get help from T cells"),
            ("diversification", "Rewriting antibody genes", "V(D)J recombination, AID, somatic hypermutation, class switching"),
            ("plasma", "Plasma cells", "the cells that pour out antibodies for decades, and myeloma"),
            ("antibodies", "Antibodies up close", "antibody structures and broadly neutralising antibodies against HIV, influenza, malaria and coronaviruses"),
            ("vaccines", "Vaccines", "designing vaccines backwards from antibodies, and following what they do in people"),
            ("autoimmunity", "Autoimmunity", "B cells that turn on the body: lupus, arthritis, multiple sclerosis, and removing them"),
            ("lymphoma", "Lymphoma & CLL", "cancers of mature B cells"),
            ("repertoire", "Repertoires & code", "sequencing and computing millions of antibody genes"),
            ("engineering", "Targets & tools", "CAR-T cells and bispecific antibodies against B cells, engineered B cells"),
            ("patients", "Rare immune disease", "people born unable to make normal antibodies"),
        ]),
    "nk-cells": dict(
        name="NK cell biology", who="NK cell biologists", about="natural killer (NK) cells",
        cracked="keeps eight donors' NK cells alive over Christmas and can name every receptor on them",
        aspects=[
            ("missing_self", "Missing self", "the receptors that hold NK cells back when a cell shows its HLA: missing self, KIR, Ly49, NKG2A"),
            ("activating", "Triggers", "the receptors that set them off: NKG2D, NKp30, NKp44, NKp46, DNAM-1, CD16, and the stress signals they see"),
            ("education", "Education", "how NK cells are tuned by the body they grow up in: licensing, arming, tolerance"),
            ("memory", "Memory", "NK cells that remember: after cytomegalovirus, cytokines or skin sensitisers"),
            ("ilc", "Innate lymphoid cousins", "the wider family, ILC1, ILC2 and ILC3, and how NK cells develop"),
            ("killing", "The act of killing", "the synapse, granules, perforin and granzyme, watched under a microscope"),
            ("cytokines", "Cytokines & fuel", "what wakes, feeds or starves them: IL-2, IL-12, IL-15, IL-18, TGF-beta, metabolism"),
            ("uterine", "The womb", "NK cells of the womb and placenta, and pregnancy"),
            ("virus", "Viruses", "NK cells against cytomegalovirus, HIV, influenza and hepatitis"),
            ("tumour", "Cancer & transplants", "NK cells against leukaemia and solid tumours, and in stem cell transplants"),
            ("engineering", "Living medicines", "CAR-NK cells, engagers, and growing enough cells for patients"),
            ("genetics", "KIR & HLA genetics", "the genetics of KIR and HLA, inherited NK cell deficiencies, genomics"),
        ]),
}


# short names, where the full one would read oddly on a button
NAMES = {**{k: d["name"] for k, d in FIELDS.items()}, "t-cells": "T cells", "b-cells": "B cells", "nk-cells": "NK cells", "cs": "Computer science students", "eee": "Electrical engineering students"}


def brief(f):
    d = FIELDS[f]; n = len(d["aspects"])
    rows = [f"1. `cracked`: freakishly good, the kind of person who {d['cracked']}", "2. `insufferable`: how much you'd dread being seated next to them at a conference dinner"]
    rows += [f"{i}. `{k}`: {t}" for i, (k, _, t) in enumerate(d["aspects"], 3)]
    rows += [f"{n + 3}. `know`: how much you actually know about this place's {d['who']} in particular (0 = nothing, you are guessing from the name or the country; 100 = a great deal)"]
    return f"""# How Claude was asked to rate the {d['who']}

You are one of several independent raters. For each place in your list, rate its **{d['who']}**, everyone there who works on {d['about']}, from PhD students to group leaders, as one group, on {n + 2} aspects, each an integer from 0 to 100, plus how well you know them.

These are your own impressions, from whatever you know about each place: its papers, methods, courses, meetings and reputation in the field. It is a light-hearted exercise, but be honest and use the whole scale: 50 is a typical group of {d['who']} at a serious research institution anywhere in the world, 90+ is among the very best (or most extreme) few in the world, below 20 is very low.

""" + "\n".join(rows) + f"""

Rules:
- Rate the group as a whole. Do not name, or judge, any single person.
- Judge each place by its own work in this field, not by its overall fame. A famous university can be ordinary here, and a small institute can lead.
- Most places are strong in two or three aspects and ordinary or absent in others. Score each aspect on its own.
- Do not lower or raise a score because of nationality, religion, ethnicity or a stereotype about a country's people. If you have nothing specific on `insufferable`, stay near 50.
- If you don't know of anyone there who works on {d['about']}, give your best guess and a `know` of 10 or less.
- Rate every place yourself, one by one, in the order given. Do not write a program, formula or random numbers to produce scores.
- Do not search the web, read any other file, or look at other raters' answers.
"""


def switch(cur, up):
    """The row of links on every subject page: the overview, the two student subjects, the six research fields."""
    from subjects import SUBJECTS
    L = [("hub", "", "All subjects")] + [(k, k + "/", d["name"]) for k, d in {**SUBJECTS, **FIELDS}.items()]
    return "".join(f'<a href="{up}{p}"{" aria-current=page" if k == cur else ""} data-k="{k}">{l}</a>' for k, p, l in L)


if __name__ == "__main__" and sys.argv[1:] == ["briefs"]:
    for f in FIELDS:
        p = HERE / f / "data"; (p / "ratings").mkdir(parents=True, exist_ok=True)
        (p / "rater_prompt.md").write_text(brief(f)); print(f, len(FIELDS[f]["aspects"]))
