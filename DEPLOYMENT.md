# AWS Deployment Guide for Amira

This guide outlines how to deploy Amira on AWS using free tier services where possible.

## 🎯 AWS Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                        AWS Cloud                         │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  Route 53 (DNS)                                          │
│      ↓                                                    │
│  CloudFront (CDN) - Static/Media Content                │
│      ↓                                                    │
│  Application Load Balancer (ALB)                        │
│      ↓                                                    │
│  Auto Scaling Group (EC2 instances)                     │
│      ├── Python/Django/Gunicorn                         │
│      └── Multiple instances for load balancing          │
│      ↓                                                    │
│  ┌──────────┬──────────┬──────────┐                    │
│  │          │          │          │                    │
│  ↓          ↓          ↓          ↓                    │
│ S3      RDS (PostgreSQL)  ElastiCache(Redis) CloudWatch│
│ Media/   Database        Caching/Sessions   Monitoring │
│ Static                                                   │
│                                                           │
└─────────────────────────────────────────────────────────┘
```

## 📋 Pre-Deployment Checklist

- [ ] AWS Account created
- [ ] AWS CLI installed and configured
- [ ] Application tested locally
- [ ] All tests passing
- [ ] Environment variables documented
- [ ] Database migrations tested
- [ ] Static files collected
- [ ] Docker image builds successfully

## 🚀 Step-by-Step Deployment

### Phase 1: Setup AWS Services

#### 1. Create S3 Bucket (Static/Media Files)

```bash
# Create bucket
aws s3 mb s3://amira-prod-storage --region us-east-1

# Enable versioning
aws s3api put-bucket-versioning \
  --bucket amira-prod-storage \
  --versioning-configuration Status=Enabled

# Block public access
aws s3api put-public-access-block \
  --bucket amira-prod-storage \
  --public-access-block-configuration \
  "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true"

# Enable CORS for CloudFront
cat > cors.json << EOF
{
  "CORSRules": [
    {
      "AllowedOrigins": ["*"],
      "AllowedMethods": ["GET", "HEAD"],
      "AllowedHeaders": ["*"],
      "MaxAgeSeconds": 3000
    }
  ]
}
EOF

aws s3api put-bucket-cors \
  --bucket amira-prod-storage \
  --cors-configuration file://cors.json
```

#### 2. Create RDS PostgreSQL Database

```bash
# Using AWS Console (Free tier eligible):
# Engine: PostgreSQL 15
# Template: Free tier
# DB Instance Class: db.t3.micro
# Storage: 20 GB (free tier)
# Multi-AZ: No (extra cost)

# Via CLI:
aws rds create-db-instance \
  --db-instance-identifier amira-prod-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username amira \
  --master-user-password [STRONG_PASSWORD] \
  --allocated-storage 20 \
  --publicly-accessible false \
  --no-multi-az \
  --db-name amira_prod
```

**Important**: Store the database password securely in AWS Secrets Manager.

#### 3. Create ElastiCache Redis Instance

```bash
# Using AWS Console (Free tier eligible):
# Engine: Redis 7
# Cache node type: cache.t3.micro (free tier)
# Number of cache nodes: 1
# Automatic failover: Disabled

# Via CLI:
aws elasticache create-cache-cluster \
  --cache-cluster-id amira-redis \
  --cache-node-type cache.t3.micro \
  --engine redis \
  --num-cache-nodes 1 \
  --engine-version 7.0
```

#### 4. Create Security Groups

```bash
# Create security group for ALB
aws ec2 create-security-group \
  --group-name amira-alb-sg \
  --description "Security group for Amira ALB" \
  --vpc-id [VPC_ID]

# Allow inbound HTTP
aws ec2 authorize-security-group-ingress \
  --group-id [SG_ID] \
  --protocol tcp \
  --port 80 \
  --cidr 0.0.0.0/0

# Allow inbound HTTPS
aws ec2 authorize-security-group-ingress \
  --group-id [SG_ID] \
  --protocol tcp \
  --port 443 \
  --cidr 0.0.0.0/0

# Create security group for EC2
aws ec2 create-security-group \
  --group-name amira-ec2-sg \
  --description "Security group for Amira EC2" \
  --vpc-id [VPC_ID]

# Allow from ALB
aws ec2 authorize-security-group-ingress \
  --group-id [EC2_SG_ID] \
  --protocol tcp \
  --port 8000 \
  --source-group [ALB_SG_ID]
```

### Phase 2: Prepare Application

#### 1. Update Environment for Production

```bash
# Create .env.prod
DJANGO_SETTINGS_MODULE=Amira.settings.production
DEBUG=False
SECRET_KEY=[GENERATE_SECURE_KEY]

