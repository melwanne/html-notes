variable "business_division" {
  type    = string
  default = "hr"
}

variable "environment" {
  type    = string
  default = "dev"
}

variable "location" {
  type    = string
  default = "eastus"
}

variable "vnet_cidr" {
  type    = string
  default = "10.1.0.0/16"
}

variable "ssh_source" {
  type        = string
  description = "Who may SSH to the web and app tiers"
  default     = "10.1.100.0/26" # the bastion subnet

  validation {
    condition     = !contains(["*", "0.0.0.0/0", "Internet"], var.ssh_source)
    error_message = "Never open SSH to the whole internet."
  }
}
