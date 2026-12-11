pipeline {
   agent any
   triggers {
       pollSCM('H/5 * * * *')
       cron('TZ=Asia/Seoul\n0 15 * * 1-5')gir
   }
   stages {
       stage('Windows 실행 확인') {
           steps {
               echo 'Jenkinsfile loaded from GitHub'
               bat 'whoami'
               bat '"C:\\Users\\comes\\AppData\\Local\\Programs\\Python\\Python313\\python.exe" --version'
           }
       }
       stage('가상환경 준비') {
           steps {
               bat '"C:\\Users\\comes\\AppData\\Local\\Programs\\Python\\Python313\\python.exe" -m venv .venv'
               bat '.venv\\Scripts\\python.exe --version'
               bat '.venv\\Scripts\\python.exe -m pip install -r requirements.txt'
           }
       }
       stage('전체 테스트 실행') {
           steps {
               bat '.venv\\Scripts\\python.exe -m pytest -v tests/ --junitxml=reports/junit.xml --alluredir=reports/allure-results --clean-alluredir'
           }
           post {
               always {
                   junit testResults: 'reports/junit.xml'
                   allure commandline: 'allure-3', results: [[path: 'reports/allure-results']]
               }
           }
       }
   }
}