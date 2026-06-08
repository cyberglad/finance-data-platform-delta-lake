variable "subscription_id"    { type = string }
variable "location"           { type = string; default = "westeurope" }
variable "resource_group_name"{ type = string; default = "rg-finance-platform-dev" }
variable "databricks_token"   { type = string; sensitive = true }
