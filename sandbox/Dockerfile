FROM python:3.12-slim
# Group 1000 is the backend's user. Nobody else can enter the socket folder
RUN mkdir -p /run/sandbox && chown 0:1000 /run/sandbox && chmod 2770 /run/sandbox
COPY server.py /srv/server.py
USER 0:1000
CMD ["python", "-I", "/srv/server.py"]
