# Isolated environment for BugsInPy / tqdm bug #1.
# Python 3.6.9 is the version specified in bugs/tqdm/1/bug.info.
# This container is ONLY for running the buggy target codebase — the EX04
# agent code itself runs on the host via uv.
FROM python:3.6-slim

RUN apt-get update && apt-get install -y \
    git \
    curl \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Clone the BugsInPy framework
WORKDIR /opt/bugsinpy
RUN git clone --depth 1 https://github.com/soarsmu/BugsInPy.git .

# Make BugsInPy framework binaries available
ENV PATH="/opt/bugsinpy/framework/bin:${PATH}"

# Workspace where the buggy tqdm repo will be checked out
WORKDIR /workspace

# Copy the setup script into the container
COPY scripts/setup_bug.sh /usr/local/bin/setup_bug.sh
RUN chmod +x /usr/local/bin/setup_bug.sh

CMD ["/bin/bash"]
