#!/usr/bin/env bash
# Deletes only what this lab created, in your current project
for app in web web-v2 custom s2i store; do
  oc delete deployment,service,route,buildconfig,imagestream "$app" --ignore-not-found
done
oc delete configmap web-page web-v2-page web-config --ignore-not-found
oc delete secret app-secret --ignore-not-found
oc delete pvc store-data --ignore-not-found
