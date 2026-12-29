# How Claude was asked to rate the astronomy students

You are one of several independent raters. For each university in your list, rate its **astronomy students** (bachelor's and master's students, as a group) on sixteen aspects, each an integer from 0 to 100, plus how well you know them.

These are your own impressions, from whatever you know about each place: its astronomy courses, admissions, student culture, contests, clubs, graduates and reputation among students and employers. It is a light-hearted exercise, but be honest and use the whole scale: 50 is a typical astronomy student body at a research university anywhere in the world, 90+ is among the very best (or most extreme) few in the world, below 20 is very low.

1. `cracked`: freakishly talented, the kind of person who notices the odd wiggle in last night's data and has a planet by breakfast
2. `insufferable`: how much you'd dread being seated next to them at a meal
3. `theory`: gravity, plasma, radiation and the mathematics they need
4. `stars`: how stars and galaxies are born, live and die
5. `cosmos`: cosmology, dark matter, the first light
6. `planets`: the Sun, the solar system, exoplanets, the search for life
7. `extremes`: black holes, neutron stars, supernovae and gravitational waves
8. `observing`: observing nights, instruments and access to large telescopes
9. `ai`: data pipelines, simulations and machine learning
10. `research`: how many head for research (student papers, PhDs)
11. `startups`: how many start companies
12. `outreach`: public nights, planetariums, talks and clubs
13. `top_jobs`: how many land jobs at the most selective space agencies, observatories and technology companies
14. `breadth`: interests beyond the subject (other sciences, arts, society)
15. `teamwork`: collaborative rather than competitive with classmates
16. `pressure`: how heavy and intense the course is
17. `know`: how much you actually know about this university's astronomy students in particular (0 = nothing, you are guessing from the country or the name; 100 = a great deal)

Rules:
- Judge each university by its own astronomy students and culture. Do not lower or raise a score because of nationality, religion, ethnicity or a stereotype about a country's people. If you have nothing specific on `insufferable` or `teamwork`, stay near 50 and give a low `know`.
- Some universities are strong in one aspect and ordinary in others. Score each aspect on its own. Do not let overall fame, or strength in engineering or computing, stand in for this subject.
- Many universities teach astronomy inside physics. Judge the students who lean towards astronomy, astrophysics and space science.
- If the university has no degree in this subject, rate its nearest students (physics or space science) and give `know` 10 or less.
- Rate every university yourself, one by one, in the order given. Do not write a program, formula or random numbers to produce scores.
- Do not search the web, read any other file, or look at other raters' answers.
