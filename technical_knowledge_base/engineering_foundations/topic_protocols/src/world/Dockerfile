# proto-world:2, the one container in which every computer of the protocols course lives (README.md).
# Build (the only step that uses the internet), from this folder:  docker build -t proto-world:2 .
FROM debian:trixie-20261218-slim@sha256:faa19aad47c2bab02ff384beff2e98af8a452d6a089015a639b502e123d48979
RUN apt-get update && apt-get install -y --no-install-recommends \
      python3 python3-venv ca-certificates procps iproute2 iputils-ping traceroute tcpdump nftables conntrack ethtool \
      nginx libnginx-mod-stream curl openssl openssh-client openssh-server bind9-dnsutils unbound netcat-openbsd rsync tmux \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt /opt/requirements.txt
RUN python3 -m venv /opt/venv && /opt/venv/bin/pip install --no-cache-dir -r /opt/requirements.txt && /opt/venv/bin/pip freeze > /opt/versions_pip.txt
RUN useradd -m -s /bin/bash ana && mkdir -p /run/sshd && dpkg-query -W -f '${Package} ${Version}\n' nginx libnginx-mod-stream curl openssl openssh-server iproute2 nftables tcpdump conntrack bind9-dnsutils traceroute iputils-ping unbound python3 rsync tmux > /opt/versions_apt.txt
ENV PATH=/opt/venv/bin:/usr/sbin:/usr/bin:/sbin:/bin PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 LANG=C.UTF-8
WORKDIR /world
