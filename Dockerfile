ARG SOURCE_DATE_EPOCH
FROM python:3.14.2-slim-bookworm@sha256:e87711ef5c86aaeaa7031718a69db79d334d94c545c709583f651b8185870941 AS base

FROM base AS source
ARG SOURCE_DATE_EPOCH=0
COPY custom_components/thermotwin/ /app/custom_components/thermotwin/
RUN chmod -R u=rwX,go=rX /app \
    && find /app -exec touch -h -d "@${SOURCE_DATE_EPOCH}" {} +

FROM base
ARG BUILD_ARCH
ARG TARGETARCH
LABEL io.hass.name="ThermoTwin Compute" \
      io.hass.description="Local numerical service for ThermoTwin" \
      io.hass.type="app" \
      io.hass.arch="${BUILD_ARCH:-${TARGETARCH}}" \
      io.hass.version="0.8.0"
WORKDIR /app
COPY --from=source /app/custom_components/ /app/custom_components/
COPY --chmod=0644 LICENSE /usr/share/licenses/thermotwin-compute/LICENSE
EXPOSE 8766/tcp
# HA Supervisor writes /data/options.json with mode 0600. The entrypoint
# reads the options and drops to UID/GID 65532 before binding the socket.
ENTRYPOINT ["python3", "-I", "-B", "/app/custom_components/thermotwin/compute/entrypoint.py", "serve"]
