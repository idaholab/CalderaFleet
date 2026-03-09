FROM python:3.11-slim AS builder

ARG PROJECT_NAME=CalderaFleet
ARG ICM_DIR=Caldera_ICM
ARG BESS_DIR=CalderaBESS

ENV DEBIAN_FRONTEND=noninteractive

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        wget \
        build-essential \
        cmake \
        git \
        libssl-dev \
        pkg-config \
    && rm -rf /var/lib/apt/lists/*

# --- Zscaler / INL certs configs (builder) ---
RUN mkdir -p /tmp/certs /usr/local/share/ca-certificates \
    && wget -q -P /tmp/certs/ http://certstore.inl.gov/pki/CAINLROOT_B64.crt \
    && cp /tmp/certs/CAINLROOT_B64.crt /usr/local/share/ca-certificates/CAINLROOT_B64.crt \
    && update-ca-certificates \
    && git config --global http.sslcainfo /usr/local/share/ca-certificates/CAINLROOT_B64.crt

ENV REQUESTS_CA_BUNDLE=/usr/local/share/ca-certificates/CAINLROOT_B64.crt \
    CURL_CA_BUNDLE=/usr/local/share/ca-certificates/CAINLROOT_B64.crt \
    SSL_CERT_FILE=/usr/local/share/ca-certificates/CAINLROOT_B64.crt \
    NODE_EXTRA_CA_CERTS=/usr/local/share/ca-certificates/CAINLROOT_B64.crt

# Python deps for the wrapper build or tests.
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir \
        pybind11 \
        numpy \
        pandas \
        cvxopt \
        "OpenDSSDirect.py[extras]" \
        helics

WORKDIR /opt/src

# Ensure lib exists even if the build doesn't emit it.
RUN mkdir -p /opt/src/libs

# Build from the local submodule checked into the project.
COPY . /opt/src
RUN cd /opt/src/extern/${ICM_DIR} \
    && mkdir build \
    && cd build \
    && cmake -Dpybind11_DIR="$(python -m pybind11 --cmakedir)" ../ \
    && make -j"$(nproc)" \
    && make install \
    && if [ -d /opt/src/extern/${ICM_DIR}/libs ]; then \
        mkdir -p /opt/src/libs; \
        cp -a /opt/src/extern/${ICM_DIR}/libs/. /opt/src/libs/; \
      fi

RUN cd /opt/src/extern/${BESS_DIR} \
    && mkdir build \
    && cd build \
    && cmake -Dpybind11_DIR="$(python -m pybind11 --cmakedir)" ../ \
    && make -j"$(nproc)" \
    && make install \
    && if [ -d /opt/src/extern/${BESS_DIR}/libs ]; then \
        mkdir -p /opt/src/libs; \
        cp -a /opt/src/extern/${BESS_DIR}/libs/. /opt/src/libs/; \
      fi


FROM python:3.11-slim AS runtime

ENV PYTHONUNBUFFERED=1
ENV DEBIAN_FRONTEND=noninteractive

ARG BESS_DIR=CalderaBESS

# --- Zscaler / INL certs configs (runtime) ---
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates \
        wget \
        git \
        libgomp1 \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /tmp/certs /usr/local/share/ca-certificates \
    && wget -q -P /tmp/certs/ http://certstore.inl.gov/pki/CAINLROOT_B64.crt \
    && cp /tmp/certs/CAINLROOT_B64.crt /usr/local/share/ca-certificates/CAINLROOT_B64.crt \
    && update-ca-certificates \
    && git config --global http.sslcainfo /usr/local/share/ca-certificates/CAINLROOT_B64.crt

ENV REQUESTS_CA_BUNDLE=/usr/local/share/ca-certificates/CAINLROOT_B64.crt \
    CURL_CA_BUNDLE=/usr/local/share/ca-certificates/CAINLROOT_B64.crt \
    SSL_CERT_FILE=/usr/local/share/ca-certificates/CAINLROOT_B64.crt \
    NODE_EXTRA_CA_CERTS=/usr/local/share/ca-certificates/CAINLROOT_B64.crt

# Copy only the installed artifacts and the built Python wrapper bits.
COPY --from=builder /usr/local /usr/local
COPY --from=builder /opt/src/libs /app/CalderaFleet/libs

# Runtime Python deps for using the wrapper functions.
RUN python -m pip install --no-cache-dir --upgrade pip \
    && python -m pip install --no-cache-dir \
        numpy \
        pandas \
        cvxopt \
        "OpenDSSDirect.py[extras]" \
        helics \
        streamlit

WORKDIR /app/CalderaFleet

COPY app/ /app/CalderaFleet/app/
COPY assets/ /app/CalderaFleet/assets/
COPY extern/${BESS_DIR}/src/Helpers/ /app/CalderaFleet/app/BESS_Helpers/
EXPOSE 8501
CMD ["streamlit", "run", "app/main.py", "--server.address=0.0.0.0", "--server.port=8501"]
