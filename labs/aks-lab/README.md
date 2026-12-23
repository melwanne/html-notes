# Azure AKS hands-on lab ($0 path)

Needs: Terraform 1.7+, Docker (about 4 GB free RAM), kind, kubectl. macOS, Linux or WSL2.

## Lab A - Terraform with mock Azure (no account)
    cd terraform
    terraform init
    terraform validate
    terraform test        # expected: 2 passed, 0 failed

## Lab B - AKS-style node pools on kind
    cd k8s
    kind create cluster --name aks-lab --config kind.yaml
    kubectl taint nodes -l mode=system CriticalAddonsOnly=true:NoSchedule
    kubectl create namespace lab
    kubectl -n lab create secret generic mysql-secret --from-literal=MYSQL_ROOT_PASSWORD='ChangeMe-lab1'
    kubectl apply -f mysql.yaml -f web.yaml
    kubectl -n lab rollout status statefulset/mysql --timeout=300s
    kubectl apply -f netpol.yaml -f rbac.yaml
Clean up:  kind delete cluster --name aks-lab

## Lab C - optional, real Azure
    az login
    export ARM_SUBSCRIPTION_ID=$(az account show --query id -o tsv)
    cd terraform && terraform plan -out=tfplan && terraform apply tfplan
    terraform destroy

The PDF has the full tasks and checkpoints. Try them before opening solutions/.
