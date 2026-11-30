FROM jenkins/jenkins:lts-jdk17
USER root
# Docker CLI so pipeline steps can build and run images through the host's Docker socket
RUN apt-get update && apt-get install -y --no-install-recommends docker-cli curl \
    && rm -rf /var/lib/apt/lists/*
USER jenkins
RUN jenkins-plugin-cli --plugins \
    workflow-aggregator git github pipeline-stage-view pipeline-graph-view \
    configuration-as-code job-dsl
ENV JAVA_OPTS="-Djenkins.install.runSetupWizard=false"
ENV CASC_JENKINS_CONFIG=/var/jenkins_home/casc.yaml
COPY casc.yaml /var/jenkins_home/casc.yaml
