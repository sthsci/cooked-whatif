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
    "particle-physics": dict(
        name="Particle physics", who="particle physicists", about="particle physics: experiments, detectors and the theory that goes with them",
        cracked="spots a three-sigma bump at breakfast and has found the loose cable behind it by lunch",
        aspects=[
            ("higgs", "The Higgs & new particles", "the Higgs boson, W, Z and top quark, and the hunt for new particles at the LHC"),
            ("flavour", "Flavour & antimatter", "beauty, charm and strange quarks, rare decays, and why matter won over antimatter"),
            ("qcd", "Quarks, gluons & hot soup", "jets, the inside of the proton, heavy ions and the quark-gluon plasma"),
            ("neutrinos", "Neutrinos", "oscillations, masses, reactors and beams, neutrinoless double beta decay"),
            ("dark", "Dark matter hunts", "xenon, argon and germanium deep underground, axions and other light things"),
            ("precision", "Small and precise", "big questions at low energy: muon g-2, electric dipole moments, rare muon and kaon decays"),
            ("sky", "Particles from the sky", "cosmic rays, gamma rays and neutrino telescopes"),
            ("detectors", "Building detectors", "silicon trackers, calorimeters, photosensors and liquid argon, down to soldering in a cavern"),
            ("data", "Triggers & machine learning", "deciding in microseconds which collisions to keep, the computing grid, neural networks"),
            ("accelerators", "Accelerators", "magnets, beams, plasma acceleration and the next collider"),
            ("theory", "Theory next door", "phenomenologists and lattice theorists who tell the experimenters where to look"),
            ("crowd", "One name in 3,000", "how much of their work comes out of giant collaborations: 0 = their own experiment on a table, 100 = all of it with thousands of co-authors"),
        ]),
    "polymers": dict(
        name="Polymer science", who="polymer scientists", about="polymers: making, understanding and using long molecules",
        cracked="makes every chain in the flask the same length and can tell you how they will tangle",
        aspects=[
            ("synthesis", "Growing chains", "controlled polymerisation: ATRP, RAFT, ring-opening and metathesis, exact lengths and sequences"),
            ("catalysis", "Catalysts for plastics", "Ziegler-Natta and metallocene catalysts, polyolefins, stereochemistry"),
            ("physics", "Chain physics", "entanglement, reptation, scaling laws, glasses; theory and simulation"),
            ("blocks", "Self-assembly", "block copolymers, micelles and patterns a few nanometres wide"),
            ("gels", "Gels & rubbers", "hydrogels, elastomers and networks that stretch, swell or heal"),
            ("strength", "Flow & strength", "rheology, processing, fibres, composites, 3D printing, how plastics break"),
            ("conducting", "Plastics that conduct", "conjugated polymers, organic electronics, ion-conducting polymers"),
            ("bio", "Polymers in the body", "biomaterials, drug carriers, peptides and tissue scaffolds"),
            ("membranes", "Membranes", "polymers that separate water, gases or ions"),
            ("recycling", "After the bin", "chemical recycling, degradable and plant-based plastics, microplastics"),
            ("industry", "From flask to factory", "work with companies: patents, scale-up, products you can hold"),
            ("flask", "Flask or formula", "where the work happens: 0 = all equations and simulations, 100 = all hands in the flask"),
        ]),
    "optoelectronics": dict(
        name="Optoelectronic nanomaterials", who="optoelectronics researchers", about="nanomaterials that turn electricity into light and light into electricity: OLEDs, quantum dots, solar cells, detectors",
        cracked="makes a film thirty nanometres thick glow and can say where every lost photon went",
        aspects=[
            ("oled", "OLEDs", "organic light-emitting diodes: phosphorescence, delayed fluorescence, the blue that will not last"),
            ("dots", "Quantum dots", "colloidal nanocrystals whose size sets their colour, and the displays made with them"),
            ("perovskites", "Perovskites", "halide perovskite solar cells and light emitters, and keeping them alive"),
            ("plastic", "Plastic solar cells", "organic photovoltaics: donors, acceptors and how they mix"),
            ("flat", "Flat materials", "graphene and other sheets a few atoms thick, and their excitons"),
            ("nitrides", "Nanowires & nitrides", "gallium nitride, micro-LEDs, III-V nanowires, small lasers"),
            ("detectors", "Detectors & cameras", "photodetectors, image sensors, infrared and X-ray detection"),
            ("nanophotonics", "Shaping light", "plasmonics, metasurfaces, photonic crystals, optical cavities"),
            ("spectroscopy", "Catching excitons", "ultrafast spectroscopy and the physics of charge and energy transfer"),
            ("chemistry", "New molecules & inks", "designing and making the dyes, ligands and inks"),
            ("devices", "Devices that last", "whole devices: efficiency, lifetime, flexible and large areas"),
            ("factory", "Into your phone", "companies, patents, display and solar makers, certified records"),
        ]),
    "nanocatalysis": dict(
        name="Nanocatalysis", who="nanocatalysis researchers", about="catalysts made of nanoparticles, clusters and single atoms",
        cracked="counts the atoms on a nanoparticle and knows which twelve of them do the work",
        aspects=[
            ("particles", "Shaping particles", "making nanoparticles of a chosen size, shape and alloy"),
            ("single", "Single atoms", "single-atom catalysts and tiny clusters"),
            ("oxygen", "Fuel cells", "oxygen reduction, platinum alloys, hydrogen fuel cells"),
            ("water", "Splitting water", "hydrogen and oxygen evolution, electrolysers"),
            ("carbon", "Second life for CO2", "turning carbon dioxide into fuels and chemicals"),
            ("nitrogen", "Ammonia & nitrates", "ammonia, nitrates and the rivals of the Haber-Bosch process"),
            ("light", "Catalysis by light", "photocatalysis, titanium dioxide, plasmonic catalysts"),
            ("pores", "Zeolites & frameworks", "zeolites, metal-organic and covalent frameworks, particles in cages"),
            ("thermal", "Heat & pressure", "classic heterogeneous catalysis: methane, syngas, exhaust gas, selective hydrogenation"),
            ("theory", "Computed catalysts", "density functional theory, volcano plots, descriptors, machine learning"),
            ("operando", "Watching it work", "electron microscopes, X-rays and spectroscopy on a catalyst while it runs"),
            ("reactor", "From gram to tonne", "real reactors, thousands of hours of stability, work with industry"),
        ]),
    "batteries": dict(
        name="Batteries", who="battery researchers", about="batteries",
        cracked="gets a thousand cycles out of a cell that should have died after ten, and can say why",
        aspects=[
            ("cathodes", "Cathodes", "layered oxides, iron phosphate, lithium-rich and disordered materials"),
            ("anodes", "Anodes", "graphite, silicon, lithium metal and its dendrites"),
            ("electrolytes", "Electrolytes", "solvents, salts and additives, and the thin skin that forms on the electrode"),
            ("solid", "Solid-state batteries", "sulfides, oxides and polymers that conduct ions"),
            ("sodium", "Beyond lithium", "sodium, potassium, zinc, magnesium and other ions"),
            ("sulfur", "Sulfur & air", "lithium-sulfur and metal-air batteries"),
            ("grid", "For the grid", "redox flow batteries, supercapacitors, long storage"),
            ("inside", "Looking inside", "X-rays, neutrons, NMR and cryo-electron microscopy on working cells"),
            ("modelling", "Models & machine learning", "from atoms to battery packs, and finding materials by computer"),
            ("ageing", "Ageing & safety", "lifetime, fast charging, health forecasts, thermal runaway"),
            ("recycling", "Mines & recycling", "recycling, second lives, cobalt and lithium supply, life-cycle analysis"),
            ("cells", "Cells that ship", "pilot lines, pouch cells, start-ups and carmakers"),
        ]),
    "nanomedicine": dict(
        name="Nanomedicine", who="nanomedicine researchers", about="nanomedicine and drug delivery",
        cracked="gets a particle past the liver, into the right cell and out of the endosome before the coffee is cold",
        aspects=[
            ("rna", "Lipid particles & RNA", "ionisable lipids that carry mRNA and siRNA: vaccines and RNA medicines"),
            ("carriers", "Liposomes & polymers", "liposomes, micelles, polymer particles and polymer-drug conjugates"),
            ("tumour", "Into tumours", "leaky vessels, targeting, and how much of a dose really gets in"),
            ("genes", "Genes & editors", "delivering genes and CRISPR, with viruses or without"),
            ("immune", "Training immunity", "nanoparticle vaccines and particles that steer immune cells"),
            ("barriers", "Past the barriers", "brain, lung, gut and skin: inhaled, oral, microneedles"),
            ("release", "Slow release", "implants, gels and depots that release a drug for months"),
            ("nature", "Borrowed from nature", "exosomes, cell membranes, protein cages, DNA origami"),
            ("imaging", "See & treat", "contrast agents, heat from light or magnets, treatment you can watch"),
            ("fate", "What the body does to it", "protein corona, liver and spleen, toxicity, antibodies against PEG"),
            ("making", "Making it properly", "microfluidics, formulation, quality, manufacturing"),
            ("clinic", "In patients", "trials, approved products, companies founded"),
        ]),
    "cell-cycle": dict(
        name="Cell cycle", who="cell cycle biologists", about="the cell cycle: how a cell copies itself and divides in two",
        cracked="times a mitosis to the minute and can tell from one lagging chromosome what went wrong",
        aspects=[
            ("engine", "The engine", "cyclins and cyclin-dependent kinases, the switches that drive the cycle"),
            ("start", "The decision to divide", "the restriction point, Rb and E2F, quiescence, cell size"),
            ("replication", "Copying DNA", "origins, helicases, replication stress"),
            ("damage", "Damage & repair", "p53, ATM, ATR, DNA repair and when to stop"),
            ("spindle", "The spindle", "microtubules, motors and centrosomes"),
            ("kinetochore", "Wait for everyone", "kinetochores, error correction and the spindle checkpoint"),
            ("chromosomes", "Packing chromosomes", "cohesin, condensin and separase"),
            ("destruction", "Timely destruction", "ubiquitin, APC/C, SCF and the proteasome"),
            ("cytokinesis", "Cutting in two", "the contractile ring and the last cut"),
            ("meiosis", "Eggs & sperm", "meiosis, recombination, ageing eggs"),
            ("cancer", "Cancer & drugs", "wrong chromosome numbers, CDK4/6 inhibitors and other drugs that stop division"),
            ("yeast", "Yeast or human", "which creature they trust: 0 = only human cells, 100 = only yeast"),
        ]),
    "developmental-biology": dict(
        name="Developmental biology", who="developmental biologists", about="developmental biology: how one cell becomes an animal or a plant",
        cracked="spots the mutant embryo from across the room and draws the pathway on the back of the menu",
        aspects=[
            ("axes", "Head from tail", "body axes, morphogens, organisers, gastrulation"),
            ("segments", "Segments & clocks", "somites, Hox genes, the segmentation clock"),
            ("stem", "Stem cells & fate", "pluripotency, lineage decisions, reprogramming"),
            ("dish", "Embryos in a dish", "organoids, gastruloids and embryo models"),
            ("brain", "Building a brain", "neural tube, neurogenesis, neural crest"),
            ("organs", "Hearts, limbs & guts", "how organs form"),
            ("mechanics", "Forces & shape", "tissue mechanics, cell movements, live imaging"),
            ("genomics", "Enhancers & atlases", "gene regulation, single-cell atlases, lineage tracing"),
            ("regeneration", "Growing back", "regeneration in fish, salamanders and flatworms"),
            ("plants", "Plants", "roots, flowers, stem cells at the growing tip, auxin"),
            ("evodevo", "New bodies from old", "how evolution changes embryos"),
            ("zoo", "The zoo", "how many kinds of creature they keep: 0 = only mice or cells, 100 = flies, fish, frogs, worms, squid and more"),
        ]),
    "cancer-plasticity": dict(
        name="Cancer cell plasticity", who="cancer plasticity researchers", about="cancer cell plasticity: how tumour cells change what they are",
        cracked="watches a tumour change its identity and knows which three enhancers to blame",
        aspects=[
            ("emt", "Halfway to another cell", "epithelial to mesenchymal transition, the states in between and the way back"),
            ("stemness", "Cancer stem cells", "cells that can rebuild a tumour, and cells that sleep for years"),
            ("persisters", "Drug persisters", "cells that sit out a drug without a mutation"),
            ("lineage", "A new identity", "tumours that switch lineage under treatment: prostate and lung cancers that turn neuroendocrine"),
            ("chromatin", "Chromatin", "enhancers, chromatin remodellers, DNA methylation and epigenetic drugs"),
            ("metastasis", "Metastasis", "leaving, travelling and settling somewhere else"),
            ("surroundings", "Bad company", "fibroblasts, macrophages, low oxygen, TGF-beta and other pushes from outside"),
            ("skinbrain", "Melanoma & glioblastoma", "the two cancers best known for switching between states"),
            ("singlecell", "Cell by cell", "single-cell and spatial maps, barcodes, lineage tracing"),
            ("models", "Equations & landscapes", "mathematical models of states and switches, evolution against plasticity"),
            ("immune", "Hiding from immunity", "changing state to escape T cells and immunotherapy"),
            ("treatment", "Turning it into treatment", "combinations, drug holidays and trials aimed at plasticity"),
        ]),
    "scientific-ml": dict(
        name="Machine learning for science", who="scientists who work with machine learning", about="machine learning used to do science: to predict, simulate, design and discover",
        cracked="beats the simulation by a factor of a thousand, and knows exactly where it stops being right",
        aspects=[
            ("proteins", "Proteins", "structure prediction, protein design, language models of sequences"),
            ("genomes", "Genomes & cells", "regulatory DNA, single cells, microscopy, foundation models of biology"),
            ("molecules", "Molecules & drugs", "property prediction, generating molecules, synthesis planning, drug discovery"),
            ("materials", "Materials", "machine-learned force fields, crystal discovery, inverse design"),
            ("physics", "Physics & the sky", "particle collisions, telescopes, gravitational waves, neural quantum states"),
            ("climate", "Weather & climate", "forecasts by neural network, satellites, hybrid climate models"),
            ("solvers", "Learning equations", "physics-informed networks, neural operators, surrogate models, finding equations in data"),
            ("inference", "Knowing what it does not know", "uncertainty, simulation-based and Bayesian inference, calibration"),
            ("labs", "Laboratories that run themselves", "robots, active learning, experiments chosen by the machine, agents for science"),
            ("maths", "Proofs & algorithms", "theorem proving, conjectures and algorithms found by computer"),
            ("open", "Data & tools for all", "open datasets, benchmarks and code that other scientists use"),
            ("science", "Science or score", "what comes first: 0 = the benchmark score, 100 = the scientific question"),
        ]),
    "ai-research": dict(
        name="AI & machine learning", who="AI researchers", about="artificial intelligence and machine learning as a subject of its own: methods, models and theory",
        cracked="derives the bound, writes the kernel, and has the ablation finished before the meeting starts",
        aspects=[
            ("language", "Language models", "pre-training, architectures, fine-tuning, everything around large language models"),
            ("reasoning", "Reasoning & agents", "planning, tool use, search, models that act"),
            ("vision", "Computer vision", "recognition, 3D, video"),
            ("generative", "Generative models", "diffusion, flows, adversarial networks, image, sound and video"),
            ("rl", "Reinforcement learning", "learning from reward, bandits, games, many agents"),
            ("robots", "Robot learning", "machines that learn to move, grasp and drive"),
            ("theory", "Learning theory", "generalization, optimization, statistics, why any of it works"),
            ("causal", "Probability & cause", "Bayesian methods, graphical models, causal inference"),
            ("graphs", "Graphs & structure", "graph networks, geometry, tables, time series"),
            ("safety", "Safety & understanding", "alignment, interpretability, robustness, fairness, privacy"),
            ("systems", "Chips & scale", "training at scale, compilers, efficient models, hardware"),
            ("open", "Open or closed", "how much of it anyone can use: 0 = a press release, 100 = weights, data and code"),
        ]),
    "protein-design": dict(
        name="Protein folding & design", who="protein scientists", about="how proteins fold, what they look like and how to make new ones",
        cracked="sketches a fold on a napkin, has the gene by Friday and the structure by the Friday after",
        aspects=[
            ("prediction", "Predicting shapes", "from sequence to structure by computer: AlphaFold and its relatives, evolution as a clue"),
            ("design", "New to nature", "proteins designed from nothing: folds, binders, cages, enzymes"),
            ("evolution", "Directed evolution", "mutate, select, repeat: better enzymes, antibodies and glowing proteins"),
            ("folding", "The act of folding", "pathways, energy landscapes, stability, single molecules pulled apart"),
            ("dynamics", "Every atom moving", "molecular dynamics: force fields, sampling, long simulations"),
            ("cryoem", "Cryo-electron microscopy", "molecules frozen in ice, and tomography inside cells"),
            ("crystals", "Crystals & X-rays", "crystallography, synchrotrons and X-ray lasers"),
            ("floppy", "Proteins without a shape", "disordered proteins, droplets inside cells, and NMR to watch them"),
            ("membrane", "In the membrane", "channels, transporters and receptors"),
            ("misfolding", "Folding gone wrong", "amyloid, prions, chaperones, Alzheimer's and Parkinson's"),
            ("medicines", "Into medicine", "designed drugs, antibodies and vaccines, and the companies that sell them"),
            ("bench", "Bench or graphics card", "where the work happens: 0 = all on graphics cards, 100 = all at the bench"),
        ]),
    "ageing": dict(
        name="Ageing", who="ageing researchers", about="the biology of ageing",
        cracked="has kept the same mice alive for four years and can say which drug did it",
        aspects=[
            ("genes", "Worms, flies & yeast", "long-lived mutants, insulin signals and the genetics of short-lived animals"),
            ("mice", "Old mice", "lifespan studies in mice and rats, and drugs tested in them"),
            ("senescence", "Cells that will not leave", "senescent cells, the signals they send, and drugs that clear them"),
            ("telomeres", "Telomeres", "the ends of chromosomes, telomerase and DNA damage"),
            ("diet", "Eating less", "caloric restriction, fasting, mTOR, rapamycin and metformin"),
            ("energy", "Mitochondria & NAD", "how cells make energy and clean up: mitochondria, sirtuins, autophagy"),
            ("clocks", "Clocks of age", "epigenetic clocks and other measures of how old a body really is"),
            ("rejuvenation", "Turning back", "reprogramming, stem cells, young blood"),
            ("brain", "The ageing brain", "memory, sleep and neurodegeneration in old age"),
            ("immunity", "Old defences", "immune cells in old age, and the slow fire of inflammation"),
            ("people", "People who grow old", "centenarians, twins, cohorts and frailty"),
            ("promises", "Bold promises", "how much is promised: 0 = a mouse is a mouse, 100 = nobody will have to die"),
        ]),
    "quantum-computing": dict(
        name="Quantum computing", who="quantum computing researchers", about="quantum computers: building them, keeping them right and finding work for them",
        cracked="tunes forty qubits before lunch and knows which one is sulking",
        aspects=[
            ("superconducting", "Superconducting circuits", "transmons, resonators and refrigerators colder than space"),
            ("ions", "Trapped ions", "single charged atoms held by electric fields and spoken to with lasers"),
            ("atoms", "Neutral atoms", "atoms in tweezers of light, Rydberg states, simulators of matter"),
            ("photons", "Light", "photons as qubits: sources, detectors, chips, boson sampling"),
            ("spins", "Spins in solids", "silicon, quantum dots, donors and flaws in diamond"),
            ("topology", "Knots & Majoranas", "qubits that would be protected by topology"),
            ("correction", "Error correction", "codes, decoders, thresholds and fault tolerance"),
            ("algorithms", "Algorithms & proofs", "what a quantum computer can do faster, and the proof that it can"),
            ("simulation", "Chemistry & materials", "simulating molecules and materials, variational methods, today's noisy machines"),
            ("networks", "Networks & secret keys", "quantum key distribution, repeaters, satellites, a quantum internet"),
            ("industry", "Close to companies", "start-ups, patents and people who move between the two"),
            ("calm", "Hype or error bars", "how they talk about it: 0 = it will change everything next year, 100 = reads out the error bars"),
        ]),
    "fusion": dict(
        name="Fusion energy", who="fusion researchers", about="fusion energy and the hot plasma it needs",
        cracked="holds a plasma for one second longer and knows which tile paid for it",
        aspects=[
            ("tokamaks", "Tokamaks", "running doughnut-shaped machines and getting more out of each pulse"),
            ("stellarators", "Stellarators", "twisted machines that need no current in the plasma"),
            ("lasers", "Laser fusion", "small capsules crushed by large lasers"),
            ("turbulence", "Turbulence", "why heat leaks out, and the barriers that hold it"),
            ("stability", "When it slips away", "instabilities, disruptions and runaway electrons"),
            ("heating", "Heating & driving", "beams, radio waves and microwaves, fast particles"),
            ("wall", "The wall", "the divertor, tungsten and lithium: what touches the plasma"),
            ("materials", "Steel under neutrons", "radiation damage, breeding tritium, blankets"),
            ("magnets", "Magnets", "superconductors, old and new, and the forces on them"),
            ("measuring", "Seeing inside", "measuring something at a hundred million degrees"),
            ("computing", "Simulation & control", "the largest computers, and machine learning at the controls"),
            ("plant", "A power station", "from one good pulse to electricity: reactor design, private companies, costs"),
        ]),
    "robotics": dict(
        name="Robotics", who="roboticists", about="robotics",
        cracked="fixes the firmware of a robot while running along beside it",
        aspects=[
            ("hands", "Hands", "grasping, touch, and doing up a button"),
            ("legs", "Legs", "walking, running, climbing and not falling over"),
            ("flying", "Drones & swarms", "flying robots, and many robots acting as one"),
            ("maps", "Where am I?", "mapping and localisation from cameras and lasers"),
            ("learning", "Learning", "learning by trial, by watching people, and from very large models"),
            ("planning", "Planning & control", "finding a path and following it, with proofs"),
            ("soft", "Soft bodies", "robots of rubber, air and muscle-like materials, many copied from animals"),
            ("medical", "Surgery", "robots in operating theatres, catheters and capsules"),
            ("wearable", "Robots you wear", "exoskeletons, prostheses and rehabilitation"),
            ("people", "Living with people", "robots that work, talk and share a room with us, and safety"),
            ("outdoors", "Out in the mud", "farms, mines, the sea floor, disasters and other planets"),
            ("demo", "One good take", "how they show results: 0 = one perfect video, 100 = a thousand trials, failures included"),
        ]),
    "climate-modelling": dict(
        name="Climate modelling", who="climate modellers", about="modelling the climate",
        cracked="finds the missing watt per square metre, and the line of Fortran that ate it",
        aspects=[
            ("atmosphere", "Air & storms", "the circulation of the atmosphere, jets, cyclones, thunderstorms"),
            ("ocean", "The ocean", "currents, heat uptake, El Niño and the Atlantic overturning"),
            ("clouds", "Clouds & dust", "clouds, aerosols, and how strongly the Earth answers to carbon dioxide"),
            ("ice", "Ice & sea level", "sea ice, ice sheets, glaciers and how far the water will rise"),
            ("carbon", "Carbon & living things", "forests, soils, plankton and the carbon cycle"),
            ("past", "Past climates", "ice ages and hothouses as a test for the models"),
            ("extremes", "Extremes & blame", "heatwaves, floods and droughts, and how much of each is our doing"),
            ("regional", "Close to home", "monsoons, mountains and cities: climate at the scale of a region"),
            ("seasons", "The season ahead", "weather forecasts, seasonal and ten-year predictions, data assimilation"),
            ("supercomputers", "Kilometres & computers", "ever finer grids on ever larger machines"),
            ("learning", "Machine learning", "emulators, and networks that forecast the weather"),
            ("policy", "Into policy", "the IPCC, national plans, and what would happen if we dimmed the sun"),
        ]),
}


