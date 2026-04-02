FROM ubuntu:24.04 AS builder



##
###
####
#####
######
#######

WORKDIR /opt/src
ENV BUILDERWORKDIR=/opt/src

# Copy everything to ${BUILDERWORKDIR} and then we work from there.
COPY . ${BUILDERWORKDIR}
######### COPY ./CMakelists.txt ${BUILDERWORKDIR}/CMakelists.txt

# Set environment variables for non-interactive apt-get operations
ENV DEBIAN_FRONTEND=noninteractive





##
###
####
#####
######
#######

RUN apt-get update
RUN apt-get install -y --no-install-recommends \
    build-essential \
    git \
    cmake \
    pkg-config \
    libbz2-dev \
    libxml2-dev \
    libzip-dev \
    lua5.2 \
    liblua5.2-dev \
    libtbb-dev \
    curl \
    bzip2 \
    clang \
    lld \
    llvm \
    libomp-dev \
    libboost-all-dev \
    ca-certificates \
    wget \
    libssl-dev
RUN rm -rf /var/lib/apt/lists/*





##
###
####
#####
######
####### For Zscaler (builder)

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

RUN cd extern/osrm-backend && rm -rf build && mkdir build
RUN cd extern/osrm-backend/build && cmake -S .. \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_COMPILER=clang \
    -DCMAKE_CXX_COMPILER=clang++ \
    -DCMAKE_AR=llvm-ar \
    -DCMAKE_RANLIB=llvm-ranlib \
    -DCMAKE_INTERPROCEDURAL_OPTIMIZATION=OFF \
    -DBUILD_SHARED_LIBS=ON \
    -DBUILD_TESTING=OFF \
    -DCMAKE_CXX_FLAGS="-Wno-error=free-nonheap-object -Wno-error"
RUN cd extern/osrm-backend/build && cmake --build .
RUN cd extern/osrm-backend/build && cmake --build . --target install
RUN ldconfig
ENV LD_LIBRARY_PATH=/usr/local/lib:/usr/local/lib64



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
RUN conda create -n py310 python=3.10 && \
    conda clean -a -y

# Make all the rest of the 'run' commands run within
# the conda envionment.
SHELL ["conda", "run", "-n", "py310", "/bin/bash", "-c"]

RUN python -m pip install --no-cache-dir --upgrade pip
RUN conda install cvxopt -y
RUN conda install pandas numpy scipy -y
RUN pip install cython
RUN pip install 'OpenDSSDirect.py[extras]'
RUN pip install "pybind11[global]"
RUN pip install streamlit
RUN pip install openpyxl
RUN pip install plotly





##
###
####
#####
######
#######

RUN rm -rf ./extern/Caldera_ICM/build
RUN mkdir -p ./extern/Caldera_ICM/build
RUN cd ./extern/Caldera_ICM/build && cmake \
  -DCMAKE_BUILD_TYPE=Release \
  -DCMAKE_C_COMPILER=clang \
  -DCMAKE_CXX_COMPILER=clang++ \
  -DCMAKE_EXE_LINKER_FLAGS="-fuse-ld=lld" \
  -DCMAKE_SHARED_LINKER_FLAGS="-fuse-ld=lld" \
  ../
RUN cd ./extern/Caldera_ICM/build && make -j"$(nproc)"
RUN cd ./extern/Caldera_ICM/build && make install
RUN if [ -d /opt/src/extern/Caldera_ICM/libs ]; then \
    mkdir -p /opt/src/libs; \
    cp -a /opt/src/extern/Caldera_ICM/libs/. /opt/src/libs/; \
  fi






##
###
####
#####
######
#######

RUN rm -rf ./extern/Caldera_CDM/build
RUN mkdir -p ./extern/Caldera_CDM/build
RUN cd ./extern/Caldera_CDM/build && cmake \
    -DUSING_OSRM_ON_MAC=1 \
    -DCOMPILE_ON_DOCKER_FOR_CDM_AND_OSRM=1 \
    -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_C_COMPILER=clang \
    -DCMAKE_CXX_COMPILER=clang++ \
    -DCMAKE_EXE_LINKER_FLAGS="-fuse-ld=lld" \
    -DCMAKE_SHARED_LINKER_FLAGS="-fuse-ld=lld" \
    ../
RUN cd ./extern/Caldera_CDM/build && make -j"$(nproc)"
RUN cd ./extern/Caldera_CDM/build && make install
RUN if [ -d /opt/src/extern/Caldera_CDM/libs ]; then \
    mkdir -p /opt/src/libs; \
    cp -a /opt/src/extern/Caldera_CDM/libs/. /opt/src/libs/; \
  fi




# 
# 
# ##
# ###
# ####
# #####
# ######
# #######
# 
# RUN rm -rf ./build
# RUN mkdir -p ./build
# RUN cd ./build && cmake \
#     -DCMAKE_BUILD_TYPE=Release \
#     -DCMAKE_C_COMPILER=clang \
#     -DCMAKE_CXX_COMPILER=clang++ \
#     -DCMAKE_EXE_LINKER_FLAGS="-fuse-ld=lld" \
#     -DCMAKE_SHARED_LINKER_FLAGS="-fuse-ld=lld" \
#     ../
# RUN cd ./build && make -j"$(nproc)"
# RUN cd ./build && make install
# 
# 











####### ####### ####### ####### ####### ####### #######
### ####### ####### ####### ####### ####### ####### ###
####### ####### ####### ####### ####### ####### #######
### ####### ####### ####### ####### ####### ####### ###
####### ####### ####### ####### ####### ####### #######
### ####### ####### ####### ####### ####### ####### ###
####### ####### ####### ####### ####### ####### #######
### ####### ####### ####### ####### ####### ####### ###
####### ####### ####### ####### ####### ####### #######
### ####### ####### ####### ####### ####### ####### ###
####### ####### ####### ####### ####### ####### #######
### ####### ####### ####### ####### ####### ####### ###
####### ####### ####### ####### ####### ####### #######
### ####### ####### ####### ####### ####### ####### ###
####### ####### ####### ####### ####### ####### #######
### ####### ####### ####### ####### ####### ####### ###
####### ####### ####### ####### ####### ####### #######
### ####### ####### ####### ####### ####### ####### ###

FROM ubuntu:24.04 AS runtime




##
###
####
#####
######
#######

WORKDIR /app/CalderaFleet
ENV WORKDIR=/app/CalderaFleet
ENV BUILDERWORKDIR=/opt/src

# Set environment variables for non-interactive apt-get operations
ENV DEBIAN_FRONTEND=noninteractive



##
###
####
#####
######
#######

RUN apt-get update
RUN apt-get install -y --no-install-recommends \
    git \
    cmake \
    lua5.2 \
    liblua5.2 \
    libtbb-dev \
    curl \
    bzip2 \
    libomp-dev \
    libboost-all-dev \
    ca-certificates \
    osmium-tool \
    wget \
    vim
RUN rm -rf /var/lib/apt/lists/*



##
###
####
#####
######
####### For Zscaler (runtime)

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

# Bring the already-built conda env from builder
COPY --from=builder /opt/conda /opt/conda
ENV PATH=/opt/conda/bin:$PATH



##
###
####
#####
######
#######

## Copy the important results to the container for runtime.
COPY --from=builder /usr/local /usr/local
COPY --from=builder ${BUILDERWORKDIR}/libs ${WORKDIR}/libs
COPY --from=builder ${BUILDERWORKDIR}/extern/osrm-backend/profiles ${WORKDIR}/osrm-backend/profiles

RUN ldconfig
ENV LD_LIBRARY_PATH=/usr/local/lib:/usr/local/lib64

COPY app/ ${WORKDIR}/app/
COPY assets/ ${WORKDIR}/assets/
COPY sims/ ${WORKDIR}/sims/
COPY general_CBM/ ${WORKDIR}/general_CBM/
COPY default_charging_models/ ${WORKDIR}/default_charging_models/
EXPOSE 8501
CMD ["/opt/conda/envs/py310/bin/streamlit", "run", "app/ss_main_v3.py", "--server.address=0.0.0.0", "--server.port=8501"]








#

