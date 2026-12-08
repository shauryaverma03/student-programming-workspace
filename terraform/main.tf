provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project   = var.project_name
      ManagedBy = "Terraform"
      Purpose   = "Student programming lab"
    }
  }
}

# The subnet and key pair are looked up, not created or destroyed by this project.
data "aws_subnet" "selected" {
  id = var.subnet_id
}

data "aws_key_pair" "selected" {
  key_name = var.key_pair_name
}

data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"] # Canonical

  filter {
    name   = "name"
    values = var.ubuntu_ami_id == "" ? ["ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04-amd64-server-*"] : ["*"]
  }

  filter {
    name   = "architecture"
    values = ["x86_64"]
  }

  filter {
    name   = "virtualization-type"
    values = ["hvm"]
  }

  filter {
    name   = "root-device-type"
    values = ["ebs"]
  }

  # An explicit image still has to belong to Canonical and match the platform.
  filter {
    name   = "image-id"
    values = var.ubuntu_ami_id == "" ? ["ami-*"] : [var.ubuntu_ami_id]
  }
}

resource "aws_security_group" "workspace" {
  name_prefix = "${var.project_name}-"
  description = "SSH access for the student programming workspace"
  vpc_id      = data.aws_subnet.selected.vpc_id

  tags = {
    Name = "${var.project_name}-ssh"
  }
}

resource "aws_vpc_security_group_ingress_rule" "ssh" {
  security_group_id = aws_security_group.workspace.id
  description       = "SSH from the presenter laptop public IP only"
  cidr_ipv4         = var.allowed_ssh_cidr
  ip_protocol       = "tcp"
  from_port         = 22
  to_port           = 22
}

resource "aws_vpc_security_group_ingress_rule" "web" {
  security_group_id = aws_security_group.workspace.id
  description       = "Classroom web interface from the presenter public IP only"
  cidr_ipv4         = var.allowed_ssh_cidr
  ip_protocol       = "tcp"
  from_port         = 80
  to_port           = 80
}

resource "aws_vpc_security_group_egress_rule" "outbound" {
  security_group_id = aws_security_group.workspace.id
  description       = "Outbound access for Ubuntu package repositories"
  cidr_ipv4         = "0.0.0.0/0"
  ip_protocol       = "-1"
}

resource "aws_instance" "workspace" {
  ami                         = data.aws_ami.ubuntu.id
  instance_type               = var.instance_type
  subnet_id                   = data.aws_subnet.selected.id
  key_name                    = data.aws_key_pair.selected.key_name
  associate_public_ip_address = true
  vpc_security_group_ids      = [aws_security_group.workspace.id]

  root_block_device {
    volume_type           = "gp3"
    volume_size           = 8
    encrypted             = true
    delete_on_termination = true
  }

  metadata_options {
    http_endpoint = "enabled"
    http_tokens   = "required"
  }

  tags = {
    Name = var.project_name
  }
}

