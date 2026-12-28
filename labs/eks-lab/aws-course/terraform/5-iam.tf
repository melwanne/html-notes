# 5-iam.tf — two hats, four clips, zero users, $0.00
# Lesson 4: identity — who are you, and what may you do?

data "aws_iam_policy_document" "eks_trust" {
  statement {
    actions = ["sts:AssumeRole"]          # "may put the hat on"
    principals {
      type        = "Service"
      identifiers = ["eks.amazonaws.com"] # only EKS may wear it
    }
  }
}

data "aws_iam_policy_document" "nodes_trust" {
  statement {
    actions   = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["ec2.amazonaws.com"] # only EC2 may wear it
    }
  }
}

resource "aws_iam_role" "cluster" {
  name               = "aws_course_eks_cluster_role"
  assume_role_policy = data.aws_iam_policy_document.eks_trust.json
  tags = { Name = "aws_course_eks_cluster_role" }
}

resource "aws_iam_role_policy_attachment" "cluster_policy" {
  role       = aws_iam_role.cluster.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSClusterPolicy"
}

resource "aws_iam_role" "nodes" {
  name               = "aws_course_eks_nodes_role"
  assume_role_policy = data.aws_iam_policy_document.nodes_trust.json
  tags = { Name = "aws_course_eks_nodes_role" }
}

resource "aws_iam_role_policy_attachment" "nodes_worker" {
  role       = aws_iam_role.nodes.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKSWorkerNodePolicy"
}

resource "aws_iam_role_policy_attachment" "nodes_cni" {
  role       = aws_iam_role.nodes.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEKS_CNI_Policy"
}

resource "aws_iam_role_policy_attachment" "nodes_registry" {
  role       = aws_iam_role.nodes.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonEC2ContainerRegistryReadOnly"
}