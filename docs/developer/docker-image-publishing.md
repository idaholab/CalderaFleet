<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# Docker Image Publishing

This page describes how a CalderaFleet release and its container image are published.

## Published Image

```text
ghcr.io/idaholab/calderafleet:<version>
ghcr.io/idaholab/calderafleet:latest
```

The package is public and linked to the `idaholab/CalderaFleet` repository.

## Why the Image Is Built Locally

The image cannot be built on GitHub-hosted runners. The build needs two INL-internal hosts that are not reachable from the public internet:

- `github.inl.gov`, for the CalderaBESS submodule
- `certstore.inl.gov`, for the INL root certificate installed by the Dockerfile

So the image is built on the INL network, pushed to a staging location, and then copied to `ghcr.io/idaholab` by the **Publish Container Image** workflow.

## Credentials

| Credential | Where it is used | Notes |
| --- | --- | --- |
| Your classic personal access token with `write:packages` | On your machine only, with `docker login ghcr.io` | Used to push the staging image to your own namespace. Never add it to repository secrets. |
| `GITHUB_TOKEN` | Inside both workflows | Created automatically for each run. No setup needed. |

## Release Steps

### 1. Create the release

Merge to `main`. The **Release Please** workflow opens a release PR with the version bump and changelog. Merging that PR creates the tag (for example `v1.2.0`) and the GitHub Release.

To force a specific version, set `"release-as"` in `release-please-config.json` before the release, and remove it after the release is created.

### 2. Build and stage the image

On the INL network, from the release tag:

```powershell
git fetch public --tags
git checkout v1.2.0
git submodule update --init --recursive
$rev = git rev-parse HEAD
$created = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
docker build -f docker/Dockerfile --build-arg VERSION=1.2.0 --build-arg REVISION=$rev --build-arg CREATED=$created -t ghcr.io/YOUR_GITHUB_USER/calderafleet:1.2.0 .
docker login ghcr.io -u YOUR_GITHUB_USER
docker push ghcr.io/YOUR_GITHUB_USER/calderafleet:1.2.0
```

- `VERSION` must match the release tag without the leading `v`. The publish workflow refuses an image whose version label does not match.
- `docker login` asks for a password: paste your personal access token.
- The staging package under your account must be public so the workflow can pull it. This only needs to be set once.

### 3. Publish

In the repository, go to **Actions → Publish Container Image → Run workflow**, enter the release tag (for example `v1.2.0`), and run it.

The workflow:

1. Checks that a GitHub Release exists for the tag.
2. Pulls `ghcr.io/<your user>/calderafleet:<version>`, or the image given in `source_image`.
3. Checks the image's version label.
4. Pushes it as `ghcr.io/idaholab/calderafleet:<version>` and, if selected, `latest`.
5. Adds a `docker pull` command to the release notes.

### 4. Verify

```bash
docker pull ghcr.io/idaholab/calderafleet:1.2.0
docker run --rm --name calderafleet -p 8501:8501 ghcr.io/idaholab/calderafleet:1.2.0
```

Check that the package page shows the CalderaFleet description and that the release notes include the pull command.

## Image Labels

The Dockerfile sets OCI labels in the runtime stage (`title`, `description`, `source`, `licenses`, `version`, `revision`, `created`). They replace the labels inherited from the OSRM base image, and ghcr.io shows them on the package page.
