FROM alpine AS base
RUN apk update && apk add postgresql postgresql-contrib && apk add python3


FROM base AS server

RUN echo "Image established"