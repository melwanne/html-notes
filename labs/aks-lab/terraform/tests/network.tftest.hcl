# Fake Azure: no account, no login, no bill
mock_provider "azurerm" {}
mock_provider "random" {}

run "four_subnet_layout" {
  command = plan

  assert {
    condition     = length(azurerm_subnet.tier) == 3 && azurerm_subnet.bastion.name == "AzureBastionSubnet"
    error_message = "Expected web, app, db and AzureBastionSubnet."
  }
  assert {
    condition     = azurerm_network_security_rule.allow["db-5432"].source_address_prefix == "10.1.11.0/24"
    error_message = "Database must only accept the app subnet."
  }
  assert {
    condition     = alltrue([for k, r in azurerm_network_security_rule.allow : r.source_address_prefix != "*"])
    error_message = "No allow rule may use source *."
  }
  assert {
    condition     = length(azurerm_network_security_rule.deny_vnet) == 3
    error_message = "Each tier needs the VNet deny rule."
  }
}

run "reject_open_ssh" {
  command = plan

  variables {
    ssh_source = "*"
  }

  expect_failures = [var.ssh_source]
}
