locals {
  name = "${var.business_division}-${var.environment}"

  common_tags = {
    owners      = var.business_division
    environment = var.environment
  }

  subnets = {
    web = "10.1.1.0/24"
    app = "10.1.11.0/24"
    db  = "10.1.21.0/24"
  }

  # tier => port => { priority, source }
  allow_rules = {
    "web-80"   = { tier = "web", port = "80", priority = 100, source = "Internet" }
    "web-443"  = { tier = "web", port = "443", priority = 110, source = "Internet" }
    "web-22"   = { tier = "web", port = "22", priority = 120, source = var.ssh_source }
    "app-8080" = { tier = "app", port = "8080", priority = 100, source = local.subnets.web }
    "app-22"   = { tier = "app", port = "22", priority = 110, source = var.ssh_source }
    "db-5432"  = { tier = "db", port = "5432", priority = 100, source = local.subnets.app }
    "db-3306"  = { tier = "db", port = "3306", priority = 110, source = local.subnets.app }
  }
}
