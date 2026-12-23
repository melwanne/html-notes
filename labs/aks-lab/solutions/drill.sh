#!/usr/bin/env bash
# Run one block at a time, after Lab B tasks 1-5.

# 1. Create a ConfigMap and load it into web
kubectl -n lab create configmap web-config --from-literal=APP_ENV=dev
kubectl -n lab set env deploy/web --from=configmap/web-config
kubectl -n lab rollout status deploy/web
kubectl -n lab exec deploy/web -- printenv APP_ENV

# 2. Break and fix the Service selector
kubectl -n lab patch svc web -p '{"spec":{"selector":{"app":"wrong"}}}'
kubectl -n lab get endpointslices
kubectl -n lab patch svc web -p '{"spec":{"selector":{"app":"web"}}}'

# 3. Let the deployer account scale deployments
kubectl -n lab patch role deploy-manager --type=json \
  -p='[{"op":"add","path":"/rules/-","value":{"apiGroups":["apps"],"resources":["deployments/scale"],"verbs":["get","update","patch"]}}]'
kubectl auth can-i patch deployments --subresource=scale -n lab --as=system:serviceaccount:lab:deployer
