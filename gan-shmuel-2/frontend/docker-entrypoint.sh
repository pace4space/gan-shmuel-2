#!/bin/sh

# Set default values if not provided
WEIGHT_SERVICE_URL=${WEIGHT_SERVICE_URL:-"http://weight-service:5001"}
BILLING_SERVICE_URL=${BILLING_SERVICE_URL:-"http://billing-service:5002"}
SHIFT_SERVICE_URL=${SHIFT_SERVICE_URL:-"http://shift-service:5003"}
REGISTRATION_SERVICE_URL=${REGISTRATION_SERVICE_URL:-"http://provider-registration:5004"}
E2E_RUNNER_URL=${E2E_RUNNER_URL:-"http://e2e-runner:5005"}

# Replace environment variables in nginx config
envsubst '${WEIGHT_SERVICE_URL} ${BILLING_SERVICE_URL} ${SHIFT_SERVICE_URL} ${REGISTRATION_SERVICE_URL} ${E2E_RUNNER_URL}' < /etc/nginx/nginx.conf > /etc/nginx/nginx.conf.tmp
mv /etc/nginx/nginx.conf.tmp /etc/nginx/nginx.conf

# Start nginx
exec nginx -g "daemon off;"