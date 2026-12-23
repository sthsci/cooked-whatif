"""
A Bonsai tree of every university in the world pool, in the same space as the atlas's PCA, UMAP and t-SNE
(scripts/space_world.py: eleven measures, weighted by block; tuition is shown on the cards but takes no part in distances).

Bonsai (de Groot, Morillo Leonardo, Pachkov & van Nimwegen, University of Basel; Nature Biotechnology, 2026;
code at github.com/dhdegroot/Bonsai-data-representation under CC BY-NC 4.0) finds the most likely tree that links
all the universities: the length of the path between two of them along the branches stands for how far apart they
are in the eleven measures. A tree can be drawn flat without folding, so the branches are drawn to scale; what is lost
goes in fitting the measures to a tree, and straight-line distance means little (follow the branches instead). Same
official code and commit as the regional editions' trees; no Bonsai code is redistributed here.

    python3 -I scripts/bonsai_world.py prep                         # data/bonsai_input/
    BONSAI_DIR=... PYTHON=... [NP=4] scripts/run_bonsai.sh        # data/bonsai_output/final_bonsai*, then post:
    BONSAI_DIR=... $PYTHON -I scripts/bonsai_world.py post          # atlas-bonsai.js, data/atlas_bonsai.csv

Inputs. The eleven space measures, z-scored across the pool, capped at +-3 and weighted by block exactly as in
embed_world.py (research volume and highly cited share x 0.83, the five subject-mix measures x 0.59, the rest x 1).
Bonsai takes an error bar for every value, which lets it treat gaps honestly instead of counting them as average. In
pool standard deviations, before the same weighting:
- a measured value: 0.1;
- an estimate: 0.5 (research volume or highly cited share estimated from OpenAlex for universities outside the Leiden
  Ranking; AI exposure, hands-on work and the STEM, health and arts shares from the research proxy where there are
  no open data on graduates by field);
- a retraction rate: its own error bar, from 0.1 for a large university to 1 for one with few papers (space_world.py);
- no data: value 0 with an error bar of 5, which carries almost no information (as in the regional editions).
All eleven measures are kept (Bonsai's own rescaling is off).

post draws the tree with Bonsai-scout's own layout (equal angle, then equal daylight; from BONSAI_DIR) and writes
atlas-bonsai.js (window.ATLAS_BONSAI: positions of every university and every inner node, the branches, and how
faithful the tree is) and data/atlas_bonsai.csv.
"""
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from space_world import SD_ESTIMATED, SD_MEASURED, SPACE_KEYS, load, space  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SEED, K_NN = 7, 10
SD_MISSING = 5.0
IN, OUT = ROOT / "data" / "bonsai_input", ROOT / "data" / "bonsai_output"


def safe_id(i):
    """Bonsai writes Newick trees, which cannot hold ':', ',', '(', ')' or ';' in a name."""
    return re.sub(r"[:,();]", "_", i)


def prep(out=IN):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    w = load()
    sp = space(w)
    vals = sp["X"]                                                    # weighted; missing = 0
    sd = np.where(np.isnan(sp["Ss"]), SD_MISSING * sp["wt"], sp["Ss"])  # weighted error bars; missing = 5 x weight
    np.savetxt(out / "features.txt", vals.T, delimiter="\t", fmt="%.6f")  # features as rows, universities as columns
    np.savetxt(out / "standard_deviations.txt", sd.T, delimiter="\t", fmt="%.6f")
    ids = [safe_id(i) for i in w.id]
    assert len(set(ids)) == len(ids)
    (out / "cellID.txt").write_text("\n".join(ids) + "\n")
    (out / "geneID.txt").write_text("\n".join(SPACE_KEYS) + "\n")
    raw = np.where(np.isnan(sp["Ss"]), SD_MISSING, sp["Ss"] / sp["wt"])
    print(f"{len(w)} universities x {len(SPACE_KEYS)} measures -> {out}; weights {dict(zip(SPACE_KEYS, sp['wt'].round(3)))}")
    print("error bars:", {k: {str(v): int(c) for v, c in zip(*np.unique(raw[:, j].round(3), return_counts=True))} for j, k in enumerate(SPACE_KEYS)})


def knn_sets(D, k):
    """Each row's k nearest columns in a square distance matrix, itself excluded."""
    D = D.copy()
    np.fill_diagonal(D, np.inf)
    return np.argpartition(D, k, axis=1)[:, :k]


def kept(a, b, k):
    return float(np.mean([len(set(p) & set(q)) / k for p, q in zip(a, b)]))


