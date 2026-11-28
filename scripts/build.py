"""Build a project's tracker page from the template and the project folder.

    python build.py <project folder> [--out page.html] [--test test.html]

<project folder> holds project.json, map.json and items.json (see ../reference/data-model.md). It is
usually the tracker/ folder inside your own project's repo, so the whole team shares it through git.
--out   the page to publish with the Artifact tool (default: <project folder>/build/tracker.html)
--seed  a JSON list of items for the test copy in place of items.json (a saved copy of the live items)
--test  also write a local copy with a stand-in for the shared data and the same content rules as the
        artifact viewer, to open in a browser before publishing (serve the folder over http first).

The tldraw stylesheet is fetched once from jsDelivr at the pinned version, checked (no @import, no
outside url()), and cached in ../cache. Everything else comes from this repo's own files.
"""
import argparse
import json
import os
import re
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)  # the build-tracker folder
TEMPLATE = os.path.join(SKILL, "template", "tracker.html")
CACHE = os.path.join(SKILL, "cache")

TLDRAW = "3.15.6"
CDN = "https://cdn.jsdelivr.net/npm/"

# tldraw's own fonts live on cdn.tldraw.com, which the artifact viewer blocks. These are the same
# families from Google Fonts, which it allows. Variable fonts: one file covers 400 and 700.
GF = "https://fonts.gstatic.com/s/"
_SANS = GF + "ibmplexsans/v23/zYXzKVElMYYaJe8bpLHnCwDKr932-G7dytD-Dmu1syxeKYY.woff2"
_SANS_I = GF + "ibmplexsans/v23/zYXxKVElMYYaJe8bpLHnCwDKhdTEG46kmUZQCX598fQbGYTYAA.woff2"
_SERIF = GF + "ibmplexserif/v20/jizDREVNn1dOx-zrZ2X3pZvkTiUf2zc.woff2"
_SERIF_B = GF + "ibmplexserif/v20/jizAREVNn1dOx-zrZ2X3pZvkTi2k_iI0q1s.woff2"
_SERIF_I = GF + "ibmplexserif/v20/jizBREVNn1dOx-zrZ2X3pZvkTiUa6zUTjg.woff2"
_SERIF_BI = GF + "ibmplexserif/v20/jizGREVNn1dOx-zrZ2X3pZvkTiUa4442m1npjQ.woff2"
_MONO = GF + "ibmplexmono/v20/-F63fjptAgt5VM-kVkqdyU8n1i8q1w.woff2"
_MONO_B = GF + "ibmplexmono/v20/-F6qfjptAgt5VM-kVkqdyU8n3pQPwlBFgg.woff2"
_MONO_I = GF + "ibmplexmono/v20/-F6pfjptAgt5VM-kVkqdyU8n1ioa1Xdg.woff2"
_MONO_BI = GF + "ibmplexmono/v20/-F6sfjptAgt5VM-kVkqdyU8n1ioSblJ1gMoQ.woff2"
_DRAW = GF + "shantellsans/v13/FeVvS0pCoLIo-lcdY7kjvNoQqWVWB0qWpl29ajppTuUTu_kJKmHesPOL-maYi4xZeHCNQ09eBlmv8ws8PQ.woff2"
_DRAW_I = GF + "shantellsans/v13/FeVhS0pCoLIo-lcdY7kjvNoQg2xkycTqsuA6bi9pTt8YiT-NXidjb_ee-maigL6R8nKVh8BbE1mv4wwMP21l.woff2"
FONTS = {
    "tldraw_draw": _DRAW, "tldraw_draw_bold": _DRAW, "tldraw_draw_italic": _DRAW_I, "tldraw_draw_italic_bold": _DRAW_I,
    "tldraw_sans": _SANS, "tldraw_sans_bold": _SANS, "tldraw_sans_italic": _SANS_I, "tldraw_sans_italic_bold": _SANS_I,
    "tldraw_serif": _SERIF, "tldraw_serif_bold": _SERIF_B, "tldraw_serif_italic": _SERIF_I, "tldraw_serif_italic_bold": _SERIF_BI,
    "tldraw_mono": _MONO, "tldraw_mono_bold": _MONO_B, "tldraw_mono_italic": _MONO_I, "tldraw_mono_italic_bold": _MONO_BI,
}

