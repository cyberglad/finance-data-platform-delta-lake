resource "azurerm_databricks_workspace" "this" {
  name                = "dbw-finance-${var.env}"
  resource_group_name = var.resource_group_name
  location            = var.location
  sku                 = "premium"

  custom_parameters {
    no_public_ip             = true
    virtual_network_id       = var.vnet_id
    public_subnet_name       = var.public_subnet_name
    private_subnet_name      = var.private_subnet_name
    storage_account_name     = "dbwstorage${var.env}"
    storage_account_sku_name = "Standard_LRS"
  }

  tags = {
    environment = var.env
    project     = "finance-platform"
    team        = "data-engineering"
  }
}

output "workspace_url" {
  value = "https://${azurerm_databricks_workspace.this.workspace_url}"
}

output "workspace_id" {
  value = azurerm_databricks_workspace.this.workspace_id
}
