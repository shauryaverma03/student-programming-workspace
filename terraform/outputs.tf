output "public_ip" {
  description = "Copy this IP into ansible/inventory.ini after applying."
  value       = aws_instance.workspace.public_ip
}

output "instance_id" {
  description = "EC2 instance ID for checking the server in AWS."
  value       = aws_instance.workspace.id
}

output "selected_ami_id" {
  description = "Image used for this lab. Set ubuntu_ami_id to this ID to reuse the same image."
  value       = data.aws_ami.ubuntu.id
}