# jsDelivr's +esm builds pin each dependency separately, so tldraw 3.15.6 pulls in several copies of
# React and ProseMirror. Two Reacts break hooks. The import map sends every copy to one version.
# Found by crawling the module graph (2026-11-09); recrawl when TLDRAW changes.
ONE_VERSION = {
    "react": ("19.2.4", ["18.2.0", "19.0.0", "19.1.0", "19.1.1", "19.2.3", "19.2.7", "%5E18.2.0%20%7C%7C%20%5E19.0.0"]),
    "react-dom": ("19.2.4", ["19.1.0", "19.1.1", "19.2.3"]),
    "@tiptap/core": ("2.27.2", ["2.27.1"]),
    "@tiptap/pm": ("2.27.2", ["2.27.0", "2.27.1"]),
    "prosemirror-model": ("1.25.4", ["1.19.1", "1.21.0", "1.24.1", "1.25.0", "1.25.1", "1.25.3"]),
    "prosemirror-state": ("1.4.4", ["1.4.3"]),
    "prosemirror-transform": ("1.10.4", ["1.7.2", "1.9.0", "1.10.3"]),
    "@floating-ui/utils": ("0.2.11", ["0.2.10"]),
    "react-style-singleton": ("2.2.3", ["2.2.2"]),
}


def import_map():
    imports = {}
    for pkg, (keep, others) in ONE_VERSION.items():
        for v in others:
            imports[f"{CDN}{pkg}@{v}/"] = f"{CDN}{pkg}@{keep}/"
    return json.dumps({"imports": imports}, indent=1)


def tldraw_css():
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, f"tldraw-{TLDRAW}.css")
    if not os.path.exists(path):
        css = urllib.request.urlopen(f"{CDN}tldraw@{TLDRAW}/tldraw.css", timeout=60).read().decode("utf-8")
        with open(path, "w", encoding="utf-8") as f:
            f.write(css)
    css = open(path, encoding="utf-8").read()
    bare = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    if "@import" in bare:
        sys.exit("tldraw.css has an @import; check it before inlining")
    outside = [u for u in re.findall(r"url\(([^)]*)\)", bare) if not u.strip("\"' ").startswith(("data:", "%23", "#"))]
    if outside:
        sys.exit(f"tldraw.css points outside the page: {outside[:3]}")
    return css.replace("</style", "<\\/style")


def js(obj):
    return json.dumps(obj, ensure_ascii=False).replace("</", "<\\/")


def build(project_dir):
    project = json.load(open(os.path.join(project_dir, "project.json"), encoding="utf-8"))
    themap = json.load(open(os.path.join(project_dir, "map.json"), encoding="utf-8"))
    ids = {n["id"] for n in themap["nodes"]}
    zones = {z["id"] for z in themap["zones"]}
    for n in themap["nodes"]:
        if n["zone"] not in zones:
            sys.exit(f"map node {n['id']} names a zone that does not exist: {n['zone']}")
    for e in themap["edges"]:
        if e[0] not in ids or e[1] not in ids:
            sys.exit(f"map edge {e} names a node that does not exist")
    page = open(TEMPLATE, encoding="utf-8").read()
    swaps = {
        "@@TITLE@@": project["title"],
        "/*@@IMPORTMAP@@*/": import_map(),
        "/*@@TLDRAW_CSS@@*/": tldraw_css(),
        "/*@@CONFIG@@*/null": js(project),
        "/*@@MAP@@*/null": js(themap),
        "/*@@FONTS@@*/{}": js(FONTS),
    }
    for k, v in swaps.items():
        if k not in page:
            sys.exit(f"template is missing {k}")
        page = page.replace(k, v)
    return page, project


CSP = ("default-src 'none'; script-src 'unsafe-inline' https://cdnjs.cloudflare.com https://cdn.jsdelivr.net/npm/ "
       "https://unpkg.com https://cdn.tailwindcss.com https://code.jquery.com; style-src 'unsafe-inline' "
       "https://fonts.googleapis.com; font-src https://fonts.gstatic.com data:; img-src data: blob: 'self'; "
       "connect-src 'self'; worker-src blob: 'self'")

