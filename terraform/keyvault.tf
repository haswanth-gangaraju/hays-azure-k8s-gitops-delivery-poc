/**
 * Azure Key Vault with RBAC-based access for AKS managed identity.
 * All application secrets stored here — zero credentials in K8s manifests or git.
 */

data "azurerm_client_config" "current" {}

resource "azurerm_key_vault" "main" {
  name                       = "${var.cluster_name}-kv"
  location                   = var.location
  resource_group_name        = var.resource_group_name
  tenant_id                  = data.azurerm_client_config.current.tenant_id
  sku_name                   = "standard"
  enable_rbac_authorization  = true
  purge_protection_enabled   = false

  network_acls {
    default_action = "Allow"
    bypass         = "AzureServices"
  }

  tags = { environment = var.environment }
}

# Grant AKS managed identity read access to secrets
resource "azurerm_role_assignment" "aks_keyvault" {
  scope                = azurerm_key_vault.main.id
  role_definition_name = "Key Vault Secrets User"
  principal_id         = var.aks_managed_identity_principal_id
}

# Kafka bootstrap servers secret
resource "azurerm_key_vault_secret" "kafka_bootstrap" {
  name         = "kafka-bootstrap-servers"
  value        = var.kafka_bootstrap_servers
  key_vault_id = azurerm_key_vault.main.id
  depends_on   = [azurerm_role_assignment.aks_keyvault]
}

output "key_vault_name" { value = azurerm_key_vault.main.name }
output "key_vault_uri"  { value = azurerm_key_vault.main.vault_uri }
