#!/usr/bin/env python3
"""Build the AI packs for the site from the latest GitHub releases.

    python3 _ai/pack.py --out DIR     writes DIR/ai/<product>/ for every product
    python3 _ai/pack.py --check       prints changed=true|false (does the live site lag a release?)

Every file comes from the product's latest release: the Linux package, the Linux server
packages when the release has them, SHA256SUMS.txt, the Linux third-party licenses, and the
documents inside the source archive. The packages and the source archive must match the
release's SHA256SUMS.txt; any gap or mismatch stops the build with a non-zero exit, so the
site keeps the pack it already has.
Needs only python3, curl and the standard library. GH_TOKEN, when set, is sent to the API.
"""
import argparse, hashlib, html, io, json, os, re, subprocess, sys, tarfile, tempfile
from pathlib import Path, PurePosixPath

OWNER = "kaptonia"
PRODUCTS = ("zikaron", "galeed", "eravon")
SITE = os.environ.get("SITE", "https://kaptonia.github.io").rstrip("/")

# What the AI reads, by path inside the source archive. FAMILY*.md and internal audits stay out.
TOP = re.compile(r"^(README(\.en)?|CLI-SCHEMA[-A-Z]*|CHANGELOG(\.en)?)\.md$")
DOCS = re.compile(r"^docs/(manual/[^/]+|[^/]+)\.md$")
LAWS = re.compile(r"^base/docs/[^/]+\.md$")
SKIP = re.compile(r"(^|/)FAMILY[^/]*$|-review\.md$|^docs/wiring-audit\.md$")


def die(msg):
    print(f"pack: {msg}", file=sys.stderr)
    sys.exit(1)


def curl(url, dest=None, api=False):
    cmd = ["curl", "-fsSL", "--retry", "3", "--retry-delay", "5"]
    if api:
        cmd += ["-H", "Accept: application/vnd.github+json"]
        if os.environ.get("GH_TOKEN"):
            cmd += ["-H", f"Authorization: Bearer {os.environ['GH_TOKEN']}"]
    cmd += ["-o", str(dest), url] if dest else [url]
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        return None
    return True if dest else r.stdout


def latest(p):
    raw = curl(f"https://api.github.com/repos/{OWNER}/{p}/releases/latest", api=True)
    if raw is None:
        die(f"{p}: cannot read the latest release")
    return json.loads(raw)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def sums(text):
    out = {}
    for line in text.splitlines():
        m = re.match(r"^([0-9a-f]{64})\s+\*?(\S.*)$", line.strip())
        if m:
            out[m.group(2).strip()] = m.group(1)
    return out


def heading(data):
    for line in data.decode("utf-8", "replace").splitlines():
        if line.startswith("# "):
            return line[2:].strip()
    return ""


def lang(path):
    n = PurePosixPath(path).name
    if re.search(r"[.-]en\.md$", n):
        return "en"
    if re.search(r"[.-]zh\.md$", n) or n in ("README.md", "CHANGELOG.md"):
        return "zh"
    return ""


def order(path):
    n = PurePosixPath(path).name
    for i, pat in enumerate((r"^README", r"^CLI-SCHEMA\.md$", r"^CLI-SCHEMA", r"^(MANUAL|manual)", r"^DESK",
                             r"^RELEASE-NOTES", r"^CHANGELOG")):
        if re.search(pat, n):
            return (i, path)
    return (7 if path.startswith("docs/") else 8, path)


def size(n):
    return f"{n / 1e6:.1f} MB" if n >= 1e6 else f"{n / 1e3:.0f} KB" if n >= 1e3 else f"{n} B"


