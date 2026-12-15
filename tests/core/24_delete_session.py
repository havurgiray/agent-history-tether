#!/usr/bin/env python3
"""[24] deleting a session: its files here go to the Trash (never while it is
open), the backups keep it until asked, then every backup lets it go (the
store's list of files, an older zip, the copies made before a rewrite, the
pieces only it used), and the search index follows: findable as deleted
while a backup holds it, and then not at all, its words gone from the file."""
from common import *  # noqa: F401,F403  (this unit's sandbox, ck, run, ...)
import sqlite3
import zipfile

print("\n[24] deleting a session")
proj = os.path.realpath(str(roots / "Delete Check"))
os.makedirs(proj)
run("tag", proj, "--apply")
uid = (Path(proj) / ".aht" / ".project-id").read_text().strip()
trash = sb / "trash"
TRASH = {"AHT_TRASH": str(trash)}
OLD = time.time() - 3 * 86400

GONE = "1f0e2d3c-4b5a-4968-8776-655443322110"        # the session to delete
KEEP = "2a1b3c4d-5e6f-4a7b-8c9d-0e1f2a3b4c5d"        # its neighbour, which stays
cstore = tools / "claude" / enc(proj)
cstore.mkdir()
def cline(**kw):
    return json.dumps(dict({"cwd": proj, "entrypoint": "cli"}, **kw)) + "\n"
def conv(sid, word, title):
    (cstore / f"{sid}.jsonl").write_text(
        cline(type="user", sessionId=sid, timestamp=iso(OLD),
              message={"role": "user", "content": f"talk about the {word} please"})
        + cline(type="ai-title", aiTitle=title)
        + cline(type="assistant", sessionId=sid, timestamp=iso(OLD + 60),
                message={"role": "assistant", "content": f"The {word} is done."}))
conv(GONE, "flamingo", "Flamingo talk")
conv(KEEP, "albatross", "Albatross talk")
(cstore / GONE / "subagents").mkdir(parents=True)
(cstore / GONE / "subagents" / "agent-1.jsonl").write_text(cline(type="user", message={
    "role": "user", "content": "a flamingo subagent"}))
(tools / "file-history" / GONE).mkdir(parents=True)
(tools / "file-history" / GONE / "app.py@v1").write_text("print('old')\n")
(tools / "session-env" / GONE).mkdir(parents=True)
for f in list(cstore.rglob("*")) + [cstore]:
    os.utime(f, (OLD, OLD))

bk = sb / ".aht" / "backups"
JS("backup", "--project", proj, "--json")
time.sleep(1.1)
with open(cstore / f"{KEEP}.jsonl", "a") as fh:
    fh.write(cline(type="user", sessionId=KEEP, timestamp=iso(OLD + 120),
                   message={"role": "user", "content": "one more albatross question"}))
JS("backup", "--project", proj, "--json")
snaps = sorted((bk / uid).glob("*.snap"))
ck(len(snaps) == 2, f"two backups hold both sessions ({[s.name for s in snaps]})")

def held(sid):
    """The backups whose list of files names the session."""
    out = []
    for z in sorted(bk.glob("*/*.snap")) + sorted(bk.glob("*/*.zip")):
        with core.SnapshotReader(z) as rd:
            if any(n == f"claude/{sid}.jsonl" or n.startswith(f"claude/{sid}/")
                   for n in rd.names()):
                out.append(z.name)
    return out

d = JS("search", "flamingo", "--json")
hit = next((r for r in d.get("results", []) if r["session"] == GONE), {})
ck(hit.get("live") is True, f"search finds the session, here ({hit or d})")

# what would go: nothing moves yet
dry = JS("sessions", "--delete", GONE, "--json")
paths = sorted(Path(x["path"]).relative_to(tools).as_posix() for x in dry.get("live", []))
ck(dry.get("agent") == "claude" and not dry.get("blockers") and not dry.get("applied")
   and paths == sorted([f"claude/{enc(proj)}/{GONE}.jsonl", f"claude/{enc(proj)}/{GONE}",
                        f"file-history/{GONE}", f"session-env/{GONE}"])
   and dry.get("snapshots") == 2 and dry.get("title") == "Flamingo talk"
   and dry["backups"][0]["project"] == proj and (cstore / f"{GONE}.jsonl").is_file(),
   f"dry run: its conversation, its folder and its own folders in file-history and "
   f"session-env; two backups hold it; nothing moved ({paths}, {dry})")
r = run("sessions", "--delete", GONE)
ck(r.returncode == 0 and "would go to the Trash" in r.stdout and "they keep it" in r.stdout
   and "--backups" in r.stdout and "dry run" in r.stdout,
   f"…and in words ({r.stdout.strip()[-400:]})")

