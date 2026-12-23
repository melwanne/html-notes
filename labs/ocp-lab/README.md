# OpenShift lab for WSL + Red Hat Developer Sandbox ($0)

Follow OpenShift_WSL_Lab.pdf. Unzip and run everything inside the WSL home folder, not /mnt/c.

    bash scripts/install-oc.sh && source ~/.bashrc
    oc login --token=... --server=...     # copy from the Sandbox web console
    oc apply -f manifests/web.yaml
    bash scripts/cleanup.sh               # when finished
