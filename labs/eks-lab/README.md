# AWS EKS hands-on lab ($0 path)

Needs: Terraform 1.7+, Docker, kind, kubectl. macOS, Linux or WSL2.

## Lab A - Terraform with mock AWS (no account)
    cd terraform
    terraform init
    terraform validate
    terraform test        # expected: 3 passed, 0 failed

## Lab B - Kubernetes on kind
    cd k8s
    kind create cluster --name lab --config kind.yaml
    kubectl apply -f app.yaml
    kubectl -n lab rollout status deploy/web
    kubectl -n lab port-forward svc/web 8080:80
    kubectl apply -f netpol.yaml     # Task 4
Clean up:  kind delete cluster --name lab

## Lab C - optional, real AWS (free resources only)
Use your own learning account. Keep enable_nat = false.
    cd terraform
    cp terraform.tfvars.example terraform.tfvars   # put your IP in it
    terraform plan -out=tfplan
    terraform show tfplan | grep -E "nat_gateway|aws_eip|aws_instance"   # must print nothing
    terraform apply tfplan
    terraform destroy

Try the challenges first, then look in solutions/.
