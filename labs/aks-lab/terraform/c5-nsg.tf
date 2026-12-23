resource "azurerm_network_security_group" "tier" {
  for_each            = local.subnets
  name                = "${local.name}-${each.key}-nsg"
  location            = azurerm_resource_group.rg.location
  resource_group_name = azurerm_resource_group.rg.name
  tags                = local.common_tags
}

resource "azurerm_network_security_rule" "allow" {
  for_each                    = local.allow_rules
  name                        = "allow-${each.key}"
  priority                    = each.value.priority
  direction                   = "Inbound"
  access                      = "Allow"
  protocol                    = "Tcp"
  source_port_range           = "*"
  destination_port_range      = each.value.port
  source_address_prefix       = each.value.source
  destination_address_prefix  = "*"
  resource_group_name         = azurerm_resource_group.rg.name
  network_security_group_name = azurerm_network_security_group.tier[each.value.tier].name
}

# Azure allows all VNet-to-VNet traffic by default (rule 65000). Block it.
resource "azurerm_network_security_rule" "deny_vnet" {
  for_each                    = local.subnets
  name                        = "deny-other-vnet-traffic"
  priority                    = 4000
  direction                   = "Inbound"
  access                      = "Deny"
  protocol                    = "*"
  source_port_range           = "*"
  destination_port_range      = "*"
  source_address_prefix       = "VirtualNetwork"
  destination_address_prefix  = "*"
  resource_group_name         = azurerm_resource_group.rg.name
  network_security_group_name = azurerm_network_security_group.tier[each.key].name
}

resource "azurerm_subnet_network_security_group_association" "tier" {
  for_each                  = local.subnets
  subnet_id                 = azurerm_subnet.tier[each.key].id
  network_security_group_id = azurerm_network_security_group.tier[each.key].id
  depends_on                = [azurerm_network_security_rule.allow, azurerm_network_security_rule.deny_vnet]
}
