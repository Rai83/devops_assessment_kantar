output "resource_group_name" {
  value       = azurerm_resource_group.rg.name
  description = "The name of the Resource Group"
}

output "vnet_id" {
  value       = azurerm_virtual_network.vnet.id
  description = "The ID of the Virtual Network"
}

output "app_subnet_id" {
  value       = azurerm_subnet.app_subnet.id
  description = "The ID of the application subnet"
}

output "db_subnet_id" {
  value       = azurerm_subnet.db_subnet.id
  description = "The ID of the database subnet"
}

output "web_app_url" {
  value       = azurerm_linux_web_app.webapp.default_hostname
  description = "The default hostname of the Web App"
}

output "function_app_url" {
  value       = azurerm_linux_function_app.func.default_hostname
  description = "The default hostname of the Function App"
}

output "nsg_id" {
  value       = azurerm_network_security_group.nsg.id
  description = "The ID of the Network Security Group"
}