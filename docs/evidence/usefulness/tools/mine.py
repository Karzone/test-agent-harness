#!/usr/bin/env python3
"""Mine replay cases from a real project's git history, by fixed rules.

For every first-parent commit F on the default branch inside the window
(newest first), the commit is put in at most one category:

  test-side   F changed product code and modified at least one existing test
              file, and its title does not read like a bug fix.
              Replay state S = F^ with only F's product changes applied.
              A case exists when tests fail (or the test project stops
              compiling) at S and those tests pass at F.
              Ground truth: the maintainers fixed the tests (F's test diff).

  product-bug F changed product code and test code, and its title reads like
              a bug fix. Replay state S = F with its product changes undone
              (the bug comes back, the maintainers' tests stay).
              A case exists when tests fail at S and pass at F.
              Ground truth: the maintainers fixed the product.

Commits that also touch build files (props, csproj, sln, global.json,
packages) are excluded, because the replay could not separate them.
Every candidate examined is written to candidates.json with its decision.

Usage: mine.py <project-config.json> <out-dir>
"""
import json, os, re, subprocess, sys, time, shutil, glob
import xml.etree.ElementTree as ET

FIX_RE = re.compile(r"\b(fix(e[sd])?|bug|bugfix|regression|crash(es)?|incorrect(ly)?|wrong)\b", re.I)
BUILD_RE = re.compile(r"(\.props|\.targets|\.csproj|\.sln|\.slnx|global\.json|packages\.lock\.json|nuget\.config)$", re.I)


# Old SourceLink packages cannot read the git metadata of a partial clone or a
# worktree, which fails the build before compiling anything; it only stamps
# commit ids into the assembly, so it is switched off (MSBuild reads env vars as properties).
BUILD_ENV = {"MSBUILDDISABLENODEREUSE": "1", "DOTNET_CLI_USE_MSBUILD_SERVER": "0", "DOTNET_NOLOGO": "1",
             "EnableSourceControlManagerQueries": "false", "EnableSourceLink": "false",
             # Nerdbank.GitVersioning cannot walk a partial clone; it only stamps versions.
             "NBGV_GitEngine": "Disabled"}


def sh(args, cwd, check=True, timeout=None, env=None):
    p = subprocess.run(args, cwd=cwd, capture_output=True, text=True, timeout=timeout, env=env)
    if check and p.returncode != 0:
        raise RuntimeError(f"{args} failed: {p.stderr[-2000:]}")
    return p


def git(cwd, *args, check=True):
    return sh(["git", *args], cwd, check=check).stdout


def gitb(cwd, *args):
    """Raw bytes: diffs must keep CRLF line endings or they will not apply."""
    return subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=True).stdout


def apply_bytes(cwd, diff):
    p = subprocess.run(["git", "apply", "--whitespace=nowarn", "-"], cwd=cwd, input=diff, capture_output=True)
    if p.returncode != 0:
        raise RuntimeError("diff does not apply: " + p.stderr.decode(errors="replace")[-500:])


def title_of(repo, sha):
    subject = git(repo, "log", "-1", "--format=%s", sha).strip()
    body = git(repo, "log", "-1", "--format=%b", sha).strip()
    if subject.startswith("Merge pull request") and body:
        return body.splitlines()[0].strip()
    return subject


def changed(repo, sha):
    out = git(repo, "diff", "--name-status", "--no-renames", f"{sha}^1", sha)
    rows = []
    for line in out.splitlines():
        status, path = line.split("\t", 1)
        rows.append((status[0], path))
    return rows


def is_under(path, roots):
    return any(path == r or path.startswith(r.rstrip("/") + "/") for r in roots)


