#!/bin/sh
# Copies the minikube client certificate and writes a kubeconfig that uses
# minikube's address on the Docker network, for the Jenkins container to mount.
set -e
cd "$(dirname "$0")"
IP=$(minikube ip)
mkdir -p minikube
cp ~/.minikube/ca.crt ~/.minikube/profiles/minikube/client.crt ~/.minikube/profiles/minikube/client.key minikube/
cat > minikube/kubeconfig <<KCFG
apiVersion: v1
kind: Config
clusters:
  - name: minikube
    cluster: { server: "https://${IP}:8443", certificate-authority: /minikube/ca.crt }
users:
  - name: jenkins
    user: { client-certificate: /minikube/client.crt, client-key: /minikube/client.key }
contexts:
  - name: minikube
    context: { cluster: minikube, user: jenkins }
current-context: minikube
KCFG
[ -f .env ] || echo "JENKINS_ADMIN_PASSWORD=$(openssl rand -base64 18)" > .env
echo "minikube at ${IP}; kubeconfig written to jenkins/minikube/"
