# Main Terraform Configuration

terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  backend "s3" {
    # Configured via CLI or environment variables
    # bucket = "stockmarket-terraform-state"
    # key    = "env/terraform.tfstate"
    # region = "us-east-1"
  }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}

# Data sources
data "aws_availability_zones" "available" {
  state = "available"
}

data "aws_caller_identity" "current" {}

# VPC Module
module "vpc" {
  source = "./modules/vpc"

  project_name       = var.project_name
  environment        = var.environment
  vpc_cidr           = var.vpc_cidr
  availability_zones = slice(data.aws_availability_zones.available.names, 0, 3)
}

# Security Groups Module
module "security_groups" {
  source = "./modules/security-groups"

  project_name = var.project_name
  environment  = var.environment
  vpc_id       = module.vpc.vpc_id
}

# RDS Module
module "rds" {
  source = "./modules/rds"

  project_name           = var.project_name
  environment            = var.environment
  vpc_id                 = module.vpc.vpc_id
  private_subnet_ids     = module.vpc.private_subnet_ids
  db_security_group_id   = module.security_groups.db_security_group_id
  db_instance_class      = var.db_instance_class
  db_allocated_storage   = var.db_allocated_storage
  db_name                = var.db_name
  db_username            = var.db_username
  db_password            = var.db_password
  multi_az               = var.environment == "production"
}

# ElastiCache Module
module "elasticache" {
  source = "./modules/elasticache"

  project_name           = var.project_name
  environment            = var.environment
  vpc_id                 = module.vpc.vpc_id
  private_subnet_ids     = module.vpc.private_subnet_ids
  redis_security_group_id = module.security_groups.redis_security_group_id
  redis_node_type        = var.redis_node_type
  redis_num_cache_nodes  = var.redis_num_cache_nodes
}

# ECR Module
module "ecr" {
  source = "./modules/ecr"

  project_name = var.project_name
  services     = var.services
}

# ECS Module
module "ecs" {
  source = "./modules/ecs"

  project_name         = var.project_name
  environment          = var.environment
  vpc_id               = module.vpc.vpc_id
  private_subnet_ids   = module.vpc.private_subnet_ids
  public_subnet_ids    = module.vpc.public_subnet_ids
  ecs_security_group_id = module.security_groups.ecs_security_group_id
  alb_security_group_id = module.security_groups.alb_security_group_id
  services             = var.services
  ecr_repository_urls  = module.ecr.repository_urls
  
  database_url         = module.rds.connection_string
  redis_url            = module.elasticache.redis_url
  jwt_secret_key       = var.jwt_secret_key
  
  desired_count        = var.ecs_desired_count
  cpu                  = var.ecs_cpu
  memory               = var.ecs_memory
}

# S3 + CloudFront Module
module "frontend" {
  source = "./modules/frontend"

  project_name = var.project_name
  environment  = var.environment
  domain_name  = var.domain_name
}

# Route53 Module (optional)
module "dns" {
  source = "./modules/dns"
  count  = var.create_dns_records ? 1 : 0

  domain_name         = var.domain_name
  alb_dns_name        = module.ecs.alb_dns_name
  alb_zone_id         = module.ecs.alb_zone_id
  cloudfront_domain   = module.frontend.cloudfront_domain_name
  cloudfront_zone_id  = module.frontend.cloudfront_zone_id
}

# Secrets Manager Module
module "secrets" {
  source = "./modules/secrets-manager"

  project_name    = var.project_name
  environment     = var.environment
  db_password     = var.db_password
  jwt_secret_key  = var.jwt_secret_key
  google_client_id     = var.google_client_id
  google_client_secret = var.google_client_secret
}

# CloudWatch Module
module "monitoring" {
  source = "./modules/monitoring"

  project_name    = var.project_name
  environment     = var.environment
  ecs_cluster_name = module.ecs.cluster_name
  services        = var.services
  alarm_email     = var.alarm_email
}
