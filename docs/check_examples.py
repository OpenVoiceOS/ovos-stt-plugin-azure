"""Compare the README and docs/ with the source files. Run: python3 docs/check_examples.py"""
import ast
import json
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
README = (ROOT / "readme.md").read_text(encoding="utf-8")
REQUEST = (ROOT / "docs/azure-request.md").read_text(encoding="utf-8")
PYTHON = (ROOT / "docs/python.md").read_text(encoding="utf-8")
PROJECT = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))["project"]
SOURCE = ast.parse((ROOT / "ovos_stt_plugin_azure/__init__.py").read_text(encoding="utf-8"))

# keys that the STT base class of ovos-plugin-manager reads, not this package
BASE_KEYS = {"lang"}
BASE_METHODS = {"transcribe"}

errors = []
compared = 0


def same(what, documented, actual):
    global compared
    compared += 1
    if documented != actual:
        errors.append(f"{what}: docs {documented!r}, source {actual!r}")


def rows(text, header):
    """Cells of the table whose header line is `header`."""
    lines = text.split(header, 1)[1].splitlines()[2:]
    out = []
    for line in lines:
        if not line.startswith("|"):
            break
        out.append([c.strip() for c in line.strip("|").split("|")])
    return out


def blocks(text, lang):
    return re.findall(rf"^```{lang}\n(.*?)^```", text, re.S | re.M)


def text_of(node):
    """Source string of a literal or f-string, with `{name}` for each field."""
    if isinstance(node, ast.Constant):
        return node.value
    return "".join(v.value if isinstance(v, ast.Constant) else "{%s}" % v.value.attr
                   for v in node.values)


cls = next(n for n in SOURCE.body if isinstance(n, ast.ClassDef))
methods = {f.name: f for f in cls.body if isinstance(f, ast.FunctionDef)}

defaults = {}
for node in ast.walk(methods["__init__"]):
    if isinstance(node, ast.Call) and ast.unparse(node.func) == "self.config.get":
        value = node.args[1].value if len(node.args) > 1 else None
        defaults[node.args[0].value] = value

table = {r[0].strip("`"): r[1].strip("`") for r in rows(README, "| Key | Default | Effect |")}
same("config keys", sorted(table), sorted(set(defaults) | BASE_KEYS))
for key, value in defaults.items():
    same(f"default of {key}", table.get(key), "none" if value is None else value)

entry = PROJECT["entry-points"]["opm.stt"]
block = json.loads(blocks(README, "json")[0])["stt"]
name = block["module"]
same("entry point", [name], list(entry))
same("entry point class", entry.get(name), f"ovos_stt_plugin_azure:{cls.name}")
settings = block.get(name, {})
same("config block keys", sorted(settings), sorted(defaults))
for key, value in defaults.items():
    if value is not None:
        same(f"config block {key}", settings.get(key), value)

package = PROJECT["name"].replace("_", "-")
same("install command", re.search(r"uv pip install --prerelease=allow (\S+)", README)[1], package)

execute = methods["execute"]
local = {t.id: n.value for n in ast.walk(execute) if isinstance(n, ast.Assign)
         for t in n.targets if isinstance(t, ast.Name)}
call = next(n for n in ast.walk(execute)
            if isinstance(n, ast.Call) and ast.unparse(n.func) == "requests.request")
kwargs = {k.arg: k.value for k in call.keywords}
same("HTTP method", re.search(r"The request is a `(\w+)`", REQUEST)[1], call.args[0].value)
same("URL", blocks(REQUEST, "text")[0].strip(), text_of(local["url"]))

parts = rows(REQUEST, "| Part | Name | Value |")
headers = local["headers"]
same("headers", sorted(r[1].strip("`") for r in parts if r[0] == "Header"),
     sorted(k.value for k in headers.keys))
same("Content-type", next(r[2] for r in parts if r[1] == "`Content-type`").strip("`"),
     next(v.value for k, v in zip(headers.keys, headers.values) if k.value == "Content-type"))
same("query parameters", sorted(r[1].strip("`") for r in parts if r[0] == "Query"),
     sorted(k.value for k in kwargs["params"].keys))
same("timeout", "the request has no timeout" in REQUEST, "timeout" not in kwargs)

returned = next(n.value for n in ast.walk(execute) if isinstance(n, ast.Return))
same("response field", re.search(r"returns its `(\w+)` field", REQUEST)[1], returned.slice.value)

documented = [r[0].strip("`").split("(")[0] for r in rows(PYTHON, "| Method | Result |")]
same("methods", sorted(set(documented) - set(methods)), sorted(BASE_METHODS))

query = dict(zip((k.value for k in kwargs["params"].keys), kwargs["params"].values))
sent = dict(zip((k.value for k in headers.keys), headers.values))
same("subscription key value", next(r[2] for r in parts if r[1] == "`Ocp-Apim-Subscription-Key`"),
     f"the `{sent['Ocp-Apim-Subscription-Key'].attr}` key")
same("profanity value", next(r[2] for r in parts if r[1] == "`profanity`"),
     f"the `{query['profanity'].attr}` key")
same("language value", next(r[2] for r in parts if r[1] == "`language`"),
     {"lang": "the selected language"}.get(ast.unparse(query["language"])))
same("body value", next(r[2] for r in parts if r[0] == "Body"),
     {"audio.get_wav_data()": "the audio as WAV data"}.get(ast.unparse(kwargs["data"])))

args = execute.args
names = [a.arg for a in args.args[1:]]
plain = len(names) - len(args.defaults)
signature = ", ".join(names[:plain] + [f"{n}={ast.unparse(d)}" for n, d in zip(names[plain:], args.defaults)])
results = {r[0].strip("`"): r[1] for r in rows(PYTHON, "| Method | Result |")}
same("execute signature", f"execute({signature})" in results, True)
languages = next(ast.unparse(n.value) for n in ast.walk(methods["available_languages"])
                 if isinstance(n, ast.Return))
same("available_languages", results["available_languages"] == "An empty set.", languages == "set()")

for page, text in (("readme.md", README), ("docs/python.md", PYTHON)):
    for code in blocks(text, "python"):
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.ImportFrom) and node.module == "ovos_stt_plugin_azure":
                same(f"import in {page}", [a.name for a in node.names], [cls.name])
            if isinstance(node, ast.Call) and ast.unparse(node.func) == "stt.execute":
                same(f"execute keywords in {page}", sorted({k.arg for k in node.keywords} - set(names)), [])
            if isinstance(node, ast.Dict):
                keys = {k.value for k in node.keys}
                same(f"example keys in {page}", sorted(keys - set(defaults)), [])

print("NOT RUN: the Python examples (they need the package, an Azure key, network and an audio file)")
print("NOT RUN: uv pip install (needs network)")
for error in errors:
    print(error)
print(f"compared: {compared}, differences: {len(errors)}")
sys.exit(1 if errors else 0)
