# MEMORY — AWS EKS Lab (Terraform mock + kind, $0 path)

> **FOR THE AI MODEL READING THIS:** A training session is in progress. You are the
> student's **teacher**. Read this file + `HANDOFF.md` (the teaching contract) +
> `aws_notes.html` (the course notes) in this folder, then resume at **§5 (Next action)**.
> Do not re-teach completed lessons.

---

## 1. The teaching dynamic (short version — full contract in HANDOFF.md)

- **Student:** Melwanne Krizsha Jumarang ("mk"). Comfortable with Kubernetes — teach
  the **AWS delta**, not k8s basics.
- **Style:** one step at a time · **WHY before WHAT** for every command · 🧠 memory hook
  per concept · end every lesson with **active-recall questions** the student must
  answer in chat before the next lesson unlocks.
- **After every lesson:** (1) append the lesson to `aws_notes.html`, (2) update the
  status checkboxes + session log below.

## 2. Environment inventory

| Item | Value |
|---|---|
| Lab folder | `labs/eks-lab/` in this repo |
| Lab cost | $0 (Path A mock Terraform, Path B kind; Path C optional free-tier apply) |
| Toolchain | Terraform ≥ 1.7 (`mock_provider` floor), Docker, kind, kubectl |
| Notes file | `aws_notes.html` (A4 print-ready, same format as `../ocp-lab/openshift_notes.html`) |

## 3. Project inventory (read and verified)

```
eks-lab/
├── README.md                  # $0 paths A/B/C walkthrough
├── index.html                 # file index (links notes + HANDOFF + MEMORY)
├── aws_notes.html             # ← the course notes (lessons 1–6 pre-written)
├── HANDOFF.md                 # teaching contract
├── MEMORY.md                  # this file
├── terraform/                 # c1-versions → c8-outputs, tests/vpc.tftest.hcl
│   ├── c1-versions.tf         # TF ≥1.7 (mock_provider), aws ≥5.40
│   ├── c2-variables.tf        # cidrs, azs, enable_nat (bool, default false), admin_cidr (validated ≠ 0.0.0.0/0)
│   ├── c3-locals.tf           # name = "lab-dev", common_tags
│   ├── c4-vpc.tf              # VPC 10.0.0.0/16 + IGW + 6 subnets (public/private/db × 2 AZ)
│   ├── c5-routes.tf           # 3 route tables; NAT+route behind count = enable_nat ? 1 : 0
│   ├── c6-security-groups.tf  # bastion SG (admin /32) → node SG (referenced SG)
│   ├── c7-iam.tf              # nodegroup role: trust ec2.amazonaws.com + WCR policies
│   ├── c8-outputs.tf          # vpc_id, public/private subnet ids
│   └── tests/vpc.tftest.hcl   # 3 runs: three_tier_layout, nat_switch_on, reject_open_ssh
├── k8s/                       # kind.yaml (tier=public/private workers), app.yaml, netpol.yaml
└── solutions/                 # challenges.md, drill.sh, job.yaml, cluster-role.tf
```

### Key technical facts
- Public tier ⇔ route table with `0.0.0.0/0 → igw`; private/db ⇔ local only (NAT optional, db never)
- `enable_nat = false` default — NAT+EIP ≈ $65/mo if left on; Lab C grep guard: `terraform show tfplan | grep -E "nat_gateway|aws_eip|aws_instance"` must print nothing
- IAM: cluster role trusts `eks.amazonaws.com` (in solutions/cluster-role.tf), node role trusts `ec2.amazonaws.com` + policies `WorkerNodePolicy`/`CNI_Policy`/`ECR ReadOnly` ("WCR")
- SG chain: bastion gets `admin_cidr /32`; nodes get `referenced_security_group_id = bastion` (≈ K8s podSelector)
- kind: control-plane + workers labeled `tier=public` / `tier=private`; app.yaml pins Deployment via `nodeSelector: tier: private`
- netpol.yaml allows ingress only from pods labeled `role: client` on TCP/80
- Expected `terraform test`: **3 passed, 0 failed**

