#!/bin/bash

# Update Alertmanager with webhook.site URL

if [ -z "$WEBHOOK_URL" ]; then
    echo "Error: WEBHOOK_URL environment variable not set"
    echo ""
    echo "Usage: WEBHOOK_URL='https://webhook.site/...' bash webhook-update.sh"
    echo ""
    echo "Steps:"
    echo "1. Visit https://webhook.site"
    echo "2. Copy your unique URL"
    echo "3. Run: WEBHOOK_URL='https://webhook.site/YOUR_ID' bash webhook-update.sh"
    exit 1
fi

ALERTMANAGER_FILE="monitoring/alertmanager/alertmanager.yml"

if [ ! -f "$ALERTMANAGER_FILE" ]; then
    echo "Error: $ALERTMANAGER_FILE not found"
    exit 1
fi

# Update both receiver webhook URLs
sed -i.bak "s|WEBHOOK_URL_HERE|$WEBHOOK_URL|g" "$ALERTMANAGER_FILE"

if [ $? -eq 0 ]; then
    echo "✅ Updated $ALERTMANAGER_FILE with webhook URL"
    echo ""
    echo "Restarting Alertmanager..."
    docker compose restart alertmanager

    if [ $? -eq 0 ]; then
        echo "✅ Alertmanager restarted successfully"
        echo ""
        echo "Testing alerts:"
        echo "1. Stop a service: docker stop weight-service"
        echo "2. Wait 30 seconds for alert to evaluate"
        echo "3. Check webhook.site - you should see the alert"
        echo "4. Restart service: docker start weight-service"
    fi
else
    echo "❌ Failed to update config"
    exit 1
fi
