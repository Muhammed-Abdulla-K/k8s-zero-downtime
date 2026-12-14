# Zero-Downtime Deployments on Kubernetes (k3s) with CI/CD

A small Flask web app that runs as 3 replicas on a k3s (lightweight Kubernetes) cluster on AWS EC2. Every code push to `main` builds a Docker image, pushes it to Docker Hub and rolls it out to the cluster with no downtime. A bad release can be rolled back with one command.

## Architecture

Push to GitHub -> GitHub Actions (build image) -> Docker Hub -> SSH to EC2 -> kubectl apply -> k3s cluster (3 pods) -> Service -> Traefik Ingress -> Browser

## What is included

- k3s Kubernetes cluster on a single AWS EC2 instance
- Containerized Python (Flask) app, image stored on Docker Hub
- Deployment with 3 replicas and a rolling update strategy
- Readiness and liveness probes on the /health endpoint
- Service and Traefik Ingress as the public entry point
- ConfigMap for settings and a Kubernetes Secret for the API key
- GitHub Actions pipeline: build, push, deploy
- One-command rollback

## How the zero-downtime rollout works

- `maxUnavailable: 0` and `maxSurge: 1`: a new pod starts and becomes ready before an old pod is removed
- Readiness probe: traffic only goes to pods that pass /health
- `preStop` pause of 10 seconds: an old pod keeps serving while the ingress stops sending it traffic

To test it, I sent a request every 0.5 seconds during a rollout and watched the status codes. After the preStop fix (see Problems I solved), every response in my test was 200.

![Rolling update with no failed requests](docs/rolling-update.png)

## Pipeline

Each push builds an image tagged with the run number (for example build-5), pushes it to Docker Hub, then connects to the server over SSH and applies the Kubernetes files.

![GitHub Actions pipeline](docs/pipeline.png)

![Three running pods](docs/pods.png)

## Rollback

List the release history:

    kubectl rollout history deployment/webapp

Go back to the previous version:

    kubectl rollout undo deployment/webapp

The app shows its version, so the change is visible in the browser (build-7 back to build-5). Version numbers are GitHub Actions run numbers, so they can skip.

![Rollback in the terminal](docs/rollback.png)

![Page after rollback](docs/rollback-page.png)

## Problems I solved

1. **kubectl permission denied in the pipeline.** k3s keeps its config in a root-only file. I copied it to the ubuntu user's `~/.kube/config` and passed it with `--kubeconfig` in the workflow.
2. **A 504 during a rollout.** The ingress sent one request to a pod that was already shutting down. I added a `preStop` sleep and a termination grace period, and the next rollout had no failed requests.

## Secrets

CI secrets (Docker Hub token, SSH key, host) are stored in GitHub Secrets. The app's API key is a Kubernetes Secret that is created on the server only and never committed to the repo:

    kubectl create secret generic webapp-secret --from-literal=API_KEY=<your-value>

## Tech used

Kubernetes (k3s), Docker, Docker Hub, GitHub Actions, AWS EC2, Traefik, Python (Flask), Gunicorn, Linux, Bash

## How to run it

1. Install k3s on an Ubuntu EC2 instance: `curl -sfL https://get.k3s.io | sh -`
2. Copy the kubeconfig for the ubuntu user to `~/.kube/config`
3. Create the Secret on the server (see Secrets above)
4. Clone this repo into `~/k8s-zero-downtime` on the server
5. Make the Docker Hub repository public so the cluster can pull the image
6. Add these GitHub Actions secrets: `DOCKERHUB_USERNAME`, `DOCKERHUB_TOKEN`, `EC2_HOST`, `EC2_USER`, `EC2_SSH_KEY`
7. Push to `main` and the pipeline builds, pushes and rolls out the app

## What I would improve next

- Run a multi-node cluster instead of a single node
- Replace the SSH deploy step with a GitOps tool such as Argo CD
- Add monitoring and alerts with Prometheus and Grafana
- Scan the image for vulnerabilities in the pipeline

## Notes

- The image tag in `k8s/deployment.yaml` is a placeholder. The pipeline replaces it with the new build tag on every deploy, so release by pushing a new commit. Re-running an old workflow run would redeploy the old version.
- There is no live link. The server is stopped when not in use to avoid AWS cost, so the screenshots above show the running system.
- If the server is stopped and started, its public IP changes, so update the `EC2_HOST` secret. Ports 22 and 80 must be open in the security group.