def post(results=OUT):
    sys.path.insert(0, os.environ["BONSAI_DIR"])
    from bonsai_scout.my_tree_layout import getLayout, reconstructTreeFromEdgeVertInfo
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import dijkstra
    from scipy.spatial.distance import pdist, squareform
    from scipy.stats import spearmanr
    from sklearn.manifold import trustworthiness

    tree_dir = sorted(Path(results).glob("final_bonsai*"))[-1]
    _, vert_to_node, edges, lengths, tree = reconstructTreeFromEdgeVertInfo(str(tree_dir))
    names = pd.read_csv(tree_dir / "vertInfo.txt", sep="\t")
    nn = len(names)
    # the layout's coordinate rows are by nodeInd, and the root's nodeInd is -1 (so its row is the last)
    node_of = {v: ni % nn for v, ni in zip(names.vertInd, names.nodeInd)}
    name_of = {ni % nn: nm for ni, nm in zip(names.nodeInd, names.vertName)}

    ly, _ = getLayout(tree, eq_daylight=True, dendrogram=False, verbose=False)
    C = ly.coords
    assert len(C) == nn

    w = load()
    n = len(w)
    pos = {safe_id(name): i for i, name in enumerate(w.id)}
    # order: the universities first, in the order of world.csv (= atlas.js), then the inner nodes
    order = [None] * n
    inner = []
    for node in range(nn):
        nm = name_of[node]
        if nm in pos:
            order[pos[nm]] = node
        else:
            inner.append(node)
    assert all(o is not None for o in order), "a university is missing from the tree"
    order += inner
    new = {node: k for k, node in enumerate(order)}
    E = np.array([[new[node_of[a]], new[node_of[b]]] for a, b in edges])
    L = np.array(lengths)

    # distances: in the space (as the atlas measures them: weighted, missing = 0), along the branches, and straight across the drawing
    X = space(w)["X"]
    G = coo_matrix((np.r_[L, L] + 1e-12, (np.r_[E[:, 0], E[:, 1]], np.r_[E[:, 1], E[:, 0]])), shape=(nn, nn)).tocsr()
    Dt = dijkstra(G, directed=False, indices=np.arange(n))[:, :n]
    Dx = squareform(pdist(X))
    XY = C[order[:n]]
    Dd = squareform(pdist(XY))
    nx, nt, nd = knn_sets(Dx, K_NN), knn_sets(Dt, K_NN), knn_sets(Dd, K_NN)
    iu = np.triu_indices(n, 1)
    rng = np.random.default_rng(SEED)
    pick = rng.choice(len(iu[0]), 400_000, replace=False)
    a, b = iu[0][pick], iu[1][pick]
    fid = dict(
        knn_tree=round(kept(nx, nt, K_NN), 3), knn=round(kept(nx, nd, K_NN), 3),
        trust=round(float(trustworthiness(X, XY, n_neighbors=K_NN)), 3),
        rho_tree=round(float(spearmanr(Dx[a, b], Dt[a, b])[0]), 3), rho=round(float(spearmanr(Dx[a, b], Dd[a, b])[0]), 3),
    )
    # the same distance check for the other three maps, for comparison
    atlas = json.loads((ROOT / "atlas.js").read_text().split("=", 1)[1].rstrip(";\n"))
    for m in ("umap", "tsne"):
        Y = np.array(atlas[m]["xy"]).reshape(-1, 2)
        fid["rho_" + m] = round(float(spearmanr(Dx[a, b], np.hypot(*(Y[a] - Y[b]).T))[0]), 3)
    P = np.array(atlas["pca"]["xy"]).reshape(-1, atlas["pca"]["dims"])[:, :2]
    fid["rho_pca"] = round(float(spearmanr(Dx[a, b], np.hypot(*(P[a] - P[b]).T))[0]), 3)

    # draw it the way the other maps are drawn: centred on the median, 99th percentile at about 1
    allxy = C[order]
    allxy = allxy - np.median(XY, axis=0)
    allxy = allxy / np.percentile(np.abs(allxy[:n]), 99, axis=0).max()
    # how many branch points (inner nodes with three or more branches) and how many universities sit on an inner node
    deg = np.bincount(E.ravel(), minlength=nn)
    blob = dict(
        built="2026-12-23", n=n, nodes=nn, xy=[round(float(v), 4) for v in allxy.ravel()],
        edges=[int(v) for v in E.ravel()], len=[round(float(v), 4) for v in L],
        fidelity=fid, k_nn=K_NN, leaves=int((deg[:n] == 1).sum()),
        sd=dict(measured=SD_MEASURED, estimated=SD_ESTIMATED, missing=SD_MISSING), weighted=True,
        source=dict(repo="github.com/dhdegroot/Bonsai-data-representation",
                    version=(OUT / "bonsai_version.txt").read_text().strip() if (OUT / "bonsai_version.txt").exists() else ""),
    )
    (ROOT / "atlas-bonsai.js").write_text("window.ATLAS_BONSAI = " + json.dumps(blob, separators=(",", ":")) + ";\n")
    pd.DataFrame({"id": w.id, "ed": w.ed, "name": w.name, "bonsai1": XY[:, 0], "bonsai2": XY[:, 1]}).round(4) \
        .to_csv(ROOT / "data" / "atlas_bonsai.csv", index=False)
    print(f"{n} universities, {nn} nodes, {len(E)} branches; {blob['leaves']} universities on leaves")
    print("fidelity", fid)
    print(f"atlas-bonsai.js {len((ROOT / 'atlas-bonsai.js').read_text()) // 1024} KB")


if __name__ == "__main__":
    {"prep": prep, "post": post}[sys.argv[1]](*sys.argv[2:])