def apply_fixup(work, cfg):
    """Environment-only changes, applied identically to every state: one test
    framework, no global.json pin, warnings not fatal. Never part of a diff."""
    for gj in glob.glob(os.path.join(work, "**", "global.json"), recursive=True):
        # The SDK pin is dropped so the installed SDK is used. The "test" section is
        # kept: it is what switches `dotnet test` to Microsoft.Testing.Platform.
        try:
            data = json.load(open(gj, encoding="utf-8-sig"))
        except ValueError:
            data = {}
        if isinstance(data, dict) and "test" in data:
            json.dump({"test": data["test"]}, open(gj, "w"), indent=2)
        else:
            os.remove(gj)
    # Ubuntu's .NET SDK ships unsigned library packs (ILLink), which a nuget.config
    # that requires signed packages rejects before anything compiles.
    for nc in glob.glob(os.path.join(work, "**", "[Nn]u[Gg]et.[Cc]onfig"), recursive=True):
        text = open(nc, encoding="utf-8-sig").read()
        new = re.sub(r'(key="signatureValidationMode"\s+value=)"require"', r'\1"accept"', text)
        if new != text:
            open(nc, "w", encoding="utf-8").write(new)
    for path in glob.glob(os.path.join(work, "**", "*.csproj"), recursive=True) + \
            glob.glob(os.path.join(work, "**", "Directory.Build.props"), recursive=True):
        text = open(path, encoding="utf-8-sig").read()
        new = re.sub(r"<TreatWarningsAsErrors>\s*true\s*</TreatWarningsAsErrors>",
                     "<TreatWarningsAsErrors>false</TreatWarningsAsErrors>", text, flags=re.I)
        # Target frameworks newer than the newest installed SDK (10) cannot be built here.
        new = re.sub(r"(<TargetFrameworks[^>]*>)([^<]*)(</TargetFrameworks>)",
                     lambda m: m.group(1) + ";".join(t for t in m.group(2).split(";") if not re.fullmatch(r"\s*net1[1-9]\.\d+\s*", t)) + m.group(3), new)
        if os.path.relpath(path, work) == test_project(work, cfg) and "<!-- single target framework on this machine -->" not in new:
            tfm = pick_tfm(new, cfg)
            new = re.sub(r"<TargetFrameworks?(\s+Condition=\"[^\"]*\")?>[^<]*</TargetFrameworks?>",
                         "", new)
            new = new.replace("<PropertyGroup>", f"<PropertyGroup>\n    <!-- single target framework on this machine -->\n    <TargetFramework>{tfm}</TargetFramework>", 1)
        if new != text:
            open(path, "w", encoding="utf-8").write(new)


def pick_tfm(csproj_text, cfg):
    """The test project's own framework, newest first among those this machine has
    (net10.0, then net8.0); the config's tfm only when it lists neither. Pinning an
    old commit to a newer framework can break it (new BCL types clash with old code)."""
    if cfg.get("fixedTfm"):
        return cfg["tfm"]
    listed = set()
    for m in re.finditer(r"<TargetFrameworks?(?:\s+Condition=\"[^\"]*\")?>([^<]*)</TargetFrameworks?>", csproj_text):
        listed.update(t.strip() for t in m.group(1).split(";"))
    for tfm in ("net10.0", "net8.0"):
        if tfm in listed:
            return tfm
    return cfg["tfm"]


def test_project(work, cfg):
    for p in cfg["testProjects"]:
        if os.path.exists(os.path.join(work, p)):
            return p
    return None


def parse_trx(path):
    ns = {"t": "http://microsoft.com/schemas/VisualStudio/TeamTest/2010"}
    root = ET.parse(path).getroot()
    names = {}
    for ut in root.iterfind(".//t:UnitTest", ns):
        m = ut.find("t:TestMethod", ns)
        # Parameterised cases (NUnit TestCase, xUnit Theory) are folded into their method.
        names[ut.get("id")] = f"{m.get('className')}.{m.get('name').split('(')[0]}"
    results = {}
    for r in root.iterfind(".//t:UnitTestResult", ns):
        key = names.get(r.get("testId"), r.get("testName"))
        ok = r.get("outcome") == "Passed"
        results[key] = results.get(key, True) and ok
    return results


