# 4-sg.tf — Lesson 3: security groups, the locks on the doors
# Three guards, six rules, $0.00. Hired before the staff arrives:
# alb ENIs land L7, node ENIs land L6, the db ENI later still.
# Allow-lists only (absence = the lock) · stateful (replies ride free).
#
# WHY standalone rule resources: alb→nodes and nodes→alb as INLINE rules
# would be a creation cycle (terraform plan: "Cycle: alb, nodes"). So the
# guards are hired rule-free, then the three SG→SG rules attach separately.

resource "aws_security_group" "alb" {
  # 🟢 the front-door guard — the only doors the world may knock on
  name        = "aws_course_alb_sg"
  description = "Lesson 3: ALB front door - 80/443 from world, forwards to nodes"
  vpc_id      = aws_vpc.this.id

  ingress {
    description = "world knocks: HTTP/HTTPS"
    from_port   = 80
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "aws_course_alb_sg" }
}

resource "aws_security_group" "nodes" {
  # 🟡 the pods' bodyguard — app traffic from the ALB, family chatter inside
  name        = "aws_course_nodes_sg"
  description = "Lesson 3: node guard - app from ALB SG, kubelet/control-plane in-VPC, image pulls out"
  vpc_id      = aws_vpc.this.id

  ingress {
    description = "EKS control plane + kubelet chatter - inside the family only (L5)"
    from_port   = 443
    to_port     = 443
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/16"]
  }

  ingress {
    description = "kubelet (L5/L6) - inside the family only"
    from_port   = 10250
    to_port     = 10250
    protocol    = "tcp"
    cidr_blocks = ["10.0.0.0/16"]
  }

  egress {
    description = "image pulls + patches - rides the (rebuildable) NAT when it exists"
    from_port   = 0
    to_port     = 0
    protocol    = "-1"
    cidr_blocks = ["0.0.0.0/0"]
  }

  tags = { Name = "aws_course_nodes_sg" }
}

resource "aws_security_group" "db" {
  # 🔴 the vault — one port, one crowd, nobody else
  name        = "aws_course_db_sg"
  description = "Lesson 3: db vault - 5432 from nodes SG only, no egress (replies ride free)"
  vpc_id      = aws_vpc.this.id

  # NO egress block at all: stateful replies ride free, the db starts nothing

  tags = { Name = "aws_course_db_sg" }
}

# ── the three SG→SG rules (the podSelector trick, one resource each) ──────

resource "aws_vpc_security_group_ingress_rule" "nodes_from_alb" {
  # app traffic enters nodes from the ALB crowd
  security_group_id            = aws_security_group.nodes.id
  referenced_security_group_id = aws_security_group.alb.id
  from_port                    = 80
  to_port                      = 80
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "alb_to_nodes" {
  # the ALB forwards to pods - wherever they land (crowd, not place)
  security_group_id            = aws_security_group.alb.id
  referenced_security_group_id = aws_security_group.nodes.id
  ip_protocol                  = "-1"
}

resource "aws_vpc_security_group_ingress_rule" "db_from_nodes" {
  # the family visit: Postgres from nodes, nothing else, ever
  security_group_id            = aws_security_group.db.id
  referenced_security_group_id = aws_security_group.nodes.id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"
}
