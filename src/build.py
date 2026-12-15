"""把 web/data.json 嵌入範本，產生可離線開啟的 web/index.html"""
from config import ROOT
t = (ROOT/"web/template.html").read_text(encoding="utf-8"); d = (ROOT/"web/data.json").read_text(encoding="utf-8").replace("<", "\\u003c")
(ROOT/"web/index.html").write_text(t.replace("/*DATA*/", d), encoding="utf-8"); print("web/index.html")
