// Jenkinsfile : le même pipeline que image.yml, pour Jenkins
pipeline {
    agent any                                        // n'importe quelle machine Jenkins avec Docker

    environment {
        IMAGE = 'rihabezidani/certichain-web'
    }

    stages {
        stage('Récupérer le code') {
            steps { checkout scm }                   // GIT_COMMIT contient alors l'identifiant du commit
        }
        stage('Construire') {
            steps { sh 'docker build --build-arg VERSION=$GIT_COMMIT -t $IMAGE:$GIT_COMMIT .' }
        }
        stage('Publier') {
            steps {
                // identifiants Docker Hub enregistrés dans Jenkins sous le nom « dockerhub »
                withCredentials([usernamePassword(credentialsId: 'dockerhub',
                                 usernameVariable: 'DH_USER', passwordVariable: 'DH_TOKEN')]) {
                    sh 'echo $DH_TOKEN | docker login -u $DH_USER --password-stdin'
                    sh 'docker push $IMAGE:$GIT_COMMIT'
                }
            }
        }
    }
}