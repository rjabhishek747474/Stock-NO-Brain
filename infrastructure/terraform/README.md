# Terraform AWS Infrastructure

This directory contains Terraform modules for deploying StockMarket-No-Brain to AWS.

## Architecture

- **VPC**: Isolated network with public/private subnets
- **ECS Fargate**: Container orchestration for microservices
- **RDS PostgreSQL**: Primary database with Multi-AZ
- **ElastiCache Redis**: Caching and Pub/Sub
- **ALB**: Application Load Balancer for traffic distribution
- **S3 + CloudFront**: Frontend static hosting
- **Route53**: DNS management
- **ACM**: SSL/TLS certificates
- **WAF**: Web Application Firewall
- **Secrets Manager**: Secure credential storage

## Usage

```bash
# Initialize
terraform init

# Plan
terraform plan -var-file="environments/dev.tfvars"

# Apply
terraform apply -var-file="environments/dev.tfvars"

# Destroy
terraform destroy -var-file="environments/dev.tfvars"
```

## Environments

- `dev.tfvars` - Development environment
- `staging.tfvars` - Staging environment
- `production.tfvars` - Production environment