# never while it is open
(tools / "sessions").mkdir(exist_ok=True)
rec = tools / "sessions" / f"{os.getpid()}.json"
rec.write_text(json.dumps({"pid": os.getpid(), "sessionId": GONE, "cwd": proj,
                           "status": "busy"}))
r = run("sessions", "--delete", GONE, "--apply", "--json", extra_env=TRASH)
o = json.loads(r.stdout or "{}")
ck(r.returncode == 3 and "open in Claude Code" in " ".join(o.get("blockers", []))
   and (cstore / f"{GONE}.jsonl").is_file() and not trash.exists(),
   f"an open session is not deleted ({r.returncode}, {o.get('blockers')})")
rec.unlink()

# here: to the Trash; the backups keep it, and search says so
d = JS("sessions", "--delete", GONE, "--apply", "--json", extra_env=TRASH)
ck(d.get("applied") and len(d.get("trashed", [])) == 4 and not (cstore / f"{GONE}.jsonl").exists()
   and not (cstore / GONE).exists() and not (tools / "file-history" / GONE).exists()
   and (trash / f"{GONE}.jsonl").is_file() and (cstore / f"{KEEP}.jsonl").is_file()
   and len(held(GONE)) == 2,
   f"--apply: its four parts go to the Trash, the neighbour stays, the backups keep it "
   f"({d.get('trashed')}, {d.get('problems')}, {held(GONE)}, {d.get('unparsed')})")
d = JS("search", "flamingo", "--json")
hit = next((r for r in d.get("results", []) if r["session"] == GONE), {})
ck(hit.get("live") is False and (hit.get("restore") or {}).get("stamp") == snaps[-1].stem,
   f"search still finds it, deleted, with the newest backup to restore it from ({hit})")
r = run("sessions", "--delete", GONE, "--json")
ck(r.returncode == 3 and "--backups" in " ".join(json.loads(r.stdout or "{}").get("blockers", [])),
   f"only the backups hold it: without --backups nothing is to do ({r.stdout[-300:]})")

# an older zip backup and a copy made before a rewrite hold it too
zp = bk / uid / "20200101-000000.zip"
with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as zf:
    zf.writestr(f"claude/{GONE}.jsonl", (cstore / f"{KEEP}.jsonl").read_text().replace(
        "albatross", "flamingo"))
    zf.writestr(f"claude/{KEEP}.jsonl", (cstore / f"{KEEP}.jsonl").read_text())
rw = bk / uid / "rewrites" / f"claude-20261101-000000" / GONE
rw.mkdir(parents=True)
(rw / "x.json").write_text("{}")

# from every backup: for good.  The pieces only it used go (they are older
# than the hour a piece is spared for, as they would be after a day)
for f in (bk / "objects").rglob("*"):
    if f.is_file():
        os.utime(f, (time.time() - 7200, time.time() - 7200))
before = sum(f.stat().st_size for f in (bk / "objects").rglob("*") if f.is_file())
dry = JS("sessions", "--delete", GONE, "--backups", "--json")
ck(not dry.get("blockers") and dry.get("snapshots") == 3 and dry.get("rewrites") == 1
   and not dry.get("live"),
   f"--backups, dry run: two store backups, the zip and the rewrite's copy ({dry})")
d = JS("sessions", "--delete", GONE, "--backups", "--apply", "--json", extra_env=TRASH)
after = sum(f.stat().st_size for f in (bk / "objects").rglob("*") if f.is_file())
ck(d.get("applied") and d.get("removed_from") == 3 and not held(GONE) and not rw.exists()
   and (bk / uid / "rewrites").is_dir() and d.get("freed", 0) > 0 and after < before
   and not d.get("problems"),
   f"--backups --apply: no backup holds it any more, its pieces are freed "
   f"({d.get('removed_from')}, {held(GONE)}, {before} -> {after}, {d.get('problems')})")
with zipfile.ZipFile(zp) as zf:
    ck(zf.namelist() == [f"claude/{KEEP}.jsonl"], f"the zip keeps the rest ({zf.namelist()})")
meta = json.loads(snaps[-1].with_suffix(".meta.json").read_text())
ck(meta.get("sessions") == 1 and meta.get("sessions_deleted") == 1,
   f"its meta file counts what is left ({meta})")
