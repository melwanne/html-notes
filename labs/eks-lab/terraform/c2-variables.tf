variable "aws_region" {
  type    = string
  default = "us-east-1"
}

variable "environment" {
  type    = string
  default = "dev"
}

variable "business_division" {
  type    = string
  default = "lab"
}

variable "vpc_cidr" {
  type    = string
  default = "10.0.0.0/16"
}

variable "azs" {
  type    = list(string)
  default = ["us-east-1a", "us-east-1b"]
}

variable "public_subnets" {
  type    = list(string)
  default = ["10.0.101.0/24", "10.0.102.0/24"]
}

variable "private_subnets" {
  type    = list(string)
  default = ["10.0.1.0/24", "10.0.2.0/24"]
}

variable "database_subnets" {
  type    = list(string)
  default = ["10.0.151.0/24", "10.0.152.0/24"]
}

# COST SWITCH: keep false. true = NAT gateway + Elastic IP (billed hourly).
variable "enable_nat" {
  type    = bool
  default = false
}

variable "admin_cidr" {
  type        = string
  description = "Your public IP as x.x.x.x/32"
  default     = "203.0.113.10/32" # documentation-only example IP

  validation {
    condition     = var.admin_cidr != "0.0.0.0/0"
    error_message = "Never open SSH to the whole internet."
  }
}