# short names, where the full one would read oddly on a button
# how the menu and the overview group them; then a short name and a very short one for the table's headings
GROUPS = [
    ("Life sciences", ["cell-immunology", "t-cells", "b-cells", "nk-cells", "cell-cycle", "developmental-biology", "cancer-plasticity", "nanomedicine", "protein-design", "ageing"]),
    ("Physics & materials", ["theoretical-physics", "particle-physics", "polymers", "optoelectronics", "nanocatalysis", "batteries", "quantum-computing", "fusion"]),
    ("Maths & computing", ["mathematical-biology", "scientific-ml", "ai-research", "robotics", "climate-modelling"])]
SHORT = {"mathematical-biology": ("Maths biology", "Maths"), "theoretical-physics": ("Theory", "Theory"), "cell-immunology": ("Cell immunology", "Imm."), "t-cells": ("T cells", "T"), "b-cells": ("B cells", "B"), "nk-cells": ("NK cells", "NK"),
         "particle-physics": ("Particles", "Part."), "polymers": ("Polymers", "Poly."), "optoelectronics": ("Light & devices", "Light"), "nanocatalysis": ("Nanocatalysis", "Cat."), "batteries": ("Batteries", "Batt."), "nanomedicine": ("Nanomedicine", "Med."),
         "cell-cycle": ("Cell cycle", "Cycle"), "developmental-biology": ("Development", "Dev."), "cancer-plasticity": ("Cancer plasticity", "Cancer"), "scientific-ml": ("ML for science", "SciML"), "ai-research": ("AI research", "AI"),
         "protein-design": ("Proteins", "Prot."), "ageing": ("Ageing", "Age"), "quantum-computing": ("Quantum", "Quant."), "fusion": ("Fusion", "Fus."), "robotics": ("Robotics", "Rob."), "climate-modelling": ("Climate", "Clim.")}
assert sorted(k for _, g in GROUPS for k in g) == sorted(FIELDS) == sorted(SHORT)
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
    """The row of links on every subject page: the overview, the other pages of its kind, and the way to the other kind."""
    from subjects import SUBJECTS, ready
    mine, other = ({k: SUBJECTS[k] for k in ready(cur)}, ("other", "#fields", "Research fields →")) if cur in SUBJECTS else ({k: d for k, d in FIELDS.items() if k == cur or (HERE / k / "index.html").exists()}, ("other", "#subjects", "Students by subject →"))
    L = [("hub", "", "All subjects")] + [(k, k + "/", d["name"]) for k, d in mine.items()] + [other]
    return "".join(f'<a href="{up}{p}"{" aria-current=page" if k == cur else ""} data-k="{k}">{l}</a>' for k, p, l in L)


if __name__ == "__main__" and sys.argv[1:] == ["briefs"]:
    for f in FIELDS:
        p = HERE / f / "data"; (p / "ratings").mkdir(parents=True, exist_ok=True)
        (p / "rater_prompt.md").write_text(brief(f)); print(f, len(FIELDS[f]["aspects"]))