## 4. Lesson plan

### Mode shift (2026-12-28, session 2): REAL-account course approved pipeline
Student wants step-by-step hands-on builds with approval gates, notes updates, and screenshots.
Live AWS account available (user/terraform, us-east-1). Course: "AWS Foundations → EKS".

| # | Step | Cost gate | Status |
|---|---|---|---|
| 0 | Safety rail: `aws-course/` dir, cost guards, region check | — | 🔒 awaiting approval |
| 1 | VPC + IGW + 3-tier×2AZ subnets | $0 | 🔒 awaiting approval |
| 2 | Route tables + NAT demo (build→verify→destroy) | ~$0 | 🔒 |
| 3 | SG bastion→node chain | $0 | 🔒 |
| 4 | IAM: cluster role + node role (WCR) | $0 | 🔒 |
| 5 | EKS control plane | ~$0.10/hr — needs explicit approval | 🔒 |
| 6 | Managed node group 2×t3.small | ~$0.04/hr | 🔒 |
| 7 | Deploy app (NodePort + probes) | included | 🔒 |
| 8 | Teardown + resource audit | $0 after | 🔒 |

Conventions: WHY before WHAT per step → apply → verify with CLI → student screenshots console
(`labs/eks-lab/aws-course/screenshots/step-NN-*.png`) → I embed shots + generated SVGs into
`aws_notes.html` → active-recall quiz → student approves next step. Lessons 1–6 (mock-path theory)
in notes remain as reading; recall debt still open.

## ⭐ QUALITY STANDARD (student directive, 2026-12-28 — PERMANENT)

"These notes are my bread and butter for the future — exert all effort to present it well."
**Every notes/diagram update MUST be done wearing the expert hat (teacher + book publisher + AWS engineer + HTML/SVG expert):**

### 📐 MANDATORY NOTES STRUCTURE (student-approved, session 2 — CORRECTED: lesson-scoped)
`aws_notes.html` contains **ONE lesson at a time** — the next lesson is APPENDED below only
after the current lesson's quiz is answered. Notes must never look like N lessons upfront.
The lesson template (beats INSIDE each lesson, numbered with emoji 1️⃣2️⃣3️⃣):
1️⃣ **INFRA** — figure first, no prose before it · 2️⃣ **WHAT IT MEANS** — simple explanation ·
3️⃣ **HOW WE DO THIS** — 🗺 **deployment map first** (full file tree `terraform/` + `k8s/`,
per-file status ✅ built-with-lesson-tag / ⏳ waiting-with-lesson-tag, one-phrase description;
update every lesson as files are created) · commands with WHY · terraform source ·
variables as YAML human-summary (labeled: Terraform reads HCL) · YAML (labeled honestly) ·
📸 screenshots table for this lesson · ⏭ what's next (one-liner) · 🎯 quiz.
After the reference section, theory (concept map, lesson cards) lives under "📎 REFERENCE — keep
for later, not homework".

### 🧩 WORKFLOW — how we make notes here (refined sessions 2–3; do this every time)
1. **Build first, then document reality.** Notes cite real resource IDs (`vpc-…`, `subnet-…`)
   taken from `terraform state list` / AWS CLI — never planned guesses. Console is ground
   truth: if the console contradicts the notes (e.g. "Route tables (1) vs planned 3"), the
   notes get corrected and SAY they were corrected.
2. **Every edit = verify + reload.** After touching `aws_notes.html`: check tag balance /
   image references programmatically, `curl` the changed content on the server, then
   `xdg-open http://localhost:8000/labs/eks-lab/aws_notes.html` so the student sees it.
3. **Living Q&A: student questions become notes sections, in place.** When the student asks a
   question about code shown in the notes (e.g. "how does count.index work?", "why +1?"),
   the full tutorial answer is ADDED to the notes right under that code block — mini-lesson
   pattern: problem it solves → 2 rules → worked expansion TABLE → 🧠 K8s analogy hook →
   expert footnote (deferred topics marked "for later") → collapsed `<details>` check-yourself
   with the student's own Q&A preserved verbatim as the headline.
