# MEMORY — OpenShift Lab Documentation (WSL + Red Hat Developer Sandbox)

> ⚠️ **TRAINING MOVED TO THE MACBOOK.** The complete continuation package — teaching
> contract, Mac setup commands, remaining steps, all lessons learned — is in
> **`HANDOFF.md`** in this folder. The next AI must read `HANDOFF.md` first, then this file.

> This file is a living memory/documentation of everything done and everything that
> will be done for this lab. Update it as steps are completed.
>
> Companion guide: `../OpenShift_WSL_Lab.pdf`
> Working directory for all commands: `~/ocp-lab` **inside WSL Ubuntu** (NOT `/mnt/c/...`)

---

## 1. Environment (discovered)

| Item | Value |
|---|---|
| Host OS | Windows (win32) |
| WSL distro | Ubuntu 24.04.1 LTS |
| WSL version | WSL 2 (kernel 6.6.87.2-microsoft-standard-WSL2) |
| WSL default user | root |
| WSL state | Stopped by default — starts on demand when a command runs |
| Windows project path | `C:\Users\mk.jumarang\Desktop\BYE\PDF\Training\OPENSHIFT\ocp-lab` |
| WSL mount of same path | `/mnt/c/Users/mk.jumarang/Desktop/BYE/PDF/Training/OPENSHIFT/ocp-lab` |
| Target platform | Red Hat OpenShift Developer Sandbox (free, $0) |
| Lab cost | $0 |

**Rule from README:** unzip and run everything inside the WSL home folder (`~/ocp-lab`),
not from `/mnt/c` — shell scripts with LF endings and `oc` behave poorly across the
Windows mount.

---

## 2. Project inventory (read and verified)

```
ocp-lab/
├── .gitattributes            # forces LF endings for .sh/.yaml/Dockerfile
├── README.md                 # quickstart (login → apply → cleanup)
├── docker-build/
│   ├── Dockerfile            # FROM registry.access.redhat.com/ubi9/httpd-24:latest
│   │                         # COPY index.html /var/www/html/index.html
│   └── index.html            # "Built by a BuildConfig - build 1"
├── manifests/
│   ├── web.yaml              # app v1: ConfigMap + 2-replica Deployment + Service + Route
│   └── web-v2.yaml           # app v2: ConfigMap + 1-replica Deployment + Service
└── scripts/
    ├── install-oc.sh         # installs oc/kubectl into ~/.local/bin (no sudo)
    └── cleanup.sh            # deletes only lab-created resources
```

### Key technical facts
- Base image everywhere: `registry.access.redhat.com/ubi9/httpd-24:latest` (httpd 2.4 on UBI9)
- Container port: **8080** (httpd-24 image runs unprivileged on 8080 by default)
- Probes: readiness `httpGet / 8080`; liveness `httpGet / 8080` (initialDelay 5s)
- Resources: requests `cpu 20m / memory 64Mi`, limits `cpu 200m / memory 256Mi`
- Strategy: `RollingUpdate` (maxSurge 1, maxUnavailable 0) → zero-downtime rollout
- App v1 serves "Hello from version 1" from ConfigMap `web-page` mounted at `/var/www/html`
- App v2 serves "Hello from version 2" from ConfigMap `web-v2-page` mounted at `/var/www/html`
- Route (`route.openshift.io/v1`): edge TLS, `insecureEdgeTerminationPolicy: Redirect`
  (HTTP→HTTPS), `haproxy.router.openshift.io/balance: roundrobin`
- Labels: everything tagged `lab: ocp` so cleanup can target it precisely

---

## 3. What WILL be done — full step-by-step plan with commands

### Step 0 — Copy the lab into the WSL home
```bash
# inside WSL Ubuntu
cp -r /mnt/c/Users/mk.jumarang/Desktop/BYE/PDF/Training/OPENSHIFT/ocp-lab ~/ocp-lab
cd ~/ocp-lab
chmod +x scripts/*.sh
```
Why: Linux file modes/line-endings are unreliable on `/mnt/c`; `oc` and bash work
cleanly in the native ext4 filesystem.
> **DONE ✅ (session 1):** `~/ocp-lab` exists in WSL; scripts show `-rwxr-xr-x`.