def build(p, out, work):
    rel = latest(p)
    tag = rel["tag_name"]
    ver = tag.lstrip("v")
    assets = {a["name"]: a for a in rel.get("assets", [])}

    def one(rx, what):
        hits = [n for n in assets if re.fullmatch(rx, n)]
        if len(hits) != 1:
            die(f"{p} {tag}: expected one {what}, found {hits}")
        return hits[0]

    names = {"sums": one(r"SHA256SUMS\.txt", "SHA256SUMS.txt"),
             "deb": one(r".+_amd64\.deb", "Linux .deb"),
             "src": one(r".+-src\.tar\.gz", "source archive"),
             "lic": one(r"THIRD-PARTY-LICENSES-linux\.txt", "Linux third-party licenses")}
    # Server packages (the command line alone, static), one per architecture, when the release has them.
    server = {}
    for n in assets:
        m = re.fullmatch(r".+-linux-(x86_64|aarch64)-musl\.tar\.gz", n)
        if m:
            if m.group(1) in server:
                die(f"{p} {tag}: two server packages for {m.group(1)}")
            server[m.group(1)] = n
            names[f"srv-{m.group(1)}"] = n
    w = work / p
    w.mkdir(parents=True)
    for n in names.values():
        if not curl(assets[n]["browser_download_url"], w / n):
            die(f"{p} {tag}: download failed: {n}")
    listed = sums((w / names["sums"]).read_text(encoding="utf-8"))
    for k in ["deb", "src"] + [f"srv-{a}" for a in server]:  # the licenses file is not in SHA256SUMS.txt; it comes over the same HTTPS as the list
        n = names[k]
        if n not in listed:
            die(f"{p} {tag}: {n} is not in SHA256SUMS.txt")
        if sha256(w / n) != listed[n]:
            die(f"{p} {tag}: {n} does not match SHA256SUMS.txt")

    d = out / "ai" / p
    d.mkdir(parents=True)
    docs = {}
    with tarfile.open(w / names["src"], "r:gz") as t:
        for m in t.getmembers():
            parts = PurePosixPath(m.name).parts
            if not m.isfile() or len(parts) < 2 or ".." in parts or m.name.startswith("/"):
                continue
            rp = "/".join(parts[1:])
            if SKIP.search(rp) or not (TOP.match(rp) or DOCS.match(rp) or LAWS.match(rp)):
                continue
            docs[rp] = t.extractfile(m).read()
    for need in ("README.md", "CLI-SCHEMA.md", "CHANGELOG.md"):
        if need not in docs:
            die(f"{p} {tag}: {need} is missing from the source archive")
    body = (rel.get("body") or "").strip()
    if body:
        docs["RELEASE-NOTES.md"] = (f"# {p.upper()} {ver}\n\n" + body + "\n").encode("utf-8")
    for rp, data in docs.items():
        f = d / rp
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(data)

    # One archive of every document, byte-stable for the same release.
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w", format=tarfile.PAX_FORMAT) as t:
        for rp in sorted(docs):
            ti = tarfile.TarInfo(f"{p}-{ver}-docs/{rp}")
            ti.size, ti.mtime, ti.mode = len(docs[rp]), 0, 0o644
            t.addfile(ti, io.BytesIO(docs[rp]))
    import gzip
    with open(d / "docs.tar.gz", "wb") as f:
        with gzip.GzipFile(filename="", mode="wb", fileobj=f, mtime=0) as g:
            g.write(buf.getvalue())

    for k in ["deb", "sums", "lic"] + [f"srv-{a}" for a in server]:
        os.replace(w / names[k], d / names[k])

    base = f"{SITE}/ai/{p}/"
    deb = names["deb"]
    files = sorted(str(x.relative_to(d)) for x in d.rglob("*") if x.is_file())
    meta = {"product": p, "version": ver, "tag": tag, "published": rel.get("published_at"),
            "release": rel.get("html_url"), "base": base, "package": deb, **({"server": server} if server else {}),
            "files": {f: {"size": (d / f).stat().st_size, "sha256": sha256(d / f)} for f in files}}
    head = {rp: heading(docs[rp]) for rp in docs}
    write_guides(p, ver, tag, rel.get("html_url"), base, deb, server, d, docs, head, meta)
    (d / "latest.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    write_index(p, ver, base, deb, d)
    return {"product": p, "version": ver, "base": base}


def write_guides(p, ver, tag, url, base, deb, server, d, docs, head, meta):
    P = p.upper()
    srv = ""
    if server:  # the file name with the architecture left to uname -m on the machine itself
        name = re.sub(r"-linux-(x86_64|aarch64)-musl", "-linux-$ARCH-musl", next(iter(server.values())))
        folder = name[:-len(".tar.gz")]
        archs = " / ".join(sorted(server))
        srv = (f"ARCH=$(uname -m)   # {archs}\ncurl -fLO {base}{name}\ncurl -fLO {base}SHA256SUMS.txt\n"
               f"sha256sum -c --ignore-missing SHA256SUMS.txt\ntar xzf {name}\n./{folder}/{p} contract")
    install = (f"curl -fLO {base}{deb}\ncurl -fLO {base}SHA256SUMS.txt\n"
               f"sha256sum -c --ignore-missing SHA256SUMS.txt\n"
               f"sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -o Dpkg::Options::=--force-confold ./{deb}")
    alldocs = f"curl -fLO {base}docs.tar.gz\ntar xzf docs.tar.gz"
    rows = "\n".join(f"| [{f}]({f}) | {size(v['size'])} | `{v['sha256']}` |" for f, v in meta["files"].items())
    srvzh = (f"## 安装（Linux 服务器，没有窗口）\n\n服务器包只有命令行 `{p}`，静态链接，不依赖系统库，有 {archs} 两种；解开即用，不用 sudo。"
             f"在这类机器上建密钥库、凭口令文件开库，见使用手册与 CLI-SCHEMA.md 里的 `vault-init` 与 `--passcode-file`。\n\n```\n{srv}\n```\n\n") if server else ""
    srven = (f"## Install (Linux server, no window)\n\nThe server package holds only the `{p}` command line, statically linked with no system libraries to depend on, for {archs.replace(' / ', ' and ')}; unpack it and it runs, with no sudo. "
             f"For building the vault and opening it with a passcode file on such a machine, see `vault-init` and `--passcode-file` in the user manual and CLI-SCHEMA.md.\n\n```\n{srv}\n```\n\n") if server else ""
    for lg in ("zh", "en"):
        read = [rp for rp in sorted(docs, key=order) if lang(rp) in ("", lg)]
        lines = "\n".join(f"{i}. [{rp}]({rp})" + (f"：{head[rp]}" if lg == "zh" else f": {head[rp]}") * bool(head[rp])
                          for i, rp in enumerate(read, 1))
        if lg == "zh":
            text = f"""# {P} {ver} · 给 AI 的文档与安装包

这里收着 {P} {ver} 的说明文档与 Linux 安装包{"（另有没有窗口的机器用的服务器包）" if server else ""}，取自 GitHub 上的发布 {tag}（{url}），每个文件都对过那一版的 SHA256SUMS.txt。访问不了 GitHub 时，从这里取就够了。新版本发布后，这里随之换成新版。

- 这一处：{base}
- 版本与每个文件的 SHA-256：[latest.json](latest.json)

## 读什么

按这个次序读。装好后运行 `{p} contract`，命令的动词、参数与退出码以它的输出为准。

{lines}

发布说明与文档里指向 github.com 的链接，对应的文件在这里同样的路径下。

## 一次取完全部文档

```
{alldocs}
```

{srvzh}## 安装（Linux x86_64{"，带窗口" if server else ""}）

```
{install}
```

## 全部文件

| 文件 | 大小 | SHA-256 |
|---|---|---|
{rows}
"""
            name = "GUIDE.md"
        else:
            text = f"""# {P} {ver} · Docs and packages for AI agents

This folder holds the documents and the Linux package{" (and the server packages for machines with no window)" if server else ""} of {P} {ver}, taken from the GitHub release {tag} ({url}); every file was checked against that release's SHA256SUMS.txt. When GitHub is out of reach, everything you need is here. When a new version is released, this folder moves to it.

- This folder: {base}
- The version and every file's SHA-256: [latest.json](latest.json)

## What to read

Read in this order. Once installed, run `{p} contract`; its verbs, flags and exit codes are the ones that hold.

{lines}

Links to github.com in the release notes and documents have their files here under the same paths.

## All the documents at once

```
{alldocs}
```

{srven}## Install (Linux x86_64{", with the window" if server else ""})

```
{install}
```

## All files

| File | Size | SHA-256 |
|---|---|---|
{rows}
"""
            name = "GUIDE.en.md"
        (d / name).write_text(text, encoding="utf-8")


def write_index(p, ver, base, deb, d):
    files = sorted(str(x.relative_to(d)) for x in d.rglob("*") if x.is_file())
    li = "".join(f'<li><a href="{html.escape(f)}">{html.escape(f)}</a></li>' for f in files)
    (d / "index.html").write_text(f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{p.upper()} {ver} · AI</title><meta name="robots" content="noindex">
<style>body{{font:15px/1.6 system-ui,sans-serif;max-width:46rem;margin:0 auto;padding:32px 16px;color:#1d1d1f;background:#fff}}a{{color:inherit}}code{{font-size:13px}}h1{{font-size:22px}}ul{{padding-left:20px}}</style></head><body>
<h1>{p.upper()} {ver}</h1>
<p>给 AI 的文档与安装包，先读 <a href="GUIDE.md">GUIDE.md</a>。Docs and packages for AI agents; start with <a href="GUIDE.en.md">GUIDE.en.md</a>.</p>
<p><code>{html.escape(base)}</code></p>
<ul>{li}</ul></body></html>
""", encoding="utf-8")


def check():
    changed = False
    for p in PRODUCTS:
        tag = latest(p)["tag_name"]
        raw = curl(f"{SITE}/ai/{p}/latest.json")
        live = json.loads(raw).get("tag") if raw else None
        print(f"{p}: release {tag}, site {live}", file=sys.stderr)
        changed |= live != tag
    print(f"changed={'true' if changed else 'false'}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.check:
        return check()
    if not a.out:
        die("give --out DIR or --check")
    out = Path(a.out)
    if (out / "ai").exists():
        die(f"{out / 'ai'} already exists")
    with tempfile.TemporaryDirectory() as tmp:
        made = [build(p, out, Path(tmp)) for p in PRODUCTS]
    lis = "".join(f'<li><a href="{m["product"]}/">{m["product"].upper()} {m["version"]}</a></li>' for m in made)
    (out / "ai" / "index.html").write_text(f"""<!doctype html><html lang="zh"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AI</title><meta name="robots" content="noindex">
<style>body{{font:15px/1.6 system-ui,sans-serif;max-width:46rem;margin:0 auto;padding:32px 16px;color:#1d1d1f;background:#fff}}a{{color:inherit}}</style></head><body>
<p>给 AI 的文档与安装包 · Docs and packages for AI agents</p><ul>{lis}</ul></body></html>
""", encoding="utf-8")
    for m in made:
        print(f"{m['product']} {m['version']} -> {m['base']}")


if __name__ == "__main__":
    main()
