# Copyright 2026, Battelle Energy Alliance, LLC, ALL RIGHTS RESERVED

# Stable CalderaFleet Docker image.
ARG OSRM_IMAGE=ghcr.io/project-osrm/osrm-backend:v26.4.1-debian
ARG PYTHON_IMAGE=python:3.14-slim-bookworm

FROM ${PYTHON_IMAGE} AS python

FROM ${OSRM_IMAGE} AS builder

WORKDIR /opt/src
ENV BUILDERWORKDIR=/opt/src
ENV DEBIAN_FRONTEND=noninteractive
ENV PATH=/opt/venv/bin:/usr/local/bin:$PATH
ENV CMAKE_PREFIX_PATH=/opt/venv
ENV PKG_CONFIG_PATH=/usr/local/lib/pkgconfig
ENV LD_LIBRARY_PATH=/usr/local/lib:/usr/local/lib64

COPY --from=python /usr/local /usr/local

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ca-certificates \
    cmake \
    git \
    libboost-all-dev \
    osmium-tool \
    pkg-config \
    zlib1g-dev \
    wget && \
    rm -rf /var/lib/apt/lists/*

RUN mkdir -p /tmp/certs /usr/local/share/ca-certificates && \
    wget -q -P /tmp/certs/ http://certstore.inl.gov/pki/CAINLROOT_B64.crt && \
    cp /tmp/certs/CAINLROOT_B64.crt /usr/local/share/ca-certificates/CAINLROOT_B64.crt && \
    update-ca-certificates && \
    git config --global http.sslCAInfo /etc/ssl/certs/ca-certificates.crt

ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
ENV CURL_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
ENV NODE_EXTRA_CA_CERTS=/etc/ssl/certs/ca-certificates.crt

RUN python -m venv /opt/venv

COPY pyproject.toml README.md ${BUILDERWORKDIR}/

RUN python -m pip install --no-cache-dir --upgrade pip && \
    python -m pip install --no-cache-dir .

COPY CMakeLists.txt ${BUILDERWORKDIR}/
COPY cmake/ ${BUILDERWORKDIR}/cmake/
COPY extern/ ${BUILDERWORKDIR}/extern/

# USING_OSRM_ON_MAC is not Mac-specific despite its name: in Caldera_CDM it enables the
# OSRM routing engine (COMPILE_OSRM_BACKEND). It is required for route analysis on Linux too.
RUN rm -rf build && mkdir build && \
    cd build && cmake \
      -DCOMPILE_ON_DOCKER_FOR_CDM_AND_OSRM=1 \
      -DUSING_OSRM_ON_MAC=1 \
      -DCMAKE_BUILD_TYPE=Release \
      ../ && \
    make -j"$(nproc)" && \
    make install


FROM ${OSRM_IMAGE} AS runtime

WORKDIR /app/CalderaFleet
ENV WORKDIR=/app/CalderaFleet
ENV DEBIAN_FRONTEND=noninteractive
ENV PATH=/opt/venv/bin:/usr/local/bin:$PATH
ENV LD_LIBRARY_PATH=/usr/local/lib:/usr/local/lib64

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    git \
    libboost-all-dev \
    libgomp1 \
    osmium-tool \
    wget && \
    rm -rf /var/lib/apt/lists/*

RUN mkdir -p /tmp/certs /usr/local/share/ca-certificates && \
    wget -q -P /tmp/certs/ http://certstore.inl.gov/pki/CAINLROOT_B64.crt && \
    cp /tmp/certs/CAINLROOT_B64.crt /usr/local/share/ca-certificates/CAINLROOT_B64.crt && \
    update-ca-certificates && \
    git config --global http.sslCAInfo /etc/ssl/certs/ca-certificates.crt

ENV REQUESTS_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
ENV CURL_CA_BUNDLE=/etc/ssl/certs/ca-certificates.crt
ENV SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt
ENV NODE_EXTRA_CA_CERTS=/etc/ssl/certs/ca-certificates.crt

COPY --from=builder /usr/local /usr/local
COPY --from=builder /opt/venv /opt/venv
COPY --from=builder /opt/src/libs ${WORKDIR}/libs

RUN mkdir -p ${WORKDIR}/osrm-backend/profiles && \
    cp -r /opt/*.lua /opt/lib /opt/examples /opt/OSRM_GITSHA ${WORKDIR}/osrm-backend/profiles/

COPY app/ ${WORKDIR}/app/
COPY assets/ ${WORKDIR}/assets/
COPY general_CBM/ ${WORKDIR}/general_CBM/
COPY default_charging_models/ ${WORKDIR}/default_charging_models/
COPY .streamlit/ ${WORKDIR}/.streamlit

# Replace the labels inherited from the OSRM base image; ghcr.io shows these on the package page.
ARG VERSION=dev
ARG REVISION=unknown
ARG CREATED=unknown
LABEL org.opencontainers.image.title="CalderaFleet" \
      org.opencontainers.image.description="Browser-based tool for evaluating and optimizing fleet electrification plans, built on the Caldera EV modeling toolkit." \
      org.opencontainers.image.source="https://github.com/idaholab/CalderaFleet" \
      org.opencontainers.image.url="https://github.com/idaholab/CalderaFleet" \
      org.opencontainers.image.licenses="Apache-2.0" \
      org.opencontainers.image.version="${VERSION}" \
      org.opencontainers.image.revision="${REVISION}" \
      org.opencontainers.image.created="${CREATED}"

EXPOSE 8501

CMD ["streamlit", "run", "app/home.py", "--server.address=0.0.0.0", "--server.port=8501"]
