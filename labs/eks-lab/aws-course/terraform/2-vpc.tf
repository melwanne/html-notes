locals {
  name = var.project
}

# ── The VPC: our private IP estate ─────────────────────────────────────────
# WHY both DNS flags: EKS requires them; private DNS + node hostnames need them.
resource "aws_vpc" "this" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = { Name = "${local.name}-vpc" }
}

# ── The IGW: the VPC's only door to the internet (free, one per VPC) ──────
resource "aws_internet_gateway" "this" {
  vpc_id = aws_vpc.this.id

  tags = { Name = "${local.name}-igw" }
}

# ── Subnets: 3 tiers × 2 AZs, minted with count (one block, six twins) ────
# count.index = the zip code: subnet[i] is pinned to azs[i] so tiers survive an AZ outage.
resource "aws_subnet" "public" {
  count             = length(var.public_subnets)
  vpc_id            = aws_vpc.this.id
  cidr_block        = var.public_subnets[count.index]
  availability_zone = var.azs[count.index]

  tags = { Name = "${local.name}-public-${count.index + 1}", tier = "public" }
}

resource "aws_subnet" "private" {
  count             = length(var.private_subnets)
  vpc_id            = aws_vpc.this.id
  cidr_block        = var.private_subnets[count.index]
  availability_zone = var.azs[count.index]

  tags = { Name = "${local.name}-private-${count.index + 1}", tier = "private" }
}

resource "aws_subnet" "database" {
  count             = length(var.database_subnets)
  vpc_id            = aws_vpc.this.id
  cidr_block        = var.database_subnets[count.index]
  availability_zone = var.azs[count.index]

  tags = { Name = "${local.name}-db-${count.index + 1}", tier = "database" }
}
