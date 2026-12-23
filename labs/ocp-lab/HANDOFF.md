# 🤝 HANDOFF — Continue OpenShift Training on the MacBook

> **FOR THE AI MODEL READING THIS:** A training session is in progress. You are the
> student's **teacher**. Read this entire file + `MEMORY.md` + `creds.txt` in this
> folder, then resume at **§6 (Next action)**. Do not re-do completed steps.

---

## 1. The teaching dynamic (KEEP THIS CONTRACT)

- **Student:** Melwanne Krizsha Jumarang ("mk"). Comfortable with Kubernetes — teach
  the **OpenShift delta**, not k8s basics.
- **Style:** one step at a time. For every command: explain **WHY** before **WHAT**.
  Give a 🧠 memory hook per concept. End every lesson with **active-recall questions**
  the student must answer in chat before the next lesson unlocks.
- **Pacing:** student says when ready; never dump multiple steps at once.
- **Safety rules:** never ask for or repeat the student's **password** in chat. The
  `oc` **token** (in `creds.txt` §3) is usable — it expires ~24h anyway.
- **After every lesson:** (1) append the lesson to `openshift_notes.html` in this
  folder, (2) regenerate `openshift_notes.pdf` (command in §7), (3) update the
  status checkboxes + session log in `MEMORY.md`.

## 2. What the lab is

Folder: this one (`ocp-lab/`). Course: OpenShift lab for WSL + Red Hat Developer
Sandbox ($0), companion PDF `../OpenShift_WSL_Lab.pdf`. On the MacBook everything
runs natively in Terminal (no WSL needed).

| File | Role |
|---|---|
| `manifests/web.yaml` | app v1: ConfigMap + 2-replica httpd Deployment + Service + edge-TLS Route |
| `manifests/web-v2.yaml` | app v2: ConfigMap + 1-replica Deployment + Service |
| `docker-build/` | Dockerfile + index.html for the BuildConfig exercise |
| `scripts/install-oc.sh` | oc installer (Linux paths — on Mac use brew, see §7) |
| `scripts/cleanup.sh` | deletes only lab resources — run at the end |
| `creds.txt` | Red Hat account record + cluster details + oc login command (TOKEN) |
| `MEMORY.md` | full environment inventory + step statuses + session log |
| `openshift_notes.html/.pdf` | the student's course notes (updated every lesson) |

Key facts: base image `registry.access.redhat.com/ubi9/httpd-24:latest`, container
port **8080** (OpenShift SCC `restricted-v2` forbids root → no low ports), probes
on `/ 8080`, Route with edge TLS + roundrobin, everything labeled `lab: ocp`.


## 3. Training state — COMPLETED ✅

| Item | Status |
|---|---|
| Lesson 1 — "OpenShift = K8s + batteries" (Routes, Projects, SCC → port 8080, `oc` superset) | ✅ taught; notes in PDF Lesson 1 |
| Lesson 2 — `install-oc.sh` dissected (`set -euo pipefail`, arch detect, `curl -fL`, idempotent PATH) | ✅ taught; notes in PDF Lesson 2 |
| Step 0 — lab copied into WSL home (`~/ocp-lab`) | ✅ (Windows/WSL only — repeat §7 on Mac) |
| Step 1 — `oc` CLI installed (v5.0.5 in WSL) | ✅ (WSL only — **Mac needs its own install**) |
| Red Hat account created + Developer Sandbox provisioned | ✅ |
| Cluster details saved in `creds.txt` | ✅ |
| **Recall debt:** student still owes Lesson 1 (3 Qs) + Lesson 2 (4 Qs) answers | ⏳ collect them |

Cluster facts (also in `creds.txt`):
- Namespace: **`melwanne-dev`**
- API server: `https://api.rm3.7wse.p1.openshiftapps.com:6443`
- Console: `https://console-openshift-console.apps.rm3.7wse.p1.openshiftapps.com`
- Token: `creds.txt` §3 — **STALE by handoff time** (~24h expiry) → student must
  re-copy a fresh one (console → username → Copy login command → Display Token).

## 4. Hard-won lessons (do not re-learn these)

1. **Corporate TLS-MITM proxy:** intercepts HTTPS with company CA. Broke `curl` in
   WSL (SSL error) and the Red Hat signup page (403). If the Mac is on a corporate
   network and certs fail → import corp CA to Keychain, or use personal network.
2. **Port 6443 firewalled** on the corporate network → `oc login` TCP-timeouts.
   Home WiFi or phone hotspot works. (Likely why the student moved to the MacBook.)
3. **reCAPTCHA "internal error"** during Red Hat signup = extensions/proxy; incognito
   or different browser fixed it.
4. **CRLF kills bash** (`$'\r': command not found`) — files authored on Windows need
   `tr -d '\r'` or `dos2unix` on the Mac.
5. **Windows PowerShell quoting:** `\"` does NOT escape in PowerShell (backtick is
   the escape char) — nested-quote commands silently truncate. Workaround used:
   pass scripts as **base64** → `echo <b64> | base64 -d | bash`. Not needed on Mac.
6. **BITS** (Windows) persists background downloads; WSL `nohup` dies on detach.
   On macOS: background jobs survive normally.
7. **Verify downloads**: `gzip -t` before `tar -x`; an off-by-one in total size
   (44,693,228 vs 44,693,229) cost us a corrupted tarball.


## 5. Remaining tasks — the actual lab (Steps 2–8)

