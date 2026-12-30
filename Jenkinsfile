pipeline {
    agent any
    environment {
        DOCKERHUB_USER = '<YOUR_DOCKERHUB_USER>'
        IMAGE_NAME     = 'flask-hello-world'
    }
    stages {
        stage('Checkout') {
            steps { checkout scm }
        }
        stage('Lint') {
            steps { sh 'flake8 app.py --max-line-length=120 || true' }
        }
        stage('Build & Push Docker Image') {
            steps {
                withCredentials([usernamePassword(credentialsId: 'dockerhub-creds',
                    usernameVariable: 'DH_USER', passwordVariable: 'DH_PASS')]) {
                    sh '''
                      echo "$DH_PASS" | docker login -u "$DH_USER" --password-stdin
                      docker build -t ${DH_USER}/${IMAGE_NAME}:${BUILD_NUMBER} -t ${DH_USER}/${IMAGE_NAME}:latest .
                      docker push ${DH_USER}/${IMAGE_NAME}:${BUILD_NUMBER}
                      docker push ${DH_USER}/${IMAGE_NAME}:latest
                    '''
                }
            }
        }
        stage('Deploy to Kubernetes') {
            steps {
                withCredentials([file(credentialsId: 'k8s-kubeconfig', variable: 'KUBECONFIG')]) {
                    sh '''
                      kubectl apply -f k8s/deployment.yaml
                      kubectl apply -f k8s/service.yaml
                      kubectl set image deployment/flask-hello-world flask=${DOCKERHUB_USER}/${IMAGE_NAME}:${BUILD_NUMBER}
                      kubectl rollout status deployment/flask-hello-world --timeout=180s
                    '''
                }
            }
        }
    }
}