# =============================================================================
# Cloud DevOps Pipeline POC — Terraform Variables
# =============================================================================
# Configurable parameters for the EKS infrastructure deployment.
# Override these values via terraform.tfvars or -var flags.
# =============================================================================

# -----------------------------------------------------------------------------
# AWS Region Configuration
# -----------------------------------------------------------------------------

variable "aws_region" {
  description = "AWS region where resources will be provisioned"
  type        = string
  default     = "eu-west-2" # London region — closest to UK-based team
}

# -----------------------------------------------------------------------------
# Environment Configuration
# -----------------------------------------------------------------------------

variable "environment" {
  description = "Deployment environment (dev, staging, production)"
  type        = string
  default     = "dev"

  validation {
    condition     = contains(["dev", "staging", "production"], var.environment)
    error_message = "Environment must be one of: dev, staging, production."
  }
}

# -----------------------------------------------------------------------------
# VPC Configuration
# -----------------------------------------------------------------------------

variable "vpc_cidr" {
  description = "CIDR block for the VPC"
  type        = string
  default     = "10.0.0.0/16"

  validation {
    condition     = can(cidrhost(var.vpc_cidr, 0))
    error_message = "VPC CIDR must be a valid IPv4 CIDR block."
  }
}

# -----------------------------------------------------------------------------
# EKS Cluster Configuration
# -----------------------------------------------------------------------------

variable "cluster_name" {
  description = "Name of the EKS cluster"
  type        = string
  default     = "cloud-devops-pipeline-cluster"

  validation {
    condition     = length(var.cluster_name) > 0 && length(var.cluster_name) <= 100
    error_message = "Cluster name must be between 1 and 100 characters."
  }
}

variable "kubernetes_version" {
  description = "Kubernetes version for the EKS cluster"
  type        = string
  default     = "1.29"
}

# -----------------------------------------------------------------------------
# Node Group Configuration
# -----------------------------------------------------------------------------

variable "node_instance_type" {
  description = "EC2 instance type for EKS worker nodes"
  type        = string
  default     = "t3.medium" # 2 vCPU, 4 GiB RAM — balanced for dev/staging workloads
}

variable "node_desired_count" {
  description = "Desired number of worker nodes in the node group"
  type        = number
  default     = 2

  validation {
    condition     = var.node_desired_count >= 1 && var.node_desired_count <= 10
    error_message = "Desired node count must be between 1 and 10."
  }
}

variable "node_min_count" {
  description = "Minimum number of worker nodes (for autoscaling)"
  type        = number
  default     = 1

  validation {
    condition     = var.node_min_count >= 1
    error_message = "Minimum node count must be at least 1."
  }
}

variable "node_max_count" {
  description = "Maximum number of worker nodes (for autoscaling)"
  type        = number
  default     = 4

  validation {
    condition     = var.node_max_count >= 1 && var.node_max_count <= 20
    error_message = "Maximum node count must be between 1 and 20."
  }
}
