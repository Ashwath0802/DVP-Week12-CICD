
pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    environment {
        IMAGE_NAME = 'ashwath0803/dvp-week12-cicd'
    }

    stages {

        stage('Checkout') {
            steps {
                echo 'Checking out source code from GitHub...'
                checkout scm
            }
        }

        stage('Install Dependencies') {
            steps {
                echo 'Installing Python dependencies...'
                bat 'python --version'
                bat 'python -m pip install -r requirements.txt'
            }
        }

        stage('Build and Test') {
            steps {
                echo 'Running application tests...'
                bat 'python -m pytest -v --junitxml=test-results.xml'
            }

            post {
                always {
                    junit allowEmptyResults: true,
                          testResults: 'test-results.xml'
                }
            }
        }

        stage('SonarQube Analysis') {
            steps {
                echo 'Running SonarQube code analysis...'

                script {
                    def scannerHome = tool 'SonarScanner'

                    withSonarQubeEnv('SonarQube') {
                        bat "\"${scannerHome}\\bin\\sonar-scanner.bat\""
                    }
                }
            }
        }

        stage('Quality Gate') {
            steps {
                echo 'Waiting for SonarQube Quality Gate result...'

                timeout(time: 5, unit: 'MINUTES') {
                    script {
                        def qualityGate = waitForQualityGate()

                        echo "Quality Gate Status: ${qualityGate.status}"

                        if (qualityGate.status != 'OK') {
                            error "Pipeline stopped: SonarQube Quality Gate failed!"
                        }
                    }
                }
            }
        }

        stage('Docker Build') {
            steps {
                echo 'Building Docker image...'

                bat 'docker build -t "%IMAGE_NAME%:latest" -t "%IMAGE_NAME%:%BUILD_NUMBER%" .'
            }
        }

        stage('Push to DockerHub') {
            steps {
                echo 'Logging in and pushing Docker images to DockerHub...'

                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_PASS'
                    )
                ]) {
                    bat 'echo %DOCKER_PASS%| docker login --username %DOCKER_USER% --password-stdin'

                    bat 'docker push "%IMAGE_NAME%:latest"'

                    bat 'docker push "%IMAGE_NAME%:%BUILD_NUMBER%"'

                    bat 'docker logout'
                }
            }
        }

        stage('Deploy Locally') {
            steps {
                echo 'Deploying application locally...'

                bat 'docker rm -f student-api 2>NUL || exit /b 0'

                bat 'docker run -d --name student-api -p 5000:5000 --restart unless-stopped "%IMAGE_NAME%:latest"'

                echo 'Checking application health...'

                powershell '''
                    $attempt = 0

                    do {
                        try {
                            $response = Invoke-RestMethod `
                                -Uri "http://localhost:5000/health" `
                                -TimeoutSec 5

                            if ($response.status -eq "healthy") {
                                Write-Host "Application is healthy!"
                                exit 0
                            }
                        }
                        catch {
                            Start-Sleep -Seconds 2
                        }

                        $attempt++
                    } while ($attempt -lt 15)

                    throw "Application health check failed!"
                '''
            }
        }
    }

    post {
        success {
            echo 'SUCCESS: CI/CD Pipeline completed successfully!'
            echo 'SonarQube analysis passed.'
            echo 'Docker image pushed to DockerHub.'
            echo 'Application deployed locally.'
        }

        failure {
            echo 'FAILURE: CI/CD Pipeline failed. Check the stage logs.'
        }

        always {
            echo 'CI/CD Pipeline execution finished.'
        }
    }
}
