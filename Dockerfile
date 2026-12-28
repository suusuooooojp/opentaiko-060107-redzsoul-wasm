FROM mcr.microsoft.com/dotnet/sdk:10.0 AS build

ENV DOTNET_CLI_TELEMETRY_OPTOUT=1 \
    DOTNET_NOLOGO=1

RUN apt-get update && apt-get install -y --no-install-recommends \
    git curl unzip python3 ca-certificates xz-utils \
    && rm -rf /var/lib/apt/lists/*

RUN dotnet workload install wasm-tools --skip-manifest-update

WORKDIR /src
COPY . /src

RUN bash scripts/fetch-sources.sh
RUN bash scripts/build-native.sh
RUN bash scripts/apply-patches.sh
RUN bash scripts/build-wasm.sh
RUN bash scripts/prepare-assets.sh

FROM python:3.12-slim AS serve
WORKDIR /app
COPY --from=build /src/dist /app/dist
COPY scripts/serve-dist.py /app/serve-dist.py
EXPOSE 8080
CMD ["python3", "/app/serve-dist.py", "--dir", "/app/dist", "--port", "8080"]
