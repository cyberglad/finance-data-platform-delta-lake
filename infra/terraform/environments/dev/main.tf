# Dev environment — Finance Data Platform

terraform {
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 3.90"
    }
    databricks = {
      source  = "databricks/databricks"
      version = "~> 1.36"
    }
  }
  backend "azurerm" {
    resource_group_name  = "rg-finance-platform-tfstate"
    storage_account_name = "tfstatefinancedev"
    container_name       = "tfstate"
    key                  = "dev.terraform.tfstate"
  }
}

provider "azurerm" {
  features {}
  subscription_id = var.subscription_id
}

provider "databricks" {
  host  = module.databricks.workspace_url
  token = var.databricks_token
}

module "networking" {
  source              = "../../modules/networking"
  env                 = "dev"
  location            = var.location
  resource_group_name = var.resource_group_name
}

module "storage" {
  source              = "../../modules/storage"
  env                 = "dev"
  location            = var.location
  resource_group_name = var.resource_group_name
  subnet_id           = module.networking.private_subnet_id
}

module "keyvault" {
  source              = "../../modules/keyvault"
  env                 = "dev"
  location            = var.location
  resource_group_name = var.resource_group_name
}

module "databricks" {
  source              = "../../modules/databricks"
  env                 = "dev"
  location            = var.location
  resource_group_name = var.resource_group_name
  storage_account_id  = module.storage.account_id
  vnet_id             = module.networking.vnet_id
  public_subnet_name  = module.networking.public_subnet_name
  private_subnet_name = module.networking.private_subnet_name
}
