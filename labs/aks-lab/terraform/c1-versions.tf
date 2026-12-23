terraform {
  required_version = ">= 1.7" # mock_provider needs 1.7+
  required_providers {
    azurerm = {
      source  = "hashicorp/azurerm"
      version = "~> 4.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.5"
    }
  }
}

# Real apply only (Lab C): export ARM_SUBSCRIPTION_ID=<id>
provider "azurerm" {
  features {}
}
