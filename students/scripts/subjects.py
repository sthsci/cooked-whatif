"""
The subjects of the students channel. To add one: a rating brief and ratings in <key>/data/, its papers through
fetch_openalex.py (MEASURES), its alumni through fetch_wikidata.py, its companies through fetch_companies.py (SUBJECTS),
an entry here and a page in <key>/index.html; then run build.py <key>.
"""
import numpy as np, pandas as pd

LOG, SHARE, PLAIN = "log", "share", "plain"


def shares(num, den, k=50):
    return (num + k * num.sum() / den.sum()) / (den + k)          # small counts are pulled to the overall share


def cs_record(o, al, src):
    ic = pd.read_csv(src / "icpc_finals.csv").set_index("id").loc[o.index]; n = o.papers
    raw = pd.DataFrame(dict(volume=n, top10=o.top10 / n, focus=n / o.all_fields, ai_top=o.ai_top10, ai_share=o.ai / n, compute_papers=o.compute, theory_share=o.theory / n, systems_share=o.systems / n,
                            company=o.company / n, intl=o.intl / n, icpc=ic.score, alumni=al.cs))
    fit = pd.DataFrame(dict(volume=np.log10(n), top10=shares(o.top10, n), focus=raw.focus, ai_top=np.log1p(o.ai_top10), ai_share=shares(o.ai, n), compute_papers=np.log1p(o.compute), theory_share=shares(o.theory, n),
                            systems_share=shares(o.systems, n), company=shares(o.company, n), intl=shares(o.intl, n), icpc=ic.score, alumni=np.log1p(al.cs)))
    return raw, fit, {"icpc": [[int(f), int(m)] for f, m in zip(ic.finals, ic.medals)]}


def eee_record(o, al, src):
    n = o[["chips", "devices", "power", "comms", "control"]].sum(axis=1)
    raw = pd.DataFrame(dict(volume=n, top10=o.top10 / n, chips_share=o.chips / n, devices_share=o.devices / n, power_share=o.power / n, comms_share=o.comms / n, control_share=o.control / n, chip_journals=o.chip_journals,
                            company=o.company / n, intl=o.intl / n, alumni=al.eee))
    fit = pd.DataFrame(dict(volume=np.log10(n + 1), top10=shares(o.top10, n), **{f"{a}_share": shares(o[a], n) for a in ("chips", "devices", "power", "comms", "control")}, chip_journals=np.log1p(o.chip_journals),
                            company=shares(o.company, n), intl=shares(o.intl, n), alumni=np.log1p(al.eee)))
    return raw, fit, {}


SUBJECTS = dict(
    cs=dict(name="Computer science", short="CS", raters=4, record_fn=cs_record, jobs="big_tech", charts=True,
            aspects=[("cracked", "Technical brilliance"), ("insufferable", "Hard to sit next to"), ("theory", "Theory & maths"), ("systems", "Building systems"), ("ai", "AI & machine learning"), ("ai_build", "Building with AI"),
                     ("compute", "Large-scale computing"), ("contests", "Programming contests"), ("research", "Heading for research"), ("startups", "Founding companies"), ("big_tech", "Top tech & trading jobs"), ("ai_labs", "Heading for AI labs"),
                     ("breadth", "Interests beyond computing"), ("teamwork", "Teamwork"), ("pressure", "Workload & pressure")],
            record=[("volume", "CS papers", LOG), ("top10", "Highly cited CS papers", SHARE), ("focus", "CS share of all papers", SHARE), ("ai_top", "Highly cited AI papers", LOG), ("ai_share", "AI share of CS papers", SHARE), ("compute_papers", "Computing papers", LOG),
                    ("theory_share", "Theory share", SHARE), ("systems_share", "Systems share", SHARE), ("company", "Papers with companies", SHARE), ("intl", "Papers with other countries", SHARE), ("icpc", "ICPC World Finals record", PLAIN), ("alumni", "Computing alumni on Wikipedia", LOG)],
            companies=["ai", "big", "chips", "asia", "quant"], axes=dict(claude=["cracked", "breadth", "teamwork"], character=["breadth", "teamwork", "startups"], record=["volume", "icpc", "alumni"])),
    eee=dict(name="Electrical and electronic engineering", short="EEE", raters=4, record_fn=eee_record, jobs="top_jobs", charts=False,
             aspects=[("cracked", "Technical brilliance"), ("insufferable", "Hard to sit next to"), ("theory", "Maths, signals & fields"), ("hands_on", "Building real hardware"), ("chips", "Chip design"), ("devices", "Devices & photonics"), ("power", "Power & energy"),
                      ("comms", "Communications & signals"), ("control", "Control & robotics"), ("ai", "AI & its hardware"), ("research", "Heading for research"), ("startups", "Founding companies"), ("top_jobs", "Top chip & tech jobs"),
                      ("breadth", "Interests beyond engineering"), ("teamwork", "Teamwork"), ("pressure", "Workload & pressure")],
             record=[("volume", "EEE papers", LOG), ("top10", "Highly cited EEE papers", SHARE), ("chips_share", "Chips & circuits share", SHARE), ("devices_share", "Devices & photonics share", SHARE), ("power_share", "Power & energy share", SHARE), ("comms_share", "Communications share", SHARE),
                     ("control_share", "Control & robotics share", SHARE), ("chip_journals", "Papers in core chip journals", LOG), ("company", "Papers with companies", SHARE), ("intl", "Papers with other countries", SHARE), ("alumni", "Engineers & IEEE Fellows on Wikipedia", LOG)],
             companies=["chips", "power", "telecom", "asia", "aero", "big", "ai"], axes=dict(claude=["cracked", "breadth", "teamwork"], character=["breadth", "teamwork", "startups"], record=["volume", "chips_share", "alumni"])))

# each group is named after what its universities score highest or lowest on once the overall level is removed, in this order
SUBJECTS["cs"]["groups"] = [("theory", 1, "Theory and contests"), ("systems", 1, "Systems builders"), ("ai_build", 1, "AI product makers"), ("breadth", 1, "Broad and research-minded")]
SUBJECTS["eee"]["groups"] = [("research", 1, "Close to physics"), ("teamwork", 1, "Hands-on team players"), ("startups", 1, "Careers and start-ups"), ("pressure", 1, "Rigorous and classical")]
# a closer look at one strand: Claude's aspects against the facts nearest to them ("co:" = people at a group of companies)
SUBJECTS["cs"]["focus"] = dict(aspects=["ai", "ai_build", "compute", "ai_labs"], facts=["ai_top", "ai_share", "compute_papers", "co:ai", "co:chips"], pairs=[("ai", "ai_top"), ("compute", "compute_papers"), ("ai_labs", "co:ai")])
SUBJECTS["eee"]["focus"] = dict(aspects=["chips", "devices", "power", "comms", "control", "ai"], facts=["chip_journals", "n_chips", "n_devices", "n_power", "n_comms", "n_control", "co:chips", "co:power"],
                                pairs=[("chips", "chip_journals"), ("devices", "n_devices"), ("power", "n_power"), ("comms", "n_comms"), ("control", "n_control")])
