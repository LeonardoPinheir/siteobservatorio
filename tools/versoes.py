#!/usr/bin/env python3
"""Guarda e restaura versões de design do site.

  python3 tools/versoes.py salvar v1-original "Descrição curta"
  python3 tools/versoes.py restaurar v1-original

salvar    copia o HTML, CSS e JS atuais para site/versoes/<nome>/ (navegável em /versoes/<nome>/)
          e registra a versão em site/versoes/versoes.json (lista exibida em /versoes).
restaurar devolve o HTML, CSS e JS dessa versão para a raiz de site/ (dados, capas e editor não mudam).
"""
import json, re, shutil, sys, datetime, pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent / "site"
VERS = RAIZ / "versoes"
PAGINAS = sorted([p.stem for p in RAIZ.glob("*.html") if p.stem != "index"], key=len, reverse=True)
NOINDEX = '<meta name="robots" content="noindex">'
PATH_ORIG = r"location.pathname.replace(/\/$/, '')"
PATH_SNAP = r"location.pathname.replace(/^\/versoes\/[^/]+/, '').replace(/\/$/, '')"

def para_versao(txt, n):
    base = f"/versoes/{n}/"
    txt = re.sub(r"([\"'(])/(css|js)/", lambda m: f"{m[1]}{base}{m[2]}/", txt)
    txt = re.sub(r"([\"'])/(?=[#\"'])", lambda m: f"{m[1]}{base}", txt)
    txt = re.sub(r"([\"'])/(" + "|".join(PAGINAS) + r")(?![\w-])", lambda m: f"{m[1]}{base}{m[2]}", txt)
    txt = txt.replace(PATH_ORIG, PATH_SNAP)
    if "<head>" in txt:
        txt = txt.replace("<head>", "<head>\n" + NOINDEX, 1)
    return txt

def para_raiz(txt, n):
    txt = txt.replace(f"/versoes/{n}/", "/")
    txt = txt.replace(PATH_SNAP, PATH_ORIG)
    return txt.replace("<head>\n" + NOINDEX, "<head>", 1)

def arquivos():
    return [p for p in RAIZ.glob("*.html")] + list((RAIZ / "css").glob("*")) + list((RAIZ / "js").glob("*"))

def salvar(n, desc):
    dest = VERS / n
    if dest.exists():
        shutil.rmtree(dest)
    for p in arquivos():
        rel = p.relative_to(RAIZ)
        (dest / rel).parent.mkdir(parents=True, exist_ok=True)
        (dest / rel).write_text(para_versao(p.read_text(encoding="utf-8"), n), encoding="utf-8")
    reg = VERS / "versoes.json"
    lista = json.loads(reg.read_text(encoding="utf-8")) if reg.exists() else []
    lista = [v for v in lista if v["pasta"] != n]
    lista.append({"pasta": n, "descricao": desc, "data": datetime.date.today().isoformat()})
    reg.write_text(json.dumps(lista, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("salvo em", dest)

def restaurar(n):
    src = VERS / n
    if not src.exists():
        sys.exit("versão não encontrada: " + n)
    for p in src.rglob("*"):
        if p.is_file():
            rel = p.relative_to(src)
            (RAIZ / rel).parent.mkdir(parents=True, exist_ok=True)
            (RAIZ / rel).write_text(para_raiz(p.read_text(encoding="utf-8"), n), encoding="utf-8")
    print("restaurado:", n)

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) >= 2 and a[0] == "salvar": salvar(a[1], a[2] if len(a) > 2 else "")
    elif len(a) == 2 and a[0] == "restaurar": restaurar(a[1])
    else: sys.exit(__doc__)
