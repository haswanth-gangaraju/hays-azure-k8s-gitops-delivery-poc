# Azure Kubernetes GitOps Delivery Pipeline POC

A proof-of-concept demonstrating enterprise-grade Azure DevOps + ArgoCD GitOps delivery pipeline with AKS Kubernetes cluster management, Helm chart templating, Azure Key Vault secrets integration, ACR container registry, and Kafka event streaming.

## What This Demonstrates

- **Azure DevOps IaC pipelines** — container build, ACR push, multi-stage release
- **ArgoCD GitOps** — declarative Kubernetes deployments with drift detection and self-healing
- **Kubernetes & Helm** — AKS cluster management with Helm chart releases and HPA
- **Azure Key Vault** — secrets management with managed identity access (no credentials in code)
- **ACR/ECR** — container image registry management and pull policies
- **Kafka on Kubernetes** — event streaming with producer/consumer services
- **RabbitMQ** — message queue deployment and consumer group management
- **Bash scripting** — automation tooling for operations tasks

## Repository Structure

```
hays-azure-k8s-gitops-delivery-poc/
├── .azure-pipelines/
│   └── azure-pipelines.yml         # Azure DevOps pipeline definition
├── argocd/
│   ├── app-of-apps.yaml            # ArgoCD App-of-Apps pattern
│   ├── applications/
│   │   ├── app-service.yaml        # Application ArgoCD Application
│   │   ├── kafka.yaml              # Kafka ArgoCD Application
│   │   └── rabbitmq.yaml           # RabbitMQ ArgoCD Application
│   └── install/
│       └── argocd-values.yaml      # ArgoCD Helm values
├── helm/
│   ├── app-service/
│   │   ├── Chart.yaml
│   │   ├── values.yaml
│   │   └── templates/
│   │       ├── deployment.yaml
│   │       ├── service.yaml
│   │       ├── hpa.yaml
│   │       └── external-secret.yaml  # Azure Key Vault external secret
│   ├── kafka/
│   │   ├── Chart.yaml
│   │   └── values.yaml
│   └── rabbitmq/
│       ├── Chart.yaml
│       └── values.yaml
├── app/
│   ├── Dockerfile
│   ├── app.py                      # Flask app with Kafka producer
│   ├── consumer.py                 # Kafka consumer service
│   └── requirements.txt
├── terraform/
│   ├── aks.tf                      # AKS cluster definition
│   ├── acr.tf                      # Azure Container Registry
│   ├── keyvault.tf                 # Azure Key Vault with RBAC
│   ├── networking.tf               # VNet and subnet config
│   └── variables.tf
├── scripts/
│   ├── bootstrap.sh                # Cluster bootstrap script
│   ├── rotate-secrets.sh           # Azure Key Vault secret rotation
│   └── health-check.sh             # Deployment health verification
├── tests/
│   └── test_pipeline.py            # Pipeline integration tests
├── requirements.txt
├── .gitignore
└── README.md
```

## Architecture

```
Azure DevOps Pipeline
        │
        ▼
  Build & Push to ACR
        │
        ▼
  Update Helm values.yaml (image tag)
        │
        ▼
  Git commit → ArgoCD detects drift
        │
        ▼
  ArgoCD syncs to AKS cluster
        │
   ┌────┴────┐
   ▼         ▼
App Pods   Kafka/RabbitMQ
   │
   ▼
Azure Key Vault (secrets via External Secrets Operator)
```

## Prerequisites

- Azure subscription with Contributor access
- Azure CLI >= 2.50
- Terraform >= 1.5.0
- kubectl >= 1.28
- Helm >= 3.12

## Quick Start

### 1. Provision Azure Infrastructure

```bash
cd terraform
terraform init
terraform plan -out=tfplan
terraform apply tfplan
```

### 2. Bootstrap ArgoCD on AKS

```bash
chmod +x scripts/bootstrap.sh
./scripts/bootstrap.sh
```

### 3. Deploy App-of-Apps

```bash
kubectl apply -f argocd/app-of-apps.yaml
```

ArgoCD will automatically deploy all applications defined in `argocd/applications/`.

### 4. Configure Azure DevOps Pipeline

Import `.azure-pipelines/azure-pipelines.yml` into your Azure DevOps project. Set the following pipeline variables:
- `ACR_NAME` — your Azure Container Registry name
- `AKS_CLUSTER` — AKS cluster name
- `RESOURCE_GROUP` — Azure resource group

## Key Features

### ArgoCD Self-Healing
ArgoCD is configured with `selfHeal: true` — any manual changes to the cluster are automatically reverted to match the git state.

### Azure Key Vault Integration
Application secrets are managed via the External Secrets Operator, pulling credentials from Azure Key Vault using managed identity — zero credentials in Kubernetes manifests or git.

### Kafka Event Streaming
The app service publishes events to a Kafka topic on every API request. A separate consumer service processes these events, demonstrating decoupled event-driven architecture.

### RabbitMQ Message Queues
Background job processing uses RabbitMQ with dead letter queues configured for failed message handling and automatic retry logic.

## Author

Haswanth Varma Gangaraju — [GitHub](https://github.com/haswanth-gangaraju)