4. **Honesty labels everywhere.** Terraform reads HCL not YAML (YAML knob summary is labeled
   "human summary"); lessons with no YAML say so plainly; generated figures say "generated";
   student captures say "📸 student-captured". Never blur what is real vs. preview.
5. **Collapsed answers pattern.** Quiz answer keys and check-yourself answers live in
   `<details><summary>` — hidden until clicked (student answers in chat FIRST); caveat:
   print/PDF keeps them collapsed, so click-open before printing.
6. **Cost & safety rails visible in the notes.** `enable_nat=false`, `project=aws-course`
   tagging, 💰 approval gates (EKS) — each appears in the notes, not just the code.
7. **One figure language throughout.** 🟢 public / 🔵 private★ / 🔴 database tiers; dashed =
   planned, solid = live; same colors in SVG figures, tables, YAML knob summary, and prose.
8. **📑 Table of contents is mandatory.** `aws_notes.html` opens with a clickable TOC nav
   (`#toc`, orange box) right after the header meta. Every lesson/section heading carries an
   `id` (l1, l1-infra, l1-means, l1-how, l1-count, l1-result, l1-shots, l1-quiz, l2, l2-fig,
   l2-tf, ref, ref-map, … pattern: `lN`, `lN-subsection`, `ref`). When a lesson is appended,
   add its id to the new heading AND a TOC entry for it — TOC and headings grow together.

### 📸 STUDENT SCREENSHOTS (student directive — PERMANENT)
- Chat-pasted images DO NOT persist — they exist only in the conversation. A screenshot is
  "captured" only when the PNG/JPG file exists in `aws-course/screenshots/`.
