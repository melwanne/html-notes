# ═══ Lesson 2 · Routing — door keys for each tier ═══
# public_rt  : local + 0.0.0.0/0 → IGW   → makes public subnets actually public
# private_rt : local (+ NAT line during demo) → private stays private, can egress
# db tier    : untouched — keeps implicit main table (door-less by design, L3 adds SGs)

resource "aws_route_table" "public_rt" {
  vpc_id = aws_vpc.this.id
  route {
    cidr_block = "0.0.0.0/0"                    # "anything not in the VPC…"
    gateway_id = aws_internet_gateway.this.id   # "…carry out the front door"
  }
  tags = { Name = "${local.name}-public-rt" }
}

resource "aws_route_table_association" "public" {
  count          = length(aws_subnet.public)          # public[0], public[1]
  subnet_id      = aws_subnet.public[count.index].id  # the room…
  route_table_id = aws_route_table.public_rt.id       # …follows this signpost
}

resource "aws_route_table" "private_rt" {
  vpc_id = aws_vpc.this.id                        # deliberately NO igw route here
  tags   = { Name = "${local.name}-private-rt" }
}

resource "aws_route_table_association" "private" {
  count          = length(aws_subnet.private)         # private[0], private[1]
  subnet_id      = aws_subnet.private[count.index].id
  route_table_id = aws_route_table.private_rt.id
}

# ── NAT DEMO — OFF by default. Flip var.enable_nat (or -target) to build it,
#    then destroy the same session. These 3 resources never spend a night. ──
resource "aws_eip" "nat" {
  count  = var.enable_nat ? 1 : 0                 # 🛑 the cost switch from 1-variables.tf
  domain = "vpc"                                  # the NAT's fixed public address
  tags   = { Name = "${local.name}-nat-demo-eip", destroy-after = "demo-only" }
}

resource "aws_nat_gateway" "demo" {
  count         = var.enable_nat ? 1 : 0          # same switch — demo stays a demo
  allocation_id = aws_eip.nat[0].id
  subnet_id     = aws_subnet.public[0].id         # ⚠️ guard stands in the 🟢 yard (needs the IGW)
  tags          = { Name = "${local.name}-nat-demo", destroy-after = "demo-only" }
  depends_on    = [aws_internet_gateway.this]     # NAT can't work before the door exists
}

resource "aws_route" "private_nat" {              # adds ONE line to private_rt:
  count                  = var.enable_nat ? 1 : 0 # no NAT → no window → private stays sealed
  route_table_id         = aws_route_table.private_rt.id
  destination_cidr_block = "0.0.0.0/0"            # "everything else…"
  nat_gateway_id         = aws_nat_gateway.demo[0].id  # "…via the one-way window"
}