FROM jenkins/jenkins:lts-jdk17
USER root
ARG TARGETARCH
# Docker CLI, kubectl and Helm for the pipeline stages
RUN apt-get update && apt-get install -y --no-install-recommends docker-cli curl git \
    && rm -rf /var/lib/apt/lists/* \
    && curl -fsSLo /usr/local/bin/kubectl "https://dl.k8s.io/release/v1.37.3/bin/linux/${TARGETARCH}/kubectl" \
    && chmod +x /usr/local/bin/kubectl \
    && curl -fsSL "https://get.helm.sh/helm-v4.3.2-linux-${TARGETARCH}.tar.gz" | tar -xz -C /tmp \
    && mv /tmp/linux-${TARGETARCH}/helm /usr/local/bin/helm \
    && git config --system --add safe.directory '*'   # workspace may be owned by another uid
USER jenkins
RUN jenkins-plugin-cli --plugins \
    workflow-aggregator git github pipeline-stage-view pipeline-graph-view \
    configuration-as-code job-dsl timestamper credentials-binding
ENV JAVA_OPTS="-Djenkins.install.runSetupWizard=false"
ENV CASC_JENKINS_CONFIG=/var/jenkins_home/casc.yaml
COPY casc.yaml /var/jenkins_home/casc.yaml
