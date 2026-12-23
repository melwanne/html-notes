# Fake AWS: no account, no credentials, no bill
mock_provider "aws" {}

run "three_tier_layout" {
  command = apply

  assert {
    condition     = length(aws_subnet.public) == 2 && length(aws_subnet.private) == 2 && length(aws_subnet.database) == 2
    error_message = "Expected 2 subnets per tier."
  }
  assert {
    condition     = aws_route.public_default.gateway_id == aws_internet_gateway.this.id
    error_message = "Public default route must use the IGW."
  }
  assert {
    condition     = length(aws_nat_gateway.this) == 0
    error_message = "NAT must be off (cost guard)."
  }
}

run "nat_switch_on" {
  command = apply

  variables {
    enable_nat = true
  }

  assert {
    condition     = aws_route.private_default[0].nat_gateway_id == aws_nat_gateway.this[0].id
    error_message = "Private default route must use the NAT gateway."
  }
}

run "reject_open_ssh" {
  command = plan

  variables {
    admin_cidr = "0.0.0.0/0"
  }

  expect_failures = [var.admin_cidr]
}
