"""
The seven science subjects of the students channel: what the students are rated on, and the brief the raters were given.
Computer science and EEE came first; their aspects are in subjects.py and their briefs were written by hand.

    python3 scripts/briefs.py      # writes students/<subject>/data/rater_prompt.md
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MEAL = "how much you'd dread being seated next to them at a meal"
END = lambda beyond: [("breadth", "Interests beyond " + beyond, "interests beyond the subject (other sciences, arts, society)"), ("teamwork", "Teamwork", "collaborative rather than competitive with classmates"),
                      ("pressure", "Workload & pressure", "how heavy and intense the course is")]
RESEARCH = ("research", "Heading for research", "how many head for research (student papers, PhDs)")
STARTUPS = ("startups", "Founding companies", "how many start companies")

# name; short name; who is meant; the genius; nearest = whom to rate where the degree does not exist; note = a rule of its own; aspects: key, label, meaning
SCIENCES = {
    "biology": dict(name="Biology", short="Biology", who="biology students", cracked="finds a new species on the field trip and has its genome assembled by Monday",
        nearest="biochemistry, biomedical, agricultural or environmental science", note="Biology is wide: judge everyone who takes a degree in biological or life sciences, not only the molecular side.",
        aspects=[("theory", "Theory & numbers", "statistics, mathematical models and the big ideas of evolution"), ("cells", "Molecules & cells", "molecular and cell biology, genetics, development"),
                 ("ecology", "Evolution & ecology", "whole organisms, ecosystems, conservation and evolution"), ("neuro", "Brains & behaviour", "neuroscience and animal behaviour"),
                 ("microbes", "Microbes & immunity", "bacteria, viruses, parasites and the immune system"), ("bench", "Bench & boots", "work with their own hands: pipettes, microscopes, nets and muddy boots"),
                 ("ai", "Genomes, code & AI", "bioinformatics, programming and machine learning on biological data"), RESEARCH, ("medicine", "Heading for medicine", "how many use the degree as a way into medicine or another health profession"),
                 STARTUPS, ("top_jobs", "Top biotech & pharma jobs", "how many land jobs at the most selective biotechnology and pharmaceutical companies"), *END("biology")]),
    "biochemistry": dict(name="Biochemistry", short="Biochem", who="biochemistry students", cracked="purifies the protein nobody else could, solves its structure and dreams about its active site",
        nearest="biology, chemistry or biomedical science", note="Where biochemistry is taught within biology, chemistry or medicine, judge the biochemistry side.",
        aspects=[("theory", "Physical chemistry & numbers", "thermodynamics, kinetics and quantitative reasoning"), ("structure", "Protein structures", "X-ray crystallography, cryo-electron microscopy, NMR, how proteins fold"),
                 ("enzymes", "Enzymes & metabolism", "how enzymes work and how cells run their chemistry"), ("genes", "DNA, RNA & editing", "molecular biology, RNA and genome editing"),
                 ("drugs", "Making medicines", "chemical biology, drug discovery and antibodies"), ("synbio", "Engineering biology", "synthetic biology, engineered enzymes and cells, student teams such as iGEM"),
                 ("bench", "At the bench", "lab skill: cloning, purifying, getting an experiment to work"), ("ai", "Code & AI", "bioinformatics, structure prediction and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top biotech & pharma jobs", "how many land jobs at the most selective biotechnology and pharmaceutical companies"), *END("biochemistry")]),
    "chemistry": dict(name="Chemistry", short="Chemistry", who="chemistry students", cracked="makes in three steps what the textbook makes in nine, and knows why it worked",
        nearest="biochemistry, chemical engineering or materials", note="Where chemistry is taught together with chemical engineering, judge the chemistry side.",
        aspects=[("theory", "Quantum & theory", "physical and quantum chemistry, thermodynamics and the maths behind them"), ("organic", "Making molecules", "organic synthesis: mechanisms, total synthesis, new reactions"),
                 ("inorganic", "Metals & solids", "inorganic chemistry, catalysts, frameworks and solids"), ("analytical", "Measuring", "spectroscopy, mass spectrometry and analytical chemistry"),
                 ("medicinal", "Medicines & biology", "medicinal chemistry and chemical biology"), ("green", "Energy & green chemistry", "batteries, solar fuels, plastics and cleaner processes"),
                 ("bench", "At the bench", "lab skill: clean, safe, high-yield work with their own hands"), ("ai", "Computing & AI", "computational chemistry, programming and machine learning for molecules"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top chemical & pharma jobs", "how many land jobs at the most selective chemical, pharmaceutical and energy companies"), *END("chemistry")]),
    "physics": dict(name="Physics", short="Physics", who="physics students", cracked="estimates anything on a napkin to within a factor of two, then builds the experiment to check",
        nearest="engineering physics, electronics or applied mathematics", note="Judge physics students, theorists and experimenters alike, not engineers.",
        aspects=[("theory", "Theory & maths", "quantum mechanics, fields, relativity and the mathematics they need"), ("experiment", "Building experiments", "lasers, vacuum, electronics and detectors: getting hardware to work"),
                 ("particles", "Particles & nuclei", "particle and nuclear physics, big detectors"), ("astro", "Stars & the universe", "astronomy, astrophysics, cosmology and space"),
                 ("matter", "Solids & soft matter", "condensed matter, superconductors, semiconductors, soft matter"), ("quantum", "Quantum & light", "quantum computing, cold atoms, optics and photonics"),
                 ("contests", "Physics contests", "olympiads, and student contests such as PLANCKS and the International Physicists' Tournament"), ("ai", "Computing & AI", "simulation, data analysis and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top tech & trading jobs", "how many land jobs at the most selective technology, trading and engineering firms"), *END("physics")]),
    "materials": dict(name="Materials science", short="Materials", who="materials science students", cracked="looks at the edge of a broken spoon and tells you how it was made and why it snapped",
        nearest="mechanical or chemical engineering, or solid-state physics or chemistry", note="Include metallurgy and materials engineering.",
        aspects=[("theory", "Thermodynamics & theory", "thermodynamics, phase diagrams, mechanics and solid-state physics"), ("metals", "Metals & ceramics", "alloys, steels and ceramics, how they break and how to stop it"),
                 ("polymers", "Polymers & composites", "plastics, rubbers, fibres and composites"), ("electronic", "Electronic materials", "semiconductors, magnets, thin films and two-dimensional materials"),
                 ("energy", "Energy materials", "batteries, solar cells, catalysts and hydrogen"), ("bio", "Materials for the body", "implants, biomaterials and tissue scaffolds"),
                 ("making", "Furnaces & microscopes", "work with their own hands: casting, sintering, 3D printing, electron microscopes"), ("ai", "Computing & AI", "simulation, materials databases and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top materials & chip jobs", "how many land jobs at the most selective chip, battery, aerospace and materials companies"), *END("materials")]),
    "pure-maths": dict(name="Mathematics (pure)", short="Pure maths", who="pure mathematics students", cracked="spots the gap in a published proof on the bus and has filled it before their stop",
        nearest="applied mathematics or statistics", note="Many universities have one mathematics degree. Judge the students who lean towards proofs: algebra, geometry, analysis, logic.",
        aspects=[("theory", "Abstraction & rigour", "how far they go: abstraction, rigour, graduate courses taken as undergraduates"), ("algebra", "Algebra & number theory", "algebra, number theory, representation theory, algebraic geometry"),
                 ("geometry", "Geometry & topology", "topology, differential geometry, manifolds and knots"), ("analysis", "Analysis", "real, complex and functional analysis, dynamical systems, probability as pure mathematics"),
                 ("discrete", "Combinatorics & logic", "combinatorics, graph theory, logic and sets"), ("contests", "Olympiads & contests", "strength in mathematics contests, before and during university"),
                 ("commonroom", "Chalk & common rooms", "student seminars, reading groups, problem sessions and full blackboards"), ("ai", "Computers, proofs & AI", "programming, proof assistants such as Lean, machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top trading & tech jobs", "how many land jobs at the most selective trading and technology firms"), *END("mathematics")]),
    "applied-maths": dict(name="Mathematics (applied)", short="Applied maths", who="applied mathematics students", cracked="models the traffic jam on the way to class and has it solved on paper by the time they arrive",
        nearest="pure mathematics, statistics, engineering or computer science", note="Many universities have one mathematics degree. Judge the students who lean towards modelling, computation, statistics and decisions.",
        aspects=[("theory", "Proof & rigour", "how sound the mathematics underneath is"), ("modelling", "Modelling the world", "turning messy questions from physics, biology or society into equations"),
                 ("numerics", "Numerical maths", "numerical analysis, scientific computing, simulations that can be trusted"), ("stats", "Statistics & probability", "statistics, probability and stochastic processes"),
                 ("mechanics", "Fluids & waves", "differential equations, fluids, mechanics and waves"), ("decisions", "Decisions & money", "optimisation, operations research, game theory and financial mathematics"),
                 ("contests", "Modelling contests", "contests such as the Mathematical Contest in Modeling, data challenges and hackathons"), ("ai", "Machine learning", "the mathematics and practice of machine learning and AI"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top trading & tech jobs", "how many land jobs at the most selective trading, technology and consulting firms"), *END("mathematics")]),
}
FIRST = lambda c: [("cracked", "Technical brilliance", f"freakishly talented, the kind of person who {c}"), ("insufferable", "Hard to sit next to", MEAL)]
aspects = lambda key: [(a, l) for a, l, _ in FIRST(SCIENCES[key]["cracked"]) + SCIENCES[key]["aspects"]]


def brief(d):
    A = FIRST(d["cracked"]) + d["aspects"]; w = d["who"]; field = w[:-len(" students")]
    items = "\n".join(f"{i}. `{a}`: {m}" for i, (a, _, m) in enumerate(A, 1)); n = {16: "sixteen", 15: "fifteen", 17: "seventeen"}[len(A)]
    return f"""# How Claude was asked to rate the {w}