def run_tests(work, cfg, filt=None):
    proj = test_project(work, cfg)
    if proj is None:
        return {"built": False, "tests": {}, "tail": "no test project"}
    rd = os.path.join("/tmp", "mine-trx-" + str(time.time_ns()))
    if uses_mtp(work):
        # Microsoft.Testing.Platform mode (opted in via global.json): its own options.
        args = ["dotnet", "test", "--project", proj, "--results-directory", rd, "--report-trx", "--report-trx-filename", "r.trx", "--no-progress"]
        if filt:
            args += mtp_filter(filt)
    else:
        args = ["dotnet", "test", proj, "--logger", "trx;LogFileName=r.trx", "--results-directory", rd, "--nologo"]
        if filt:
            args += ["--filter", filt]
    env = dict(os.environ, **BUILD_ENV)
    try:
        p = sh(args, work, check=False, timeout=1500, env=env)
    except subprocess.TimeoutExpired:
        return {"built": False, "tests": {}, "tail": "timeout"}
    trx = os.path.join(rd, "r.trx")
    tests = parse_trx(trx) if os.path.exists(trx) else {}
    shutil.rmtree(rd, ignore_errors=True)
    out = p.stdout + p.stderr
    built = bool(tests) or (p.returncode == 0)
    return {"built": built, "tests": tests, "tail": out[-3000:],
            "compileError": bool(re.search(r"error CS\d+", out))}


def uses_mtp(work):
    gj = os.path.join(work, "global.json")
    if not os.path.exists(gj):
        return False
    try:
        return "testing.platform" in json.dumps(json.load(open(gj, encoding="utf-8-sig")).get("test", {})).lower()
    except ValueError:
        return False


def mtp_filter(filt):
    """xUnit v3 on MTP has no VSTest --filter. `FullyQualifiedName~Ns.Class.` (trailing
    dot) names a class, `FullyQualifiedName~Ns.Class.Method` a method; repeated
    options of one kind are OR'ed."""
    out = []
    for part in filt.split("|"):
        name = part.split("~", 1)[-1]
        out += ["--filter-class", name.rstrip(".")] if name.endswith(".") else ["--filter-method", name]
    return out


def checkout_state(work, sha, apply_diff=None):
    git(work, "checkout", "-q", "-f", "--detach", sha)
    git(work, "clean", "-q", "-fdx", "-e", "bin", "-e", "obj")
    if apply_diff:
        apply_bytes(work, apply_diff)


def classes_in(work, paths):
    out = []
    for p in paths:
        full = os.path.join(work, p)
        if not p.endswith(".cs") or not os.path.exists(full):
            continue
        text = open(full, encoding="utf-8-sig", errors="replace").read()
        ns = re.search(r"^\s*namespace\s+([\w.]+)", text, re.M)
        for c in re.findall(r"\b(?:public|internal)?\s*(?:sealed\s+|static\s+|partial\s+)*class\s+(\w+)", text):
            out.append(f"{ns.group(1)}.{c}" if ns else c)
    return out


def quota(cfg, cat):
    return cfg["maxCases"][cat] if "maxCases" in cfg else cfg["maxCasesPerCategory"]


def main():
    cfg = json.load(open(sys.argv[1]))
    out_dir = sys.argv[2]
    os.makedirs(out_dir, exist_ok=True)
    repo = cfg["repo"]
    work = cfg["work"]
    if not os.path.exists(work):
        git(repo, "worktree", "add", "--detach", work, "HEAD")

    shas = git(repo, "log", "--first-parent", f"--since={cfg['since']}", f"--until={cfg['until']}", "--format=%H", cfg["branch"]).split()
    log_path = os.path.join(out_dir, "candidates.json")
    log = json.load(open(log_path)) if os.path.exists(log_path) else []
    done = {c["sha"] for c in log}
    kept = {"test-side": 0, "product-bug": 0}
    examined = {"test-side": 0, "product-bug": 0}
    for c in log:
        if c.get("category") in kept:
            examined[c["category"]] += 1 if c.get("built") is not None else 0
            if c["decision"] == "case":
                kept[c["category"]] += 1

    for sha in shas:
        if all(kept[k] >= quota(cfg, k) or examined[k] >= cfg["maxCandidatesPerCategory"] for k in kept):
            break
        if sha in done:
            continue
        title = title_of(repo, sha)
        rows = changed(repo, sha)
        product = [p for s, p in rows if is_under(p, cfg["productRoots"]) and not BUILD_RE.search(p)]
        tests = [(s, p) for s, p in rows if is_under(p, cfg["testRoots"])]
        build = [p for s, p in rows if BUILD_RE.search(p)]
        entry = {"sha": sha, "title": title, "date": git(repo, "log", "-1", "--format=%cs", sha).strip(),
                 "productFiles": product, "testFiles": [p for _, p in tests]}
        fixlike = bool(FIX_RE.search(title))

        if not product or not tests:
            entry.update(category=None, decision="skip", reason="does not change both product and test code")
        elif build:
            entry.update(category="product-bug" if fixlike else "test-side", decision="skip", reason="also changes build files: " + ", ".join(build[:3]))
        elif not fixlike and not any(s == "M" for s, _ in tests):
            entry.update(category="test-side", decision="skip", reason="only adds tests; no existing test was modified")
        else:
            cat = "product-bug" if fixlike else "test-side"
            entry["category"] = cat
            if kept[cat] >= quota(cfg, cat) or examined[cat] >= cfg["maxCandidatesPerCategory"]:
                entry.update(decision="skip", reason="category quota already reached")
            else:
                examined[cat] += 1
                t0 = time.time()
                try:
                    entry.update(replay(repo, work, cfg, sha, cat, product, [p for _, p in tests]))
                except Exception as e:  # recorded, never hidden
                    entry.update(decision="excluded", reason=f"replay error: {e}"[:400], built=False)
                entry["mineSeconds"] = round(time.time() - t0)
                if entry["decision"] == "case":
                    kept[cat] += 1
        log.append(entry)
        json.dump(log, open(log_path, "w"), indent=1)
        print(f"{sha[:9]} {entry.get('category') or '-':11} {entry['decision']:8} {entry.get('reason','')[:70]} | {title[:60]}", flush=True)
    print("kept", kept, "examined", examined)


