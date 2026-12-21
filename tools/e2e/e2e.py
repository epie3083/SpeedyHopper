#!/usr/bin/env python3
"""End-to-end test for SpeedyHopper.

For one checked-out project directory (any mc/* branch) this script:
  1. builds the production (reobfuscated) mod jar with Gradle,
  2. installs a real Forge dedicated server of the matching version (cached),
  3. runs the server WITHOUT the mod (control) and WITH the mod,
  4. in each run builds  chest -> hopper -> chest  via RCON and measures how
     many items the hopper moves per game tick,
  5. asserts the modded hopper is ~8x faster than the vanilla control and that
     no Mixin errors were logged.

Only the Python standard library is used.
"""
import argparse, glob, json, os, random, re, shutil, socket, struct, subprocess, sys, time, urllib.request

HOME = os.path.expanduser("~")
JDK21 = f"{HOME}/Library/Java/JavaVirtualMachines/temurin-21.0.11/Contents/Home"
JDK25 = "/Library/Java/JavaVirtualMachines/temurin-25.jdk/Contents/Home"


def find_jdk17():
    c = glob.glob(f"{HOME}/.gradle/jdks/eclipse_adoptium-17-aarch64-os_x*/**/Contents/Home", recursive=True)
    c += glob.glob("/Library/Java/JavaVirtualMachines/*17*/Contents/Home")
    return c[0] if c else None


def props(project):
    d = {}
    for line in open(os.path.join(project, "gradle.properties")):
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            k, v = line.split("=", 1)
            d[k.strip()] = v.strip()
    return d


def vtuple(v):
    return tuple(int(x) for x in v.split("."))


def find_jdk8():
    c = glob.glob(f"{HOME}/.gradle/jdks/temurin-8*/*/Contents/Home")
    return c[0] if c else None


def runtime_jdk(mc):
    t = vtuple(mc)
    override = os.environ.get("E2E_JDK_" + mc.replace(".", "_"))  # e.g. E2E_JDK_1_16_3=/path/to/jdk-11
    if override:
        return override
    if t <= (1, 16, 5):
        return find_jdk8()
    if t[0] >= 26:
        return JDK25
    if t >= (1, 20, 5):
        return JDK21
    return find_jdk17()


def build_jdk(mc):
    if LOADER in ("fabric", "neoforge"):  # Loom 1.20 / ModDevGradle: run Gradle on Java 25 (toolchains pick the game JDK)
        return JDK25
    # JVM that runs Gradle itself (not the game): 1.12.2 / 1.7.10 templates use Gradle 9 + plugins needing Java 25
    return JDK25 if vtuple(mc)[0] >= 26 or vtuple(mc) <= (1, 12, 2) else JDK21


def extra_mods(mc):
    """Mixin loader mods that old Forge versions need next to this mod (taken from the Gradle cache)."""
    env = os.environ.get("E2E_EXTRA_MODS")
    if env:  # explicit list of loader mods (os.pathsep separated), e.g. UniMixins for 1.7.10
        return [p for p in env.split(os.pathsep) if p]
    if vtuple(mc) <= (1, 7, 10):
        raise RuntimeError("set E2E_EXTRA_MODS to the UniMixins runtime jar for 1.7.10")
    if vtuple(mc) <= (1, 12, 2):
        c = sorted(glob.glob(f"{HOME}/.gradle/caches/**/mixinbooter-*.jar", recursive=True))
        c = [j for j in c if not j.endswith(("-sources.jar", "-dev.jar"))]
        if not c:
            raise RuntimeError("MixinBooter jar not found in the Gradle cache; run a build first")
        return [c[-1]]
    return []


LOADER = os.environ.get("E2E_LOADER", "forge")  # "forge" | "fabric" | "neoforge"
_unused = None  # "forge" | "fabric" (auto-detected from gradle.properties in main())
FABRIC_LOADER = "0.20.1"
FABRIC_INSTALLER = "1.1.1"


