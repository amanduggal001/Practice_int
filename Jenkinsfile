pipeline {
    agent any

    environment {
        IMAGE_NAME      = "your-dockerhub-username/fastapi-cicd"
        IMAGE_TAG       = "${BUILD_NUMBER}"
        DOCKER_REGISTRY = "docker.io"
        KUBECONFIG_ID   = "kubeconfig-credentials"   // Jenkins credential ID
        DOCKER_CREDS_ID = "dockerhub-credentials"    // Jenkins credential ID
    }

    stages {

        // ── Stage 1: Checkout ──────────────────────────────────────────────
        stage('Checkout') {
            steps {
                echo "Checking out source code..."
                checkout scm
            }
        }

        // ── Stage 2: Install & Test ────────────────────────────────────────
        stage('Install & Test') {
            steps {
                echo "Installing dependencies and running tests..."
                sh '''
                    python3 -m venv venv
                    . venv/bin/activate
                    pip install --quiet -r requirements.txt
                    pytest tests/ -v --tb=short
                '''
            }
            post {
                always {
                    echo "Test stage complete."
                }
                failure {
                    error "Tests failed — aborting pipeline."
                }
            }
        }

        // ── Stage 3: Build Docker Image ────────────────────────────────────
        stage('Build Docker Image') {
            steps {
                echo "Building Docker image: ${IMAGE_NAME}:${IMAGE_TAG}"
                sh "docker build -t ${IMAGE_NAME}:${IMAGE_TAG} -t ${IMAGE_NAME}:latest ."
            }
        }

        // ── Stage 4: Push to Docker Hub ────────────────────────────────────
        stage('Push to Docker Hub') {
            steps {
                echo "Pushing image to Docker Hub..."
                withCredentials([usernamePassword(
                    credentialsId: "${DOCKER_CREDS_ID}",
                    usernameVariable: 'DOCKER_USER',
                    passwordVariable: 'DOCKER_PASS'
                )]) {
                    sh '''
                        echo "$DOCKER_PASS" | docker login -u "$DOCKER_USER" --password-stdin
                        docker push ${IMAGE_NAME}:${IMAGE_TAG}
                        docker push ${IMAGE_NAME}:latest
                    '''
                }
            }
        }

        // ── Stage 5: Deploy to Kubernetes ─────────────────────────────────
        stage('Deploy to Kubernetes') {
            steps {
                echo "Deploying to Kubernetes cluster..."
                withCredentials([file(
                    credentialsId: "${KUBECONFIG_ID}",
                    variable: 'KUBECONFIG'
                )]) {
                    sh '''
                        # Patch image tag in deployment
                        sed -i "s|IMAGE_TAG_PLACEHOLDER|${IMAGE_TAG}|g" k8s/deployment.yaml

                        # Apply all manifests
                        kubectl apply -f k8s/deployment.yaml
                        kubectl apply -f k8s/service.yaml

                        # Wait for rollout to complete
                        kubectl rollout status deployment/fastapi-cicd --timeout=120s
                    '''
                }
            }
        }
    }

    post {
        success {
            echo "Pipeline succeeded! Image ${IMAGE_NAME}:${IMAGE_TAG} is live."
        }
        failure {
            echo "Pipeline FAILED. Check the logs above for details."
        }
        always {
            // Clean up local Docker images to save disk
            sh "docker rmi ${IMAGE_NAME}:${IMAGE_TAG} || true"
            cleanWs()
        }
    }
}
