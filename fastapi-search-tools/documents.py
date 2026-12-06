# documents.py
DOCUMENTS = [
    {
        "id": 0,
        "title": {"en": "SSL Configuration Guide", "th": "คู่มือการตั้งค่า SSL"},
        "text": {
            "en": "How to configure SSL certificates for the production server using Nginx and Let's Encrypt.",
            "th": "วิธีตั้งค่าใบรับรอง SSL สำหรับเซิร์ฟเวอร์โปรดักชันด้วย Nginx และ Let's Encrypt",
        },
    },
    {
        "id": 1,
        "title": {"en": "Backup Policy v2", "th": "นโยบายสำรองข้อมูล v2"},
        "text": {
            "en": "Daily automated backups run at 2 AM UTC. Retention is 30 days for full backups, 7 days for incremental.",
            "th": "ระบบสำรองข้อมูลอัตโนมัติทำงานทุกวันเวลา 02:00 UTC เก็บไว้ 30 วันสำหรับ full backup และ 7 วันสำหรับ incremental",
        },
    },
    {
        "id": 2,
        "title": {"en": "Backup Schedule", "th": "ตารางเวลาสำรองข้อมูล"},
        "text": {
            "en": "Backups are scheduled nightly. Weekly full backups on Sunday, daily incremental on other days.",
            "th": "สำรองข้อมูลทุกคืน full backup ทุกวันอาทิตย์ และ incremental ทุกวันอื่น ๆ",
        },
    },
    {
        "id": 3,
        "title": {"en": "Employee Onboarding Checklist", "th": "เช็กลิสต์พนักงานใหม่"},
        "text": {
            "en": "New hire checklist: laptop setup, email account, VPN access, HR paperwork, and team introduction.",
            "th": "เช็กลิสต์พนักงานใหม่: ติดตั้งแล็ปท็อป บัญชีอีเมล สิทธิ์ VPN เอกสาร HR และแนะนำทีม",
        },
    },
    {
        "id": 4,
        "title": {"en": "VPN Access Setup", "th": "การตั้งค่าสิทธิ์ VPN"},
        "text": {
            "en": "Steps to request and configure VPN access for remote employees using the corporate gateway.",
            "th": "ขั้นตอนการขอและตั้งค่าสิทธิ์ VPN สำหรับพนักงานรีโมทผ่านเกตเวย์ขององค์กร",
        },
    },
    {
        "id": 5,
        "title": {"en": "Database Migration Plan", "th": "แผนการย้ายฐานข้อมูล"},
        "text": {
            "en": "PostgreSQL migration from v13 to v16 using pg_upgrade with minimal downtime strategy.",
            "th": "การย้าย PostgreSQL จาก v13 เป็น v16 ด้วย pg_upgrade โดยลด downtime ให้น้อยที่สุด",
        },
    },
    {
        "id": 6,
        "title": {"en": "Incident Response Playbook", "th": "คู่มือรับมือเหตุการณ์"},
        "text": {
            "en": "Steps for handling production incidents: detection, triage, communication, resolution, post-mortem.",
            "th": "ขั้นตอนรับมือเหตุการณ์ในโปรดักชัน: ตรวจจับ คัดแยก สื่อสาร แก้ไข และสรุปบทเรียน",
        },
    },
    {
        "id": 7,
        "title": {"en": "Docker Deployment Guide", "th": "คู่มือ deploy ด้วย Docker"},
        "text": {
            "en": "Containerizing services with Docker, multi-stage builds, and pushing to the registry.",
            "th": "การทำ container ด้วย Docker, multi-stage build และ push ขึ้น registry",
        },
    },
    {
        "id": 8,
        "title": {"en": "Kubernetes Cluster Setup", "th": "การตั้งค่า Kubernetes Cluster"},
        "text": {
            "en": "Bootstrapping a K8s cluster with kubeadm, configuring networking, and installing ingress.",
            "th": "การสร้าง K8s cluster ด้วย kubeadm ตั้งค่า networking และติดตั้ง ingress",
        },
    },
    {
        "id": 9,
        "title": {"en": "Monitoring with Prometheus", "th": "การมอนิเตอร์ด้วย Prometheus"},
        "text": {
            "en": "Setting up Prometheus and Grafana for metrics collection, alerting, and dashboards.",
            "th": "การตั้งค่า Prometheus และ Grafana สำหรับเก็บ metrics, alert และ dashboard",
        },
    },
]

# Simulate 100 docs
DOCUMENTS = (DOCUMENTS * 10)[:100]
for i, doc in enumerate(DOCUMENTS):
    doc["id"] = i