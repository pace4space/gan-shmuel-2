#!/bin/bash

# Instructions for setting up webhook.site alert notifications

echo "=== Webhook.site Alert Notification Setup ==="
echo ""
echo "1. Go to: https://webhook.site"
echo "2. Copy your unique URL (e.g., https://webhook.site/12345678-abcd-...)"
echo "3. Run this command with your URL:"
echo ""
echo "   WEBHOOK_URL='https://webhook.site/YOUR_UNIQUE_ID' bash webhook-update.sh"
echo ""
echo "Or manually edit:"
echo "   monitoring/alertmanager/alertmanager.yml"
echo ""
echo "Replace 'WEBHOOK_URL_HERE' with your webhook.site URL"
echo ""
echo "Then restart Alertmanager:"
echo "   docker compose restart alertmanager"