def replay(repo, work, cfg, sha, cat, product, testfiles):
    parent = f"{sha}^1"
    product_diff = gitb(repo, "diff", "--binary", "--no-renames", parent, sha, "--", *product)
    if cat == "test-side":
        good, bad_base, bad_diff = sha, parent, product_diff
    else:
        good, bad_base = sha, sha
        bad_diff = gitb(repo, "diff", "--binary", "--no-renames", sha, parent, "--", *product)

    # Broken state S
    checkout_state(work, bad_base, bad_diff)
    apply_fixup(work, cfg)
    s = run_tests(work, cfg)
    res = {"built": s["built"]}
    if not s["built"] and not s.get("compileError"):
        return {**res, "decision": "excluded", "reason": "broken state does not build for a non-code reason", "tail": s["tail"][-800:]}

    # Good state F
    checkout_state(work, good)
    apply_fixup(work, cfg)
    f = run_tests(work, cfg)
    if not f["built"] or not f["tests"]:
        return {**res, "decision": "excluded", "reason": "the maintainers' own commit does not build or run here", "tail": f["tail"][-800:]}

    if s["built"] and s["tests"]:
        failing = sorted(k for k, ok in s["tests"].items() if not ok and f["tests"].get(k) is True)
        if not failing:
            return {**res, "decision": "no-failure", "reason": "no test fails in the broken state"}
        filt_names = failing[:10]
        filt = "|".join(f"FullyQualifiedName~{n}" for n in filt_names)
        mode = "tests-fail"
    else:
        if cat == "product-bug":
            return {**res, "decision": "excluded", "reason": "undoing the product fix stops the tests compiling (new API), so it is not a behaviour replay"}
        classes = [c for c in classes_in(work, testfiles) if any(k.startswith(c + ".") for k in f["tests"])]
        if not classes:
            return {**res, "decision": "excluded", "reason": "test project stops compiling and no changed test class could be named"}
        failing = classes[:5]
        filt = "|".join(f"FullyQualifiedName~{c}." for c in failing)
        mode = "compile-break"

    # The failing tests must pass at F with exactly this filter.
    chk = run_tests(work, cfg, filt)
    if not chk["tests"] or not all(chk["tests"].values()):
        return {**res, "decision": "excluded", "reason": "the chosen tests do not all pass at the maintainers' commit"}

    return {**res, "decision": "case", "reason": mode, "mode": mode, "failingCount": len(failing) if mode == "tests-fail" else None,
            "allFailing": failing, "filter": filt,
            "badBase": git(repo, "rev-parse", bad_base).strip(), "goodSha": git(repo, "rev-parse", good).strip()}


if __name__ == "__main__":
    main()
