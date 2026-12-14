# Common stage: install dependencies, set up the Debian image
# ===========================================================

FROM debian:latest AS chapel-base

RUN apt-get update && apt-get install -y --no-install-recommends \
    bash \
    ca-certificates \
    curl \
    wget \
    file \
    locales \
    libedit-dev \
    git \
    mawk \
    make \
    cmake \
    m4 \
    perl \
    pkg-config \
    gcc \
    g++ \
    clang \
    libclang-dev \
    libclang-cpp-dev \
    llvm \
    llvm-dev \
    libgmp10 \
    libgmp-dev \
    protobuf-compiler \
    python3 \
    python3-dev \
    python3-setuptools \
    python3-pip \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

# configure locale
RUN sed -i -e 's/# en_US.UTF-8 UTF-8/en_US.UTF-8 UTF-8/' /etc/locale.gen && \
    echo 'LANG="en_US.UTF-8"'>/etc/default/locale && \
    dpkg-reconfigure --frontend=noninteractive locales && \
    update-locale LANG=en_US.UTF-8

# configure dummy git user (required for Mason unit tests)
RUN git config --global user.email "noreply@example.com" && \
    git config --global user.name  "Chapel user"

# set up Chapel environment variables
ENV CHPL_HOME=/opt/chapel \
    CHPL_GMP=system \
    CHPL_LLVM=system \
    CHPL_TARGET_CPU=none

WORKDIR $CHPL_HOME


# Build stage: build Chapel from sources
# ======================================

FROM chapel-base AS chapel-build

ARG MAKE_THREADS=1

# acquire sources
COPY . .


RUN ./util/packaging/docker/util/build-chapel.bash
RUN ./util/packaging/docker/util/build-chapel-tools.bash
RUN ./util/packaging/docker/util/clean-chapel.bash

# Hack to get access to Chapel binaries
RUN cd $CHPL_HOME/bin && ln -s */* .


# Final stage: copy build results, but omit large files.
# ======================================

FROM chapel-base AS chapel
COPY --from=chapel-build $CHPL_HOME $CHPL_HOME

ENV PATH="${PATH}:${CHPL_HOME}/bin:${CHPL_HOME}/util"

# Explicitly invoking CMD in this image.
CMD ["/bin/bash"]
