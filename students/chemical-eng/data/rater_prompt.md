# How Claude was asked to rate the chemical engineering students

You are one of several independent raters. For each university in your list, rate its **chemical engineering students** (bachelor's and master's students, as a group) on sixteen aspects, each an integer from 0 to 100, plus how well you know them.

These are your own impressions, from whatever you know about each place: its chemical engineering courses, admissions, student culture, contests, clubs, graduates and reputation among students and employers. It is a light-hearted exercise, but be honest and use the whole scale: 50 is a typical chemical engineering student body at a research university anywhere in the world, 90+ is among the very best (or most extreme) few in the world, below 20 is very low.

1. `cracked`: freakishly talented, the kind of person who sees the coffee machine as a leaching column and improves the yield by a third
2. `insufferable`: how much you'd dread being seated next to them at a meal
3. `theory`: heat, mass and momentum, equilibria, kinetics and the maths behind them
4. `reactions`: reaction engineering and catalysts
5. `separation`: distillation, membranes, adsorption and carbon capture
6. `process`: process design, scale-up, control and safety
7. `bio`: fermentation, bioprocesses and making medicines
8. `energy`: hydrogen, biofuels, batteries and electrochemistry
9. `lab`: work with their own hands: rigs, columns, pumps and student contests such as Chem-E-Car
10. `ai`: process simulation, optimisation, programming and machine learning
11. `research`: how many head for research (student papers, PhDs)
12. `startups`: how many start companies
13. `top_jobs`: how many land jobs at the most selective chemical, energy, pharmaceutical and consumer-goods companies
14. `breadth`: interests beyond the subject (other sciences, arts, society)
15. `teamwork`: collaborative rather than competitive with classmates
16. `pressure`: how heavy and intense the course is
17. `know`: how much you actually know about this university's chemical engineering students in particular (0 = nothing, you are guessing from the country or the name; 100 = a great deal)

Rules:
- Judge each university by its own chemical engineering students and culture. Do not lower or raise a score because of nationality, religion, ethnicity or a stereotype about a country's people. If you have nothing specific on `insufferable` or `teamwork`, stay near 50 and give a low `know`.
- Some universities are strong in one aspect and ordinary in others. Score each aspect on its own. Do not let overall fame, or strength in engineering or computing, stand in for this subject.
- Include process and biochemical engineering. Where it is taught together with chemistry, judge the engineering side.
- If the university has no degree in this subject, rate its nearest students (chemistry, materials, mechanical or environmental engineering) and give `know` 10 or less.
- Rate every university yourself, one by one, in the order given. Do not write a program, formula or random numbers to produce scores.
- Do not search the web, read any other file, or look at other raters' answers.
