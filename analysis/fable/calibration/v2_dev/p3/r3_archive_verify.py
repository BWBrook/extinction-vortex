"""Verify a round-3 collection archive against its collector summary, offline: every library named in the summary is in
the archive with the recorded sha256 and 2,000 lines, member names are unique, and the summary embedded in the archive
is byte-identical to the one beside it. Usage: r3_archive_verify.py DIR TAG  (reads DIR/TAG.tar.gz and
DIR/collect_TAG.json, e.g. TAG=W2_i). Prints one JSON line. Generalises the per-tag copies used on deep for W2_e to W2_g."""
import hashlib, json, sys, tarfile

d, tag = sys.argv[1], sys.argv[2]
summ = f"{d}/collect_{tag}.json"; c = json.load(open(summ))
want = {f"lib/{r['dir']}.jsonl": r["library_sha256"] for r in c["rows"] if r.get("library_sha256")}
seen, bad, names, emb = {}, [], [], None
with tarfile.open(f"{d}/{tag}.tar.gz") as tf:
    for m in tf:
        names.append(m.name)
        if not m.isfile():
            continue
        b = tf.extractfile(m).read(); n = m.name[2:] if m.name.startswith("./") else m.name
        if n in want:
            if hashlib.sha256(b).hexdigest() != want[n] or b.count(b"\n") != 2000:
                bad.append(n)
            seen[n] = 1
        elif n == f"collect_{tag}.json":
            emb = hashlib.sha256(b).hexdigest() == hashlib.sha256(open(summ, "rb").read()).hexdigest()
print(json.dumps({"tag": tag, "members": len(names), "unique": len(set(names)), "libraries": len(seen), "expected": len(want),
                  "bad": bad[:5], "embedded_summary_identical": emb, "status": c["status"], "errors": c["errors"],
                  "binding": {k: v[:8] for k, v in c["binding"].items()}}))
