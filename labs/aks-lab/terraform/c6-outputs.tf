output "resource_group_name" {
  value = azurerm_resource_group.rg.name
}

output "subnet_ids" {
  value = { for k, s in azurerm_subnet.tier : k => s.id }
}
