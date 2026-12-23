# Lab A challenges
1. The "No allow rule may use source *" assert fails.
2. Without deny_vnet, the built-in AllowVnetInBound rule lets the web subnet reach the database.
3. Only the length assert fails. Add to the test:
       assert {
         condition     = alltrue([for k, r in azurerm_network_security_rule.deny_vnet : r.priority > 200])
         error_message = "Deny must be evaluated after the allows."
       }
4. Add mgmt = "10.1.31.0/24" to local.subnets. The NSG, deny rule and association follow from for_each.
   Update the test's subnet count from 3 to 4.

# Drill (see drill.sh)
