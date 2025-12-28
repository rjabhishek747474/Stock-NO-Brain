# Monitoring Module (CloudWatch)

variable "project_name" {
  type = string
}

variable "environment" {
  type = string
}

variable "ecs_cluster_name" {
  type = string
}

variable "services" {
  type = list(string)
}

variable "alarm_email" {
  type    = string
  default = ""
}

# SNS Topic for Alarms
resource "aws_sns_topic" "alarms" {
  name = "${var.project_name}-${var.environment}-alarms"
}

resource "aws_sns_topic_subscription" "email" {
  count = var.alarm_email != "" ? 1 : 0

  topic_arn = aws_sns_topic.alarms.arn
  protocol  = "email"
  endpoint  = var.alarm_email
}

# CloudWatch Dashboard
resource "aws_cloudwatch_dashboard" "main" {
  dashboard_name = "${var.project_name}-${var.environment}"

  dashboard_body = jsonencode({
    widgets = concat(
      [
        {
          type   = "text"
          x      = 0
          y      = 0
          width  = 24
          height = 1
          properties = {
            markdown = "# ${var.project_name} - ${var.environment} Dashboard"
          }
        }
      ],
      [
        for i, service in var.services : {
          type   = "metric"
          x      = (i % 4) * 6
          y      = 1 + floor(i / 4) * 6
          width  = 6
          height = 6
          properties = {
            title  = service
            region = data.aws_region.current.name
            metrics = [
              ["AWS/ECS", "CPUUtilization", "ClusterName", var.ecs_cluster_name, "ServiceName", service],
              [".", "MemoryUtilization", ".", ".", ".", "."]
            ]
            period = 300
            stat   = "Average"
          }
        }
      ]
    )
  })
}

data "aws_region" "current" {}

# CPU Utilization Alarm per Service
resource "aws_cloudwatch_metric_alarm" "cpu_high" {
  for_each = toset(var.services)

  alarm_name          = "${var.project_name}-${var.environment}-${each.value}-cpu-high"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "CPUUtilization"
  namespace           = "AWS/ECS"
  period              = 300
  statistic           = "Average"
  threshold           = 80
  alarm_description   = "CPU utilization is too high for ${each.value}"
  
  dimensions = {
    ClusterName = var.ecs_cluster_name
    ServiceName = each.value
  }

  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]

  tags = {
    Service = each.value
  }
}

# Memory Utilization Alarm per Service
resource "aws_cloudwatch_metric_alarm" "memory_high" {
  for_each = toset(var.services)

  alarm_name          = "${var.project_name}-${var.environment}-${each.value}-memory-high"
  comparison_operator = "GreaterThanThreshold"
  evaluation_periods  = 2
  metric_name         = "MemoryUtilization"
  namespace           = "AWS/ECS"
  period              = 300
  statistic           = "Average"
  threshold           = 80
  alarm_description   = "Memory utilization is too high for ${each.value}"
  
  dimensions = {
    ClusterName = var.ecs_cluster_name
    ServiceName = each.value
  }

  alarm_actions = [aws_sns_topic.alarms.arn]
  ok_actions    = [aws_sns_topic.alarms.arn]

  tags = {
    Service = each.value
  }
}

# Outputs
output "sns_topic_arn" {
  value = aws_sns_topic.alarms.arn
}

output "dashboard_name" {
  value = aws_cloudwatch_dashboard.main.dashboard_name
}
