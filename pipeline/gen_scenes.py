#!/usr/bin/env python3 -I
"""python3 -I gen_scenes.py doc.txt N out.json : section « N. Titre » du doc -> scènes (viz choisie automatiquement)."""
import re, sys, json
doc, N, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; AR = len(sys.argv) > 4 and sys.argv[4] == "ar"
L = open(doc, encoding="utf-8").read().split("\n"); sec = []; on = False
for l in L:
    m = re.match(r"^(\d+)\. ", l)
    if m:
        if on: break
        on = int(m.group(1)) == N; continue
    if on:
        if l.startswith(("À vérifier", "Statut")): continue
        if " : " not in l: 
            if sec: break
            continue
        sec.append(l)
WARN = ("piège", "attention", "erreur", "danger", "risque") + (("المشكل", "الخطر", "الخطأ", "خطر") if AR else ()); ADV = ("conseil", "avant de", "retenez", "à retenir", "en résumé") + (("نصيحة",) if AR else ())
DET = ("votre", "vos", "le", "la", "les", "un", "une", "du", "des", "l'", "d'")
def items(text):
    t = re.sub(r"\.$", "", text.split(" : ")[-1] if " : " in text else text)
    parts = [p.strip() for p in re.split(r"، |, | et ", t) if p.strip()]
    if len(parts) < 3 or len(parts) > 5: return None
    w = parts[0].split()
    for k, x in enumerate(w[:5]):
        if x.lower() in DET or x.lower().startswith(("l'", "d'")): parts[0] = " ".join(w[k:]); break
    parts = [p[0].upper() + p[1:] for p in parts]
    return parts if all(len(p) <= 42 for p in parts) else None
scenes = []
for idx, l in enumerate(sec):
    lab, txt = l.split(" : ", 1); txt = txt.strip()
    say = txt.replace(" دج", " دينار") if AR else txt.replace(" DA", " dinars").replace("G50", "G cinquante")
    low = lab.lower(); sc = {"title": lab, "text": say}
    num = re.search(r"(\d[\d  ]*\d|\d)\s?(DA|دج|dinars|%|jours|mois|ans|heures|minutes|ratios|يوم|شهر|ساعة|دقيقة)", txt)
    it = items(txt)
    if idx > 0 and any(w in low for w in WARN): sc.update(viz="check", args={"lines": [1, 2, 3, 4], "ok": False})
    elif idx > 0 and any(w in low for w in ADV): sc.update(viz="check", args={"lines": [1, 2, 3, 4], "ok": True})
    elif it and idx > 0: sc.update(viz="list", args={"items": it})
    elif num and idx > 0:
        sc.update(viz="stat", args={"big": num.group(1).replace(" ", " "), "unit": num.group(2).replace("dinars", "DA").replace("دج", "دج"), "cap": txt if len(txt) <= 125 else txt[:120].rsplit(" ", 1)[0] + "…"})
    else:
        first = re.split(r"(?<=[.!?]) ", txt)[0]
        icon = str(idx + 1) if idx else "▶"
        sc.update(viz="card", args={"icon": icon, "cap": first[:120]})
    scenes.append(sc)
scenes.append({"title": "للتذكير" if AR else "À retenir", "text": "محتوى تعليمي. لوضعيتك الخاصة، استشر المحاسب تاعك." if AR else "Contenu éducatif. Pour votre situation précise, demandez conseil à votre comptable.", "viz": "check", "args": {"lines": [1, 2, 3, 4], "ok": True}})
json.dump({"name": "Nadia", "char3d": True, "lang": "ar" if AR else "fr", "scenes": scenes}, open(out, "w"), ensure_ascii=False, indent=1)
print(N, len(scenes), [s["viz"] for s in scenes])
