/* The shell of every page: the header bar with logo, menus and search; the update band; the tags under the title; the
   footer; the Find and Cite boxes; comments. A page has <nav class="top" id="nav" data-base="../" data-current="key"></nav>
   as the first thing in its .wrap and loads this script; links are relative to the site root (data-base).
   The look is in brand.css, the movement in motion.js, the list of sources in sources.js, the search list in find.js. */
(function () {
  "use strict";
  // ================================================================ settings
  // CHANGE THIS WITH EVERY UPDATE: the date, then .2, .3 and so on for more updates on the same day. Every page shows the
  // date, and the count of update requests starts again from zero.
  const RELEASE = "2027-01-01", UPDATED = RELEASE.slice(0, 10);
  const EDITION = "2026.12";
  // DOI stands for the project and always leads to its newest archive at Zenodo. ARCHIVE is the copy of one edition: change it
  // when a new release on GitHub has been archived, then run scripts/brand_head.py.
  const DOI = "10.5281/zenodo.25598877", ARCHIVE = { edition: "2026.12", doi: "10.5281/zenodo.25598878", date: "2026-12-24" };
  // Visits: Abacus counts them without an account (see visits() below); a GoatCounter code here adds GoatCounter's own count.
  const GOATCOUNTER = "";  // "abc" for abc.goatcounter.com
  const NAME = "High-Dimensional Universities: an open analysis of 3,990 universities";
  const REPO = "https://github.com/sthsci/cooked-whatif", SITE = "https://sthsci.github.io/cooked-whatif/";
  const ONLINE = location.hostname === "sthsci.github.io";
  // Presses of the update button and visits are counted by Abacus (abacus.jasoncameron.dev), a free counter: numbers only, no
  // sign-in, no names, no cookies. Anywhere but on the live site a separate test space is used.
  const ABACUS = "https://abacus.jasoncameron.dev/", SPACE = `cooked-whatif${ONLINE ? "" : "-test"}`;
  const ASKS = `${ABACUS}%/${SPACE}/update-${RELEASE}`;

  // ================================================================ the pages: key, address, name, a line for the menu
  const PAGES = [
    ["home", "", "Home"],
    ["atlas", "world/atlas.html", "All universities on one map", "3,990 universities in eleven dimensions"],
    ["map", "world/map.html", "Where they are in the world", "Every university on the world map, with what each place has within reach"],
    ["money", "money/", "What a year costs", "Tuition at 2,764 universities, against what they publish"],
    ["world", "world/", "Design your own ranking", "Set the weights, see who comes first"],
    ["number-one", "universities/number-one.html", "Make any university #1", "The smallest change that puts it on top"],
    ["research", "research/", "Research powerhouses", "CAS, CNRS, Max Planck, NIH and 103 more"],
    ["funding", "funding/", "Research funding", "Who wins the grants of 31 funders, from the ERC to Wellcome"],
    ["university", "university/", "University profiles", "One page for each of the 3,990"],
    ["universities", "universities/", "United Kingdom"],
    ["eu", "eu/", "EU + Switzerland"],
    ["us", "us/", "United States"],
    ["canada", "canada/", "Canada"],
    ["europe", "europe/", "Europe", "48 countries, from Iceland to Russia"],
    ["north-america", "north-america/", "North America", "The United States, Canada and Mexico"],
    ["africa", "africa/", "Africa", "50 countries, Egypt among them"],
    ["south-america", "south-america/", "South America", "nine countries, more than half of them in Brazil"],
    ["anz", "anz/", "Australia & New Zealand"],
    ["east-asia", "east-asia/", "East Asia", "Mainland China, Japan, Taiwan, South Korea, Hong Kong, Macau"],
    ["south-asia", "south-asia/", "South & Southeast Asia"],
    ["middle-east", "middle-east/", "Middle East"],
    ["students", "students/", "All subjects", "How Claude rates the people in each field"],
    ["cs", "students/cs/", "Computer science"],
    ["statistics", "students/statistics/", "Statistics"],
    ["applied-maths", "students/applied-maths/", "Applied mathematics"],
    ["pure-maths", "students/pure-maths/", "Pure mathematics"],
    ["eee", "students/eee/", "Electrical & electronic engineering"],
    ["mechanical", "students/mechanical/", "Mechanical engineering"],
    ["aerospace", "students/aerospace/", "Aerospace engineering"],
    ["civil", "students/civil/", "Civil engineering"],
    ["chemical-eng", "students/chemical-eng/", "Chemical engineering"],
    ["biomedical-eng", "students/biomedical-eng/", "Biomedical engineering"],
    ["industrial", "students/industrial/", "Industrial engineering"],
    ["energy", "students/energy/", "Energy & nuclear engineering"],
    ["materials", "students/materials/", "Materials science"],
    ["physics", "students/physics/", "Physics"],
    ["astronomy", "students/astronomy/", "Astronomy"],
    ["chemistry", "students/chemistry/", "Chemistry"],
    ["earth", "students/earth/", "Earth sciences"],
    ["environment", "students/environment/", "Environmental science"],
    ["biology", "students/biology/", "Biology"],
    ["biochemistry", "students/biochemistry/", "Biochemistry"],
    ["neuroscience", "students/neuroscience/", "Neuroscience"],
    ["pharmacology", "students/pharmacology/", "Pharmacology & pharmacy"],
    ["agriculture", "students/agriculture/", "Agricultural & food science"],
    ["cell-immunology", "students/cell-immunology/", "Cell immunology"],
    ["t-cells", "students/t-cells/", "T cell biology"],
    ["b-cells", "students/b-cells/", "B cell biology"],
    ["nk-cells", "students/nk-cells/", "NK cell biology"],
    ["cell-cycle", "students/cell-cycle/", "Cell cycle"],
    ["developmental-biology", "students/developmental-biology/", "Developmental biology"],
    ["cancer-plasticity", "students/cancer-plasticity/", "Cancer cell plasticity"],
    ["nanomedicine", "students/nanomedicine/", "Nanomedicine"],
    ["protein-design", "students/protein-design/", "Protein folding & design"],
    ["ageing", "students/ageing/", "Ageing"],
    ["theoretical-physics", "students/theoretical-physics/", "Theoretical physics"],
    ["particle-physics", "students/particle-physics/", "Particle physics"],
    ["polymers", "students/polymers/", "Polymer science"],
    ["optoelectronics", "students/optoelectronics/", "Optoelectronic nanomaterials"],
    ["nanocatalysis", "students/nanocatalysis/", "Nanocatalysis"],
    ["batteries", "students/batteries/", "Batteries"],
    ["quantum-computing", "students/quantum-computing/", "Quantum computing"],
    ["fusion", "students/fusion/", "Fusion energy"],
    ["mathematical-biology", "students/mathematical-biology/", "Mathematical biology"],
    ["scientific-ml", "students/scientific-ml/", "Machine learning for science"],
    ["ai-research", "students/ai-research/", "AI & machine learning"],
    ["robotics", "students/robotics/", "Robotics"],
    ["climate-modelling", "students/climate-modelling/", "Climate modelling"],
    ["retractions", "retractions/", "Retractions"],
    ["careers", "careers/", "Careers", "Where a PhD leads, in five fields"],
    ["imperial", "imperial/", "Imperial"],
    ["imperial-explore", "imperial/explore.html", "Imperial explorer"],
    ["new-logo", "imperial/new-logo.html", "Imperial's new logo", "Seven what-ifs about a rebrand"],
    ["oxford", "oxford/", "Oxford"],
    ["cambridge", "cambridge/", "Cambridge"],
    ["london", "london/", "University of London"],
    ["london-ucl", "london/ucl/", "UCL"],
    ["london-kcl", "london/kcl/", "King's College London"],
    ["london-lse", "london/lse/", "LSE"],
    ["london-qmul", "london/qmul/", "Queen Mary"],
    ["london-city-st-georges", "london/city-st-georges/", "City St George's"],
    ["london-st-georges", "london/st-georges/", "St George's"],
    ["london-royal-holloway", "london/royal-holloway/", "Royal Holloway"],
    ["london-goldsmiths", "london/goldsmiths/", "Goldsmiths"],
    ["london-birkbeck", "london/birkbeck/", "Birkbeck"],
    ["london-soas", "london/soas/", "SOAS"],
    ["london-rvc", "london/rvc/", "Royal Veterinary College"],
    ["london-central", "london/central/", "Royal Central School of Speech and Drama"],
    ["methods", "methods/", "How it works", "Measures, models, ratings and their limits"],
    ["visitors", "visitors/", "Visitors", "How many people open these pages"],
  ];
  // The University of London is a federation, not one university: its entry opens into its member institutions,
  // each a view of the London page filtered to that member (london/#m=slug)
  const LONDON = [["ucl", "UCL"], ["kcl", "King's College London"], ["lse", "LSE"], ["qmul", "Queen Mary"],
    ["city-st-georges", "City St George's"], ["st-georges", "St George's"], ["royal-holloway", "Royal Holloway"],
    ["goldsmiths", "Goldsmiths"], ["birkbeck", "Birkbeck"], ["soas", "SOAS"], ["rvc", "Royal Veterinary College"],
    ["central", "Royal Central School of Speech and Drama"]];
  // The bar, in order: a page key, or a menu of page keys. In a menu, a string that is not a page is a small heading, an
  // object opens into its own list, and [address, name, line] is any other link.
  // research fields, in the groups of the menu (written by scripts/register_fields.py)
  const FIELDS = [["Life sciences", "cell-immunology", "t-cells", "b-cells", "nk-cells", "cell-cycle", "developmental-biology", "cancer-plasticity", "nanomedicine", "protein-design", "ageing"], ["Physics & materials", "theoretical-physics", "particle-physics", "polymers", "optoelectronics", "nanocatalysis", "batteries", "quantum-computing", "fusion"], ["Maths & computing", "mathematical-biology", "scientific-ml", "ai-research", "robotics", "climate-modelling"]];
  // student subjects, in the groups of the menu (written by students/scripts/register_subjects.py)
  const STUDENT_GROUPS = [["Computing & maths", "cs", "statistics", "applied-maths", "pure-maths"], ["Engineering", "eee", "mechanical", "aerospace", "civil", "chemical-eng", "biomedical-eng", "industrial", "energy", "materials"], ["Physical & earth sciences", "physics", "astronomy", "chemistry", "earth", "environment"], ["Life sciences", "biology", "biochemistry", "neuroscience", "pharmacology", "agriculture"]];
  const STUDENTS = STUDENT_GROUPS.flatMap(g => g.slice(1));
  const REGION_PAGES = ["europe", "north-america", "south-america", "africa", "middle-east", "south-asia", "east-asia", "anz"], CLOSER = ["universities", "eu", "us", "canada"];
  const BAR = [
    { key: "rankings", label: "Rankings", items: ["atlas", "map", "money", "world", "number-one", "research", "funding"] },
    { key: "regions", label: "Regions", two: true, three: true, items: [
      ["One region", ...REGION_PAGES], ["A closer look", ...CLOSER],
      ["UK programmes, course by course", "imperial", "imperial-explore", "new-logo", "oxford", "cambridge",
        { key: "london", label: "University of London", hint: `${LONDON.length} members`, all: "All members", members: LONDON }]] },
    { key: "by-subject", label: "Subjects", two: true, three: true, four: true, items: (([a, b, ...c], [d, ...e], of = w => ([q, ...k]) => [`${w} · ${q}`, ...k]) =>
      [["students", ...[a, b].flatMap(of("Students"))], c.flatMap(of("Students")), of("Research")(d), e.flatMap(of("Research"))])(STUDENT_GROUPS, FIELDS) },
    "retractions", "careers",
    { key: "about", label: "Methods", right: true, items: ["methods", ["methods/#sources", "Sources and DOIs", "Every dataset and method, with its reference"],
      ["methods/#cite", "How to cite"], ["methods/#corrections", "Corrections"], "visitors", [REPO, "Code and data", "Everything on GitHub"]] },
  ];
  // What a page's figures are, for the tags under its title and its Cite box: kinds of evidence, coverage, folder, sources
  const RANK = "leiden openalex wikidata ai", MAPS = "umap bonsai";
  const INFO = {
    home: ["measured modelled rated", "3,990 universities", "", `${RANK} retractionwatch ror claude ${MAPS} mfa`],
    atlas: ["measured modelled", "3,990 universities, eight regions", "world", `${RANK} retractionwatch ror ${MAPS} tsne xd mfa`],
    map: ["measured", "3,990 universities, 3,779 websites", "world", `${RANK} retractionwatch ror naturalearth crossrefevents muspan`],
    money: ["measured", "2,764 universities with a published fee", "money", "leiden ror wikidata"],
    world: ["measured", "3,990 universities, ten measures", "world", RANK],
    "number-one": ["measured modelled", "3,990 universities", "universities", `${RANK} leo nss ref`],
    research: ["measured", "107 organisations, 3,990 universities", "research", "openalex leiden wikidata"],
    funding: ["measured", "4,488 universities, 31 funders", "funding", "cordis gtr nihreporter usaspending jsps nrfkorea nrfsg nstc threesixty europepmc leverhulme royalsociety gates openalex ror wikidata ipeds worldbank ercranking"],
    university: ["measured modelled rated", "3,990 universities", "world", `${RANK} retractionwatch ror claude umap mfa`],
    universities: ["measured modelled", "149 universities", "universities", `ai onet leo nss ref wikidata ${MAPS}`],
    eu: ["measured modelled", "778 universities, 28 countries", "eu", `ai onet eter leiden wikidata ${MAPS}`],
    us: ["measured modelled", "698 universities, 50 states and DC", "us", `ai onet ipeds leiden openalex wikidata ${MAPS}`],
    canada: ["measured modelled", "71 universities, ten provinces", "canada", `ai onet statcan statcan2 leiden openalex wikidata ${MAPS}`],
    anz: ["measured modelled", "50 universities, two countries", "anz", `ai onet aunz leiden openalex wikidata ${MAPS}`],
    "east-asia": ["measured modelled", "797 universities, six places", "east-asia", `ai onet eastasia leiden openalex ror wikidata ${MAPS}`],
    "south-asia": ["measured modelled", "564 universities, 13 countries", "south-asia", `ai onet mysg leiden wikidata ${MAPS}`],
    europe: ["measured modelled", "1,093 universities, 48 countries", "europe", `ai onet eter leo leiden openalex ror wikidata ${MAPS}`],
    "north-america": ["measured modelled", "801 universities, three countries", "north-america", `ai onet ipeds statcan statcan2 leiden openalex ror wikidata ${MAPS}`],
    africa: ["measured modelled", "202 universities, 50 countries", "africa", `ai onet leiden openalex ror wikidata ${MAPS}`],
    "south-america": ["measured modelled", "197 universities, nine countries", "south-america", `ai onet leiden openalex ror wikidata ${MAPS}`],
    "middle-east": ["measured modelled", "286 universities, 15 countries", "middle-east", `ai onet yok leiden openalex wikidata ${MAPS}`],
    students: ["rated measured", "23 student subjects, twenty-three research fields", "students", "claude openalex inspire ror pubmed wikidata icpc orcid umap"],
    cs: ["rated measured", "345 universities, 88 companies", "students/cs", "claude openalex ror wikidata icpc orcid umap"],
    statistics: ["rated measured", "345 universities, 90 companies", "students/statistics", "claude openalex ror wikidata orcid umap leiden"],
    "applied-maths": ["rated measured", "345 universities, 72 companies", "students/applied-maths", "claude openalex ror wikidata orcid umap leiden"],
    "pure-maths": ["rated measured", "345 universities, 64 companies", "students/pure-maths", "claude openalex ror wikidata orcid umap leiden"],
    eee: ["rated measured", "345 universities, 113 companies", "students/eee", "claude openalex ror wikidata orcid umap"],
    mechanical: ["rated measured", "345 universities, 93 companies", "students/mechanical", "claude openalex ror wikidata orcid umap leiden"],
    aerospace: ["rated measured", "345 universities, 63 companies", "students/aerospace", "claude openalex ror wikidata orcid umap leiden"],
    civil: ["rated measured", "345 universities, 63 companies", "students/civil", "claude openalex ror wikidata orcid umap leiden"],
    "chemical-eng": ["rated measured", "345 universities, 87 companies", "students/chemical-eng", "claude openalex ror wikidata orcid umap leiden"],
    "biomedical-eng": ["rated measured", "345 universities, 79 companies", "students/biomedical-eng", "claude openalex ror wikidata orcid umap leiden"],
    industrial: ["rated measured", "345 universities, 104 companies", "students/industrial", "claude openalex ror wikidata orcid umap leiden"],
    energy: ["rated measured", "345 universities, 56 companies", "students/energy", "claude openalex ror wikidata orcid umap leiden"],
    materials: ["rated measured", "345 universities, 108 companies", "students/materials", "claude openalex ror wikidata orcid umap leiden"],
    physics: ["rated measured", "345 universities, 96 companies", "students/physics", "claude openalex ror wikidata orcid umap leiden"],
    astronomy: ["rated measured", "345 universities, 66 companies", "students/astronomy", "claude openalex ror wikidata orcid umap leiden"],
    chemistry: ["rated measured", "345 universities, 111 companies", "students/chemistry", "claude openalex ror wikidata orcid umap leiden"],
    earth: ["rated measured", "345 universities, 49 companies", "students/earth", "claude openalex ror wikidata orcid umap leiden"],
    environment: ["rated measured", "345 universities, 68 companies", "students/environment", "claude openalex ror wikidata orcid umap leiden"],
    biology: ["rated measured", "345 universities, 83 companies", "students/biology", "claude openalex ror wikidata orcid umap leiden"],
    biochemistry: ["rated measured", "345 universities, 62 companies", "students/biochemistry", "claude openalex ror wikidata orcid umap leiden"],
    neuroscience: ["rated measured", "345 universities, 82 companies", "students/neuroscience", "claude openalex ror wikidata orcid umap leiden"],
    pharmacology: ["rated measured", "345 universities, 59 companies", "students/pharmacology", "claude openalex ror wikidata orcid umap leiden"],
    agriculture: ["rated measured", "345 universities, 34 companies", "students/agriculture", "claude openalex ror wikidata orcid umap leiden"],
    "cell-immunology": ["rated measured", "95 places", "students/cell-immunology", "claude openalex ror pubmed umap"],
    "t-cells": ["rated measured", "96 places", "students/t-cells", "claude openalex ror pubmed umap"],
    "b-cells": ["rated measured", "95 places", "students/b-cells", "claude openalex ror pubmed umap"],
    "nk-cells": ["rated measured", "92 places", "students/nk-cells", "claude openalex ror pubmed umap"],
    "cell-cycle": ["rated measured", "99 places", "students/cell-cycle", "claude openalex ror pubmed umap"],
    "developmental-biology": ["rated measured", "100 places", "students/developmental-biology", "claude openalex ror pubmed umap"],
    "cancer-plasticity": ["rated measured", "96 places", "students/cancer-plasticity", "claude openalex ror pubmed umap"],
    "nanomedicine": ["rated measured", "92 places", "students/nanomedicine", "claude openalex ror pubmed umap"],
    "protein-design": ["rated measured", "100 places", "students/protein-design", "claude openalex ror pubmed umap"],
    "ageing": ["rated measured", "100 places", "students/ageing", "claude openalex ror pubmed umap"],
    "theoretical-physics": ["rated measured", "96 places", "students/theoretical-physics", "claude openalex inspire ror umap"],
    "particle-physics": ["rated measured", "100 places", "students/particle-physics", "claude openalex inspire ror umap"],
    "polymers": ["rated measured", "99 places", "students/polymers", "claude openalex ror pubmed umap"],
    "optoelectronics": ["rated measured", "100 places", "students/optoelectronics", "claude openalex ror pubmed umap"],
    "nanocatalysis": ["rated measured", "93 places", "students/nanocatalysis", "claude openalex ror pubmed umap"],
    "batteries": ["rated measured", "95 places", "students/batteries", "claude openalex ror pubmed umap"],
    "quantum-computing": ["rated measured", "99 places", "students/quantum-computing", "claude openalex ror pubmed umap"],
    "fusion": ["rated measured", "99 places", "students/fusion", "claude openalex ror pubmed umap"],
    "mathematical-biology": ["rated measured", "93 places", "students/mathematical-biology", "claude openalex ror umap"],
    "scientific-ml": ["rated measured", "100 places", "students/scientific-ml", "claude openalex ror pubmed umap"],
    "ai-research": ["rated measured", "99 places", "students/ai-research", "claude openalex ror pubmed umap"],
    "robotics": ["rated measured", "100 places", "students/robotics", "claude openalex ror pubmed umap"],
    "climate-modelling": ["rated measured", "93 places", "students/climate-modelling", "claude openalex ror pubmed umap"],
    "new-logo": ["measured modelled", "69 disputed rebrands", "imperial", "felix petition ucas"],
    retractions: ["measured modelled", "3,401 universities, 54,372 retracted papers", "retractions", "openalex retractionwatch ror leiden"],
    careers: ["pilot modelled", "4,770 PhDs in five fields", "careers", "openalex orcid ror inspire"],
    imperial: ["measured modelled", "265 programmes", "imperial", "ai onet ashe"],
    "imperial-explore": ["measured modelled", "265 programmes, 15 dimensions", "imperial", "ai onet ashe leo"],
    oxford: ["measured modelled", "460 courses", "oxford", "ai onet ashe"],
    cambridge: ["measured modelled", "394 courses", "cambridge", "ai onet ashe"],
    london: ["measured modelled", "12 member institutions", "london", "ai onet ashe leo"],
    methods: ["", "", "", "*"],   // *: every source in sources.js
    visitors: ["measured", "Counted only if you say yes", "", ""],
  };
  // The four kinds of evidence. Every figure on the site is one of these.
  const I = (d, more = "") => `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"${more}>${d}</svg>`;
  const ICON = {
    measured: I('<path d="M1.5 10.5 10.5 1.5l4 4-9 9z"/><path d="m4.5 7.5 1.6 1.6M6.8 5.2l2.4 2.4M9 3l1.6 1.6"/>'),
    modelled: I('<path d="M1.5 13.5C5 13.5 5.4 3 8 3s3 10.5 6.5 10.5"/><path d="M1.5 15h13" opacity=".5"/>'),
    rated: '<i class="orb" aria-hidden="true"></i>',
    pilot: I('<path d="M6 1.5h4M7 1.5v5L2.6 13a1.2 1.2 0 0 0 1 1.5h8.8a1.2 1.2 0 0 0 1-1.5L9 6.5v-5"/><path d="M4.6 10.5h6.8"/>'),
    place: I('<circle cx="8" cy="8" r="6.5"/><path d="M1.5 8h13M8 1.5c2.4 2 2.4 11 0 13M8 1.5c-2.4 2-2.4 11 0 13"/>'),
    edition: I('<rect x="2" y="3" width="12" height="11" rx="1.5"/><path d="M2 6.5h12M5 1.5v3M11 1.5v3"/>'),
    data: I('<ellipse cx="8" cy="3.7" rx="5.5" ry="2.2"/><path d="M2.5 3.7v8.5c0 1.2 2.5 2.2 5.5 2.2s5.5-1 5.5-2.2V3.7M2.5 8c0 1.2 2.5 2.2 5.5 2.2s5.5-1 5.5-2.2"/>'),
    cite: I('<path d="M6.5 4.5C4 5 2.5 6.7 2.5 9.2v2.3h4V8h-2M13.5 4.5C11 5 9.5 6.7 9.5 9.2v2.3h4V8h-2"/>'),
    link: I('<path d="M6.5 9.5a3 3 0 0 0 4.2 0l2.4-2.4a3 3 0 0 0-4.2-4.2l-1 1"/><path d="M9.5 6.5a3 3 0 0 0-4.2 0L2.9 8.9a3 3 0 0 0 4.2 4.2l1-1"/>'),
    find: I('<circle cx="7" cy="7" r="4.7"/><path d="m10.7 10.7 3.8 3.8"/>'),
    access: I('<circle cx="4.3" cy="4.6" r="2.9"/><path d="M9.4 1.9h5.2v5.2H9.4z"/><path d="m8 8.9 3.2 5.4H4.8z"/>'),
  };
  const KINDS = {
    measured: ["Measured", "Counted or published by someone else: statistics offices, paper databases, registers."],
    modelled: ["Modelled", "Worked out from measured data by a model this site describes; it comes with a range or an accuracy check where one is possible."],
    rated: ["AI-rated", "Claude's impressions, averaged over four separate runs: opinions, not measurements."],
    pilot: ["Pilot", "A first try on a small sample, to see whether the method works."],
  };
  const REGIONS = { eu: "Europe", na: "North America", anz: "Australia & New Zealand", ea: "East Asia", sa: "South & Southeast Asia", me: "Middle East", af: "Africa", sam: "South America" };
  // A university's id starts with the table it came from (uk:…, us:…, ca:…); its region is this. The same rule as scripts/regions.py.
  const regionOf = id => /^me:EG-/.test(id) ? "af" : (p => ({ uk: "eu", us: "na", ca: "na" }[p] || p))(id.split(":")[0]);
  /* dodo, from scripts/logo.py */ const MARK = '<svg viewBox="-13 -3 119 104" aria-hidden="true"><path d="M7.7 34.1C2.6 31.4 -2.1 24.4 -0.3 18.6C1.3 14.7 6.5 15.5 6.7 19.8C4.5 17.9 2.1 19.3 2.3 22.0C3.0 25.9 6.9 28.8 10.4 30.9ZM6.0 39.9C0.2 40.3 -7.4 36.8 -9.0 30.9C-9.7 26.8 -4.9 24.7 -2.5 28.3C-5.3 27.9 -6.6 30.3 -5.0 32.5C-2.3 35.4 2.5 35.8 6.6 35.7ZM8.7 44.8C4.8 47.7 -2.1 48.5 -5.8 45.1C-8.2 42.5 -5.7 38.9 -2.4 40.3C-4.6 41.3 -4.4 43.6 -2.3 44.4C0.9 45.3 4.4 43.4 7.3 41.6Z" fill="var(--dodo-tail)"/><path d="M46.9 95.9C49.0 96.2 52.2 93.6 53.6 91.4C55.0 89.2 55.5 85.3 55.1 82.5C54.7 79.6 51.5 76.8 51.1 74.3C50.7 71.9 50.9 69.0 52.6 67.7C54.4 66.5 59.1 67.9 61.7 66.7C64.3 65.5 67.4 63.2 68.4 60.8C69.3 58.3 67.6 54.9 67.5 52.0C67.4 49.2 66.4 45.7 67.8 43.8C69.3 41.9 74.2 42.3 76.3 40.5C78.5 38.7 80.0 35.7 80.8 33.0C81.6 30.2 81.8 26.7 81.2 23.8C80.6 21.0 79.1 18.0 77.1 15.9C75.1 13.8 72.2 12.3 69.4 11.2C66.6 10.1 63.5 9.6 60.5 9.2C57.5 8.7 53.9 7.5 51.5 8.5C49.1 9.6 48.2 13.9 45.9 15.5C43.7 17.2 40.8 17.7 38.0 18.4C35.2 19.2 32.1 19.7 29.1 20.2C26.1 20.8 22.9 20.9 20.1 21.8C17.2 22.7 14.3 23.9 11.9 25.6C9.5 27.4 6.5 29.6 5.5 32.1C4.5 34.6 4.7 38.1 5.9 40.5C7.1 42.9 11.3 44.0 12.8 46.4C14.3 48.9 14.1 52.2 14.9 55.1C15.7 57.9 16.2 61.1 17.9 63.6C19.5 66.0 22.2 67.9 24.7 69.6C27.2 71.3 30.5 71.9 32.8 73.8C35.1 75.7 37.1 78.1 38.3 80.7C39.6 83.4 39.1 87.1 40.5 89.6C41.9 92.1 44.7 95.6 46.9 95.9Z" fill="var(--dodo-body)"/><path d="M71.4 18.5C67.0 16.5 58.0 17.4 55.8 23.7C53.6 30.8 58.9 37.1 65.6 39.3C68.3 40.2 70.5 41.5 71.4 42.4C75.9 35.3 76.3 26.3 71.4 18.5Z" fill="var(--dodo-face)"/><path d="M48.2 91.5L60.7 95.5M48.2 91.5L49.1 97.3M48.2 91.5L37.5 95.5" stroke="var(--dodo-toes)" stroke-width="4.4" stroke-linecap="round" fill="none"/><path d="M70.5 20.1C78.6 19.2 83.9 25.0 89.3 24.6C95.5 24.1 98.7 29.0 97.8 36.2C96.9 42.0 94.2 46.4 91.1 49.1C91.1 44.2 89.3 40.6 85.7 39.7C81.2 38.4 76.8 42.4 69.6 42.4C75.4 35.3 75.9 26.3 70.5 20.1Z" fill="var(--dodo-bill)"/><path d="M86.2 24.8C87.5 24.6 88.4 24.6 89.3 24.6C95.5 24.1 98.7 29.0 97.8 36.2C96.9 42.0 94.2 46.4 91.1 49.1C91.1 44.2 89.3 40.6 85.7 39.7C87.9 35.3 88.4 29.9 86.2 24.8Z" fill="var(--dodo-hook)"/><path d="M76.3 31.7C81.7 33.0 87.1 31.7 92.0 35.7" stroke="var(--dodo-line)" stroke-width="1.5" fill="none" stroke-linecap="round"/><circle cx="63.8" cy="27.2" r="4.4" fill="var(--dodo-white)"/><circle cx="64.5" cy="27.2" r="2.4" fill="var(--dodo-line)"/><path d="M26.8 36.2C24.1 48.7 33.9 58.5 49.1 54.0C43.7 52.2 42.0 50.4 41.1 47.8C38.4 47.8 35.7 46.9 34.8 44.2C32.1 43.3 28.6 40.6 26.8 36.2Z" fill="var(--dodo-wing)"/></svg>'; /* end dodo */

  // pages that exist on the live site (menus list only these); a page can override with window.SITE_PAGES
  const LIVE = PAGES.map(p => p[0]);
  const BY = Object.fromEntries(PAGES.map(([key, href, label, line]) => [key, { href, label, line }]));
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const nav = () => document.getElementById("nav");
  const base = () => (nav() && nav().dataset.base) || "";
  const at = href => /^https?:/.test(href) ? href : (base() + href) || "./";
  // files loaded only when needed carry this script's own ?v=, so they always match it
  const V = ((document.currentScript && String(document.currentScript.src).match(/\?v=\w+/)) || [""])[0];
  const script = (src, ready) => { const s = document.createElement("script"); s.src = src + V; s.onload = ready; document.head.appendChild(s); };
  const day = iso => new Date(iso + "T12:00:00").toLocaleDateString("en-GB", { day: "numeric", month: "long", year: "numeric" });

  // ================================================================ header bar
  function bar() {
    const n = nav();
    if (!n) return;
    const cur = n.dataset.current, have = window.SITE_PAGES || LIVE;
    let head = document.querySelector(".site-head");
    if (!head) {
      const wrap = n.closest(".wrap") || document.body;
      head = document.createElement("div"); head.className = "site-head"; head.setAttribute("role", "banner");
      head.innerHTML = `<div class="site-in"><a class="brand" href="${at("")}" aria-label="High-Dimensional Universities: home page">${MARK}<span><b>High-Dimensional Universities</b><small>An open analysis of 3,990 universities</small></span></a>` +
        `<button type="button" class="find-btn" aria-haspopup="dialog" title="Find a university (press /)">${ICON.find}<span>Find a university</span></button>${accessible("acc-btn", "Accessible")}` +
        `<button type="button" class="menu-btn" aria-expanded="false" aria-controls="nav">Menu</button></div>`;
      const room = getComputedStyle(wrap).maxWidth;
      if (/px$/.test(room)) document.documentElement.style.setProperty("--wrap", room);
      document.body.prepend(head);
      head.querySelector(".brand").after(n);
      n.setAttribute("aria-label", "Main");
      head.querySelector(".find-btn").addEventListener("click", () => find());
      const mb = head.querySelector(".menu-btn");
      mb.addEventListener("click", () => { const open = head.classList.toggle("open"); mb.setAttribute("aria-expanded", String(open)); mb.textContent = open ? "Close" : "Menu"; });
    }
    const link = (key, label) => `<a href="${at(BY[key].href)}"${key === cur ? ' aria-current="page"' : ""}><span>${esc(label || BY[key].label)}${BY[key].line && !label ? `<small>${esc(BY[key].line)}</small>` : ""}</span></a>`;
    const member = (location.hash.match(/(?:^#|&)m=([^&]+)/) || [])[1] || "";
    // an entry that opens into its own list (the University of London's members); open on its own pages
    const expander = it => {
      const here = it.key === cur, on = m => here && member === m ? ' aria-current="page"' : "";
      return `<button type="button" class="subtoggle${here ? " current" : ""}" aria-expanded="${here}" aria-controls="navsub-${it.key}">${esc(it.label)}<span class="hint">${it.hint}</span></button>` +
        `<div class="subitems" id="navsub-${it.key}"${here ? "" : " hidden"}><a href="${at(BY[it.key].href)}"${on("")}>${it.all}</a>` +
        it.members.map(([m, name]) => `<a href="${at(`london/${m}/`)}"${on(`london-${m}`)}>${esc(name)}</a>`).join("") + `</div>`;
    };
    const entry = it => typeof it === "string" ? (BY[it] ? (have.includes(it) ? link(it) : "") : `<div class="sub">${esc(it)}</div>`)
      : Array.isArray(it) ? `<a href="${at(it[0])}"><span>${esc(it[1])}${it[2] ? `<small>${esc(it[2])}</small>` : ""}</span></a>` : have.includes(it.key) ? expander(it) : "";
    const keys = items => items.flatMap(it => typeof it === "string" ? [it] : Array.isArray(it) ? (it.some(x => BY[x]) || it.some(x => typeof x === "object") ? keys(it) : []) : [it.key]);
    n.innerHTML = BAR.map(b => {
      if (typeof b === "string") return have.includes(b) ? link(b, BY[b].label) : "";  // the name alone: the bar has no room for the line under it
      const id = `navmenu-${b.key}`, here = keys(b.items).includes(cur);
      const body = b.two ? b.items.map(col => `<div>${col.map(entry).join("")}</div>`).join("") : b.items.map(entry).join("");
      return `<span class="navmenu${b.right ? " right" : ""}" data-menu="${b.key}"><button type="button" aria-expanded="false" aria-controls="${id}"${here ? ' class="current"' : ""}>${b.label}</button><div class="menu${b.two ? " two" : ""}${b.three ? " three" : ""}${b.four ? " four" : ""}" id="${id}">${body}</div></span>`;
    }).join("");
    n.insertAdjacentHTML("beforeend", accessible("acc-row", "Accessible mode: shapes as well as colours"));
    n.querySelectorAll(".navmenu").forEach(wire);
  }
  // the switch for accessible mode (assets/paint.js): in the header, in the menu on small screens, and in the footer
  function accessible(cls, label) {
    return window.Paint ? `<button type="button" class="${cls}" data-access-switch aria-pressed="${window.Paint.on}" title="Accessible mode: a shape for every colour, larger marks, darker text">${ICON.access}<span>${label}</span></button>` : "";
  }

  const wide = matchMedia("(min-width: 1121px)");
  document.addEventListener("click", e => { const b = e.target.closest("[data-count-switch]"); if (b) setCount(b.getAttribute("aria-pressed") !== "true"); });

  function wire(box) {
    const btn = box.querySelector(":scope > button");
    const links = () => [...box.querySelectorAll(".menu a, .menu .subtoggle")].filter(e => e.getClientRects().length);
    let shut = 0;
    const set = open => { clearTimeout(shut); box.classList.toggle("open", open); btn.setAttribute("aria-expanded", String(open)); };
    // with a mouse on a wide screen, hovering has already opened it, so a click keeps it open; touch and keyboard toggle
    btn.addEventListener("click", e => set(e.pointerType === "mouse" && wide.matches ? true : !box.classList.contains("open")));
    box.addEventListener("pointerenter", e => { if (e.pointerType === "mouse" && wide.matches) set(true); });
    box.addEventListener("pointerleave", e => { if (e.pointerType === "mouse" && wide.matches) { clearTimeout(shut); shut = setTimeout(() => set(false), 220); } });
    box.querySelectorAll(".subtoggle").forEach(t => t.addEventListener("click", () => {
      const open = t.getAttribute("aria-expanded") !== "true";
      t.setAttribute("aria-expanded", String(open)); document.getElementById(t.getAttribute("aria-controls")).hidden = !open;
    }));
    box.addEventListener("keydown", e => {
      if (e.key === "ArrowDown") set(true);
      const ls = links(), i = ls.indexOf(document.activeElement);
      if (e.key === "Escape") { set(false); btn.focus(); }
      else if (e.key === "ArrowDown") { e.preventDefault(); ls[Math.min(i + 1, ls.length - 1)].focus(); }
      else if (e.key === "ArrowUp") { e.preventDefault(); if (i > 0) ls[i - 1].focus(); else { set(false); btn.focus(); } }
    });
    box.addEventListener("focusout", e => { if (wide.matches && e.relatedTarget && !box.contains(e.relatedTarget)) set(false); });
    box.close = () => set(false);
  }
  // a press anywhere else closes an open menu; a new #m= (a member picked on the London page) redraws the bar
  document.addEventListener("pointerdown", e => { if (wide.matches) document.querySelectorAll(".navmenu.open").forEach(b => { if (!b.contains(e.target) && b.close) b.close(); }); });
  window.addEventListener("hashchange", bar);

  // ================================================================ when the site was last updated, and a button that asks for an update
  function updated() {
    const wrap = document.querySelector(".wrap");
    if (!nav() || !wrap || document.getElementById("updated")) return;
    const days = Math.max(0, Math.round((new Date().setHours(12, 0, 0, 0) - new Date(UPDATED + "T12:00:00")) / 864e5));
    const ago = days === 0 ? "today" : days === 1 ? "yesterday" : days < 60 ? `${days} days ago` : `about ${Math.round(days / 30.4)} months ago`;
    const box = document.createElement("section");
    box.id = "updated"; box.className = "updated"; box.setAttribute("aria-label", "Last update of this site");
    box.innerHTML = `<div class="when">${ICON.edition}<span>This site was last updated</span><b><time datetime="${UPDATED}">${day(UPDATED)}</time></b><span>${ago} · edition ${EDITION}</span></div>` +
      `<div class="ask"><button type="button" class="bigbtn run">Ask for an update</button><div class="asked" role="status"></div></div>`;
    wrap.prepend(box);
    const btn = box.querySelector("button"), out = box.querySelector(".asked"), KEY = "update-asked";
    let mine = false, n = null;
    try { mine = localStorage.getItem(KEY) === RELEASE; } catch (e) { /* storage is off: the button simply works again next time */ }
    const issue = `${REPO}/issues/new?` + new URLSearchParams({ title: "Please update the site",
      body: `@sthsci, please update this page: ${location.origin}${location.pathname}\n\nWhat is out of date or missing:\n` });
    const show = failed => {
      btn.disabled = mine; btn.textContent = mine ? "\u2713 You asked for an update" : "Ask for an update";
      const tally = n === null ? "" : n === 0 ? "Nobody has asked since this update." : `<b class="num">${n.toLocaleString("en-GB")}</b> ${n === 1 ? "request" : "requests"} since this update.`;
      out.innerHTML = (failed ? "The counter did not answer, so this was not counted. " : tally + " ") +
        (mine || failed ? `<a href="${issue}" target="_blank" rel="noopener">Say what needs updating</a> (GitHub)` : "");
      const num = out.querySelector(".num");
      if (num && window.Motion) window.Motion.digits(num, n);
    };
    const call = what => fetch(ASKS.replace("%", what), { referrerPolicy: "no-referrer", credentials: "omit", cache: "no-store" })
      .then(r => r.status === 404 ? { value: 0 } : r.ok ? r.json() : Promise.reject(r.status)).then(d => { n = Math.max(0, Number(d.value) || 0); });
    btn.addEventListener("click", () => {
      btn.disabled = true; btn.textContent = "Sending\u2026";
      call("hit").then(() => { mine = true; try { localStorage.setItem(KEY, RELEASE); } catch (e) { /* as above */ } show(); }, () => show(true));
    });
    show(); call("get").then(() => show(), () => {});
  }

  // ================================================================ tags under the title
  const kindTag = (k, cls = "tag") => `<a class="${cls} k-${k}" href="${at("methods/#evidence")}" title="${esc(KINDS[k][1])}">${ICON[k]}<b>${KINDS[k][0]}</b></a>`;
  function tags() {
    const n = nav(), info = n && INFO[n.dataset.current], lede = document.querySelector(".wrap > header .lede");
    if (!info || !lede || document.querySelector(".tags.auto") || n.dataset.current === "university") return;
    const [kinds, cover, folder] = info, ul = document.createElement("div");
    ul.className = "tags auto"; ul.setAttribute("aria-label", "About this page");
    ul.innerHTML = (kinds ? kinds.split(" ").map(k => kindTag(k)).join("") : "") +
      (cover ? `<span class="tag">${ICON.place}${esc(cover)}</span>` : "") + `<span class="tag">${ICON.edition}Edition ${EDITION}</span>` +
      (DOI ? `<a class="tag doi" href="https://doi.org/${DOI}"><i>DOI</i>${DOI}</a>` : "") +
      (folder ? `<a class="tag" href="${REPO}/tree/main/${folder}">${ICON.data}Open data</a>` : "") +
      `<button type="button" class="tag" data-cite>${ICON.cite}Cite and sources</button>`;
    lede.after(ul);
  }

  // ================================================================ dialogs
  function dialog(id, html) {
    let d = document.getElementById(id);
    if (!d) {
      d = document.createElement("dialog"); d.id = id; d.className = "dlg"; document.body.appendChild(d);
      d.addEventListener("click", e => { if (e.target === d || e.target.closest(".x")) d.close(); });
    }
    d.innerHTML = html;
    if (!d.open) d.showModal();
    return d;
  }

  // ---- find a university
  const fold = s => String(s).normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/ß/g, "ss").replace(/ł/gi, "l").replace(/ø/gi, "o").replace(/ı/g, "i").toLowerCase().replace(/[^\p{L}\p{N}]+/gu, " ").trim();
  let list = null;
  function lookup(q, most = 12) {  // best matches first: a whole name or acronym, the start of the short name, of the name, of every word, of a name in another language, then anywhere
    const f = fold(q), words = f.split(" ");
    if (!f || !list) return [];
    const hits = [];
    for (const u of list) {
      const s = u.fs, m = u.fn;
      const r = s === f || m === f || u.more.includes(f) ? 0 : s.startsWith(f) ? 1 : m.startsWith(f) ? 2 : words.every(w => u.ws.some(x => x.startsWith(w))) ? 3
        : u.more.some(x => x.startsWith(f) || (f.length > 1 && /[^\u0000-\u024f]/.test(f) && x.includes(f))) ? 4 : m.includes(f) ? 5 : -1;
      if (r >= 0) hits.push([r, u]);
    }
    return hits.sort((a, b) => a[0] - b[0]).slice(0, most).map(h => h[1]);  // the list is in order of research volume, so ties keep the larger first
  }
  function initials(name, short) {
    if (short && /^[A-Z][A-Za-z&]{1,4}$/.test(short) && short.replace(/[^A-Z]/g, "").length >= 2) return short.slice(0, 5);
    const w = name.replace(/\(.*?\)|["“”„'’]/g, "").split(/[\s,–-]+/).filter(x => x && !/^(university|universit\w*|universid\w*|of|the|and|&|at|in|for|de|la|di|da|do|du|del|des|college|institute|national|state)$/i.test(x));
    if (!w.length) return name.slice(0, 2).toUpperCase();
    return w.length === 1 ? w[0][0].toUpperCase() + (w[0][1] || "").toLowerCase() : w.slice(0, 3).map(x => x[0].toUpperCase()).join("");
  }
  // A university's own logo where a free one exists (assets/logos/), otherwise a tile with its letters. For Imperial it is the old logo, on purpose.
  let logos = null;
  const logo = (id, kind = "s") => {
    if (!window.LOGOS || !id) return "";
    if (!logos) { logos = { s: new Map(), w: new Map(), long: new Map() }; for (const k in logos) for (const e of LOGOS[k].split(" ")) { const a = e.split("="); a.forEach(x => logos[k].set(x, a[0].replace(":", "-"))); } }
    const f = logos[kind].get(id.replace(/^s:/, "st:")); return f ? at(`assets/logos/${kind === "w" ? "wide/" : ""}${f}.webp`) : "";
  };
  const badge = (u, big = "") => {
    const small = logo(u.id), wide = (big || !small && !logo(u.id, "long")) && logo(u.id, "w"), pic = wide || small; if (pic) return `<span class="ubadge pic${big ? " big" : ""}${wide ? (big ? " wide" : " strip") : ""}" aria-hidden="true"${u.id === "uk:10003270" ? ` title="Imperial's old logo, on purpose"` : ""}><img src="${pic}" alt="" decoding="async"></span>`;
    const t = u.b || initials(u.name, u.short); return `<span class="ubadge${big ? " big" : ""}" style="--c:var(--${u.ed});--t:var(--on-${u.ed})${t.length === 3 ? "" : `;font-size:${((big ? 25 : 13) * [0, 1.5, 1.22, 1, .82, .68][t.length]).toFixed(1)}px`}" aria-hidden="true">${esc(t)}</span>`;
  };
  function withList(then) {
    if (list) return then();
    const ready = () => {
      list = (window.FIND || []).map(([id, name, short, where, more, b]) => ({ id, name, short, where, b, more: more ? more.split(" | ").map(fold) : [], ed: regionOf(id), fn: fold(name), fs: fold(short || name), ws: fold(name + " " + short + " " + where + " " + (REGIONS[regionOf(id)] || "")).split(" ") }));
      then();
    };
    const names = () => { if (window.FIND) ready(); else script(at("assets/find.js"), ready); };
    if (window.LOGOS) names(); else script(at("assets/logos/list.js"), names);  // ids that start with "s:" are universities on the subject pages only
  }
  function find(start = "", then = null) {  // then: what to do with the chosen id, instead of opening its profile
    const d = dialog("find-dlg", `<div class="dhead">${ICON.find.replace("<svg", '<svg width="20" height="20"')}<input type="search" placeholder="Name, short name or place: UCL, Kyoto, 清华" aria-label="Find a university" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="true" aria-controls="find-list"><button type="button" class="x" aria-label="Close">×</button></div>` +
      `<ul class="found" id="find-list" role="listbox"></ul><div class="foot">3,990 universities in eight regions. Arrow keys to move, Enter to open.</div>`);
    const inp = d.querySelector("input"), ul = d.querySelector("ul");
    let hits = [], on = 0;
    const paint = () => {
      ul.innerHTML = hits.length ? hits.map((u, i) => `<li role="option" id="find-${i}" aria-selected="${i === on}"><a href="${u.ed === "s" ? `${at("students/")}#u=${u.id.slice(2)}` : `${at("university/")}#${encodeURIComponent(u.id).replace("%3A", ":")}`}" class="${i === on ? "on" : ""}" tabindex="-1">${badge(u)}<span>${esc(u.name)}${u.short && fold(u.short) !== fold(u.name) && u.short.length < 14 ? ` <small style="display:inline">(${esc(u.short)})</small>` : ""}<small>${esc(u.where)} · ${REGIONS[u.ed] || "on the subject pages only"}</small></span></a></li>`).join("")
        : `<li class="none">${inp.value.trim() ? "No university of that name here. Try its English name or its city. Universities in Central America, the Caribbean and Central Asia are not covered yet." : "Start typing a name."}</li>`;
      inp.setAttribute("aria-activedescendant", hits.length ? `find-${on}` : "");
      const a = ul.querySelector("a.on"); if (a) a.scrollIntoView({ block: "nearest" });
    };
    const go = () => withList(() => { hits = (inp.value.trim() ? lookup(inp.value, 40) : list.slice(0, 8)).filter(u => !then || u.ed !== "s").slice(0, 12); on = 0; paint(); });
    inp.addEventListener("input", go);
    inp.addEventListener("keydown", e => {
      if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); on = Math.max(0, Math.min(hits.length - 1, on + (e.key === "ArrowDown" ? 1 : -1))); paint(); }
      else if (e.key === "Enter" && hits[on]) { e.preventDefault(); ul.querySelector("a.on").click(); }
    });
    ul.addEventListener("click", e => {
      const a = e.target.closest("a"); if (!a) return;
      if (then) { e.preventDefault(); then(hits[[...ul.children].indexOf(a.closest("li"))].id); }
      d.close();
    });
    inp.value = start; inp.focus(); go();
  }
  document.addEventListener("keydown", e => {
    const typing = /^(INPUT|TEXTAREA|SELECT)$/.test((e.target.tagName || "")) || e.target.isContentEditable;
    if ((e.key === "/" && !typing && !e.metaKey && !e.ctrlKey && !e.altKey) || (e.key.toLowerCase() === "k" && (e.metaKey || e.ctrlKey))) { e.preventDefault(); find(); }
  });

  // ---- cite this page, and the sources behind it
  // The whole project is cited by the archived edition. A page is cited as it was read, with the DOI of the project: pages change between archives.
  function citation(title, url, whole = false) {
    const y = UPDATED.slice(0, 4), today = new Date().toISOString().slice(0, 10), tex = title.replace(/#/g, "\\#").replace(/&/g, "\\&"), entry = o => `@misc{hdu${y},\n${Object.entries(o).map(([k, v]) => `  ${k.padEnd(9)} = {${v}}`).join(",\n")}\n}`;
    if (whole) return { text: `Marsian, J. (${ARCHIVE.date.slice(0, 4)}). ${title} (Version ${ARCHIVE.edition}) [Data set]. Zenodo. https://doi.org/${ARCHIVE.doi}`,
      bib: entry({ author: "Marsian, Jiggle", title: tex, year: ARCHIVE.date.slice(0, 4), version: ARCHIVE.edition, publisher: "Zenodo", doi: ARCHIVE.doi, url: `https://doi.org/${ARCHIVE.doi}` }) };
    return { text: `Marsian, J. (${y}). ${title}. High-Dimensional Universities. https://doi.org/${DOI}. Page read on ${day(today)}: ${url}`,
      bib: entry({ author: "Marsian, Jiggle", title: tex, year: y, howpublished: "High-Dimensional Universities", doi: DOI, url, note: `Site updated ${UPDATED}, page read ${today}` }) };
  }
  const sourceList = (keys, licence) => `<ul class="srcs">${keys.filter(k => window.SOURCES[k]).map(k => { const [name, use, doi, url, lic, , what] = window.SOURCES[k];
    return `<li><b>${url ? `<a href="${url}" target="_blank" rel="noopener">${esc(name)}</a>` : esc(name)}</b>: ${esc(use)}.${doi ? ` <span class="d">DOI <a href="https://doi.org/${doi}" target="_blank" rel="noopener">${doi}</a></span>${what === "data" ? "" : ` (${what})`}` : ""}${licence && lic ? ` <span style="color:var(--ink-3)">${esc(lic)}</span>` : ""}</li>`; }).join("")}</ul>`;
  const withSources = then => window.SOURCES ? then() : script(at("assets/sources.js"), then);
  function cite() {
    withSources(() => {
      const n = nav(), key = BY[n.dataset.current] ? n.dataset.current : "home", info = INFO[key] || [], h = key === n.dataset.current && document.querySelector(".wrap > header h1");
      const whole = key === "home", title = whole ? NAME : (h ? h.textContent : document.title).replace(/\s+/g, " ").trim(), url = SITE + BY[key].href + (key === "university" ? location.hash : "");
      const c = citation(title, url, whole), keys = info[3] === "*" ? Object.keys(window.SOURCES) : (info[3] || "").split(" ").filter(Boolean);
      const d = dialog("cite-dlg", `<div class="dhead"><h2>Cite this page</h2><button type="button" class="x" aria-label="Close">×</button></div><div class="dbody">` +
        `<div class="citebox"><span>${esc(c.text)}</span><button type="button" class="copy">Copy</button></div>` +
        `<div class="citebox"><pre>${esc(c.bib)}</pre><button type="button" class="copy">Copy</button></div>` +
        (/rated/.test(info[0] || "") ? `<p><b>AI-rated figures</b> are Claude Opus 5.6's opinions. If you quote one, please say so.</p>` : "") +
        (keys.length ? `<h2 style="font:650 17px/1.3 var(--display);margin:4px 0 4px">Sources behind this page</h2>${sourceList(keys)}` : "") +
        `<p><a href="${at("methods/")}" style="color:var(--link)">How the numbers are made</a></p></div>`);
      wireCopy(d);
    });
  }
  function wireCopy(root) {
    root.querySelectorAll(".copy").forEach(b => b.addEventListener("click", () => {
      const t = b.parentElement.querySelector("span, pre").textContent;
      const done = ok => { b.textContent = ok ? "Copied" : "Press ⌘C"; setTimeout(() => { b.textContent = "Copy"; }, 1600); };
      const pick = () => { const r = document.createRange(); r.selectNodeContents(b.parentElement.querySelector("span, pre")); const s = getSelection(); s.removeAllRanges(); s.addRange(r); };
      if (navigator.clipboard) navigator.clipboard.writeText(t).then(() => done(true), () => { pick(); done(false); }); else { pick(); done(false); }
    }));
  }
  document.addEventListener("click", e => { if (e.target.closest("[data-cite]")) cite(); else if (e.target.closest("[data-find]")) find(); else if (e.target.closest("[data-access-switch]") && window.Paint) window.Paint.toggle(); });

  // ================================================================ comments on the pages that have none of their own (GitHub Discussions, through giscus)
  const TALK = { home: "The site", students: "Students by subject", cs: "Computer science students", statistics: "Statistics students", "applied-maths": "Applied mathematics students", "pure-maths": "Pure mathematics students", eee: "EEE students", mechanical: "Mechanical engineering students", aerospace: "Aerospace engineering students", civil: "Civil engineering students", "chemical-eng": "Chemical engineering students", "biomedical-eng": "Biomedical engineering students", industrial: "Industrial engineering students", energy: "Energy & nuclear engineering students", materials: "Materials science students", physics: "Physics students", astronomy: "Astronomy students", chemistry: "Chemistry students", earth: "Earth sciences students", environment: "Environmental science students", biology: "Biology students", biochemistry: "Biochemistry students", neuroscience: "Neuroscience students", pharmacology: "Pharmacology & pharmacy students", agriculture: "Agricultural & food science students", "cell-immunology": "Cell immunology", "t-cells": "T cells", "b-cells": "B cells", "nk-cells": "NK cells", "cell-cycle": "Cell cycle", "developmental-biology": "Developmental biology", "cancer-plasticity": "Cancer cell plasticity", "nanomedicine": "Nanomedicine", "protein-design": "Protein folding & design", "ageing": "Ageing", "theoretical-physics": "Theoretical physics", "particle-physics": "Particle physics", "polymers": "Polymer science", "optoelectronics": "Optoelectronic nanomaterials", "nanocatalysis": "Nanocatalysis", "batteries": "Batteries", "quantum-computing": "Quantum computing", "fusion": "Fusion energy", "mathematical-biology": "Mathematical biology", "scientific-ml": "Machine learning for science", "ai-research": "AI & machine learning", "robotics": "Robotics", "climate-modelling": "Climate modelling", retractions: "Retraction index", funding: "Research funding", careers: "Career paths", methods: "Methods and data", university: "University profiles", visitors: "Visitors" };
  function talk() {
    const n = nav(), term = n && TALK[n.dataset.current], foot = document.querySelector(".wrap > footer");
    if (!term || !foot || document.querySelector(".giscus, #comments")) return;
    const s = document.createElement("section");
    s.id = "comments"; s.className = "talk";
    s.innerHTML = `<h2>Comments</h2><p class="sub">Something wrong, missing or surprising? Leave a comment or a reply. Comments are kept as a GitHub Discussion, so you need a GitHub account to post.</p><div class="giscus"></div>`;
    foot.before(s);
    const load = () => {
      const g = document.createElement("script");
      const set = { repo: "sthsci/cooked-whatif", "repo-id": "R_kgDOWAUxdw", category: "Announcements", "category-id": "DIC_kwDOWAUxd84DMPyK", mapping: "specific", term: `Comments: ${term}`, strict: "0",
        "reactions-enabled": "1", "emit-metadata": "0", "input-position": "top", theme: "preferred_color_scheme", lang: "en", loading: "lazy" };
      Object.entries(set).forEach(([k, v]) => g.setAttribute("data-" + k, v));
      g.src = "https://giscus.app/client.js"; g.crossOrigin = "anonymous"; g.async = true; document.body.appendChild(g);
    };
    // only when someone scrolls down to it
    if ("IntersectionObserver" in window) { const io = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { io.disconnect(); load(); } }, { rootMargin: "600px" }); io.observe(s); } else load();
  }

  // ================================================================ footer
  function foot() {
    if (!nav() || document.querySelector(".site-foot")) return;
    const li = (key, label) => `<li><a href="${at(BY[key].href)}">${esc(label || BY[key].label)}</a></li>`;
    const f = document.createElement("div");
    f.className = "site-foot"; f.setAttribute("role", "contentinfo");
    f.innerHTML = `<div class="in"><div class="me">${MARK}<b>High-Dimensional Universities</b>An independent, open analysis. No university pays for, sees or approves its numbers.` +
      `<blockquote>“Everybody has won, and all must have prizes.”<cite>The Dodo, asked who won the race, in <i>Alice’s Adventures in Wonderland</i> (1865)</cite></blockquote></div>` +
      `<div><h3>Rankings</h3><ul>${["atlas", "map", "money", "world", "number-one", "research", "funding", "retractions", "careers"].map(k => li(k)).join("")}</ul><h3 style="margin-top:16px">Regions</h3><ul>${[...REGION_PAGES, ...CLOSER].map(k => li(k)).join("")}</ul></div>` +
      `<div><h3>Students</h3><ul>${["students", ...STUDENTS].map(k => li(k)).join("")}</ul></div>` +
      `<div><h3>Research fields</h3><ul>${FIELDS.flatMap(g => g.slice(1)).map(k => li(k)).join("")}</ul><h3 style="margin-top:16px">UK programmes</h3><ul>${["imperial", "oxford", "cambridge", "london"].map(k => li(k)).join("")}</ul></div>` +
      `<div><h3>About</h3><ul>${li("methods")}<li><a href="${at("methods/#sources")}">Sources and DOIs</a></li><li><button type="button" data-cite>Cite this page</button></li><li>${accessible("", "Accessible mode")}</li><li>${countSwitch("")}</li><li><a href="${at("methods/#colours")}">Colours and shapes</a></li><li><a href="${at("methods/#corrections")}">Corrections</a></li><li><a href="${at("methods/#logo")}">Why a dodo?</a></li>${li("visitors")}<li><a href="${REPO}">Code and data</a></li></ul></div></div>` +
      `<div class="base"><span>Edition ${EDITION}, updated ${day(UPDATED)}</span>${DOI ? `<a href="https://doi.org/${DOI}">DOI ${DOI}</a>` : ""}<span>Code under the MIT licence; data under each source’s own</span><span>Not affiliated with any university</span></div>`;
    document.body.appendChild(f);
  }

  // ================================================================ visits and page views: plain totals, no names, no cookies
  // A visit is counted once per browser tab and day, a view once per page, tab and day. Read back on the Visitors page.
  const SINCE = "2026-12-24";  // the day counting began
  const KEYS = { visits: "visits-all", day: d => `visits-day-${d}`, views: "views-all", page: key => `views-page-${key}`,
    where: cc => `where-${cc}`, placed: "where-all" };
  const hit = k => fetch(`${ABACUS}hit/${SPACE}/${k}`, { referrerPolicy: "no-referrer", credentials: "omit", cache: "no-store", keepalive: true }).catch(() => {});

  // Roughly where a visit came from. The browser's own time zone says which country the computer is set to,
  // and the lookup happens here, in the browser: no address is sent anywhere, nothing is asked of anyone else,
  // and what the site keeps is one tally per country. A time zone is not an address, and it is often wrong
  // (a traveller, a VPN, a clock left on another country) -- the visitors page says so.
  function country() {
    let tz = "";
    try { tz = Intl.DateTimeFormat().resolvedOptions().timeZone || ""; } catch (e) { /* no Intl: not placed */ }
    const place = () => { const cc = tz && window.WHERE && window.WHERE.zone[tz]; hit(KEYS.where(/^[A-Z]{2}$/.test(cc || "") ? cc : "ZZ")); hit(KEYS.placed); };
    if (window.WHERE) return place();
    const s = document.createElement("script");  // the table of time zones is fetched only when a visit is counted
    s.src = at("assets/where.js") + "?v=" + EDITION; s.onload = place; s.onerror = () => { hit(KEYS.where("ZZ")); hit(KEYS.placed); };
    document.head.appendChild(s);
  }

  // Nothing is counted, and nothing is put on anybody's computer, until the reader says yes. The answer itself is
  // kept (it has to be, to be honoured), and it can be changed at any time from the footer or the visitors page.
  const SAY = "count-ok";
  function saidCount() { try { return localStorage.getItem(SAY); } catch (e) { return "no"; } }   // no storage: nothing to count with
  function setCount(yes) {
    try { localStorage.setItem(SAY, yes ? "yes" : "no"); } catch (e) { /* then it is only for this page */ }
    document.querySelectorAll("[data-count-switch]").forEach(b => { b.setAttribute("aria-pressed", String(!!yes)); b.textContent = countLabel(yes); });
    const bar = document.getElementById("countbar"); if (bar) bar.remove();
    if (yes) visits();
  }
  const countLabel = yes => yes ? "Counted: yes" : "Counted: no";
  function countSwitch(cls) {
    const yes = saidCount() === "yes";
    return `<button type="button" class="${cls}" data-count-switch aria-pressed="${yes}" title="Whether this browser is counted in the site's visitor numbers">${countLabel(yes)}</button>`;
  }
  function askCount() {
    if (saidCount() || !document.body) return;
    const bar = document.createElement("div");
    bar.id = "countbar"; bar.className = "countbar"; bar.setAttribute("role", "region"); bar.setAttribute("aria-label", "Whether to count this visit");
    bar.innerHTML = `<p><b>Count this visit?</b> The <a href="${at("visitors/")}">visitors page</a> shows how many people open these pages, and which. ` +
      `Saying yes adds one to a few totals: the day, the page, and the country your browser's clock is set to. No cookies, no name, ` +
      `nothing that would recognise you later, and nothing at all is kept until you answer.</p>` +
      `<div class="go"><button type="button" class="yes">Yes, count it</button><button type="button" class="no">No</button></div>`;
    document.body.appendChild(bar);
    bar.querySelector(".yes").addEventListener("click", () => setCount(true));
    bar.querySelector(".no").addEventListener("click", () => setCount(false));
  }

  function visits() {
    const n = nav();
    if (!n || !BY[n.dataset.current] || saidCount() !== "yes") return;
    const key = n.dataset.current, today = new Date().toISOString().slice(0, 10), first = k => { if (sessionStorage.getItem(k) === today) return false; sessionStorage.setItem(k, today); return true; };
    let hits = [];
    try { if (first(`seen-${key}`)) hits = [KEYS.page(key), KEYS.views, ...(first("seen") ? [KEYS.day(today), KEYS.visits] : [])]; } catch (e) { return; }  // no storage: not counted rather than counted twice
    hits.forEach(hit);
    if (hits.includes(KEYS.visits)) country();  // a new visit: add one to its country's tally as well
    if (GOATCOUNTER && ONLINE && !document.getElementById("goatcounter-js")) {
      const s = document.createElement("script");
      s.id = "goatcounter-js"; s.async = true; s.src = "https://gc.zgo.at/count.js";
      s.dataset.goatcounter = `https://${GOATCOUNTER}.goatcounter.com/count`;
      s.dataset.goatcounterSettings = JSON.stringify({ path: location.pathname || "/" });  // the hash is never sent
      document.head.appendChild(s);
    }
  }

  window.SiteNav = { countSwitch, saidCount, setCount, render: bar, NAME, SITE, PAGES, LONDON, GOATCOUNTER, UPDATED, EDITION, DOI, ARCHIVE, KINDS, ICON, REGIONS, INFO, regionOf, MARK, fitLabels: () => fitLabels(), ABACUS, SPACE, SINCE, KEYS, ONLINE,
    find, cite, citation, badge, logo, initials, withList, lookup, sourceList, withSources, wireCopy, kindTag, at, esc, list: () => list };
  // ---- heatmaps on the regional pages: the names of the measures can be longer than the room left for them, so the
  // drawing's box is widened until every name is inside it, on screen and in an exported figure
  const fits = [], fitLabels = () => fits.forEach(f => f());
  function roomy() {
    document.querySelectorAll("svg#corr, svg#famHeat, svg#rankHeat, svg#rankCoef, svg#rankAgree").forEach(s => {
      const fit = () => {
        const v = s.viewBox.baseVal; if (!v || !s.childElementCount || !s.getClientRects().length) return;
        const b = s.getBBox(), x0 = Math.min(v.x, Math.floor(b.x - 2)), y0 = Math.min(v.y, Math.floor(b.y - 2)), x1 = Math.max(v.x + v.width, Math.ceil(b.x + b.width + 2)), y1 = Math.max(v.y + v.height, Math.ceil(b.y + b.height + 2));
        if (x0 !== v.x || y0 !== v.y || x1 !== v.x + v.width || y1 !== v.y + v.height) s.setAttribute("viewBox", `${x0} ${y0} ${x1 - x0} ${y1 - y0}`);
      };
      fits.push(fit);
      let t = 0; const soon = () => { clearTimeout(t); t = setTimeout(fit, 30); };
      new MutationObserver(soon).observe(s, { childList: true, attributes: true, attributeFilter: ["viewBox"] });
      new ResizeObserver(soon).observe(s);
    });
  }

  // The dodo asks for a comment, once the reader has stayed a while or read most of the way down. Sent away,
  // it stays away for three months; after a comment, for a year. Nothing about this is counted or stored anywhere
  // but in this browser.
  function saydodo() {
    const KEY = "say-dodo", now = Date.now(), MONTH = 2592e6;
    let until = 0; try { until = Number(localStorage.getItem(KEY)) || 0; } catch (e) { return; }  // no storage: no pop-up
    if (now < until) return;
    const box = document.createElement("div");
    box.className = "saydodo"; box.hidden = true;
    box.innerHTML = `<div class="card" hidden role="dialog" aria-label="Leave a comment">` +
      `<b>Anything to say?</b><p>What is wrong, what is missing, or what you would like to see: all of it helps, and it is all read.</p>` +
      `<div class="go"><a class="first" href="${REPO}/discussions/new/choose" target="_blank" rel="noopener">Leave a comment</a>` +
      `<a href="${REPO}/issues/new?${new URLSearchParams({ title: "Something is wrong on this page", body: `Page: ${location.origin}${location.pathname}\n\nWhat is wrong:\n` })}" target="_blank" rel="noopener">Report a problem</a></div>` +
      `<button type="button" class="away">No thanks, hide this</button></div>` +
      `<button type="button" class="bird" aria-label="Leave a comment" aria-expanded="false" title="Leave a comment">${MARK}</button>`;
    document.body.appendChild(box);
    const card = box.querySelector(".card"), bird = box.querySelector(".bird");
    const open = on => { card.hidden = !on; bird.setAttribute("aria-expanded", String(on)); if (on) card.querySelector("a").focus(); };
    bird.addEventListener("click", () => open(card.hidden));
    box.querySelector(".away").addEventListener("click", () => { box.remove(); try { localStorage.setItem(KEY, String(now + 3 * MONTH)); } catch (e) { /* nothing to remember it with */ } });
    box.querySelectorAll(".go a").forEach(a => a.addEventListener("click", () => { try { localStorage.setItem(KEY, String(now + 12 * MONTH)); } catch (e) { /* as above */ } setTimeout(() => box.remove(), 400); }));
    document.addEventListener("keydown", e => { if (e.key === "Escape" && !card.hidden) { open(false); bird.focus(); } });
    const deep = () => (scrollY + innerHeight) / Math.max(document.body.scrollHeight, 1) > .55;
    const show = () => { if (!box.hidden) return; box.hidden = false; removeEventListener("scroll", look); };
    const look = () => { if (deep()) show(); };
    addEventListener("scroll", look, { passive: true });
    setTimeout(show, 50e3);  // or simply after a while, for a page nobody scrolls
  }

  const start = () => { bar(); updated(); tags(); talk(); foot(); visits(); askCount(); roomy(); saydodo(); document.dispatchEvent(new Event("sitenav")); };
  if (document.readyState !== "loading") start();
  else {
    // the header, the update band and the tags go in as soon as the page's own header has arrived, not after its big data files
    const early = new MutationObserver(() => { const h = document.querySelector(".wrap > header"); if (nav() && h && h.nextElementSibling) { early.disconnect(); bar(); updated(); tags(); } });
    early.observe(document.documentElement, { childList: true, subtree: true });
    document.addEventListener("DOMContentLoaded", () => { early.disconnect(); start(); });
  }
})();
