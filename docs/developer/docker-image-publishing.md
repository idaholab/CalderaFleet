<!-- Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED -->

# Docker Image Publishing

This page records the current CalderaFleet Docker image publishing process for developers.

## Current Image

The image is currently published to the internal GitHub Enterprise container registry:

```text
containers.github.inl.gov/caldera/calderafleet:latest
```

In this image name, `caldera` is the organization namespace and `calderafleet` is the container package/image name.

## Repository Association

For GitHub's Container registry, images are scoped to a personal account or organization namespace. They are not pushed directly to a repository URL such as `https://github.inl.gov/Caldera/CalderaFleet`.

The package can still be connected to the `Caldera/CalderaFleet` repository so that it appears with the repository and can inherit repository permissions. GitHub documents two common ways to do that:

- Publish the image from a workflow in the repository using `GITHUB_TOKEN`.
- Add an OCI source label to the image, or connect the package from the package settings UI.

For this repository, the OCI source label would be:

```dockerfile
LABEL org.opencontainers.image.source=https://github.inl.gov/Caldera/CalderaFleet
```

Before changing the image path, confirm the expected registry behavior with the GitHub Enterprise administrators. The current `containers.github.inl.gov/caldera/calderafleet` path matches the Container registry naming model.

References:

- [Working with the Container registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)
- [Connecting a repository to a package](https://docs.github.com/en/packages/learn-github-packages/connecting-a-repository-to-a-package)
- [Publishing and installing a package with GitHub Actions](https://docs.github.com/en/packages/managing-github-packages-using-github-actions-workflows/publishing-and-installing-a-package-with-github-actions)

## Manual Publish

Prerequisites:

- Docker Desktop or Docker Engine is running.
- Your GitHub Enterprise account has permission to publish packages under the `Caldera` organization.
- You have a GitHub Enterprise token with package publishing permissions. A personal access token is preferred over typing a password interactively.

From the repository root:

```powershell
docker login containers.github.inl.gov -u YOUR_GHES_USERNAME

docker build -f docker/Dockerfile -t containers.github.inl.gov/caldera/calderafleet:latest .

docker push containers.github.inl.gov/caldera/calderafleet:latest
```

Do not include punctuation after the tag. The image tag is `latest`, not `latest.`.

For a non-interactive login in PowerShell:

```powershell
$env:CR_PAT | docker login containers.github.inl.gov -u YOUR_GHES_USERNAME --password-stdin
```

## Version Tags

When publishing a release build, prefer pushing both the immutable release tag and `latest`:

```powershell
$version = "v1.2.3"

docker build `
  -f docker/Dockerfile `
  -t containers.github.inl.gov/caldera/calderafleet:$version `
  -t containers.github.inl.gov/caldera/calderafleet:latest `
  .

docker push containers.github.inl.gov/caldera/calderafleet:$version
docker push containers.github.inl.gov/caldera/calderafleet:latest
```

## GitHub Actions Publishing

Publishing from `.github/workflows/release_please.yml` is doable. The important pieces are:

- The runner must have Docker available and be allowed to reach `containers.github.inl.gov`.
- The workflow needs package write permission.
- Login should use `GITHUB_TOKEN` if the package is connected to this repository and the GitHub Enterprise instance permits that access.
- If `GITHUB_TOKEN` cannot publish to the package, store a package publishing token as a repository secret and use that instead.
- Gate the Docker publish steps behind `steps.release.outputs.releases_created == 'true'` so images are published only when release-please creates a release.

Example release-only publishing steps:

```yaml
permissions:
  contents: write
  pull-requests: write
  packages: write

env:
  REGISTRY: containers.github.inl.gov
  IMAGE_NAME: caldera/calderafleet

jobs:
  build-release:
    runs-on: [ self-hosted ]
    steps:
      - name: Checkout git repo
        uses: actions/checkout@v4

      - name: release-please
        id: release
        uses: googleapis/release-please-action@v4
        with:
          token: ${{ secrets.ACTIONS_RELEASE_TOKEN }}
          release-type: simple
          target-branch: ${{ github.ref_name }}
          github-api-url: https://api.github.inl.gov
          github-graphql-url: https://github.inl.gov/api

      - name: Log in to container registry
        if: ${{ steps.release.outputs.releases_created == 'true' }}
        run: echo "${{ secrets.GITHUB_TOKEN }}" | docker login ${{ env.REGISTRY }} -u ${{ github.actor }} --password-stdin

      - name: Build Docker image
        if: ${{ steps.release.outputs.releases_created == 'true' }}
        run: |
          docker build `
            -f docker/Dockerfile `
            -t ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:${{ steps.release.outputs.tag_name }} `
            -t ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:latest `
            .

      - name: Push Docker image
        if: ${{ steps.release.outputs.releases_created == 'true' }}
        run: |
          docker push ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:${{ steps.release.outputs.tag_name }}
          docker push ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}:latest
```

If the self-hosted runner uses Bash rather than PowerShell, replace the line continuations in the `docker build` command with backslashes.

If `GITHUB_TOKEN` does not have package write access, change the login step to use a repository secret:

```yaml
- name: Log in to container registry
  if: ${{ steps.release.outputs.releases_created == 'true' }}
  run: echo "${{ secrets.CONTAINER_REGISTRY_TOKEN }}" | docker login ${{ env.REGISTRY }} -u YOUR_GHES_USERNAME --password-stdin
```