### Step 1 — Install the `oc` CLI  **[DONE ✅ session 2 — oc 5.0.5]**
```bash
bash scripts/install-oc.sh        # FAILED here: corporate TLS-MITM proxy (see §4)
# workaround used: BITS download → stalled → 6-way parallel ranged download in WSL
# → 1-byte off-by-one (total 44693228 vs real 44693229) → fixed with curl -r 44693228-44693228
source ~/.bashrc
oc version --client               # → Client Version: 5.0.5 ✅
```
What `install-oc.sh` does:
1. Detects CPU arch (`x86_64` → `openshift-client-linux.tar.gz`, `aarch64` → arm64 build)
2. Downloads from `https://mirror.openshift.com/pub/openshift-v4/clients/ocp/stable/`
3. Extracts `oc` and `kubectl` into `~/.local/bin` (no sudo required)
4. Adds `~/.local/bin` to PATH in `~/.bashrc` if missing
5. Prints the client version to confirm success

**Status: [ ] not done**

### Step 2 — Get Sandbox credentials and log in
1. Go to https://developers.redhat.com/developer-sandbox → start free OpenShift Sandbox
2. Web console → username (top-right) → **Copy login command** → **Display Token**
3. Copy the one-line `oc login --token=... --server=...` and run it in WSL
```bash
oc login --token=<TOKEN> --server=<API_URL>
oc whoami            # should print your Red Hat account
oc project           # shows your assigned namespace/project
```
Note: Sandbox tokens expire (~24h); Sandbox gives you one namespace.

**Status: [ ] not done — needs user-provided token**

### Step 3 — Deploy application version 1
```bash
oc apply -f manifests/web.yaml
oc status
oc get pods -l app=web -w          # wait for 2/2 Running, Ctrl+C to exit
oc get route web -o jsonpath='{.spec.host}'; echo
```
Creates 4 objects in one command:
- ConfigMap `web-page` (the HTML)
- Deployment `web` (2 replicas of httpd)
- Service `web` (8080→8080)
- Route `web` (public HTTPS URL, edge TLS, roundrobin)

Open the printed route URL in a browser → **"Hello from version 1"**.

**Status: [ ] not done**

### Step 4 — Explore / exercise the v1 app
```bash
# zero-downtime scaling
oc scale deployment/web --replicas=4
oc get pods -l app=web

# roundrobin load-balancing across pods via the Route
for i in $(seq 1 6); do curl -sk https://$(oc get route web -o jsonpath='{.spec.host}'); done

# live config change: edit the ConfigMap page and roll it out
oc patch configmap/web-page --type merge -p '{"data":{"index.html":"Hello after edit!"}}'
oc rollout restart deployment/web   # httpd caches the docroot content
```
Concepts: Routes (OpenShift-specific), Services, rolling updates with
`maxUnavailable: 0`, ConfigMap volume mounts, HTTP→HTTPS redirect.

**Status: [ ] not done**



---


### Step 5 — Deploy application version 2 (side-by-side)
```bash
oc apply -f manifests/web-v2.yaml
oc get pods -l app=web-v2
oc get svc web-v2
# expose it the quick way (OpenShift creates a Route for you):
oc expose service web-v2
oc get route web-v2 -o jsonpath='{.spec.host}'; echo
```
Browser → "Hello from version 2". Both v1 and v2 run simultaneously for comparison.

**Status: [ ] not done**

