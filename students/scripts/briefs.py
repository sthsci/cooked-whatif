"""
The science and engineering subjects of the students channel: what the students are rated on, and the brief the raters were given.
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
    # added on 29 December 2026: the rest of science and engineering
    "mechanical": dict(name="Mechanical engineering", short="Mech eng", who="mechanical engineering students", cracked="hears a rattle from across the room, names the worn bearing and has a better one machined by dinner",
        nearest="aerospace, manufacturing, materials or civil engineering", note="Include manufacturing, automotive and mechatronic engineering. Aerospace engineering is a subject of its own.",
        aspects=[("theory", "Mechanics & maths", "statics, dynamics, thermodynamics and the mathematics behind them"), ("design", "Machines & design", "mechanisms, engines, gears, vehicles: turning an idea into a drawing that works"),
                 ("solids", "Strength & fracture", "stress, vibration, fatigue: knowing when and why things break"), ("fluids", "Heat & fluids", "flow, heat transfer, combustion and refrigeration"),
                 ("making", "Manufacturing", "machining, forming, welding, 3D printing and production"), ("robots", "Robots & control", "robotics, mechatronics and control"),
                 ("workshop", "In the workshop", "work with their own hands: lathes, prototypes, student race cars and robots"), ("ai", "Simulation & AI", "finite elements, flow simulation, programming and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top engineering jobs", "how many land jobs at the most selective car, machine, energy and technology companies"), *END("engineering")]),
    "aerospace": dict(name="Aerospace engineering", short="Aerospace", who="aerospace engineering students", cracked="watches a paper plane stall once, trims it, and it leaves the building",
        nearest="mechanical engineering, physics or electronics", note="Include aeronautical, space and aviation engineering, but not training to be a pilot.",
        aspects=[("theory", "Mechanics & maths", "fluid and flight mechanics, orbits and the mathematics behind them"), ("aero", "Aerodynamics", "wings, drag, turbulence, wind tunnels"),
                 ("propulsion", "Engines & rockets", "jet engines, rockets, combustion, electric propulsion"), ("structures", "Light structures", "airframes, composites, flutter and fatigue"),
                 ("space", "Spacecraft & orbits", "satellites, space missions and orbital mechanics"), ("flight", "Flight & drones", "flight control, navigation, drones and air traffic"),
                 ("building", "Building things that fly", "work with their own hands: student rockets, CubeSats, gliders and drones"), ("ai", "Simulation & AI", "flow simulation, autonomy, programming and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top aerospace jobs", "how many land jobs at the most selective aircraft, engine and space companies and agencies"), *END("engineering")]),
    "civil": dict(name="Civil engineering", short="Civil eng", who="civil engineering students", cracked="walks over a footbridge, counts the sway and tells you what the designer left out",
        nearest="architecture, environmental or mechanical engineering", note="Include structural, geotechnical, water and transport engineering, but not architecture.",
        aspects=[("theory", "Mechanics & maths", "structural mechanics, hydraulics and the mathematics behind them"), ("structures", "Bridges & towers", "structural design, earthquakes, wind"),
                 ("materials", "Concrete & steel", "concrete, asphalt, timber, and how to make them last with less carbon"), ("ground", "Soil & tunnels", "foundations, slopes, dams and tunnels"),
                 ("water", "Water & coasts", "rivers, floods, coasts, supply and drainage"), ("transport", "Roads, rail & cities", "transport, traffic and the running of a city"),
                 ("site", "On site", "work with their own hands and boots: surveying, labs, bridge-building and concrete-canoe contests"), ("ai", "Digital models & AI", "building information models, simulation, sensors and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top design & building jobs", "how many land jobs at the most selective engineering consultancies and contractors"), *END("engineering")]),
    "chemical-eng": dict(name="Chemical engineering", short="Chem eng", who="chemical engineering students", cracked="sees the coffee machine as a leaching column and improves the yield by a third",
        nearest="chemistry, materials, mechanical or environmental engineering", note="Include process and biochemical engineering. Where it is taught together with chemistry, judge the engineering side.",
        aspects=[("theory", "Transport & thermodynamics", "heat, mass and momentum, equilibria, kinetics and the maths behind them"), ("reactions", "Reactors & catalysis", "reaction engineering and catalysts"),
                 ("separation", "Separating things", "distillation, membranes, adsorption and carbon capture"), ("process", "Plants & control", "process design, scale-up, control and safety"),
                 ("bio", "Cells as factories", "fermentation, bioprocesses and making medicines"), ("energy", "Fuels & batteries", "hydrogen, biofuels, batteries and electrochemistry"),
                 ("lab", "In the pilot plant", "work with their own hands: rigs, columns, pumps and student contests such as Chem-E-Car"), ("ai", "Simulation & AI", "process simulation, optimisation, programming and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top chemical & energy jobs", "how many land jobs at the most selective chemical, energy, pharmaceutical and consumer-goods companies"), *END("engineering")]),
    "biomedical-eng": dict(name="Biomedical engineering", short="Biomed eng", who="biomedical engineering students", cracked="borrows a hairdryer motor and a pressure sensor and returns with a working ventilator",
        nearest="electronics, mechanical engineering, materials or biomedical science", note="Include bioengineering and medical engineering, but not medicine and not laboratory biomedical science.",
        aspects=[("theory", "Maths & physiology", "signals, mechanics and modelling, applied to how a body works"), ("tissue", "Tissue & implants", "biomaterials, scaffolds, growing tissue"),
                 ("imaging", "Seeing inside", "MRI, CT, ultrasound, optical imaging and image analysis"), ("movement", "Bones & movement", "biomechanics, prosthetics and rehabilitation robots"),
                 ("devices", "Sensors & devices", "biosensors, wearables, microfluidics and medical instruments"), ("neural", "Wires & brains", "neural engineering, brain interfaces, stimulation"),
                 ("building", "Building prototypes", "work with their own hands: devices, circuits, cells and hospital visits"), ("ai", "Code & AI", "programming and machine learning on medical data"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top medical-technology jobs", "how many land jobs at the most selective device, imaging and biotechnology companies"), *END("engineering")]),
    "industrial": dict(name="Industrial engineering", short="Industrial", who="industrial engineering students", cracked="stands in a queue for two minutes and works out how to halve it",
        nearest="mechanical engineering, management science or applied mathematics", note="Include production, systems and operations engineering, and engineering management where it is taught as engineering.",
        aspects=[("theory", "Maths & probability", "optimisation theory, probability and statistics"), ("operations", "Finding the best plan", "operations research: scheduling, routing, decisions"),
                 ("production", "Factories", "production systems, automation, smart factories"), ("supply", "Supply chains", "logistics, inventories, transport and ports"),
                 ("quality", "Quality & reliability", "statistical process control, maintenance, risk"), ("people", "People at work", "ergonomics, safety and how people and machines share a job"),
                 ("cases", "Cases & contests", "case competitions, factory projects, simulation games"), ("ai", "Data & AI", "simulation, data analysis and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top operations & consulting jobs", "how many land jobs at the most selective manufacturers, logistics firms, technology companies and consultancies"), *END("engineering")]),
    "energy": dict(name="Energy & nuclear engineering", short="Energy", who="energy engineering students", cracked="reads the electricity meter and tells you what is on in every room",
        nearest="mechanical, electrical, chemical or mining engineering", note="Energy is several degrees under one name: include nuclear, petroleum, mining and renewable energy engineering.",
        aspects=[("theory", "Thermodynamics & maths", "thermodynamics, reactor or reservoir physics and the mathematics behind them"), ("nuclear", "Nuclear", "reactors, fuel, radiation, fusion"),
                 ("petroleum", "Oil, gas & mining", "reservoirs, drilling, mines and minerals"), ("renewables", "Sun, wind & water", "solar, wind, hydro, geothermal and wave power"),
                 ("storage", "Storage & hydrogen", "batteries, hydrogen and fuel cells"), ("systems", "Whole systems", "grids, markets, efficiency, and how a country gets off carbon"),
                 ("field", "Rigs & reactors", "work with their own hands: teaching reactors, rigs, turbines, field camps"), ("ai", "Simulation & AI", "simulation, forecasting, programming and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top energy jobs", "how many land jobs at the most selective energy companies, utilities and laboratories"), *END("engineering")]),
    "earth": dict(name="Earth sciences", short="Earth", who="earth science students", cracked="picks a pebble off the beach and tells you which mountain range it used to be",
        nearest="geography, environmental science, civil or mining engineering", note="Include geology, geophysics, oceanography and atmospheric science.",
        aspects=[("theory", "Physics & numbers", "geophysics, fluid dynamics, geochemistry and the maths behind them"), ("rocks", "Rocks & minerals", "petrology, geochemistry, ore and hydrocarbons"),
                 ("quakes", "Quakes & volcanoes", "earthquakes, volcanoes, plates and the deep Earth"), ("oceans", "Oceans", "physical, chemical and biological oceanography"),
                 ("climate", "Weather & climate", "atmosphere, ice and climate, now and long ago"), ("fossils", "Fossils & landscapes", "palaeontology, sediments, rivers and glaciers"),
                 ("fieldwork", "Hammer & boots", "fieldwork: mapping, ships, camps, any weather"), ("ai", "Satellites, code & AI", "remote sensing, seismic data, modelling and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top energy, mining & survey jobs", "how many land jobs at the most selective energy and mining companies, geological surveys and weather services"), *END("the subject")]),
    "environment": dict(name="Environmental science", short="Environment", who="environmental science students", cracked="tests the stream behind the campus, finds the leak and has it closed within the week",
        nearest="earth science, biology, geography or civil engineering", note="Include environmental engineering and sustainability degrees with a scientific core.",
        aspects=[("theory", "Numbers & systems", "chemistry, statistics and models of how the environment works"), ("water", "Water", "rivers, groundwater, drinking water and sewage"),
                 ("pollution", "Pollution & cleaning up", "air quality, toxic chemicals, plastics, waste and clean technology"), ("climate", "Climate change", "carbon, climate impacts and adaptation"),
                 ("nature", "Nature & conservation", "ecosystems, land use, protecting species"),
                 ("policy", "Policy & action", "law, economics, campaigning: getting something done"), ("fieldwork", "Field & lab", "work with their own hands: sampling, sensors, muddy boots"),
                 ("ai", "Data & AI", "mapping, satellites, programming and machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top environment jobs", "how many land jobs at the most selective environmental consultancies, agencies, charities and utilities"), *END("the subject")]),
    "astronomy": dict(name="Astronomy", short="Astronomy", who="astronomy students", cracked="notices the odd wiggle in last night's data and has a planet by breakfast",
        nearest="physics or space science", note="Many universities teach astronomy inside physics. Judge the students who lean towards astronomy, astrophysics and space science.",
        aspects=[("theory", "Theory & maths", "gravity, plasma, radiation and the mathematics they need"), ("stars", "Stars & galaxies", "how stars and galaxies are born, live and die"),
                 ("cosmos", "The whole universe", "cosmology, dark matter, the first light"), ("planets", "The Sun & planets", "the Sun, the solar system, exoplanets, the search for life"),
                 ("extremes", "Black holes & bangs", "black holes, neutron stars, supernovae and gravitational waves"),
                 ("observing", "At the telescope", "observing nights, instruments and access to large telescopes"), ("ai", "Code & AI", "data pipelines, simulations and machine learning"), RESEARCH, STARTUPS,
                 ("outreach", "Sharing the sky", "public nights, planetariums, talks and clubs"), ("top_jobs", "Top space & tech jobs", "how many land jobs at the most selective space agencies, observatories and technology companies"), *END("astronomy")]),
    "statistics": dict(name="Statistics", short="Statistics", who="statistics students", cracked="glances at the chart in the newspaper and asks, politely, about the denominator",
        nearest="mathematics, econometrics, data science or biostatistics", note="Include data science degrees taught by statisticians. Many universities teach statistics inside mathematics: judge the students who lean towards it.",
        aspects=[("theory", "Probability & proof", "measure, probability and the theory of inference"), ("inference", "Methods", "regression, Bayesian methods, causal inference and good design"),
                 ("medical", "Medicine & trials", "biostatistics, clinical trials and epidemiology"), ("society", "Surveys & society", "sampling, official statistics, social and economic data"),
                 ("money", "Forecasts & finance", "time series, risk, insurance"), ("ai", "Machine learning & AI", "statistical learning, large models and their mathematics"),
                 ("computing", "Code & software", "R, Python and software other people use"), ("contests", "Data contests", "datathons, Kaggle and forecasting tournaments"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top data & trading jobs", "how many land jobs at the most selective technology, pharmaceutical, insurance and trading firms"), *END("statistics")]),
    "neuroscience": dict(name="Neuroscience", short="Neuro", who="neuroscience students", cracked="hears one neuron crackle on the loudspeaker and tells you what the animal is looking at",
        nearest="psychology, biology or biomedical science", note="Include cognitive neuroscience, but judge psychology students only where there is nothing closer.",
        aspects=[("theory", "Theory & models", "computational neuroscience, statistics and the mathematics of circuits"), ("molecules", "Cells & synapses", "molecules, synapses, ion channels, development"),
                 ("circuits", "Circuits & senses", "how networks of cells see, hear, move and remember"), ("mind", "Mind & behaviour", "thinking, feeling and language, with brain scans and experiments"),
                 ("disease", "Brain diseases", "dementia, stroke, psychiatry and how to treat them"), ("neurotech", "Tools & implants", "optogenetics, electrodes, imaging and brain interfaces"),
                 ("bench", "At the rig", "work with their own hands: electrodes, microscopes, patience"), ("ai", "Code & AI", "data analysis, neural networks of both kinds"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top biotech & tech jobs", "how many land jobs at the most selective biotechnology, pharmaceutical and technology companies"), *END("neuroscience")]),
    "pharmacology": dict(name="Pharmacology & pharmacy", short="Pharma", who="pharmacology and pharmacy students", cracked="reads the back of the medicine box and spots the one interaction everybody missed",
        nearest="chemistry, biochemistry or biomedical science", note="Include pharmacy, pharmaceutical science and toxicology, but not medicine.",
        aspects=[("theory", "Kinetics & chemistry", "dose and response, pharmacokinetics and medicinal chemistry"), ("discovery", "Finding drugs", "targets, screening, natural products, drug design"),
                 ("delivery", "Getting drugs there", "formulation, delivery, tablets, nanoparticles"), ("biologics", "Antibodies & vaccines", "protein drugs, vaccines, gene and cell therapy"),
                 ("safety", "Side effects & poisons", "toxicology and drug safety"),
                 ("patients", "With patients", "clinical pharmacy: advising patients, wards and community pharmacies"), ("bench", "At the bench", "lab skill: assays, cells, analysis"), ("ai", "Code & AI", "modelling, drug design by computer, health data"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top pharma jobs", "how many land jobs at the most selective pharmaceutical companies and regulators"), *END("the subject")]),
    "agriculture": dict(name="Agricultural & food science", short="Agri & food", who="agricultural and food science students", cracked="rubs the soil between two fingers and tells you what to plant and when it will rain",
        nearest="biology, environmental science or food technology", note="Include agronomy, animal science, forestry, horticulture and food science, but not veterinary medicine.",
        aspects=[("theory", "Genetics & numbers", "genetics, statistics, chemistry and field trials done right"), ("crops", "Crops & plants", "breeding, agronomy, plant diseases"),
                 ("animals", "Animals & fish", "livestock, poultry, aquaculture and their welfare"), ("food", "Food", "food chemistry, processing, safety, taste"),
                 ("soil", "Soil & water", "soil, irrigation, fertiliser and erosion"), ("forests", "Forests & land", "forestry, landscapes and farming with nature"),
                 ("fieldwork", "Farm & field", "work with their own hands: farms, greenhouses, tractors, early mornings"), ("ai", "Precision farming & AI", "drones, sensors, genomics, machine learning"), RESEARCH, STARTUPS,
                 ("top_jobs", "Top food & farming jobs", "how many land jobs at the most selective food, seed and farm-technology companies and institutes"), *END("the subject")]),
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
