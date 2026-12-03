pipeline {
  agent { label 'portfolio-local' }
  options { disableConcurrentBuilds(); skipDefaultCheckout(true) }
  stages {
    stage('Checkout') { steps { checkout scm } }
    stage('Test') { steps { sh '''set -eu
      python3 -m venv .venv
      .venv/bin/pip install -r requirements-dev.txt
      mkdir -p reports
      .venv/bin/python -m pytest --cov=app --junitxml=reports/tests.xml
    ''' } }
    stage('Build') { steps { script {
      env.IMAGE_TAG = sh(script: 'git rev-parse --short=12 HEAD', returnStdout: true).trim() + '-' + env.BUILD_NUMBER
      sh 'docker build -t "health-api:$IMAGE_TAG" .'
    } } }
    stage('Scan') { steps { sh 'trivy image --severity HIGH,CRITICAL --exit-code 1 --format json --output reports/trivy.json "health-api:$IMAGE_TAG"' } }
    stage('Deploy and check') { steps { sh 'bash scripts/deploy.sh "$IMAGE_TAG"' } }
  }
  post { always { archiveArtifacts artifacts: 'reports/*', allowEmptyArchive: true } }
}
