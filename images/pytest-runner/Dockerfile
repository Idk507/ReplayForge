# Minimal Python + pinned pytest for ReplayForge sandbox runs.
# Base pinned by digest (observed 2026-11-10 for python:3.12-slim).
FROM python@sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b

ENV PYTHONDONTWRITEBYTECODE=1 PIP_DISABLE_PIP_VERSION_CHECK=1

# Wheels come from the hash-verified local wheelhouse; nothing is fetched here.
COPY wheelhouse/ /opt/wheelhouse/
COPY requirements.txt /opt/requirements.txt
RUN pip install --no-index --find-links /opt/wheelhouse --require-hashes         -r /opt/requirements.txt     && rm -rf /root/.cache

# Unprivileged workload user matching the uid observed in the default sandbox.
RUN useradd --uid 1000 --create-home --shell /bin/sh sandbox     && mkdir -p /sandbox /workspace/repo     && chown sandbox:sandbox /sandbox /workspace /workspace/repo
USER sandbox
WORKDIR /sandbox