FAKE = r"""<script>
/* Local stand-in for the artifact viewer's db and user capabilities. Test copies only. */
(function () {
  var SEED = __SEED__, docs = {}, subs = [];
  SEED.forEach(function (it) { var b = Object.assign({}, it); delete b.id; docs["items/" + it.id] = b; });
  function snapOf(path) { var d = docs[path]; return { id: path.split("/").pop(), exists: !!d, data: function () { return d && JSON.parse(JSON.stringify(d)); }, metadata: { fromCache: false, hasPendingWrites: false } }; }
  function fire() { subs.forEach(function (s) { s(); }); }
  function query(coll, ord, lim) {
    var q = {
      orderBy: function (f, dir) { return query(coll, [f, dir || "asc"], lim); },
      limit: function (n) { return query(coll, ord, n); },
      get: function () { return Promise.resolve(run()); },
      onSnapshot: function (next) { var s = function () { next(run()); }; subs.push(s); setTimeout(s, 300); return function () {}; },
      doc: function (id) { return ref(coll + "/" + (id || Math.random().toString(36).slice(2))); },
      add: function (data) { var r = ref(coll + "/" + Math.random().toString(36).slice(2)); return r.set(data).then(function () { return r; }); }
    };
    function run() {
      var ds = Object.keys(docs).filter(function (p) { return p.slice(0, coll.length + 1) === coll + "/" && p.split("/").length === coll.split("/").length + 1; }).map(snapOf);
      if (ord) ds.sort(function (a, b) { var x = a.data()[ord[0]], y = b.data()[ord[0]]; return (x < y ? -1 : x > y ? 1 : 0) * (ord[1] === "desc" ? -1 : 1); });
      if (lim) ds = ds.slice(0, lim);
      return { docs: ds, size: ds.length, empty: !ds.length, docChanges: function () { return []; }, metadata: { fromCache: false, hasPendingWrites: false } };
    }
    return q;
  }
  function ref(path) {
    return {
      id: path.split("/").pop(), path: path,
      get: function () { return Promise.resolve(snapOf(path)); },
      set: function (d) { docs[path] = JSON.parse(JSON.stringify(d)); fire(); return Promise.resolve(); },
      update: function (d) { if (!docs[path]) return Promise.reject({ code: "invalid_argument" }); Object.assign(docs[path], JSON.parse(JSON.stringify(d))); fire(); return Promise.resolve(); },
      delete: function () { delete docs[path]; fire(); return Promise.resolve(); },
      onSnapshot: function (next) { var s = function () { next(snapOf(path)); }; subs.push(s); setTimeout(s, 300); return function () {}; },
      collection: function (c) { return query(path + "/" + c); }
    };
  }
  var db = { doc: ref, collection: function (c) { return query(c); } };
  var user = { me: function () { return Promise.resolve({ id: "u_test", name: "Test Owner", isOwner: true, canEdit: true }); }, can: function () { return Promise.resolve(true); }, profiles: function (ids) { var o = {}; [].concat(ids).forEach(function (i) { o[i] = { id: i, name: "" }; }); return Promise.resolve(o); } };
  window.claude = { use: function (n) { return new Promise(function (r) { setTimeout(function () { r(n === "db" ? db : n === "user" ? user : null); }, 200); }); } };
})();
</script>"""


def test_copy(page, project_dir, seed_path=None):
    seed = json.load(open(seed_path or os.path.join(project_dir, "items.json"), encoding="utf-8"))
    head = ('<!doctype html><html><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<meta http-equiv="Content-Security-Policy" content="{CSP}">'
            '<style>:root{color-scheme:light;padding-top:env(safe-area-inset-top);padding-bottom:env(safe-area-inset-bottom)}'
            'body{margin:0;font:14px system-ui,sans-serif}img{max-width:100%}[hidden]{display:none!important}</style>'
            + FAKE.replace("__SEED__", js(seed)) + "</head><body>")
    return head + page + "</body></html>"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--out")
    ap.add_argument("--test")
    ap.add_argument("--seed", help="items for the test copy instead of items.json, such as a saved copy of the live items")
    a = ap.parse_args()
    page, project = build(a.project)
    out = a.out or os.path.join(a.project, "build", "tracker.html")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print(f"page  {out}  {len(page.encode('utf-8')):,} bytes")
    if a.test:
        t = test_copy(page, a.project, a.seed)
        os.makedirs(os.path.dirname(os.path.abspath(a.test)), exist_ok=True)
        with open(a.test, "w", encoding="utf-8", newline="\n") as f:
            f.write(t)
        print(f"test  {a.test}  {len(t.encode('utf-8')):,} bytes")


if __name__ == "__main__":
    main()
