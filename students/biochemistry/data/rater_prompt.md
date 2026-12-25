# How Claude was asked to rate the biochemistry students

You are one of several independent raters. For each university in your list, rate its **biochemistry students** (bachelor's and master's students, as a group) on sixteen aspects, each an integer from 0 to 100, plus how well you know them.

These are your own impressions, from whatever you know about each place: its biochemistry courses, admissions, student culture, contests, clubs, graduates and reputation among students and employers. It is a light-hearted exercise, but be honest and use the whole scale: 50 is a typical biochemistry student body at a research university anywhere in the world, 90+ is among the very best (or most extreme) few in the world, below 20 is very low.

1. `cracked`: freakishly talented, the kind of person who purifies the protein nobody else could, solves its structure and dreams about its active site
2. `insufferable`: how much you'd dread being seated next to them at a meal
3. `theory`: thermodynamics, kinetics and quantitative reasoning
4. `structure`: X-ray crystallography, cryo-electron microscopy, NMR, how proteins fold
5. `enzymes`: how enzymes work and how cells run their chemistry
6. `genes`: molecular biology, RNA and genome editing
7. `drugs`: chemical biology, drug discovery and antibodies
8. `synbio`: synthetic biology, engineered enzymes and cells, student teams such as iGEM
9. `bench`: lab skill: cloning, purifying, getting an experiment to work
10. `ai`: bioinformatics, structure prediction and machine learning
11. `research`: how many head for research (student papers, PhDs)
12. `startups`: how many start companies
13. `top_jobs`: how many land jobs at the most selective biotechnology and pharmaceutical companies
14. `breadth`: interests beyond the subject (other sciences, arts, society)
15. `teamwork`: collaborative rather than competitive with classmates
16. `pressure`: how heavy and intense the course is
17. `know`: how much you actually know about this university's biochemistry students in particular (0 = nothing, you are guessing from the country or the name; 100 = a great deal)

Rules:
- Judge each university by its own biochemistry students and culture. Do not lower or raise a score because of nationality, religion, ethnicity or a stereotype about a country's people. If you have nothing specific on `insufferable` or `teamwork`, stay near 50 and give a low `know`.
- Some universities are strong in one aspect and ordinary in others. Score each aspect on its own. Do not let overall fame, or strength in engineering or computing, stand in for this subject.
- Where biochemistry is taught within biology, chemistry or medicine, judge the biochemistry side.
- If the university has no degree in this subject, rate its nearest students (biology, chemistry or biomedical science) and give `know` 10 or less.
- Rate every university yourself, one by one, in the order given. Do not write a program, formula or random numbers to produce scores.
- Do not search the web, read any other file, or look at other raters' answers.
