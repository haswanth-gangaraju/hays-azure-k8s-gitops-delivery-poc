/**
 * AKS Cluster with managed identity and system-assigned identity for Key Vault access.
 */

resource "azurerm_kubernetes_cluster" "main" {
  name                = var.cluster_name
  location            = var.location
  resource_group_name = var.resource_group_name
  dns_prefix          = var.cluster_name
  kubernetes_version  = var.kubernetes_version

  default_node_pool {
    name                = "system"
    node_count          = var.system_node_count
    vm_size             = var.vm_size
    vnet_subnet_id      = var.subnet_id
    enable_auto_scaling = true
    min_count           = 1
    max_count           = 5
  }

  identity {
    type = "SystemAssigned"
  }

  network_profile {
    network_plugin = "azure"
    network_policy = "azure"
    service_cidr   = "10.100.0.0/16"
    dns_service_ip = "10.100.0.10"
  }

  key_vault_secrets_provider {
    secret_rotation_enabled = true
  }

  tags = { environment = var.environment }
}

# Grant AKS managed identity access to ACR
resource "azurerm_role_assignment" "aks_acr" {
  scope                = var.acr_id
  role_definition_name = "AcrPull"
  principal_id         = azurerm_kubernetes_cluster.main.kubelet_identity[0].object_id
}

output "kube_config"  { value = azurerm_kubernetes_cluster.main.kube_config_raw; sensitive = true }
output "cluster_name" { value = azurerm_kubernetes_cluster.main.name }
