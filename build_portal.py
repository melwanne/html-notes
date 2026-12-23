#!/usr/bin/env python3
"""Build the full-deck library page (library.html) from decks/ + sources/. The curated topic home is index.html."""
import html, json, os, re

ROOT = os.path.dirname(os.path.abspath(__file__))
GROUPS = [
 ("Kubernetes Foundations", "Architecture, install, controllers and the object model.", '#8b9bff',
  ["kubernetes-administration", "kubernetes-install", "kubernetes-controller",
   "kubernetes-application-deployment", "working-with-kubernetes-cluster"]),
 ("Kubernetes Workloads & Objects", "Pods, configuration, labels and the security baseline.", '#4fd1a5',
  ["running-and-managing-pods", "kubernetes-config-maps",
   "kubernetes-labels-annotations-namespaces", "kubernetes-security"]),
 ("Kubernetes Platform & Ops", "Networking, storage, the API itself and the ops runbook.", '#f6a65c',
  ["kubernetes-networking", "kubernetes-storage-and-scheduling",
   "managing-kubernetes-api-server-and-pods", "kubectl-cheat-sheet", "tasks-kubernetes-deployment"]),
 ("Terraform / IaC", "State, modules, workflows and AWS delivery.", '#c084fc',
  ["terraform", "terraform-notes", "terraform-on-aws", "terraform-on-aws-eks-v5"]),
 ("Monitoring & Quality", "Grafana/Prometheus pipelines and SonarQube gates.", '#f472b6',
  ["grafana", "grafana-queries-prometheus-setup", "sonarqube"]),
 ("Automation & CI/CD", "Ansible automation, Azure DevOps delivery and Git branching.", '#38bdf8',
  ["ansible", "ansible-in-pod", "azure-devops-containers", "azure-devops-kubernetes", "branching-strategies"]),
 ("Cloud Kubernetes — AKS · EKS · OpenShift", "The multi-cloud notes: VNet/VPC networking, AKS and EKS with Terraform, and the OpenShift delta.", '#34d399',
  ["azure-aks", "aws-eks-vpc", "openshift", "openshift-guides"]),
 ("Tools & Cheat Sheets", "Docker commands, platform runbooks, Elasticsearch and SQL.", '#facc15',
  ["docker-commands", "cheatsheet-2024", "cheatsheet-2025", "elastic-search-efk-kibana", "db-sql"]),
]
SLUG_NOTE = {
 'kubernetes-labels-annotations-namespaces': 'KUBERNETES Labels,Annotations, and Namespaces.pdf',
 'grafana-queries-prometheus-setup': 'GRAFANA QUERIESPROM SETUPMOSAIC INTEG.pdf',
 'tasks-kubernetes-deployment': 'Tasks - Kubernetes Deployment_eec4ffdd346148a399b01fe1419e058c-101126-1849-1596.pdf',
 'managing-kubernetes-api-server-and-pods': 'MANAGING KUBERNETS API SERVER AND PODS.pdf',
 'ansible-in-pod': 'ANSIBL_PODE.pdf',
 'branching-strategies': 'branchingstrat.pdf',
 'elastic-search-efk-kibana': 'ELASTIC SEARCHEFKKIBANA.pdf',
 'terraform-on-aws-eks-v5': 'eks-v5.pdf',
 'azure-aks': 'azure-aks.pdf',
 'aws-eks-vpc': 'aws-eks-vpc.pdf',
 'openshift': 'openshift.pdf',
 'openshift-guides': 'openshift-guides.pdf',
}

def pages_of(path):
    return open(path, encoding='utf-8').read().count('<section class="page"')

def card(slug, note, pages, color):
    n = note or {}
    bits = [f'<a class="card" style="--g:{color}" href="decks/{slug}.html" id="card-{slug}">']
    bits.append(f'<div class="cardtop"><span class="pages">{pages} pages</span></div>')
    bits.append(f'<h3>{html.escape(n.get("title", slug))}</h3>')
    if n.get('explanation'):
        bits.append(f'<p class="desc">{html.escape(n["explanation"])}</p>')
    if n.get('questions'):
        q = n['questions'][0]
        bits.append('<details class="peek"><summary>Self-test: '
                    + html.escape(q['q'][:72]) + '</summary><p>'
                    + html.escape(q.get('a', '')) + '</p></details>')
    bits.append('<span class="open">Open deck <span class="arr">\u2192</span></span></a>')
    return ''.join(bits)

def main():
    notes = json.load(open(os.path.join(ROOT, 'sources', 'training_explanations.json')))['parts']
    sections, total, total_pages = [], 0, 0
    for gname, gdesc, color, slugs in GROUPS:
        cards, pages = [], 0
        for slug in slugs:
            p = os.path.join(ROOT, 'decks', slug + '.html')
            if not os.path.exists(p):
                print('MISSING deck:', slug); continue
            pg = pages_of(p); pages += pg; total += 1; total_pages += pg
            key = SLUG_NOTE.get(slug)
            note = notes.get(key) if key else next((v for k, v in notes.items()
                         if re.sub(r'[^a-z0-9]+', '-', re.sub(r'\.pdf$', '', k).lower()).strip('-') == slug), None)
            if note is None: print('NO NOTES for', slug)
            cards.append(card(slug, note, pg, color))
        sections.append(f'<section class="group" id="g{total}">'
                        f'<div class="ghead"><span class="dot" style="background:{color}"></span>'
                        f'<h2>{html.escape(gname)}</h2>'
                        f'<span class="gcount">{len(cards)} decks \u00b7 {pages} pages</span></div>'
                        f'<p class="gdesc">{gdesc}</p><div class="grid">{"".join(cards)}</div></section>')
    tpl = open(os.path.join(ROOT, 'library_template.html'), encoding='utf-8').read()
    out = (tpl.replace('<!--GROUPS-->', ''.join(sections))
              .replace('<!--COUNT-->', str(total))
              .replace('<!--TOTALPAGES-->', str(total_pages)))
    open(os.path.join(ROOT, 'library.html'), 'w', encoding='utf-8').write(out)
    print(f'library.html: {total} decks, {total_pages} pages')

if __name__ == '__main__':
    main()
