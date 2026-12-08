variable "aws_region" {
  description = "AWS region containing the existing subnet and EC2 key pair."
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Name used for the server and resource tags."
  type        = string
  default     = "student-programming-workspace"

  validation {
    condition     = can(regex("^[a-z][a-z0-9-]{2,39}$", var.project_name))
    error_message = "Use 3 to 40 lowercase letters, digits, or hyphens, starting with a letter."
  }
}

variable "subnet_id" {
  description = "Existing public subnet with an internet gateway route in aws_region."
  type        = string

  validation {
    condition     = can(regex("^subnet-[0-9a-f]+$", var.subnet_id))
    error_message = "Provide an existing AWS subnet ID, such as subnet-0123456789abcdef0."
  }
}

variable "key_pair_name" {
  description = "Existing EC2 key pair name in aws_region; keep its private key on your laptop."
  type        = string

  validation {
    condition     = length(trimspace(var.key_pair_name)) > 0
    error_message = "An existing EC2 key pair name is required."
  }
}

variable "allowed_ssh_cidr" {
  description = "Your current public IPv4 address followed by /32. Only this address can use SSH and the classroom web interface."
  type        = string

  validation {
    condition     = can(cidrnetmask(var.allowed_ssh_cidr)) && endswith(var.allowed_ssh_cidr, "/32")
    error_message = "Use one public IPv4 address with a /32 suffix; broad SSH ranges are not accepted."
  }
}

variable "instance_type" {
  description = "Small x86 instance type compatible with the selected Ubuntu image. Check regional pricing."
  type        = string
  default     = "t3.micro"

  validation {
    condition     = contains(["t3.micro", "t3.small", "t3a.micro", "t3a.small"], var.instance_type)
    error_message = "Choose t3.micro, t3.small, t3a.micro, or t3a.small for this small x86 lab."
  }
}

variable "ubuntu_ami_id" {
  description = "Optional Ubuntu 24.04 x86_64 AMI ID. Empty selects the latest Canonical image in the region."
  type        = string
  default     = ""

  validation {
    condition     = var.ubuntu_ami_id == "" || can(regex("^ami-[0-9a-f]+$", var.ubuntu_ami_id))
    error_message = "Leave empty for automatic lookup or provide an AMI ID."
  }
}

