resource "azurerm_storage_account" "this" {
  name                     = "stfinance${var.env}${random_string.suffix.result}"
  resource_group_name      = var.resource_group_name
  location                 = var.location
  account_tier             = "Standard"
  account_replication_type = "LRS"
  is_hns_enabled           = true  # ADLS Gen2

  blob_properties {
    delete_retention_policy { days = 7 }
  }

  tags = { environment = var.env }
}

resource "random_string" "suffix" {
  length  = 4
  special = false
  upper   = false
}

# Bronze / Silver / Gold containers
resource "azurerm_storage_container" "layers" {
  for_each             = toset(["bronze", "silver", "gold", "landing"])
  name                 = each.key
  storage_account_name = azurerm_storage_account.this.name
}

output "account_id"   { value = azurerm_storage_account.this.id }
output "account_name" { value = azurerm_storage_account.this.name }
