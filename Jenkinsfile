pipeline {
    agent { label 'fa23bai023-agent' }

    options {
        timestamps()
        buildDiscarder(logRotator(numToKeepStr: '30'))
        disableConcurrentBuilds()
    }

    environment {
        STUDENT_NAME       = 'Muhammad Usman'
        REGISTRATION_NO    = 'FA23-BAI-023'
        PROJECT_TITLE      = 'DevOps Assignment 03 - Assignment Submission Portal'
        REPORT_RECEIVER    = 'http://host.docker.internal:5001/report'
        PYTHONUNBUFFERED   = '1'
        PIP_DISABLE_PIP_VERSION_CHECK = '1'
    }

    stages {
        stage('1. Checkout Source') {
            steps {
                checkout scm
                sh '''
                    echo "Repository : $(git config --get remote.origin.url)"
                    echo "Branch     : $(git rev-parse --abbrev-ref HEAD)"
                    git rev-parse HEAD > commit_sha.txt
                    echo "Commit     : $(cat commit_sha.txt)"
                '''
            }
        }

        stage('2. Prepare Python Environment') {
            steps {
                sh '''
                    python3 --version
                    python3 -m pip --version
                    git --version
                    java -version 2>&1 | head -n 1
                '''
            }
        }

        stage('3. Install Dependencies') {
            steps {
                sh '''
                    python3 -m pip install --quiet -r requirements.txt
                    python3 -c "import flask, pytest; print('Flask', flask.__version__)"
                '''
            }
        }

        stage('4. Run Automated Tests') {
            steps {
                sh '''
                    set +e
                    set -o pipefail
                    python3 -m pytest -v \
                        --json-report --json-report-file=pytest-results.json \
                        --junitxml=test-results.xml 2>&1 | tee pytest-output.txt
                    echo $? > pytest-exit-code.txt
                    set +o pipefail
                    set -e
                    echo "pytest exit code: $(cat pytest-exit-code.txt)"
                '''
            }
        }

        stage('5. Generate Test Reports') {
            steps {
                sh '''
                    python3 scripts/generate_report.py
                    echo "--- testreport.json ---"
                    cat testreport.json
                '''
            }
        }

        stage('6. Publish JUnit Results') {
            steps {
                junit allowEmptyResults: true, testResults: 'test-results.xml'
            }
        }

        stage('7. Send Report To Receiver') {
            steps {
                sh '''
                    python3 send_report.py || echo "WARNING: report receiver was not reachable"
                '''
            }
        }

        stage('8. Archive Artifacts') {
            steps {
                archiveArtifacts artifacts: 'pytest-results.json, test-results.xml, pytest-exit-code.txt, testreport.json, commit_sha.txt, pytest-output.txt', allowEmptyArchive: true, fingerprint: true
            }
        }
    }

    post {
        always {
            junit allowEmptyResults: true, testResults: 'test-results.xml'
            archiveArtifacts artifacts: 'pytest-results.json, test-results.xml, pytest-exit-code.txt, testreport.json, commit_sha.txt, pytest-output.txt', allowEmptyArchive: true, fingerprint: true
            script {
                // A failed test suite must fail the build, even when every
                // reporting stage managed to run.
                if (fileExists('pytest-exit-code.txt')) {
                    def exitCode = readFile('pytest-exit-code.txt').trim()
                    if (exitCode != '0') {
                        currentBuild.result = 'FAILURE'
                    }
                }
            }
        }
        success {
            echo 'Pipeline finished: automated tests passed.'
        }
        failure {
            echo 'Pipeline finished: automated tests failed. Reports were still archived.'
        }
    }
}