You are one of several independent raters. For each university in your list, rate its **{w}** (bachelor's and master's students, as a group) on {n} aspects, each an integer from 0 to 100, plus how well you know them.

These are your own impressions, from whatever you know about each place: its {field} courses, admissions, student culture, contests, clubs, graduates and reputation among students and employers. It is a light-hearted exercise, but be honest and use the whole scale: 50 is a typical {field} student body at a research university anywhere in the world, 90+ is among the very best (or most extreme) few in the world, below 20 is very low.

{items}
{len(A) + 1}. `know`: how much you actually know about this university's {w} in particular (0 = nothing, you are guessing from the country or the name; 100 = a great deal)

Rules:
- Judge each university by its own {w} and culture. Do not lower or raise a score because of nationality, religion, ethnicity or a stereotype about a country's people. If you have nothing specific on `insufferable` or `teamwork`, stay near 50 and give a low `know`.
- Some universities are strong in one aspect and ordinary in others. Score each aspect on its own. Do not let overall fame, or strength in engineering or computing, stand in for this subject.
- {d['note']}
- If the university has no degree in this subject, rate its nearest students ({d['nearest']}) and give `know` 10 or less.
- Rate every university yourself, one by one, in the order given. Do not write a program, formula or random numbers to produce scores.
- Do not search the web, read any other file, or look at other raters' answers.
"""


if __name__ == "__main__":
    for k, d in SCIENCES.items():
        p = ROOT / k / "data" / "rater_prompt.md"; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(brief(d)); print(k, len(d["aspects"]) + 2, "aspects")
