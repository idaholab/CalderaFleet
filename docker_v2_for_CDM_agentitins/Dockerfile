FROM ubuntu:24.04

# Set environment variables for non-interactive apt-get operations
ENV DEBIAN_FRONTEND=noninteractive

# Stick our stuff in /app
WORKDIR /app
ENV WORKDIR=/app

RUN apt-get update
RUN apt-get install -y --no-install-recommends \
    build-essential git cmake pkg-config libbz2-dev libxml2-dev libzip-dev libboost-all-dev lua5.2 liblua5.2-dev libtbb-dev curl bzip2
RUN apt-get update && apt-get install -y --no-install-recommends \
    clang lld llvm
RUN apt-get update && apt-get install -y --no-install-recommends \
    libomp-dev
RUN apt-get update && apt-get install -y --no-install-recommends \
    libboost-all-dev


RUN apt-get update
RUN apt-get install -y --no-install-recommends ca-certificates wget libssl-dev pkg-config
RUN mkdir -p /tmp/certs /usr/local/share/ca-certificates
RUN wget -q -P /tmp/certs/ http://certstore.inl.gov/pki/CAINLROOT_B64.crt
RUN cp /tmp/certs/CAINLROOT_B64.crt /usr/local/share/ca-certificates/CAINLROOT_B64.crt
RUN update-ca-certificates
RUN git config --global http.sslcainfo /usr/local/share/ca-certificates/CAINLROOT_B64.crt
ENV REQUESTS_CA_BUNDLE=/usr/local/share/ca-certificates/CAINLROOT_B64.crt
ENV CURL_CA_BUNDLE=/usr/local/share/ca-certificates/CAINLROOT_B64.crt
ENV SSL_CERT_FILE=/usr/local/share/ca-certificates/CAINLROOT_B64.crt
ENV NODE_EXTRA_CA_CERTS=/usr/local/share/ca-certificates/CAINLROOT_B64.crt




##
###
####
#####
######
#######

RUN git clone https://github.com/Project-OSRM/osrm-backend.git && \
    cd osrm-backend && \
    git fetch --tags && \
    ####### git checkout v6.0.0 && \
    ####### git checkout -b build-v6.0.0 v6.0.0    ###################  <---- NOTE: In order to use version 6.0.0 we need to update our maps data files.
    git checkout becfd8a56d15bc30d472e08d1d94d00854c58cf7 && \
    git checkout -b osrm_backend_develop_branch_from_Oct2024
RUN cd osrm-backend && rm -rf build
RUN cd osrm-backend && mkdir build
RUN cd osrm-backend/build && cmake -S .. \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_COMPILER=clang \
    -DCMAKE_CXX_COMPILER=clang++ \
    -DCMAKE_AR=llvm-ar \
    -DCMAKE_RANLIB=llvm-ranlib \
    -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF \
    -DBUILD_SHARED_LIBS=ON \
    -DCMAKE_CXX_FLAGS="-Wno-error=free-nonheap-object -Wno-error"
RUN cd osrm-backend/build && cmake --build .
RUN cd osrm-backend/build && cmake --build . --target install




##
###
####
#####
######
#######

ARG CONDA_DIR=/opt/conda

RUN set -eux; \
    arch="$(uname -m)"; \
    case "$arch" in \
      x86_64)  CONDA_ARCH="x86_64" ;; \
      aarch64|arm64) CONDA_ARCH="aarch64" ;; \
      *) echo "Unsupported uname -m: $arch" && exit 1 ;; \
    esac; \
    curl -fsSL -o /tmp/miniconda.sh \
      "https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-${CONDA_ARCH}.sh"; \
    bash /tmp/miniconda.sh -b -p "${CONDA_DIR}"; \
    rm /tmp/miniconda.sh

ENV PATH=${CONDA_DIR}/bin:$PATH

# Good defaults for Docker
RUN conda config --set always_yes yes --set changeps1 no && \
    conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/main && \
    conda tos accept --override-channels --channel https://repo.anaconda.com/pkgs/r && \
    conda update -q conda && \
    conda clean -a -y

# Create env (or install into base)
RUN conda create -n py310 python=3.10 numpy pandas && \
    conda clean -a -y

# Make all the rest of the 'run' commands run within
# the conda envionment.
SHELL ["conda", "run", "-n", "py310", "/bin/bash", "-c"]

RUN conda install cvxopt -y
RUN conda install pandas numpy scipy -y
RUN pip install cython
RUN pip install 'OpenDSSDirect.py[extras]'
RUN pip install "pybind11[global]"





##
###
####
#####
######
#######

RUN mkdir extern
COPY ./Caldera_CDM ${WORKDIR}/extern/Caldera_CDM
RUN mkdir ./extern/Caldera_CDM/build
RUN cd ./extern/Caldera_CDM/build && cmake \
    -DUSING_OSRM_ON_MAC=1 \
    -DCOMPILE_ON_DOCKER_FOR_CDM_AND_OSRM=1 \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_COMPILER=clang \
    -DCMAKE_CXX_COMPILER=clang++ \
    -DCMAKE_EXE_LINKER_FLAGS="-fuse-ld=lld" \
    -DCMAKE_SHARED_LINKER_FLAGS="-fuse-ld=lld" \
    ../
RUN cd ./extern/Caldera_CDM/build && make
RUN cd ./extern/Caldera_CDM/build && make install