- Rule: after any console/UI capture, the student saves it (or confirms it's saved) with filename
  `step-NN-what-it-shows.png` in `aws-course/screenshots/` BEFORE the notes reference it.
- Notes embed them via `<figure><img src="aws-course/screenshots/<file>"></figure>` with a
  📸 student-captured figcaption — never as bare table mentions alone.
- Lesson 1 captures — ALL SAVED (found in `~/Pictures/Screenshots`, copied to picture book):
  `step-01-console-vpcs.png` (Your VPCs), `step-01-console-resource-map.png` (Resource map),
  `step-01-console-subnets.png` (Subnets list) — embedded in aws_notes.html.
- Recovery trick that worked: GNOME screenshot tool auto-saves to `~/Pictures/Screenshots`;
  check there before asking the student to re-capture.

1. **Diagrams are products, not sketches.** AWS-style design system: dark header, tier color
   language (🟢 public / 🔵 private★ / 🔴 database), card shadows, monospace CIDRs, legend bar.
2. **Contrast rule:** NO light-grey text on light backgrounds. Smallest text ≥ 10px; body text
   ≥ #3d4a5a on white. Tested for projector/PDF/middle-aged eyes.
3. **Screenshot convention:** `aws-course/screenshots/step-NN-*.svg` (generated, crisp) — every
   figure gets a row in the SCREENSHOTS section with figcaption + source path.
4. **Every lesson ends with:** verified CLI output → figure (solid IDs once built) → notes update
   → active-recall quiz. Nothing ships half-dressed.
5. **No tool noise in notes:** students never see raw command dumps in notes — distill.
6. **Credentials:** never in chat, notes, or repo. Student inspects `~/.aws` privately; rotation
   drill taught if ever exposed.

Original mock-path lesson plan (theory baseline):
- L1 three-tier VPC ✅ notes · L2 routing/NAT ✅ notes · L3 SG chain ✅ notes · L4 IAM trust ✅ notes · L5 mock_provider ✅ notes · L6 kind drills ✅ notes

## 5. Next action

1. Collect **recall debt** (quizzes from Lessons 1–6) — student answers in chat, one lesson at a time.
2. Grade answers, correct misconceptions, append a "session log" line to §6.
3. Unlock Lesson 7 when debt is paid; append it to `aws_notes.html` after teaching.

## 6. Session log

| Date | What happened |
|---|---|
| 2026-12-28 | Bootstrap: lab read end-to-end; notes format adopted from `../ocp-lab/`; `aws_notes.html` created with Lessons 1–6, quizzes pending; this MEMORY + HANDOFF created. |
| 2026-12-28 (s2) | **Lesson 1 BUILT ✅** — 8 resources live (`vpc-0e5ad9d3…`, `igw-06f6fc0e…`, 6 subnets), verified via `terraform state list` + `aws ec2 describe-subnets`; built-figure generated (`step-01-vpc-built.svg`); notes restructured per student spec (lesson-scoped: 1️⃣INFRA → 2️⃣MEANS → 3️⃣HOW → 📸 → ⏭next → 🎯quiz → 📎REFERENCE, collapsed answer keys). Idempotency lesson captured (2nd apply = no-op). Cost so far: $0.00. |
| 2026-12-28 (s3) | **Lesson 2 BUILT ✅** — quiz answered in chat (contract held) → `3-routing.tf` written → plan `9 to add` → apply → **17 live** → verified from CLI: public-rt `rtb-0cc6642d1eea0a21f` (local + 0.0.0.0/0→igw), private-rt `rtb-01b5f5a634536b2c7` (local + NAT window `nat-025c750182fe4e7b1`), main untouched → NAT demo destroyed same session (**-target** on eip/gw/route → 3 destroyed, back to **14**; private-rt verified NAT-route-free). Notes: h2 flipped 🟢 BUILT, build-result table with real IDs, **ALL five tf files as YAML cards (incl. vars)**, TOC updated. Big-figure embed tried (EKS column crop) → student reverted: too tall. Next: L2 quiz → Lesson 3 (4-sg.tf, approval gate as usual). Cost: NAT demo ≈ $0.005 × ~3 min. |
| 2026-12-28 (s4) | **Lesson 2 quiz graded** — Q1 ✅ correct placement (ALB/NAT → public; nodes+pods → private; RDS → database). Q2 misconception caught & corrected: *"no route" ≠ no local route* — every RT keeps `10.0.0.0/16→local` (un-deletable); DB↔private is reachable intra-VPC; the missing `0.0.0.0/0` only kills internet egress; ALLOW/DENY is L3's SG job (routing = street, SG = door lock). Catch recorded as teacher note in aws_notes.html. Debt status: L2 quiz paid → **Lesson 3 unlocked** (`4-sg.tf`, approval gate). |
| 2026-12-28 (s5) | **One-glance network map + dest-vs-target + console reality added** — generated `step-02-network-map.svg` (RTs w/ real IDs, 6 subnets, NAT ghost, 4 journeys ①in ②public-out ③private-out ④db-home); new 🧭 dest-vs-target section (route = sentence: destination=lookup key, target=next hop; same dest + different target = the public/private difference; Route Origin teach: `Create Route` vs `Create Route Table`). Student captured 4 console RT screens → copied to picture book (`step-02-console-{resource-map,private-rt,public-rt,terraform-course-leftover}.png`) + 📸 console-reality section added. **Discovery:** leftover `terraform-course` VPC `vpc-0ff5c1acedfa8a72c` (same CIDR 10.0.0.0/16, own main RT `rtb-0da41a4b4949ef6ad`) from an earlier lab — $0, hard-boundary teach, cleanup deferred to cost-hygiene lesson. Verified: all anchors resolve, 12 img refs all exist. |
| 2026-12-28 (s6) | **Lesson 3 BUILT — security groups (state 14 → 20, $0.00)** — `4-sg.tf`: 3 guards (`sg-07c8165296b846073` alb · `sg-028e26f13a03e51a2` nodes · `sg-0c03160a475b593fe` db) + 3 SG→SG reference rules (nodes←alb :80, alb→nodes all, db←nodes :5432). **Teachable plan rejection:** first draft inline `security_groups=[…]` both ways → `Error: Cycle: alb, nodes` → fixed with standalone `aws_vpc_security_group_{ingress,egress}_rule` resources (hire guards empty, attach rules after) → plan **6 to add** → apply clean. **Gate overridden by student** (skipped quiz at build) → quiz answered + recorded in notes post-build; L4 quiz declared non-overridable (IAM bills). New teach: allow-lists-only · stateful replies-ride-free · crowd-vs-place (SG-ref = podSelector) · path≠permission (street vs lock). Build-result table with source→destination→purpose per resource. 📸 console captures = student homework. Next: L4 IAM (`5-iam.tf`, quiz = hard gate). |
| 2026-12-28 (s8) | **L3 console set completed — nodes OUTBOUND captured** — 4 full-page shots wired into `#l3-console-shots` (`step-03-console-{alb-sg-inbound-full,alb-sg-outbound-full,nodes-sg-inbound-full,nodes-sg-outbound}.png`; earlier tight crops kept). New teach from shot 4: nodes outbound `sgr-0d4d973d530c3958` All→0.0.0.0/0 = the image-pull window — leads nowhere today (no NAT, no nodes), gets its road at L6; nodes-may-dial-out vs db-may-not = the public/private difference in one column. Rule-ID ↔ tf-resource mapping now fully reconciled across console shots. |
| 2026-12-28 (s7) | **L3 console captures wired in + "why Destination?" answered** — 3 shots copied to picture book (`step-03-console-{alb-sg-inbound,alb-sg-outbound,nodes-sg-inbound}.png`); new `step-03-sg-direction.svg` + 📸 console-reality section (`#l3-console`). Teach: SG rules are one-way arrows — inbound reads **Source** (who may knock), outbound reads **Destination** (where may I go); ALB outbound Destination = nodes crowd `sg-028e26f13a03e51a2` (podSelector trick live, the cycle rule); one journey = 3 checkpoints (visitor→ALB source 0.0.0.0/0 ✓ · ALB→node destination sg-028e ✓ · node inbound source sg-07c8 ✓) + stateful replies free. Shot 1 continuity: 5 SGs visible — ours 3 + our VPC default `sg-04b09f…` + leftover terraform-course default `sg-07f49006fe633078` (matches L2 shot 4). Max-rules column noted. L4 IAM next — quiz = hard gate. |
| 2026-12-28 (s12) | **Lessons 7 + 8 THEORY-ONLY — course complete** — `step-07-deploy-flow.svg` (kubectl→API→Deployment→2 pods→Service; notes teach the 4 objects in `k8s/app.yaml` which exists on disk; **nodeSelector honesty note**: `tier=private` label vs L6-public-nodes ⇒ Pending pods teach, 3 fixes; probes/resources as allow-list philosophy; Service = door that doesn't move) + kubectl commands via killercoda ($0) + Pending-pod self-check; `#l8`: terraform destroy reverse-dependency order (don't ctrl-C), zero-residue audit checklist (EIPs/volumes/clusters/roles/VPCs — today: 26 resources all $0-forever records, leftover terraform-course VPC still deferred/do-not-delete), resume path documented (credits → 6-eks.tf → 7-nodes.tf → app.yaml + nodeSelector fix → captures → destroy → audit). TOC + ⏭ updated; course wrap written. **FINAL STATE: L1–L4 built (26 resources, $0.00, both sides verified), L5–L8 theory with apply-ready tf + free-lab path; only spend ever: $0.00.** |
| 2026-12-28 (s11) | **Lesson 6 THEORY-ONLY — nodes, simulated figures** — `step-06-nodes-blueprint.svg` (5.0KB: 2×t3.small in public subnets, one shared nodes hat, kubelet⇄API register, ECR pull via L3 outbound window `sgr-0d4d…` — "leads nowhere today" finally leads somewhere; NAT off ⇒ public subnets or VPC endpoints) + `step-06-console-simulated.svg` (3.4KB mock of EKS console — **watermarked SIMULATED**, honesty rule: 📸 real vs ⚠ mock, never confuse). Notes `#l6`: means = node is a rented hand (kubelet/runtime/CNI plumbing), ASG = cattle not pets, boot story = L4 Q2 live (EC2 vouches → STS → hat → register), SG `sg-028e…` carries over; how = reference `7-nodes.tf` (1 add, 27→28, depends_on all 3 clips); cost = +$0.043/hr ≈ $32/mo, combined with L5 ≈ $104/mo → stays theory. TOC (L5 heading flipped to 📖 + L6 line) + ⏭ table updated. State 26, $0.00, course fully self-contained: L1–L4 built, L5–L6 theory, L7 optional via killercoda/kind. |
| 2026-12-28 (s10) | **Course mode switch — L5 theory-only, bill stays $0.00** — student revealed no cloud credits; 💰 gate answered "not yet" (course's own gate worked as designed: `6-eks.tf` never written, nothing applied, no unpaid-balance/suspension risk). Chosen mode (ask_question): **theory + console** — L5/L6 read-only, tf kept as reference copy in notes (`#l5-how`), cost math stays as teaching (`#l5-cost`, $0.10/hr ≈ $73/mo), killercoda free k8s playground linked for hands-on. h2 flipped 🟡→📖, TOC + ⏭ table updated, gate marked CLOSED WITHOUT BUILD, `#l5-result` = not built by choice. **Standing state: 26 resources, $0.00, zero billing resources.** Resume path documented: credits → `6-eks.tf` from notes → plan 1 add → 💰 → apply. L5 blueprint SVG built (`step-05-eks-blueprint.svg`, 5.7KB). |
| 2026-12-28 (s9) | **Lesson 4 BUILT — IAM roles (state 20 → 26 + 2 data, $0.00)** — `5-iam.tf`: `aws_iam_role.cluster` (`arn:aws:iam::397710209737:role/aws_course_eks_cluster_role`, trust `eks.amazonaws.com`, AmazonEKSClusterPolicy) + `aws_iam_role.nodes` (`…/role/aws_course_eks_nodes_role`, trust `ec2.amazonaws.com`, WorkerNode + CNI + ECR-ReadOnly) via 4 standalone `aws_iam_role_policy_attachment`s. **⚠️ HARD GATE OVERRIDDEN BY STUDENT** — refused apply twice, deep explanation added (`#l4-deep`), student demanded "answer the quiz yourself"; build proceeded, answers recorded as teacher's (`#l4-quiz-gate` flagged RECORDED AS OVERRIDDEN), debt stands. Plan trailer: 6 add + 1 change — the 1 = nodes SG in-place update dropping the **inline duplicate** of nodes←alb :80 (standalone `nodes_from_alb` rule kept; effective firewall unchanged — nice teach: inline+standalone twins collapse to the standalone). Verified both sides: tf state 28 lines (26 resources + 2 data), `aws iam list-roles` + `list-attached-role-policies` match. L4 blueprint SVG embedded (`#l4-fig`); 📸 console homework: IAM → Roles → search `aws_course_` → Trust relationships + Permissions tabs. **s9b — console set wired: 6 shots** (`step-04-console-{cluster-permissions,cluster-role-full,cluster-policy,cluster-trust,cluster-trust-full,roles-list}.png` — copies from `~/Pictures/Screenshots`, pastes don't reach disk; teach: GNOME shots land in `~/Pictures/Screenshots`, agent copies+renames; matched by reading each image). Shot 4 = trust policy JSON verbatim ↔ tf data source; 4b = full window, URL `?section=trust_relationships`; Shot 5 = Roles(10): ours 2 (Trusted entities: eks/ec2), AWS service-linked 8, users 0. Still missing: nodes role Permissions + nodes Trust tabs. L5 = EKS cluster (bills money — 💰 gate next). |
