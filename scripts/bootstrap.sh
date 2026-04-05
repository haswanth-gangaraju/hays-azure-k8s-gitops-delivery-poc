#!/usr/bin/env bash
# Bootstrap ArgoCD on AKS cluster
set -euo pipefail

ARGOCD_VERSION="v2.9.0"
NAMESPACE="argocd"

echo "==> Bootstrapping ArgoCD ${ARGOCD_VERSION} on AKS"

# Create argocd namespace
kubectl create namespace ${NAMESPACE} --dry-run=client -o yaml | kubectl apply -f -

# Install ArgoCD
kubectl apply -n ${NAMESPACE} -f "https://raw.githubusercontent.com/argoproj/argo-cd/${ARGOCD_VERSION}/manifests/install.yaml"

# Wait for ArgoCD to be ready
echo "==> Waiting for ArgoCD pods to be ready..."
kubectl wait --for=condition=available --timeout=300s deployment/argocd-server -n ${NAMESPACE}

# Install External Secrets Operator (for Azure Key Vault integration)
echo "==> Installing External Secrets Operator..."
helm repo add external-secrets https://charts.external-secrets.io
helm upgrade --install external-secrets external-secrets/external-secrets \
  --namespace external-secrets \
  --create-namespace \
  --wait

# Get initial ArgoCD admin password
echo "==> ArgoCD admin password:"
kubectl -n ${NAMESPACE} get secret argocd-initial-admin-secret -o jsonpath="{.data.password}" | base64 -d
echo ""

echo "==> Bootstrap complete. Deploy app-of-apps with:"
echo "    kubectl apply -f argocd/app-of-apps.yaml"
