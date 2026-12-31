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

**Status: [x] done (oc 5.0.5 in WSL; oc 5.0.6 + kubectl v1.36.5 on cloud Linux VM)**

### Step 2 — Get Sandbox credentials and log in  **[DONE ✅ session 3]**
1. Go to https://developers.redhat.com/developer-sandbox → start free OpenShift Sandbox
2. Web console → username (top-right) → **Copy login command** → **Display Token**
3. Copy the one-line `oc login --token=... --server=...` and run it
```bash
oc login --token=<TOKEN> --server=<API_URL>
oc whoami            # → melwanne
oc project           # → melwanne-dev
```
Note: Sandbox tokens expire (~24h); old token in `creds.txt` returned `invalid or expired`. Never store live tokens in git.
Also discovered on login: `deployment/web` (2 pods) and Route `https://web-melwanne-dev.apps.rm3.7wse.p1.openshiftapps.com` were already deployed (~22m earlier).

**Status: [x] done — logged in as `melwanne` in `melwanne-dev` (session 3)**

### Step 3 — Deploy application version 1  **[DONE ✅ session 3 — verified live]**
```bash
oc apply -f manifests/web.yaml
oc status
oc get pods -l app=web -w          # wait for 2/2 Running, Ctrl+C to exit
oc get route web -o jsonpath='{.spec.host}'; echo
```
Verified live in `melwanne-dev`:
- `configmap/web-page` (`index.html`: `Hello from version 1`) mounted at `/var/www/html`
- `deployment/web` (`2/2` Ready, `RollingUpdate` `maxSurge: 1`, `maxUnavailable: 0`) → `replicaset/web-7b6ffbdd8d`
- `pod/web-7b6ffbdd8d-bd6cx` (`10.129.19.63`, `ip-10-0-11-107`, `us-east-1a`, SCC `restricted-v2`, UID `1012130000`)
- `pod/web-7b6ffbdd8d-zh8rx` (`10.130.0.144`, `ip-10-0-32-102`, `us-east-1b`, SCC `restricted-v2`, UID `1012130000`)
- `service/web` (`ClusterIP 172.30.139.171:8080/TCP`) + `endpoints/web`
- `route/web` (`edge/Redirect`, `roundrobin`) → `https://web-melwanne-dev.apps.rm3.7wse.p1.openshiftapps.com` (`200 OK` HTTPS, `302 Found` HTTP→HTTPS)

**Status: [x] done — Lesson 5 added to notes (infra diagram + live screenshot + live YAML)**

### Step 4 — Explore / exercise the v1 app  **[DONE ✅ session 3]**
```bash
# zero-downtime scaling
oc scale deployment/web --replicas=4
oc get pods -l app=web

# roundrobin load-balancing across pods via the Route
for i in $(seq 1 6); do curl -sk https://$(oc get route web -o jsonpath='{.spec.host}'); done

# live config change: edit the ConfigMap page and roll it out
oc patch configmap/web-page --type merge -p '{"data":{"index.html":"Hello after edit!"}}'
oc rollout restart deployment/web   # httpd caches / kubelet syncs asynchronously
```
Verified live: 4 pods across 4 nodes; HAProxy cookie hashes rotated; immediate curl pre-restart still returned `Hello from version 1`; `oc rollout restart` replaced pods 1-by-1 (`web-7b6ffbdd8d` → `web-7ddf5cb479`, `maxSurge: 1`, `maxUnavailable: 0`); post-restart curl returned `Hello after edit!`.

**Status: [x] done — Lesson 7 added to notes (session 3)**



---


