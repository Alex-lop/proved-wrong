# The local fallback, for anyone without Nebius sandbox access. Same script as the Nebius image, so the same Lean and Node.
#   docker build -t lab-lean:4.36.0 image/
FROM python:3.12-slim
COPY setup.sh /setup.sh
RUN sh /setup.sh && rm /setup.sh
