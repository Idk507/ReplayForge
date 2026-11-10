#!/bin/sh
# Build the runner image with the engine the OpenShell gateway uses (run in WSL/Linux).
# Usage: images/pytest-runner/build.sh  (from the repo root)
set -eu
here=$(dirname "$0")
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
cp "$here/Dockerfile" "$here/requirements.txt" "$stage/"
mkdir "$stage/wheelhouse"
cp artifacts/nebius-pytest-wheelhouse/*.whl "$stage/wheelhouse/"
docker build -t replayforge/pytest-runner:0.1.0 "$stage"
docker image inspect replayforge/pytest-runner:0.1.0 --format '{{.Id}}'
