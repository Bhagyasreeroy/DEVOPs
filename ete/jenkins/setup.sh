#!/bin/sh
# Copies the minikube (profile "ete") client certificate and writes a kubeconfig
# that uses the cluster's address on the Docker network, for Jenkins to mount.
set -e
cd "$(dirname "$0")"
PROFILE=ete
IP=$(minikube -p $PROFILE ip)
mkdir -p minikube
cp ~/.minikube/ca.crt ~/.minikube/profiles/$PROFILE/client.crt ~/.minikube/profiles/$PROFILE/client.key minikube/
cat > minikube/kubeconfig <<KCFG
apiVersion: v1
kind: Config
clusters:
  - name: ete
    cluster: { server: "https://${IP}:8443", certificate-authority: /minikube/ca.crt }
users:
  - name: jenkins
    user: { client-certificate: /minikube/client.crt, client-key: /minikube/client.key }
contexts:
  - name: ete
    context: { cluster: ete, user: jenkins }
current-context: ete
KCFG
# .env holds the Jenkins admin password and the Docker Hub access token.
# It is git-ignored; DOCKERHUB_TOKEN must be filled in by hand.
if [ ! -f .env ]; then
  echo "JENKINS_ADMIN_PASSWORD=$(openssl rand -base64 18)" > .env
  echo "DOCKERHUB_USER=eersay" >> .env
  echo "DOCKERHUB_TOKEN=" >> .env
fi
echo "cluster at ${IP}; kubeconfig written to jenkins/minikube/"