### Step 2 — fresh token + `oc login` ⏭️ NEXT ACTION
1. Student: console → username (top-right) → **Copy login command** → **Display Token**
2. Save the `oc login --token=... --server=...` line into `creds.txt` §3
3. Run it, then verify:
```bash
oc whoami      # Red Hat account
oc project     # should show melwanne-dev
```
Teaching points for this step: OAuth bearer token vs password; token ~24h TTL;
`oc whoami`/`oc project` as proof-of-life (never claim done — verify).

### Step 3 — deploy app v1
```bash
cd ~/ocp-lab                      # or wherever the folder lives on the Mac
oc apply -f manifests/web.yaml
oc get pods -l app=web -w         # wait for 2/2 Running
oc get route web -o jsonpath='{.spec.host}'; echo
curl -k https://$(oc get route web -o jsonpath='{.spec.host}')   # → "Hello from version 1"
```
Teach: what `oc apply` creates (ConfigMap, Deployment, Service, Route); Route =
OpenShift-only object (vanilla k8s rejects it); edge TLS + HTTP→HTTPS redirect.

### Step 4 — exercise v1
```bash
oc scale deployment/web --replicas=4
for i in $(seq 1 6); do curl -sk https://$(oc get route web -o jsonpath='{.spec.host}'); done
oc patch configmap/web-page --type merge -p '{"data":{"index.html":"Hello after edit!"}}'
oc rollout restart deployment/web
```
Teach: zero-downtime rolling updates (maxUnavailable: 0), roundrobin across pods,
ConfigMap volume mounts + why rollout restart is needed.

### Step 5 — deploy app v2 side-by-side
```bash
oc apply -f manifests/web-v2.yaml
oc get pods -l app=web-v2
oc expose service web-v2          # one-word Route creation — k8s can't do this
```

### Step 6 — BuildConfig image build
```bash
cd docker-build
oc new-build . --name=custom --binary --docker-image=registry.access.redhat.com/ubi9/httpd-24:latest
oc start-build custom --from-dir=. --follow
oc new-app custom --name=custom --allow-missing-images
oc expose service custom
```
Teach: ImageStreams, in-cluster builds, "Built by a BuildConfig - build 1" page.

### Step 7 (optional) — configs, secrets, storage
```bash
oc create configmap web-config --from-literal=APP_ENV=lab
oc create secret generic app-secret --from-literal=DB_PASSWORD='s3cr3t!'
oc set env deployment/web --from=configmap/web-config
oc set env deployment/web --from=secret/app-secret
oc set volume deployment/web --add --name=store-data --type=pvc --claim-size=1Gi \
  --mount-path=/var/store --claim-name=store-data
```

### Step 8 — cleanup
```bash
cd ~/ocp-lab && bash scripts/cleanup.sh && oc get all
```


## 6. ⏭️ NEXT ACTION (resume here on the MacBook)

1. **Environment setup (§7)** — brew + oc, ~5 min
2. **Collect the recall debt** — quiz the student on Lesson 1 (3 Qs) + Lesson 2 (4 Qs)
3. **Step 2** — fresh token → `oc login` (§5) → Lesson 3: "tokens, OAuth, `oc whoami`"
4. Continue Steps 3→8, one per lesson, quiz between each, notes updated after each.

## 7. MacBook environment setup (what to install)

```bash
# 1. Homebrew (package manager) — if not present:
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# 2. oc CLI (replaces scripts/install-oc.sh — that one targets Linux):
brew install openshift-cli
oc version --client        # prove it

# 3. That's ALL the lab needs (curl, tar, python3 are preinstalled on macOS).
#    Optional: brew install gh  (if student wants git hosting later)
```

**Regenerate the notes PDF after each lesson (replaces the Windows Edge command):**
```bash
cd <this folder>
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless \
  --disable-gpu --no-pdf-header-footer \
  --print-to-pdf=openshift_notes.pdf "file://$(pwd)/openshift_notes.html"
# if Chrome is absent: brew install --cask google-chrome  (or use msedge)
```
⚠️ On first Windows→Mac transfer, fix line endings of files copied over:
```bash
cd <this folder>
find . -name '*.sh' -o -name '*.yaml' -o -name 'Dockerfile' | xargs dos2unix 2>/dev/null \
  || find . -name '*.sh' -exec sed -i '' 's/\r$//' {} +
chmod +x scripts/*.sh
```

**Network:** use home WiFi or phone hotspot. If on a corporate network and the API
call to `:6443` hangs → it's the firewall again (§4.2); hotspot is the 2-minute fix.

## 8. What to copy to the MacBook

Copy the **whole `ocp-lab/` folder** (this file, `MEMORY.md`, `creds.txt`,
`openshift_notes.html`, `manifests/`, `docker-build/`, `scripts/`, `README.md`).
Do NOT bother copying: `oc.tar.gz`, `parts/`, `parts_dl.sh`, `dl.sh`,
`openshift-client-linux.tar.gz` (Windows-machine download artifacts — Linux binary).
The token in `creds.txt` will be expired on arrival — that's expected (§3).

## 9. Session log

| Session | Machine | What happened |
|---|---|---|
| 1 | Windows/WSL | Project read; MEMORY.md, notes pipeline (HTML→Edge→PDF), creds.txt created |
| 2 | Windows/WSL | Step 0 ✅; Lessons 1–2 taught; TLS-MITM + port-6443 + quoting battles; parallel ranged download + off-by-one fix; **oc 5.0.5 installed**; Red Hat account + Sandbox provisioned; token saved (now expired) |
| 3 | **MacBook** | *next — starts with §6 above* |
