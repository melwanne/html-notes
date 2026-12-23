resource "aws_security_group" "bastion" {
  name        = "${local.name}-bastion-sg"
  description = "SSH from admin IP only"
  vpc_id      = aws_vpc.this.id
  tags        = local.common_tags
}

resource "aws_vpc_security_group_ingress_rule" "bastion_ssh" {
  security_group_id = aws_security_group.bastion.id
  cidr_ipv4         = var.admin_cidr
  from_port         = 22
  to_port           = 22
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "bastion_all" {
  security_group_id = aws_security_group.bastion.id
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}

resource "aws_security_group" "node" {
  name        = "${local.name}-node-sg"
  description = "SSH from the bastion SG only"
  vpc_id      = aws_vpc.this.id
  tags        = local.common_tags
}

resource "aws_vpc_security_group_ingress_rule" "node_ssh" {
  security_group_id            = aws_security_group.node.id
  referenced_security_group_id = aws_security_group.bastion.id
  from_port                    = 22
  to_port                      = 22
  ip_protocol                  = "tcp"
}