def install_fabric(mc, srvdir):
    """Official Fabric server launcher from meta.fabricmc.net (it fetches libraries / the Mojang server jar itself)."""
    marker = os.path.join(srvdir, ".installed")
    if os.path.exists(marker):
        return
    os.makedirs(srvdir, exist_ok=True)
    req = urllib.request.Request("https://meta.fabricmc.net/v2/versions/installer", headers={"User-Agent": "curl/8.7.1"})
    inst = json.loads(urllib.request.urlopen(req).read())[0]["version"]
    url = f"https://meta.fabricmc.net/v2/versions/loader/{mc}/{FABRIC_LOADER}/{inst}/server/jar"
    log(f"downloading {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "curl/8.7.1"})
    with urllib.request.urlopen(req) as resp, open(os.path.join(srvdir, "fabric-server-launch.jar"), "wb") as out:
        shutil.copyfileobj(resp, out)
    open(marker, "w").write(f"{mc} fabric-loader {FABRIC_LOADER} installer {inst}")


def write_datapack(srvdir):
    """<=1.14.3: block entities are invisible to the RCON thread, so build and count from a datapack function
    (functions run on the server thread); results are read back through a scoreboard."""
    d = os.path.join(srvdir, "world", "datapacks", "e2e")
    fd = os.path.join(d, "data", "e2e", "functions")
    os.makedirs(fd, exist_ok=True)
    open(os.path.join(d, "pack.mcmeta"), "w").write('{"pack":{"pack_format":1,"description":"e2e"}}')
    setup = ["scoreboard objectives add e2e dummy", "setblock 0 6 0 minecraft:chest", "setblock 0 4 0 minecraft:chest"]
    setup += [f"replaceitem block 0 6 0 container.{i} minecraft:stone 64" for i in range(27)]
    setup += ["setblock 0 5 0 minecraft:hopper[facing=down]"]
    open(os.path.join(fd, "setup.mcfunction"), "w").write("\n".join(setup) + "\n")
    cnt = ["scoreboard players set total e2e 0"]
    for i in range(8):
        cnt += [f"scoreboard players set s{i} e2e 0", f"execute store result score s{i} e2e run data get block 0 4 0 Items[{i}].Count",
                f"scoreboard players operation total e2e += s{i} e2e"]
    open(os.path.join(fd, "count.mcfunction"), "w").write("\n".join(cnt) + "\n")


def fn_count(r):
    r.cmd("schedule function e2e:count 1t")
    time.sleep(1.5)
    m = re.search(r"has (\d+)", r.cmd("scoreboard players get total e2e"))
    return int(m.group(1)) if m else 0


NEO_VERSIONS = {"1.20.2": "20.2.93", "1.20.3": "20.3.8-beta", "1.20.4": "20.4.253", "1.20.5": "20.5.21-beta", "1.20.6": "20.6.144", "1.21": "21.0.167", "1.21.1": "21.1.268", "1.21.2": "21.2.1-beta", "1.21.3": "21.3.100", "1.21.4": "21.4.161", "1.21.5": "21.5.101", "1.21.6": "21.6.20-beta", "1.21.7": "21.7.25-beta", "1.21.8": "21.8.57", "1.21.9": "21.9.16-beta", "1.21.10": "21.10.64", "1.21.11": "21.11.48", "26.1": "26.1.0.19-beta", "26.1.1": "26.1.1.15-beta", "26.1.2": "26.1.2.130", "26.2": "26.2.0.95", "26.3": "26.3.0.119", "26.4": "26.4.0.34-beta", "26.4.1": "26.4.1.4-beta"}
NEO_VERSIONS["1.20.1"] = "1.20.1-47.1.106"  # NeoForge's fork of Forge 1.20.1 (net.neoforged:forge)


def install_neoforge(mc, srvdir):
    marker = os.path.join(srvdir, ".installed")
    if os.path.exists(marker):
        return
    os.makedirs(srvdir, exist_ok=True)
    ver = NEO_VERSIONS[mc]
    grp, art = ("net/neoforged/forge", "forge") if mc == "1.20.1" else ("net/neoforged/neoforge", "neoforge")
    url = f"https://maven.neoforged.net/releases/{grp}/{ver}/{art}-{ver}-installer.jar"
    log(f"downloading {url}")
    inst = os.path.join(srvdir, "installer.jar")
    req = urllib.request.Request(url, headers={"User-Agent": "curl/8.7.1"})
    with urllib.request.urlopen(req) as resp, open(inst, "wb") as out:
        shutil.copyfileobj(resp, out)
    # the maven publishes a .sha1 next to every file: refuse a download that does not match it
    sha = urllib.request.urlopen(urllib.request.Request(url + ".sha1", headers={"User-Agent": "curl/8.7.1"})).read().decode().split()[0]
    import hashlib
    if hashlib.sha1(open(inst, "rb").read()).hexdigest() != sha:
        raise RuntimeError("installer SHA-1 mismatch for " + url)
    run([os.path.join(runtime_jdk(mc), "bin", "java"), "-jar", "installer.jar", "--installServer"], cwd=srvdir)
    open(marker, "w").write(ver)


def log(msg):
    print(f"[e2e] {msg}", flush=True)


def run(cmd, **kw):
    log("$ " + " ".join(cmd))
    return subprocess.run(cmd, check=True, **kw)


def build_jar(project, mc):
    env = dict(os.environ, JAVA_HOME=build_jdk(mc))
    run(["sh", "gradlew", "build", "--console=plain", "-q"], cwd=project, env=env)
    libs = os.path.join(project, "build", "libs")
    jars = sorted(glob.glob(os.path.join(libs, "*.jar")))
    log("built jars: " + ", ".join(os.path.basename(j) for j in jars))
    # Production jar: reobf'd main jar on FG6, '-srg' classified jar on FG7.
    srg = [j for j in jars if j.endswith("-srg.jar")]
    plain = [j for j in jars if not any(s in os.path.basename(j) for s in ("-sources", "-slim", "-srg", "-dev"))]
    return (srg or plain)[0]


def install_server(mc, fv, srvdir):
    if LOADER == "neoforge":
        return install_neoforge(mc, srvdir)
    if LOADER == "fabric":
        return install_fabric(mc, srvdir)
    marker = os.path.join(srvdir, ".installed")
    if os.path.exists(marker):
        return
    os.makedirs(srvdir, exist_ok=True)
    ver = f"{mc}-{fv}"
    req = urllib.request.Request("https://maven.minecraftforge.net/net/minecraftforge/forge/maven-metadata.xml",
                                 headers={"User-Agent": "curl/8.7.1"})
    versions = re.findall(r"<version>([^<]+)</version>", urllib.request.urlopen(req).read().decode())
    ver = next((v for v in versions if v == ver or v.startswith(ver + "-")), ver)  # e.g. 1.7.10-10.13.4.1614-1.7.10
    url = f"https://maven.minecraftforge.net/net/minecraftforge/forge/{ver}/forge-{ver}-installer.jar"
    inst = os.path.join(srvdir, "installer.jar")
    log(f"downloading {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "curl/8.7.1"})
    with urllib.request.urlopen(req) as resp, open(inst, "wb") as out:
        shutil.copyfileobj(resp, out)
    run([os.path.join(runtime_jdk(mc), "bin", "java"), "-jar", "installer.jar", "--installServer"], cwd=srvdir)
    open(marker, "w").write(ver)


def server_command(srvdir, mc):
    java = os.path.join(runtime_jdk(mc), "bin", "java")
    if LOADER == "fabric":
        return [java, "-Xmx2G", "-jar", os.path.join(srvdir, "fabric-server-launch.jar"), "nogui"]
    args = glob.glob(os.path.join(srvdir, "libraries", "net", "minecraftforge", "forge", "*", "unix_args.txt")) \
        or glob.glob(os.path.join(srvdir, "libraries", "net", "neoforged", "*", "*", "unix_args.txt"))
    if args:
        return [java, "-Xmx2G", f"@{os.path.join(srvdir, 'user_jvm_args.txt')}", f"@{args[0]}", "nogui"]
    jars = [j for j in glob.glob(os.path.join(srvdir, "forge-*.jar")) if "installer" not in j]
    jars.sort(key=lambda j: "universal" not in j)
    if jars:  # Forge 1.16.5 and older: plain executable jar
        return [java, "-Xmx2G", "-jar", jars[0], "nogui"]
    raise RuntimeError("unsupported Forge server layout")


class Rcon:
    def __init__(self, port, pw):
        self.s = socket.create_connection(("127.0.0.1", port), timeout=15)
        self.n = 0
        self._send(3, pw)

    def _send(self, typ, body):
        self.n += 1
        data = struct.pack("<ii", self.n, typ) + body.encode() + b"\0\0"
        self.s.sendall(struct.pack("<i", len(data)) + data)
        ln = struct.unpack("<i", self._rd(4))[0]
        pkt = self._rd(ln)
        return pkt[8:-2].decode(errors="replace")

    def _rd(self, n):
        b = b""
        while len(b) < n:
            c = self.s.recv(n - len(b))
            if not c:
                raise EOFError
            b += c
        return b

    def cmd(self, c):
        return self._send(2, c)


def count_items(r, pos):
    out = r.cmd(f"data get block {pos} Items")
    return sum(int(m) for m in re.findall(r"[Cc]ount: (\d+)", out))


def game_time(r):
    out = r.cmd("time query gametime")
    m = re.search(r"(\d+)", out) if "ime" in out else None
    return int(m.group(1)) if m else None  # None on 1.7.10/1.8 (no `time query`)

import gzip


def patch_spawn(level_dat, x=0, y=4, z=0):
    """Pin the world spawn: old servers pick a random spawn, and only chunks near it stay loaded/ticking."""
    data = gzip.decompress(open(level_dat, "rb").read())
    for name, val in (("SpawnX", x), ("SpawnY", y), ("SpawnZ", z)):
        key = b"\x03" + struct.pack(">H", len(name)) + name.encode()
        i = data.index(key) + len(key)
        data = data[:i] + struct.pack(">i", val) + data[i + 4:]
    open(level_dat, "wb").write(gzip.compress(data))


def bootstrap_spawn(srvdir, mc, rport):
    """Generate the world once, stop, then pin the spawn at 0,4,0 in level.dat."""
    logf = os.path.join(srvdir, "e2e-bootstrap.log")
    proc = subprocess.Popen(server_command(srvdir, mc), cwd=srvdir, stdout=open(logf, "w"),
                            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    try:
        t0 = time.time()
        while not re.search(r"Done \([\d.,]+s\)!", open(logf, errors="replace").read()):
            if proc.poll() is not None or time.time() - t0 > 600:
                raise RuntimeError(f"server failed during bootstrap; see {logf}")
            time.sleep(2)
        time.sleep(1)
        Rcon(rport, "e2e").cmd("stop")
        try:
            proc.wait(timeout=90)
        except subprocess.TimeoutExpired:
            proc.terminate()
            proc.wait(timeout=30)
    finally:
        if proc.poll() is None:
            proc.kill()
    patch_spawn(os.path.join(srvdir, "world", "level.dat"))



def lcount(r, pos, mc, start=0):
    """Count items in a chest on pre-1.13 servers (no `data get`)."""
    if vtuple(mc) <= (1, 7, 10):
        # 1.7.10 testforblock only matches lists exactly: items fill slots from 0, so the count determines the whole NBT.
        sid = "id:1s"
        for n in range(start, 27 * 64 + 1):
            lst = [f"{{Slot:{i}b,{sid},Count:64b,Damage:0s}}" for i in range(n // 64)]
            if n % 64:
                lst.append(f"{{Slot:{n // 64}b,{sid},Count:{n % 64}b,Damage:0s}}")
            if "Successfully" in r.cmd(f"testforblock {pos} chest -1 {{Items:[{','.join(lst)}]}}"):
                return n
        raise RuntimeError("could not determine chest item count")
    total = 0
    for slot in range(27):
        if "Successfully" not in r.cmd(f"testforblock {pos} minecraft:chest -1 {{Items:[{{Slot:{slot}b}}]}}"):
            break
        for c in range(64, 0, -1):
            if "Successfully" in r.cmd(f"testforblock {pos} minecraft:chest -1 {{Items:[{{Slot:{slot}b,Count:{c}b}}]}}"):
                total += c
                break
    return total


def find_loaded(r, y):
    """Spawn is random on old servers: find a loaded chunk, then move to the middle of the loaded cluster
    (chunks at the edge of the spawn area do not tick)."""
    first = None
    for _ in range(30):
        for ring in range(0, 22):
            for gx in range(-ring, ring + 1):
                for gz in range(-ring, ring + 1):
                    if first is None and max(abs(gx), abs(gz)) == ring:
                        if "outside" not in r.cmd(f"setblock {gx * 16 + 4} {y} {gz * 16 + 4} minecraft:air"):
                            first = (gx, gz)
            if first:
                break
        if first:
            break
        time.sleep(1)
    if not first:
        raise RuntimeError("no loaded chunk found near the world origin")
    loaded = []
    for gx in range(first[0] - 14, first[0] + 15):
        for gz in range(first[1] - 14, first[1] + 15):
            if "outside" not in r.cmd(f"setblock {gx * 16 + 4} {y} {gz * 16 + 4} minecraft:air"):
                loaded.append((gx, gz))
    # the spawn area is a square around the world spawn; only its inner part stays loaded -> use the centre of the box
    cx = (min(g[0] for g in loaded) + max(g[0] for g in loaded)) // 2
    cz = (min(g[1] for g in loaded) + max(g[1] for g in loaded)) // 2
    return cx * 16 + 4, cz * 16 + 4


def legacy_measure(r, mc, base=4):
    ox, oz = 4, 4  # spawn is pinned at 0,4,0 (see bootstrap_spawn)
    P = lambda dx, y: f"{ox + dx} {y} {oz}"
    src, hop, dst, stop = P(0, base + 2), P(0, base + 1), P(0, base), P(1, base + 1)
    r.cmd(f"setblock {dst} minecraft:chest")
    if vtuple(mc) <= (1, 7, 10):  # no replaceitem on 1.7.10: place the chest with its NBT (short enough for RCON)
        items = ",".join(f"{{Slot:{i}b,id:1s,Count:64b,Damage:0s}}" for i in range(27))
        r.cmd(f"setblock {src} minecraft:chest 0 replace {{Items:[{items}]}}")
        check = f"{{Items:[{items}]}}"
    else:
        r.cmd(f"setblock {src} minecraft:chest")
        for i in range(27):
            r.cmd(f"replaceitem block {src} slot.container.{i} minecraft:stone 64")
        check = "{Items:[{Slot:26b}]}"
    assert "Successfully" in r.cmd(f"testforblock {src} minecraft:chest -1 {check}"), "source chest not filled"
    if vtuple(mc) > (1, 7, 10):
        # 1.8-1.12: counting is cheap, so measure while the hopper runs. On 1.12.2 hoppers stop ticking a few hundred
        # ticks after the server started, so keep the whole measurement short and right after startup.
        r.cmd(f"setblock {hop} minecraft:hopper 0")
        time.sleep(1)
        a_items, t0, w0 = lcount(r, dst, mc), game_time(r), time.time()
        time.sleep(7)
        b_items, t1, w1 = lcount(r, dst, mc), game_time(r), time.time()
        ticks = (t1 - t0) if t0 is not None and t1 is not None else int((w1 - w0) * 20)
        return a_items, b_items, ticks
    r.cmd(f"setblock {stop} minecraft:redstone_block")           # keep the hopper powered (off) while we prepare
    r.cmd(f"setblock {hop} minecraft:hopper 0")
    time.sleep(1)
    r.cmd(f"setblock {stop} minecraft:air")                     # start, run a while ...
    time.sleep(2)
    r.cmd(f"setblock {stop} minecraft:redstone_block")           # ... stop, read the baseline (exact counting is slow on 1.7.10)
    a_items = lcount(r, dst, mc)
    r.cmd(f"setblock {stop} minecraft:air")
    t0, w0 = game_time(r), time.time()
    time.sleep(20)
    r.cmd(f"setblock {stop} minecraft:redstone_block")
    t1, w1 = game_time(r), time.time()
    b_items = lcount(r, dst, mc, a_items)
    ticks = (t1 - t0) if t0 is not None and t1 is not None else int((w1 - w0) * 20)
    return a_items, b_items, ticks


def measure(srvdir, mc, with_mod, jar):
    mods = os.path.join(srvdir, "mods")
    shutil.rmtree(mods, ignore_errors=True)
    os.makedirs(mods)
    if with_mod:
        shutil.copy(jar, mods)
        for j in extra_mods(mc):
            shutil.copy(j, mods)
    shutil.rmtree(os.path.join(srvdir, "world"), ignore_errors=True)
    port, rport = random.randint(30000, 40000), random.randint(40001, 50000)
    open(os.path.join(srvdir, "eula.txt"), "w").write("eula=true\n")
    open(os.path.join(srvdir, "server.properties"), "w").write(
        f"online-mode=false\nserver-port={port}\nenable-rcon=true\nrcon.port={rport}\nrcon.password=e2e\n"
        "level-type=flat\nview-distance=3\nsimulation-distance=3\nspawn-protection=0\nmax-tick-time=-1\n"
        "sync-chunk-writes=false\n")
    if vtuple(mc) <= (1, 14, 3) and LOADER == "fabric":
        write_datapack(srvdir)
    if vtuple(mc) < (1, 14):  # random spawn + no `forceload` before 1.14
        bootstrap_spawn(srvdir, mc, rport)
    logf = os.path.join(srvdir, "e2e-%s.log" % ("mod" if with_mod else "control"))
    proc = subprocess.Popen(server_command(srvdir, mc), cwd=srvdir, stdout=open(logf, "w"),
                            stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    try:
        t0 = time.time()
        while True:
            if proc.poll() is not None:
                raise RuntimeError(f"server exited early; see {logf}")
            if time.time() - t0 > 600:
                raise RuntimeError(f"server start timeout; see {logf}")
            if re.search(r"Done \([\d.,]+s\)!", open(logf, errors="replace").read()):
                break
            time.sleep(2)
        time.sleep(1)
        r = Rcon(rport, "e2e")
        r.cmd("forceload add 0 0")
        time.sleep(1)
        if vtuple(mc) < (1, 13):  # legacy command set
            a_items, b_items, ticks = legacy_measure(r, mc)
            rate = (b_items - a_items) / ticks
            b_tick, a_tick = ticks, 0
        elif vtuple(mc) <= (1, 14, 3):  # RCON cannot see block entities here: use the datapack functions
            r.cmd("schedule function e2e:setup 1t")
            time.sleep(3)
            a_items, a_tick = fn_count(r), game_time(r)
            time.sleep(10)
            b_items, b_tick = fn_count(r), game_time(r)
            rate = (b_items - a_items) / (b_tick - a_tick)
        else:
            base = -60 if vtuple(mc) >= (1, 18) else 4  # first air layer above the flat world surface
            src, hop, dst = f"0 {base + 2} 0", f"0 {base + 1} 0", f"0 {base} 0"
            r.cmd(f"setblock {src} minecraft:chest")
            r.cmd(f"setblock {dst} minecraft:chest")
            for i in range(27):
                if vtuple(mc) >= (1, 17):
                    r.cmd(f"item replace block {src} container.{i} with minecraft:stone 64")
                else:
                    r.cmd(f"replaceitem block {src} container.{i} minecraft:stone 64")
            assert count_items(r, src) == 27 * 64, "source chest was not filled"
            r.cmd(f"setblock {hop} minecraft:hopper[facing=down]")
            time.sleep(2)
            a_items, a_tick = count_items(r, dst), game_time(r)
            time.sleep(10)
            b_items, b_tick = count_items(r, dst), game_time(r)
            rate = (b_items - a_items) / (b_tick - a_tick)
        log(f"{'MOD    ' if with_mod else 'CONTROL'}: {b_items - a_items} items / {b_tick - a_tick} ticks = {rate:.4f} items/tick")
        r.cmd("stop")
        try:
            proc.wait(timeout=20)
        except subprocess.TimeoutExpired:
            log("server did not stop in time after RCON stop; terminating (measurement already taken)")
            proc.terminate()
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                proc.kill()
    finally:
        if proc.poll() is None:
            proc.kill()
    text = open(logf, errors="replace").read()
    return rate, text


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", default=".")
    ap.add_argument("--cache", required=True, help="directory for installed servers / run data")
    ap.add_argument("--min-ratio", type=float, default=6.5)
    a = ap.parse_args()
    project = os.path.abspath(a.project)
    p = props(project)
    global LOADER
    if "loom_version" in p:
        LOADER = "fabric"
    if "neo_version" in p:
        LOADER = "neoforge"
    mc, fv = p["minecraft_version"], p.get("forge_version", LOADER)
    log(f"== Minecraft {mc} / {LOADER.capitalize()} {fv} ==")
    jar = build_jar(project, mc)
    srvdir = os.path.join(os.path.abspath(a.cache), f"{mc}-{fv}")
    install_server(mc, fv, srvdir)
    base, _ = measure(srvdir, mc, False, jar)
    fast, text = measure(srvdir, mc, True, jar)
    errs = re.findall(r"(?i)(mixin apply failed|Reference map .* could not be read|Mixin config .* is not available|InvalidInjectionException|MixinApplyError|Critical injection failure|Mixin transformation of .* failed)", text)
    ratio = fast / base
    log(f"ratio mod/control = {ratio:.2f}")
    ok = True
    if not 0.09 <= base <= 0.14:
        log(f"FAIL: control rate {base:.4f} is not ~1 item / 8 ticks"); ok = False
    if ratio < a.min_ratio:
        log(f"FAIL: ratio {ratio:.2f} < {a.min_ratio}"); ok = False
    if errs:
        log(f"FAIL: mixin errors in log: {errs[:3]}"); ok = False
    log(("PASS" if ok else "FAIL") + f": {mc}")
    json.dump({"mc": mc, "forge": fv, "control": base, "mod": fast, "ratio": ratio, "pass": ok},
              open(os.path.join(srvdir, "result.json"), "w"))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