v = JS("backup", "--verify", "--json")
ck(v.get("snapshots") == 2 and not v.get("problems"), f"every other file still reads back ({v})")
(cstore / f"{KEEP}.jsonl").unlink()
d = JS("restore", proj, "--stamp", snaps[-1].stem, "--apply", "--json")
ck((cstore / f"{KEEP}.jsonl").is_file() and not (cstore / f"{GONE}.jsonl").exists(),
   f"a restore brings the neighbour back, never the deleted one ({d.get('status')})")
d = JS("search", "flamingo", "--json")
ck(not [r for r in d.get("results", []) if r["session"] == GONE],
   f"search does not find it any more ({d.get('results')})")
d = JS("search", "albatross", "--json", "--no-update")
ck([r["session"] for r in d.get("results", [])] == [KEEP], "…and still finds the neighbour")
db = sqlite3.connect(str(sb / ".aht" / "search.db"))
left = db.execute("select count(*) from msgs where session = ?", (GONE,)).fetchone()[0]
db.close()
raw = (sb / ".aht" / "search.db").read_bytes()
ck(left == 0 and b"flamingo" not in raw,
   f"its words are gone from the index file too ({left} rows, {b'flamingo' in raw})")
r = run("sessions", "--delete", GONE, "--json")
ck(r.returncode == 3 and "neither here nor in a backup" in r.stdout,
   "afterwards aht finds it nowhere")

# Kimi Code: its session folder; one that changed just now may be open
ksd = tools / "kimi-code" / "sessions" / kkey(proj) / "session_k9"
(ksd / "agents" / "main").mkdir(parents=True)
(ksd / "state.json").write_text(json.dumps({"id": "session_k9", "cwd": proj, "title": "Kimi one"}))
(ksd / "agents" / "main" / "wire.jsonl").write_text(json.dumps({
    "type": "turn.prompt", "input": [{"type": "text", "text": "hello kingfisher"}],
    "origin": {"kind": "user"}, "time": int(OLD * 1000)}) + "\n")
d = JS("sessions", "--delete", "session_k9", "--json")
ck(d.get("agent") == "kimi" and "may still have it open" in " ".join(d.get("blockers", [])),
   f"a Kimi Code session that changed just now may be open: not deleted ({d.get('blockers')})")
for f in list(ksd.rglob("*")) + [ksd]:
    os.utime(f, (OLD, OLD))
JS("backup", "--project", proj, "--json")
d = JS("sessions", "--delete", "session_k9", "--backups", "--apply", "--json", extra_env=TRASH)
kheld = [z.name for z in bk.glob("*/*.snap") if any(
    n.startswith("kimi-code/session_k9/") for n in core.SnapshotReader(z).names())]
ck(d.get("applied") and not ksd.exists() and (trash / "session_k9").is_dir() and not kheld,
   f"…later, its folder goes to the Trash and out of the backups ({d.get('problems')}, {kheld})")

# Codex: its rollout file, here and in the backups
day = tools / "codex" / "2026" / "11" / "02"
day.mkdir(parents=True)
CX = "3c2b1a09-8f7e-4d6c-9b5a-493827160504"
cx = day / f"rollout-2026-11-02T10-00-00-{CX}.jsonl"
cx.write_text("".join(json.dumps(e) + "\n" for e in (
    {"type": "session_meta", "timestamp": iso(OLD), "payload": {"id": CX, "cwd": proj}},
    {"type": "event_msg", "timestamp": iso(OLD + 5),
     "payload": {"type": "user_message", "message": "explain the cormorant"}})))
os.utime(cx, (OLD, OLD))
JS("backup", "--project", proj, "--json")
crw = bk / uid / "rewrites" / "codex-20261102-000000" / "2026" / "11" / "02"
crw.mkdir(parents=True)
(crw / cx.name).write_text(cx.read_text())
d = JS("sessions", "--delete", CX, "--backups", "--apply", "--json", extra_env=TRASH)
cheld = [z.name for z in bk.glob("*/*.snap") if any(
    n.endswith(f"-{CX}.jsonl") for n in core.SnapshotReader(z).names())]
ck(d.get("agent") == "codex" and d.get("applied") and not cx.exists()
   and (trash / cx.name).is_file() and not cheld
   and not (bk / uid / "rewrites" / "codex-20261102-000000").exists(),
   f"a Codex session: its rollout file, in the backups and the rewrite's copy too "
   f"({d.get('problems')}, {cheld})")

# what aht does not take apart, and what is no session id
r = run("sessions", "--delete", "../../etc", "--json")
ck(r.returncode == 3 and "not a session id" in r.stdout, "a path is no session id")
r = run("sessions", "--delete", "no-such-session", "--json")
ck(r.returncode == 3 and "neither here nor in a backup" in r.stdout,
   "an id aht does not know: nothing happens")

done()