# Database
DB_ENGINE=django.db.backends.postgresql
DB_NAME=amira_prod
DB_USER=amira
DB_PASSWORD=[FROM_SECRETS_MANAGER]
DB_HOST=[RDS_ENDPOINT]
DB_PORT=5432

# S3
USE_S3=True
AWS_STORAGE_BUCKET_NAME=amira-prod-storage
AWS_S3_REGION_NAME=us-east-1
AWS_ACCESS_KEY_ID=[IAM_KEY]
AWS_SECRET_ACCESS_KEY=[IAM_SECRET]

# Redis
REDIS_URL=redis://[ELASTICACHE_ENDPOINT]:6379/0

# Email (AWS SES)
EMAIL_BACKEND=django_ses.SESBackend
AWS_SES_REGION_NAME=us-east-1

# Security
ALLOWED_HOSTS=amira.example.com,www.amira.example.com
CSRF_TRUSTED_ORIGINS=https://amira.example.com,https://www.amira.example.com

# SSL
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
```

#### 2. Create IAM User for Application

```bash
# Create user
aws iam create-user --user-name amira-app-user

# Create S3 access policy
cat > s3-policy.json << EOF
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "s3:DeleteObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::amira-prod-storage",
        "arn:aws:s3:::amira-prod-storage/*"
      ]
    }
  ]
}
EOF

# Attach policy
aws iam put-user-policy \
  --user-name amira-app-user \
  --policy-name AmiiraS3Access \
  --policy-document file://s3-policy.json

# Create access keys
aws iam create-access-key --user-name amira-app-user
```

### Phase 3: Docker & ECR

#### 1. Create ECR Repository

```bash
# Create repository
aws ecr create-repository \
  --repository-name amira \
  --region us-east-1

# Get login token
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin [ACCOUNT_ID].dkr.ecr.us-east-1.amazonaws.com
```

#### 2. Build and Push Docker Image

```bash
# Build image
docker build -t amira:latest .

# Tag for ECR
docker tag amira:latest [ACCOUNT_ID].dkr.ecr.us-east-1.amazonaws.com/amira:latest

# Push to ECR
docker push [ACCOUNT_ID].dkr.ecr.us-east-1.amazonaws.com/amira:latest
```

### Phase 4: EC2 & Auto Scaling

#### 1. Create AMI (Amazon Machine Image)

```bash
# Launch EC2 instance with Docker
# Use Amazon Linux 2 AMI (free tier eligible)

# Install Docker
sudo yum update -y
sudo yum install docker -y
sudo systemctl start docker

# Create launch script
cat > /opt/bootstrap.sh << EOF
#!/bin/bash
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin [ACCOUNT_ID].dkr.ecr.us-east-1.amazonaws.com

docker pull [ACCOUNT_ID].dkr.ecr.us-east-1.amazonaws.com/amira:latest

docker run -d \
  -p 8000:8000 \
  -e DJANGO_SETTINGS_MODULE=Amira.settings.production \
  -e DATABASE_URL=postgresql://amira:password@[RDS]:5432/amira_prod \
  -e REDIS_URL=redis://[ELASTICACHE]:6379/0 \
  [ACCOUNT_ID].dkr.ecr.us-east-1.amazonaws.com/amira:latest
EOF

chmod +x /opt/bootstrap.sh

# Create AMI from instance
aws ec2 create-image \
  --instance-id [INSTANCE_ID] \
  --name "amira-production-v1"
```

#### 2. Create Launch Template

```bash
aws ec2 create-launch-template \
  --launch-template-name amira-lt \
  --version-description "Amira production launch template" \
  --launch-template-data '{
    "ImageId": "ami-xxxxxxxxx",
    "InstanceType": "t2.micro",
    "SecurityGroupIds": ["sg-xxxxxxxxx"],
    "UserData": "IyEvYmluL2Jhc2gKL29wdC9ib290c3RyYXAuc2g="
  }'
```

#### 3. Create Auto Scaling Group

```bash
aws autoscaling create-auto-scaling-group \
  --auto-scaling-group-name amira-asg \
  --launch-template LaunchTemplateName=amira-lt,Version='$Latest' \
  --min-size 1 \
  --max-size 3 \
  --desired-capacity 1 \
  --vpc-zone-identifier "subnet-xxxxx,subnet-xxxxx" \
  --target-group-arns [TARGET_GROUP_ARN]
```

### Phase 5: Load Balancer

#### 1. Create Application Load Balancer

```bash
aws elbv2 create-load-balancer \
  --name amira-alb \
  --subnets subnet-xxxxx subnet-xxxxx \
  --security-groups sg-xxxxxxxxx \
  --scheme internet-facing \
  --type application
