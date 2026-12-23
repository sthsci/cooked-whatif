"""The words of each subject page that differ between subjects. build.py puts them into page.html."""
TEXT = dict(
    cs=dict(
        who="CS students", field="computer science", Field="Computer science", checked="research, contest results and alumni",
        focus_h2="AI and computing, up close",
        focus_sub="AI now shapes most computing careers, so four of the aspects cover it: machine learning, building products with AI, large-scale computing and heading for AI labs. Three of them have a measured fact close enough to set beside Claude's score.",
        tech_h2="Who ends up at the AI labs and tech giants?",
        defs="“Brilliant” and “hard to sit next to” use the original chart's definitions.",
        retest="For the <span data-s=\"first_n\"></span> universities in the first edition, the new averages match those of six earlier runs almost exactly (correlation <span data-s=\"first_low\"></span> or higher on every aspect they share). ",
        record="<span data-s=\"papers\" data-f=\"int\"></span> computer science papers from 2021–2025, counted once per university (OpenAlex): how many, how highly cited, on what, and with whom. “Computing papers” are on parallel, cloud and distributed computing, storage, on-chip networks and AI hardware. Results from ten ICPC World Finals, 2016–2025 (cphof.org). Alumni who are computer scientists or programmers with a Wikipedia page (Wikidata), which favours older and English-speaking universities. Merged universities are counted with the ones they came from.",
        missing="Most of the record describes departments and past graduates rather than today's students. Only the contests test students directly, and only a few of them. Nothing here measures how well students build with AI, so that score is Claude's word alone.",
        credit="; ICPC standings via cphof.org"),
    eee=dict(
        who="EEE students", field="electrical and electronic engineering", Field="Electrical and electronic engineering", checked="research, chip journals and alumni",
        focus_h2="Chips, power, signals: who is known for what?",
        focus_sub="EEE is several subjects under one name. Pick one to see who Claude rates highest for it, next to who publishes most in it.",
        tech_h2="Who ends up at the chip, power and telecoms companies?",
        defs="“Hard to sit next to” uses the definition from the computer science chart that started this, and “brilliant” adapts it to people who build hardware.",
        retest="",
        record="<span data-s=\"papers\" data-f=\"int\"></span> papers from 2021–2025 in five parts of the subject, counted once per university in each (OpenAlex): chips and circuits, devices and photonics, power and energy, communications, and control and robotics. Battery and solar-cell chemistry is left out. We also count papers in six core journals for circuits and devices, and alumni with a Wikipedia page who are electrical or electronic engineers or IEEE Fellows (Wikidata), which favours older and English-speaking universities. Merged universities are counted with the ones they came from.",
        missing="There is no worldwide student contest in EEE to check against, as ICPC is for computer science, so the record here describes departments and past graduates only. Claude also knows this subject less well: more of its scores are guesses.",
        credit=""),
)
