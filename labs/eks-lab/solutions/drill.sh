#!/usr/bin/env bash
# CKAD drill answers. Run one block at a time after k8s/app.yaml and netpol.yaml.

# 1. Secret as env var
kubectl -n lab create secret generic api-key --from-literal=API_KEY=demo123
kubectl -n lab set env deploy/web --from=secret/api-key
kubectl -n lab rollout status deploy/web
kubectl -n lab exec deploy/web -- printenv API_KEY

# 2. Change the page
kubectl -n lab patch configmap web-page -p '{"data":{"index.html":"<h1>Updated</h1>\n"}}'
kubectl -n lab rollout restart deploy/web
kubectl -n lab rollout status deploy/web

# 3. Break and fix the Service
kubectl -n lab patch svc web -p '{"spec":{"selector":{"app":"wrong"}}}'
kubectl -n lab get endpointslices
kubectl -n lab patch svc web -p '{"spec":{"selector":{"app":"web"}}}'

# 4. Job (its pod needs role=client to pass the NetworkPolicy)
kubectl apply -f "$(dirname "$0")/job.yaml"
kubectl -n lab wait --for=condition=complete job/web-check --timeout=60s
kubectl -n lab logs job/web-check
