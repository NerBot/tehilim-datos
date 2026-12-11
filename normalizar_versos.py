import json, re

SRC = "Tehilim - Unificado.json"
DST = "Tehilim - Unificado-v2.json"

def lines(s):
    return [l for l in (s or "").splitlines() if l.strip()]

def reparto_proporcional(texto, pesos):
    palabras = texto.split()
    total = sum(pesos)
    out, pos = [], 0
    for i in range(len(pesos)):
        fin = len(palabras) if i == len(pesos) - 1 else round(len(palabras) * sum(pesos[:i+1]) / total)
        out.append(" ".join(palabras[pos:fin]))
        pos = fin
    return out

def procesar_espanol(es, n):
    numerado = {}
    resto = []
    for l in es:
        m = re.match(r"^(\d{1,3})[.)]\s*(.*)$", l)
        if m: numerado[int(m.group(1))] = m.group(2)
        else: resto.append(l)
    if numerado:
        versos = [numerado.get(i + 1, "") for i in range(n)]
        return [v for v in versos], "numerado"
    if n and es:
        return reparto_proporcional(" ".join(es), [max(1, len(l.split())) for l in es] if False else None) if False else None
    return None, "vacio"

def main():
    d = json.load(open(SRC, encoding="utf-8"))
    reporte = []
    for i, item in enumerate(d):
        he = lines(item["hebreo"])
        n = len(he)
        pesos = [max(1, len(re.sub(r"^\{[^}]+\}\s*", "", l).split())) for l in he]

        fo = lines(item["fonetica"])
        metodo_fo = "exacto" if len(fo) == n else None
        if len(fo) != n and fo:
            fo = reparto_proporcional(" ".join(fo), pesos)
            metodo_fo = "proporcional"

        es = lines(item["espanol"])
        metodo_es = "exacto" if len(es) == n else None
        if len(es) != n:
            numerado, resto = {}, []
            for l in es:
                m = re.match(r"^(\d{1,3})[.)]\s*(.*)$", l)
                if m: numerado[int(m.group(1))] = m.group(2)
                else: resto.append(l)
            if numerado:
                es = [numerado.get(v + 1, "") for v in range(n)]
                metodo_es = "numerado"
            elif es:
                es = reparto_proporcional(" ".join(es), pesos)
                metodo_es = "proporcional"
            else:
                es = [""] * n
                metodo_es = "vacio"

        item["hebreo"] = "\n".join(he)
        item["fonetica"] = "\n".join(fo)
        item["espanol"] = "\n".join(es)
        reporte.append({"salmo": i + 1, "versos": n, "fonetica": metodo_fo, "espanol": metodo_es})

    json.dump(d, open(DST, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open("REPORTE-normalizacion.md", "w", encoding="utf-8") as f:
        f.write("# Reporte de normalización verso a verso\n\n")
        f.write("| Salmo | Versos | Fonética | Español |\n|---|---|---|---|\n")
        for r in reporte:
            f.write(f"| {r['salmo']} | {r['versos']} | {r['fonetica']} | {r['espanol']} |\n")
        from collections import Counter
        cf, ce = Counter(r["fonetica"] for r in reporte), Counter(r["espanol"] for r in reporte)
        f.write(f"\nResumen fonética: {dict(cf)}\n\nResumen español: {dict(ce)}\n")

    ver = json.load(open(DST, encoding="utf-8"))
    assert len(ver) == 150
    ok = sum(1 for it in ver if len(lines(it["hebreo"])) == len(lines(it["fonetica"])) == len(lines(it["espanol"])))
    print(f"OK: {ok}/150 salmos con los tres campos alineados verso a verso")

main()