### Step 6 — Build an image with a BuildConfig
```bash
cd ~/ocp-lab/docker-build
oc new-build . --name=custom --binary \
  --docker-image=registry.access.redhat.com/ubi9/httpd-24:latest
oc start-build custom --from-dir=. --follow
oc logs build/custom-1 -f
oc get is                       # list ImageStreams
oc new-app custom --name=custom --allow-missing-images
oc expose service custom
oc get route custom -o jsonpath='{.spec.host}'; echo
```
Browser → **"Built by a BuildConfig - build 1"**.
Concepts: ImageStreams, S2I / Docker builds, `oc start-build --from-dir`.

**Status: [ ] not done**

### Step 7 (optional) — Configs, secrets, storage
```bash
oc create configmap web-config --from-literal=APP_ENV=lab
oc create secret generic app-secret --from-literal=DB_PASSWORD='s3cr3t!'
oc set env deployment/web --from=configmap/web-config
oc set env deployment/web --from=secret/app-secret
oc set volume deployment/web --add --name=store-data --type=pvc \
  --claim-size=1Gi --mount-path=/var/store --claim-name=store-data
```
Concepts: injecting config/secrets as env vars, PersistentVolumeClaims.

**Status: [ ] not done — optional**

### Step 8 — Cleanup (deletes ONLY lab resources)
```bash
cd ~/ocp-lab
bash scripts/cleanup.sh
oc get all    # confirm the namespace is clean
```
`cleanup.sh` deletes, per app (`web web-v2 custom s2i store`):
`deployment, service, route, buildconfig, imagestream` — plus
configmaps `web-page web-v2-page web-config`, secret `app-secret`, pvc `store-data`.
All with `--ignore-not-found`, so it is safe to re-run.

**Status: [ ] not done**

---

## 4. Troubleshooting notes

| Symptom | Fix |
|---|---|
| `curl` SSL cert error (`unable to get local issuer certificate`) | Corporate TLS-MITM proxy: Windows trusts the corp CA, WSL doesn't. Download on Windows side (Invoke-WebRequest/BITS — uses Windows trust store) then copy into WSL, or import corp CA into WSL. `curl -k` = skip verification (last resort). |
| `Start-Job` / `nohup` in WSL dies after command ends | WSL kills background processes when the client session detaches. On Windows use BITS (`bitsadmin`) — jobs persist in the BITS service. |
| `oc: command not found` after install | `source ~/.bashrc` or `export PATH="$HOME/.local/bin:$PATH"` |
| `oc login` 401/expired | Sandbox tokens expire ~daily — re-copy login command from console |
| Pods `ImagePullBackOff` | Verify exact `ubi9/httpd-24` tag / registry reachability |
| Route shows old content after ConfigMap patch | `oc rollout restart deployment/web` |
| Scripts fail with `\r` errors | Run from `~/ocp-lab` (native WSL fs); `.gitattributes` keeps LF endings |
| `curl` certificate warning | Sandbox uses wildcard cert; use `curl -sk` in scripts |

---

## 5. Session log

| When | What |
|---|---|
| Session 1 | Read entire `ocp-lab` project (8 files). Verified WSL Ubuntu 24.04.1 / WSL2 reachable from Windows. Created MEMORY.md documenting environment, inventory, and the full action plan. Created notes pipeline (openshift_notes.html → Edge headless → PDF; PDF auto-encrypted by corporate NASCA DRM agent) and creds.txt template. |
| Session 2 | Step 0 done (lab copied to ~/ocp-lab). Lessons 1–2 taught (mental model, SCC/8080, install-oc.sh dissection). Corporate TLS-MITM blocked curl → BITS → stalled → 6-way parallel ranged download → off-by-one byte fix → **oc 5.0.5 installed**. Student created Red Hat account; reCAPTCHA defeated via incognito; Sandbox provisioned (**namespace melwanne-dev**, cluster rm3.7wse.p1.openshiftapps.com); token saved to creds.txt. `oc login` blocked by corporate firewall on port 6443 → **decision: move training to student's MacBook**. Created HANDOFF.md continuation package. |
| Session 3 | → on MacBook. Next AI: read HANDOFF.md §6 and resume as teacher. |
