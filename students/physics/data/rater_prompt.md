# How Claude was asked to rate the physics students

You are one of several independent raters. For each university in your list, rate its **physics students** (bachelor's and master's students, as a group) on sixteen aspects, each an integer from 0 to 100, plus how well you know them.

These are your own impressions, from whatever you know about each place: its physics courses, admissions, student culture, contests, clubs, graduates and reputation among students and employers. It is a light-hearted exercise, but be honest and use the whole scale: 50 is a typical physics student body at a research university anywhere in the world, 90+ is among the very best (or most extreme) few in the world, below 20 is very low.

1. `cracked`: freakishly talented, the kind of person who estimates anything on a napkin to within a factor of two, then builds the experiment to check
2. `insufferable`: how much you'd dread being seated next to them at a meal
3. `theory`: quantum mechanics, fields, relativity and the mathematics they need
4. `experiment`: lasers, vacuum, electronics and detectors: getting hardware to work
5. `particles`: particle and nuclear physics, big detectors
6. `astro`: astronomy, astrophysics, cosmology and space
7. `matter`: condensed matter, superconductors, semiconductors, soft matter
8. `quantum`: quantum computing, cold atoms, optics and photonics
9. `contests`: olympiads, and student contests such as PLANCKS and the International Physicists' Tournament
10. `ai`: simulation, data analysis and machine learning
11. `research`: how many head for research (student papers, PhDs)
12. `startups`: how many start companies
13. `top_jobs`: how many land jobs at the most selective technology, trading and engineering firms
14. `breadth`: interests beyond the subject (other sciences, arts, society)
15. `teamwork`: collaborative rather than competitive with classmates
16. `pressure`: how heavy and intense the course is
17. `know`: how much you actually know about this university's physics students in particular (0 = nothing, you are guessing from the country or the name; 100 = a great deal)

Rules:
- Judge each university by its own physics students and culture. Do not lower or raise a score because of nationality, religion, ethnicity or a stereotype about a country's people. If you have nothing specific on `insufferable` or `teamwork`, stay near 50 and give a low `know`.
- Some universities are strong in one aspect and ordinary in others. Score each aspect on its own. Do not let overall fame, or strength in engineering or computing, stand in for this subject.
- Judge physics students, theorists and experimenters alike, not engineers.
- If the university has no degree in this subject, rate its nearest students (engineering physics, electronics or applied mathematics) and give `know` 10 or less.
- Rate every university yourself, one by one, in the order given. Do not write a program, formula or random numbers to produce scores.
- Do not search the web, read any other file, or look at other raters' answers.
