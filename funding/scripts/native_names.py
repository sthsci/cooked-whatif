"""Native-language names of the universities in Japan, South Korea and Taiwan, from Wikidata by ROR id -> wd_native.json.
"""
import json,csv,pathlib,urllib.request,urllib.parse,time
ROOT=pathlib.Path(__file__).resolve().parents[2]
W=[r for r in csv.DictReader(open(ROOT/"world/data/world.csv",encoding="utf8")) if r["country"] in("Japan","Taiwan","South Korea") and r["ror"]]
out={}
for i in range(0,len(W),130):
    v=" ".join(f'"{r["ror"]}"' for r in W[i:i+130])
    q='SELECT ?r ?l WHERE { VALUES ?r {%s} ?i wdt:P6782 ?r. { ?i rdfs:label ?l } UNION { ?i skos:altLabel ?l } UNION { ?i wdt:P1448 ?l } FILTER(lang(?l) IN ("ja","zh","zh-tw","zh-hant","ko")) }'%v
    d=json.load(urllib.request.urlopen(urllib.request.Request("https://query.wikidata.org/sparql",data=urllib.parse.urlencode({"query":q,"format":"json"}).encode(),headers={"User-Agent":"cooked-whatif-site/1.0","Accept":"application/sparql-results+json"}),timeout=60))
    for b in d["results"]["bindings"]: out.setdefault(b["r"]["value"],[]).append(b["l"]["value"])
    time.sleep(1)
json.dump(out,open("wd_native.json","w"),ensure_ascii=False); print(len(W),len(out)); print([ (r["name"],r["country"]) for r in W if r["ror"] not in out][:40])
