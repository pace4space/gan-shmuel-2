# Alert Notifications Setup - webhook.site

## Quick Start

### Step 1: Create webhook.site endpoint
Go to **https://webhook.site** in your browser.

You'll get a unique URL like:
```
https://webhook.site/550e8400-e29b-41d4-a716-446655440000
```

### Step 2: Configure Alertmanager with webhook

```bash
cd /home/ic/bootcamp/claude-practice/gan-shmuel-2

# Set your webhook URL
export WEBHOOK_URL='https://webhook.site/YOUR_UNIQUE_ID'

# Run the update script
bash webhook-update.sh
```

The script will:
- Update `monitoring/alertmanager/alertmanager.yml` with your webhook URL
- Restart the Alertmanager container
- Display test instructions

### Step 3: Test alert notifications

#### Trigger an alert
```bash
docker stop weight-service
```

#### Wait for alert evaluation
```bash
sleep 30
```

#### Check webhook.site
Go back to your webhook.site tab in the browser. You should see an incoming POST request with the alert payload.

The alert JSON will include:
- `alerts[]` array with firing alerts
- `status` field showing "firing"
- Alert metadata (name, service, severity, etc.)

#### Example Alert Payload
```json
{
  "status": "firing",
  "alerts": [
    {
      "status": "firing",
      "labels": {
        "alertname": "WeightServiceDown",
        "severity": "critical",
        "service": "weight-service"
      },
      "annotations": {
        "summary": "Weight service is down",
        "description": "Weight service (weight-service:5001) is currently unreachable or unhealthy."
      }
    }
  ]
}
```

#### Resolve the alert
```bash
docker start weight-service
```

Wait ~30 seconds and you'll see another webhook POST with:
```json
{
  "status": "resolved",
  "alerts": [...]
}
```

---

## Alert Rules Configured

### Uptime Alerts (Critical)
- `WeightServiceDown` - triggers when weight_service_up == 0
- `BillingServiceDown` - triggers when billing_service_up == 0
- `ShiftServiceDown` - triggers when shift_service_up == 0

### Performance Alerts (Warning)
- `WeightServiceHighErrorRate` - 5xx errors > 0.1/sec for 2 minutes
- `BillingServiceHighErrorRate` - 5xx errors > 0.1/sec for 2 minutes
- `ShiftServiceHighErrorRate` - 5xx errors > 0.1/sec for 2 minutes
- `WeightServiceHighLatency` - P95 > 500ms for 5 minutes
- `BillingServiceHighLatency` - P95 > 500ms for 5 minutes
- `ShiftServiceHighLatency` - P95 > 500ms for 5 minutes
- `NoWeighingsFor30Min` - no weighing activity in 30 minutes

---

## Production Notification Channels

To use in production, add to `monitoring/alertmanager/alertmanager.yml`:

### Email
```yaml
receivers:
  - name: 'critical'
    email_configs:
      - to: 'oncall@company.com'
        from: 'alertmanager@company.com'
        smarthost: 'smtp.gmail.com:587'
        auth_username: 'alerts@gmail.com'
        auth_password: 'app-password-here'
```

### Slack
```yaml
receivers:
  - name: 'critical'
    slack_configs:
      - api_url: 'https://hooks.slack.com/services/YOUR/WEBHOOK/URL'
        channel: '#alerts'
        title: '{{ .GroupLabels.alertname }}'
        text: '{{ range .Alerts }}{{ .Annotations.description }}{{ end }}'
```

### PagerDuty
```yaml
receivers:
  - name: 'critical'
    pagerduty_configs:
      - service_key: 'YOUR_PAGERDUTY_SERVICE_KEY'
        description: '{{ .GroupLabels.alertname }}'
```

### Microsoft Teams
```yaml
receivers:
  - name: 'critical'
    webhook_configs:
      - url: 'https://outlook.webhook.office.com/webhookb2/YOUR/WEBHOOK/URL'
```

---

## Verify Alertmanager Status

Check if Alertmanager is running and configured:

```bash
# Health check
curl http://localhost:9093/-/healthy

# View configuration
curl http://localhost:9093/api/v1/status

# List firing alerts
curl http://localhost:9093/api/v1/alerts

# List all alerts (including resolved)
curl http://localhost:9093/api/v1/alerts?active=true&inhibited=true&silenced=true
```

---

## Troubleshooting

### Webhook not receiving alerts
1. Verify webhook URL is correct: `cat monitoring/alertmanager/alertmanager.yml | grep webhook`
2. Check Alertmanager logs: `docker logs gan-shmuel-alertmanager | grep webhook`
3. Verify Alertmanager restarted: `docker ps | grep alertmanager`

### Alert not firing despite service down
1. Wait 30 seconds (evaluation interval)
2. Check Prometheus: `curl http://localhost:9090/api/v1/rules | jq '.data.groups'`
3. Manually query metric: `curl http://localhost:9090/api/v1/query?query=weight_service_up`

### Old webhook URL still being used
1. Manually edit: `monitoring/alertmanager/alertmanager.yml`
2. Update both `receivers` sections with new URL
3. Restart: `docker compose restart alertmanager`
