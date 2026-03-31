# FastAPI + Jenkins + Kubernetes CI/CD Project

## Project Structure

```
fastapi-cicd/
├── app/
│   ├── __init__.py
│   ├── main.py          # FastAPI app entry point
│   └── routes.py        # API routes
├── tests/
│   └── test_main.py     # Pytest tests
├── k8s/
│   ├── deployment.yaml  # K8s Deployment
│   └── service.yaml     # K8s Service
├── Dockerfile
├── Jenkinsfile          # Jenkins pipeline definition
├── requirements.txt
└── .dockerignore
```

---

## Step-by-Step Implementation Guide

---

### STEP 1 — Set Up the Project Locally

```bash
# Clone or create the project
git init fastapi-cicd && cd fastapi-cicd

# Create a virtual environment and install deps
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run the app locally
uvicorn app.main:app --reload
# Visit: http://localhost:8000/docs
```

---

### STEP 2 — Run Tests Locally

```bash
pytest tests/ -v
```
All 4 tests should pass before pushing.

---

### STEP 3 — Push to GitHub

```bash
git add .
git commit -m "Initial FastAPI CI/CD project"
git remote add origin https://github.com/YOUR_USERNAME/fastapi-cicd.git
git push -u origin main
```

---

### STEP 4 — Install and Configure Jenkins

```bash
# Install Jenkins (Ubuntu/Debian)
sudo apt update
sudo apt install -y openjdk-17-jdk
wget -q -O - https://pkg.jenkins.io/debian/jenkins.io.key | sudo apt-key add -
sudo sh -c 'echo deb http://pkg.jenkins.io/debian-stable binary/ > /etc/apt/sources.list.d/jenkins.list'
sudo apt update && sudo apt install -y jenkins
sudo systemctl start jenkins

# Get initial admin password
sudo cat /var/lib/jenkins/secrets/initialAdminPassword
# Open: http://localhost:8080 and follow the setup wizard
```

Required Jenkins plugins (install via Manage Jenkins > Plugins):
- Git plugin
- Docker Pipeline plugin
- Kubernetes CLI plugin
- Credentials Binding plugin
- Pipeline plugin

---

### STEP 5 — Add Jenkins Credentials

In Jenkins > Manage Jenkins > Credentials > Global:

1. **Docker Hub credentials**
   - Kind: Username with password
   - ID: `dockerhub-credentials`
   - Username: your Docker Hub username
   - Password: your Docker Hub password or access token

2. **Kubeconfig credentials**
   - Kind: Secret file
   - ID: `kubeconfig-credentials`
   - File: upload your ~/.kube/config file

---

### STEP 6 — Create Jenkins Pipeline Job

1. New Item > Pipeline > give it a name
2. Under Pipeline section:
   - Definition: Pipeline script from SCM
   - SCM: Git
   - Repository URL: your GitHub repo URL
   - Branch: main
   - Script Path: Jenkinsfile
3. Save

Optionally add a GitHub webhook to auto-trigger:
- GitHub repo > Settings > Webhooks > Add webhook
- Payload URL: http://YOUR_JENKINS_IP:8080/github-webhook/
- Content type: application/json
- Event: Just the push event

---

### STEP 7 — Update Image Name in Files

Replace `your-dockerhub-username` in:
- `Jenkinsfile` → `IMAGE_NAME` variable
- `k8s/deployment.yaml` → image field

---

### STEP 8 — Set Up Kubernetes Cluster

**Option A — Local (Minikube):**
```bash
minikube start
kubectl get nodes    # verify cluster is running
```

**Option B — Cloud (AWS EKS example):**
```bash
eksctl create cluster --name fastapi-cluster --region us-east-1 --nodes 2
aws eks update-kubeconfig --name fastapi-cluster --region us-east-1
```

If using cloud, change Service type in `k8s/service.yaml` from `NodePort` to `LoadBalancer`.

---

### STEP 9 — Install kubectl on Jenkins Server

```bash
sudo curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
kubectl version --client
```

---

### STEP 10 — Run the Pipeline

1. Go to your Jenkins job
2. Click "Build Now"
3. Watch the pipeline stages execute:
   - Checkout → Test → Build → Push → Deploy
4. After success, check your K8s cluster:

```bash
kubectl get pods
kubectl get service fastapi-cicd-service
# Access the app:
# NodePort:     http://<node-ip>:30080
# LoadBalancer: http://<external-ip>/docs
```

---

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | / | Root health message |
| GET | /health | Health check (used by K8s probes) |
| GET | /docs | Interactive Swagger UI |
| GET | /api/v1/items | List all items |
| POST | /api/v1/items | Create a new item |
| GET | /api/v1/items/{id} | Get item by ID |

---

## Common Troubleshooting

**Tests fail in Jenkins but pass locally:**
Make sure Jenkins has Python 3 and pip available. Install with `sudo apt install python3 python3-pip python3-venv`.

**Docker push fails:**
Verify the `dockerhub-credentials` ID matches exactly what's in your Jenkinsfile.

**kubectl: command not found in pipeline:**
Install kubectl on the Jenkins server (Step 9) or use the Kubernetes CLI plugin.

**Pods not starting:**
Check `kubectl describe pod <pod-name>` — usually an image pull error. Verify the image name and Docker Hub credentials.
