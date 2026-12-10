FROM chapel/chapel:latest

ARG MAKE_THREADS=1

ENV CHPL_COMM=gasnet
ENV CHPL_RT_OVERSUBSCRIBED=yes

RUN ./util/packaging/docker/util/build-chapel.bash
RUN ./util/packaging/docker/util/clean-chapel.bash

ENV GASNET_SPAWNFN=L
