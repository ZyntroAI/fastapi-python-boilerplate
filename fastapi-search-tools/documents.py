# documents.py
DOCUMENTS = [
    {"id": 0, "title": "SSL Configuration Guide", "text": "How to configure SSL certificates for the production server using Nginx and Let's Encrypt."},
    {"id": 1, "title": "Backup Policy v2", "text": "Daily automated backups run at 2 AM UTC. Retention is 30 days for full backups, 7 days for incremental."},
    {"id": 2, "title": "Backup Schedule", "text": "Backups are scheduled nightly. Weekly full backups on Sunday, daily incremental on other days."},
    {"id": 3, "title": "Employee Onboarding Checklist", "text": "New hire checklist: laptop setup, email account, VPN access, HR paperwork, and team introduction."},
    {"id": 4, "title": "VPN Access Setup", "text": "Steps to request and configure VPN access for remote employees using the corporate gateway."},
    {"id": 5, "title": "Database Migration Plan", "text": "PostgreSQL migration from v13 to v16 using pg_upgrade with minimal downtime strategy."},
    {"id": 6, "title": "Incident Response Playbook", "text": "Steps for handling production incidents: detection, triage, communication, resolution, post-mortem."},
    {"id": 7, "title": "Docker Deployment Guide", "text": "Containerizing services with Docker, multi-stage builds, and pushing to the registry."},
    {"id": 8, "title": "Kubernetes Cluster Setup", "text": "Bootstrapping a K8s cluster with kubeadm, configuring networking, and installing ingress."},
    {"id": 9, "title": "Monitoring with Prometheus", "text": "Setting up Prometheus and Grafana for metrics collection, alerting, and dashboards."},
]

# Duplicate the list to simulate 100 documents for demo purposes
DOCUMENTS = (DOCUMENTS * 10)[:100]
for i, doc in enumerate(DOCUMENTS):
    doc["id"] = i