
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

        // 1. Checkout source code
        stage('Checkout') {
            steps {
                echo 'Checking out source code from GitHub...'
                checkout scm
            }
        }

        // 2. Install Python dependencies
        stage('Install Dependencies') {
            steps {
                echo 'Installing Python dependencies...'
                bat 'python --version'
                bat 'python -m pip install --upgrade pip'
                bat 'python -m pip install -r requirements.txt'
            }
        }

        // 3. Build and test application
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

        // 4. SonarQube code analysis
        stage('SonarQube Analysis') {
            steps {
                echo 'Running SonarQube code analysis...'

                script {
                    def scannerHome = tool 'SonarScanner'

                    withCredentials([
                        string(
                            credentialsId: 'sonarqube-token',
                            variable: 'SONAR_TOKEN'
                        )
                    ]) {
                        withSonarQubeEnv('SonarQube') {
                            bat """
                                "${scannerHome}\\bin\\sonar-scanner.bat" -Dsonar.token=%SONAR_TOKEN%
                            """
                        }
                    }
                }
            }
        }

        // 5. Check SonarQube Quality Gate
        stage('Quality Gate') {
            steps {
                echo 'Waiting for SonarQube Quality Gate result...'

                timeout(time: 5, unit: 'MINUTES') {
                    script {
                        def qualityGate = waitForQualityGate()

                        echo "Quality Gate Status: ${qualityGate.status}"

                        if (qualityGate.status != 'OK') {
                            error 'Pipeline stopped: SonarQube Quality Gate failed!'
                        }
                    }
                }
            }
        }

        // 6. Build Docker image
        stage('Docker Build') {
            steps {
                echo 'Building Docker image...'

                bat '''
                    docker build ^
                    -t "%IMAGE_NAME%:latest" ^
                    -t "%IMAGE_NAME%:%BUILD_NUMBER%" .
                '''
            }
        }

        // 7. Push image to DockerHub
        stage('Push to DockerHub') {
            steps {
                echo 'Checking DockerHub credentials and pushing images...'

                withCredentials([
                    usernamePassword(
                        credentialsId: 'dockerhub-credentials',
                        usernameVariable: 'DOCKER_USER',
                        passwordVariable: 'DOCKER_PASS'
                    )
                ]) {

                    powershell '''
                        Write-Host "Checking DockerHub credentials..."

                        Write-Host "Docker username received: $env:DOCKER_USER"

                        $hasPassword = -not [string]::IsNullOrWhiteSpace($env:DOCKER_PASS)

                        Write-Host "Docker PAT received: $hasPassword"
                        Write-Host "Docker PAT length: $($env:DOCKER_PASS.Length)"

                        if (-not $hasPassword) {
                            throw "DockerHub PAT is missing"
                        }

                        if ([string]::IsNullOrWhiteSpace($env:DOCKER_USER)) {
                            throw "DockerHub username is missing"
                        }

                        $password = $env:DOCKER_PASS.Trim()

                        $password | docker login `
                            --username $env:DOCKER_USER `
                            --password-stdin

                        if ($LASTEXITCODE -ne 0) {
                            throw "DockerHub login failed"
                        }

                        Write-Host "DockerHub login successful"
                    '''

                    bat 'docker push "%IMAGE_NAME%:latest"'

                    bat 'docker push "%IMAGE_NAME%:%BUILD_NUMBER%"'

                    bat 'docker logout'
                }
            }
        }

        // 8. Deploy application locally
        stage('Deploy Locally') {
            steps {
                echo 'Deploying application locally...'

                bat 'docker rm -f student-api 2>NUL || exit /b 0'

                bat '''
                    docker run -d ^
                    --name student-api ^
                    -p 5000:5000 ^
                    --restart unless-stopped ^
                    "%IMAGE_NAME%:latest"
                '''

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

    // Pipeline completion messages
    post {
        success {
            echo 'SUCCESS: CI/CD Pipeline completed successfully!'
            echo 'Python tests passed.'
            echo 'SonarQube analysis passed.'
            echo 'Quality Gate passed.'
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
