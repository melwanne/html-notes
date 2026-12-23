# Lab A answers
1. Not caught: the test only checks the gateway. Add inside run "three_tier_layout":

       assert {
         condition     = aws_route.public_default.destination_cidr_block == "0.0.0.0/0"
         error_message = "Public route must be the default route."
       }

2. The assert "NAT must be off (cost guard)" fails.
3. terraform.tfvars beats TF_VAR_environment, so local.name is lab-stag.
4. Add a third value to var.azs and to all three subnet lists. The test expects 2 subnets per tier, so update it too.
5. See cluster-role.tf. The principal is eks.amazonaws.com (nodes use ec2.amazonaws.com).
   Copy it into terraform/ to use it.
