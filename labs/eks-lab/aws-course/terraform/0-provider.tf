terraform {
  required_version = ">= 1.7"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 5.40"
    }
  }
}

provider "aws" {
  region = var.aws_region

  # COST/SAFETY RAIL: every resource this project creates is tagged automatically.
  default_tags {
    tags = {
      project = var.project
      owner   = "mk-training"
      course  = "aws-foundations-eks"
    }
  }
}
