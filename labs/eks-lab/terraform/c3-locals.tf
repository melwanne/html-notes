locals {
  name = "${var.business_division}-${var.environment}"

  common_tags = {
    owners      = var.business_division
    environment = var.environment
  }
}