### Step 5 — Deploy application version 2 (side-by-side)  **[DONE ✅ session 3]**
```bash
oc apply -f ocp-lab/manifests/web-v2.yaml
oc get pods -l app=web-v2
oc get svc web-v2
oc expose service web-v2
oc get route web-v2 -o jsonpath='{.spec.host}'; echo
```
Verified live: `web-v2` (1/1 Running, `10.128.2.108`), `svc/web-v2` (`172.30.107.77:8080`), `route/web-v2` (`http://web-v2-melwanne-dev.apps.rm3.7wse.p1.openshiftapps.com` → `Hello from version 2`, plain HTTP — no TLS termination unlike `route/web`'s `edge/Redirect`).

**Status: [x] done — Step 5 added to notes (session 3)**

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
| Session 3 | Cloud Linux VM (`oc 5.0.6` + `kubectl v1.36.5` installed, port 6443 reachable). Step 2 done (`melwanne` in `melwanne-dev`). Step 3 verified live (`web` 2/2 Running, SCC `restricted-v2`, Route `200 OK` / `302`). Created interactive infra diagram + YAML explorer (`melwanne_dev_infra.html` & embedded in notes). Computed Sandbox `ResourceQuota` (max 120 `web` pods, 119 with `maxSurge: 1`). Added Lesson 6 (visual infographic + line-by-line Route & SCC deep dive). Step 4 done (scaled to 4 pods, verified round-robin cookies, patched `web-page` ConfigMap, zero-downtime `oc rollout restart` → `Hello after edit!`). Added Lesson 7, Lesson 8 (Web Console UI book-style guide with 4 annotated screens), and Lesson 9 (OpenShift RBAC + Deployment + UI/CLI guide with visual diagram); regenerated `openshift_notes.pdf`. |

## Note Format Preference (user-requested)
For all future notes in `openshift_notes.html` (and regenerated `openshift_notes.pdf`), follow this exact visual-first format:
1. **Simple Analogy First** — Introduce the topic with a 1-sentence real-world analogy and core formula (e.g., `WHO + WHAT + WHERE = RoleBinding`).
2. **Embedded Visual Diagram** — Include a crisp, minimalist infographic generated via `generate_image` and embedded inline as a `data:image/jpeg;base64,...` URI (self-contained HTML).
3. **At-a-Glance Table** — Break down each piece (`Piece | Question it answers | Example in melwanne-dev`).
4. **Live Lab Connection** — Explain directly how it relates to our running objects (e.g., `deployment/web`, `melwanne-dev`, `melwanne`).
5. **OpenShift Extra (vs. Vanilla Kubernetes)** — Highlight CLI shortcuts, differences, and gotchas.
6. **Memory Hook** — End with a bold `.hook` callout box summarizing the concept in 1–2 punchy lines.
7. **Always regenerate PDF** — Run headless Chrome to keep `openshift_notes.pdf` in sync with `openshift_notes.html`.

## Step 6 — Completed & Verified Live (2026-12-29)
- `BuildConfig/web-custom` + `ImageStream/web-custom` created via `oc new-build --name=web-custom --binary --strategy=docker`.
- Built `ocp-lab/docker-build/` (`ubi9/httpd-24:latest` + `index.html`: `Built by a BuildConfig - build 1`) inside cluster (`build/web-custom-1`), pushed to internal registry `image-registry.openshift-image-registry.svc:5000/melwanne-dev/web-custom@sha256:269fe8e906c2234b37ce9405cd0bfe826d869d2a5f8c647e4792d132ad0b5603`.
- Deployed `deployment/web-custom` + `service/web-custom` (`172.30.22.245:8080,8443`) + `route/web-custom` (`http://web-custom-melwanne-dev.apps.rm3.7wse.p1.openshiftapps.com`).
- Verified `HTTP/1.1 200 OK`: `<h1>Built by a BuildConfig - build 1</h1>`.
- Added Step 6 visual walkthrough to `openshift_notes.html`, regenerated `openshift_notes.pdf`, and pushed to `melwanne/html-notes`.

## Note Format v2 (USER-APPROVED & LOCKED — 2026-12-29)
For ALL future topics in `openshift_notes.html` (and regenerated `openshift_notes.pdf`), use the **exact 3-part format per topic** built for a Kubernetes engineer — zero fluff, one-glance clarity:
1. **Part 1 — Infra Diagram (One Glance):** Crisp inline SVG showing the OpenShift delta over Kubernetes (`K8s -> OpenShift` badge in topic header).
2. **Part 2 — Commands & YAML:** Side-by-side `oc` commands and minimal live YAML (or concept map / output).
3. **Part 3 — OpenShift UI (`Core platform`):** Exact sidebar path (`Core platform › ...`), highlighted mini-sidebar mock, and clickable buttons corresponding to that topic.
- Previous full notes archived safely as `openshift_notes_archive.html`.
- Always regenerate `openshift_notes.pdf` via headless Chrome and push to `melwanne/html-notes`.

## Hard Workflow Rules (2026-12-29)
- **Never push to GitHub without explicit user approval.** Always draft and present a preview first.
- **Exact YAML + field-by-field explanation below:** Every YAML block must show exact live values from `melwanne-dev` with a concise table explaining each field directly underneath.

## Section 11 — OpenShift Pipeline (Tekton + BuildConfig + ImageStream) (2026-12-29)
- YAMLs saved under `/home/antigravity/ocp-lab/pipeline/`:
  - `01-imagestream-buildconfig.yaml` (`ImageStream/web-pipeline-app`, `BuildConfig/web-pipeline-app` inline Dockerfile)
  - `02-tasks.yaml` (`oc-run-build`, `oc-verify-imagestream`, `oc-deploy-imagestream` with `curl --retry 10`)
  - `03-pipeline.yaml` (`Pipeline/web-build-deploy-pipeline`)
  - `04-pipelinerun.yaml` (`PipelineRun` using `serviceAccountName: pipeline`)
- Verified live: `web-build-deploy-run-qsvwh` **`Succeeded`** (all 3 TaskRuns `True`, `build/web-pipeline-app-2` Complete in 21s).
- Route URL: `http://web-pipeline-app-melwanne-dev.apps.rm3.7wse.p1.openshiftapps.com` → `HTTP/1.1 200 OK`: `<h1>Built by OpenShift Pipeline + BuildConfig!</h1>`.
- Logged in local `openshift_notes.html` (Section 11) + regenerated `openshift_notes.pdf` (1.1 MB). **Not pushed yet** (waiting for user approval).

## Section 12 — Secrets & Storage (PVC + StorageClass) (2026-12-29)
- Created `/home/antigravity/ocp-lab/manifests/secret-pvc-demo.yaml` (`Secret/app-secret`, `PVC/app-data-pvc` 1Gi `gp3`, `Deployment/web-storage-demo`).
- Verified Sandbox StorageClasses: `gp3 (default)` (AWS EBS, RWO) and `efs-sc` (AWS EFS, RWX).
- Added Section 12 (SVG diagram, commands + YAML, UI paths + embedded base64 screenshot `openshift_ui_secrets_pvc`) to local `openshift_notes.html` (1.3M) and regenerated `openshift_notes.pdf` (2.2M). **Not pushed yet.**

## Sections 13, 14 & 15 — Cleanup, Networking & Observe (2026-12-29)
- **Section 13 (`Cleanup & oc logout`):** Teardown SVG, `cleanup.sh` + extra `oc delete` commands, embedded `Core platform` Delete/Logout UI screenshot.
- **Section 14 (`Networking`):** Services, Routes, Ingresses, `NetworkPolicy` (OVN-Kubernetes), internal DNS, `NetworkPolicy` YAML, embedded `Core platform › Networking` UI screenshot.
- **Section 15 (`Observe`):** Built-in Prometheus/Thanos/Alertmanager stack, `oc adm top pods` + PromQL query, `ServiceMonitor` YAML, embedded `Core platform › Observe` UI screenshot.
- Saved locally in `openshift_notes.html` (`3.2M`) + `openshift_notes.pdf` (`3.9M`). **Not pushed yet** (waiting for explicit user approval).

## Visual Preference (USER-LOCKED — 2026-12-30)
- **Always create an image!** When explaining concepts, diagrams, or user screenshots, always generate a clear, annotated visual image using `generate_image` — do not rely on text-only explanations.