```

#### 2. Create Target Group

```bash
aws elbv2 create-target-group \
  --name amira-tg \
  --protocol HTTP \
  --port 8000 \
  --vpc-id vpc-xxxxxxxxx \
  --health-check-protocol HTTP \
  --health-check-path /admin/ \
  --health-check-interval-seconds 30 \
  --health-check-timeout-seconds 5 \
  --healthy-threshold-count 2 \
  --unhealthy-threshold-count 3
```

#### 3. Create Listener

```bash
aws elbv2 create-listener \
  --load-balancer-arn [ALB_ARN] \
  --protocol HTTP \
  --port 80 \
  --default-actions Type=forward,TargetGroupArn=[TG_ARN]
```

### Phase 6: DNS & SSL

#### 1. Create SSL Certificate (ACM)

```bash
# Use AWS Certificate Manager (free)
# Create certificate in AWS Console for:
# - amira.example.com
# - www.amira.example.com

# Or via CLI:
aws acm request-certificate \
  --domain-name amira.example.com \
  --subject-alternative-names www.amira.example.com \
  --region us-east-1
```

#### 2. Update ALB Listener for HTTPS

```bash
aws elbv2 modify-listener \
  --listener-arn [LISTENER_ARN] \
  --protocol HTTPS \
  --port 443 \
  --certificates CertificateArn=[CERT_ARN]
```

#### 3. Create Route 53 DNS Records

```bash
# Use Route 53 to create ALIAS records pointing to ALB
# amira.example.com → ALB DNS
# www.amira.example.com → ALB DNS
```

### Phase 7: CloudFront (Optional)

```bash
# Create distribution for S3
aws cloudfront create-distribution \
  --distribution-config '{
    "CallerReference": "'$(date +%s)'",
    "Comment": "Amira static and media content",
    "Origins": {
      "Quantity": 1,
      "Items": [{
        "Id": "myS3Origin",
        "DomainName": "amira-prod-storage.s3.amazonaws.com",
        "S3OriginConfig": {
          "OriginAccessIdentity": ""
        }
      }]
    },
    "DefaultCacheBehavior": {
      "TargetOriginId": "myS3Origin",
      "ViewerProtocolPolicy": "redirect-to-https",
      "ForwardedValues": {
        "QueryString": false
      }
    },
    "Enabled": true
  }'
```

### Phase 8: Monitoring & Logging

#### 1. Setup CloudWatch

```bash
# Enable monitoring in RDS console
# Enable detailed CloudWatch monitoring for EC2
# Setup CloudWatch alarms for:
# - CPU utilization > 80%
# - Memory utilization
# - Database connections
# - Error rates
```

#### 2. Setup Application Logging

```bash
# Logs automatically go to CloudWatch from Docker
# Configure log groups in CloudWatch
# Create dashboards for monitoring
```

## 🔍 Verification Checklist

After deployment:

- [ ] Application is accessible via HTTPS
- [ ] Static files load from S3/CloudFront
- [ ] Database connections working
- [ ] Redis cache working
- [ ] Emails sending via SES
- [ ] Admin panel accessible
- [ ] User registration working
- [ ] Article creation working
- [ ] Logs being captured
- [ ] Auto-scaling working under load

## 📊 Cost Estimation (Free Tier)

| Service | Free Tier | Monthly Cost |
|---------|-----------|--------------|
| RDS PostgreSQL | 750 hrs/mo | $0 (12 months) |
| EC2 t2.micro | 750 hrs/mo | $0 (12 months) |
| S3 Storage | 5 GB | $0 (~$0.10 per 1GB) |
| CloudFront | 1 TB/mo | Minimal |
| Route53 | | $0.50/zone |
| **Total** | | **~$1/month** |

*After free tier: ~$40-60/month with auto-scaling*

## 🚨 Security Best Practices

1. **Enable MFA** on AWS account
2. **Store secrets** in AWS Secrets Manager
3. **Use IAM roles** instead of access keys (when possible)
4. **Enable VPC flow logs**
5. **Enable S3 bucket versioning and encryption**
6. **Regular database backups**
7. **Enable CloudTrail** for audit logging
8. **Use WAF** for DDoS protection (optional)

## 🔄 Continuous Deployment

### GitHub Actions to AWS

```yaml
# .github/workflows/deploy.yml
name: Deploy to AWS

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Build and push Docker image
        run: |
          docker build -t amira:latest .
          # Push to ECR
      - name: Deploy to ECS
        run: |
          # Update ECS service
```

## 📝 Maintenance Tasks

### Weekly
- Review CloudWatch metrics
- Check error logs
- Monitor database size

### Monthly
- Review costs
- Check for updates
- Test disaster recovery

### Quarterly
- Audit security
- Performance optimization
- Capacity planning

---

**Note**: This guide covers basic deployment. For production-grade setup, consider:
- Multi-AZ deployment
- Database read replicas
- Advanced monitoring
- WAF configuration
- Disaster recovery procedures

For more information: https://docs.aws.amazon.com/
