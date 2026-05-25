#!/bin/bash
# Generate .cnf files with password from .env

set -e

# Source .env to load MYSQL_ROOT_PASSWORD
if [ ! -f ".env" ]; then
    echo "Error: .env file not found"
    exit 1
fi

# Export all non-comment lines from .env
export $(grep -v '^#' .env | xargs)

if [ -z "$MYSQL_ROOT_PASSWORD" ]; then
    echo "Error: MYSQL_ROOT_PASSWORD not set in .env"
    exit 1
fi

echo "Generating .cnf files..."

# Generate weight.cnf
cat > monitoring/exporters/weight.cnf << EOF
[client]
host=weight-db
port=3306
user=root
password=${MYSQL_ROOT_PASSWORD}
EOF

# Generate billing.cnf
cat > monitoring/exporters/billing.cnf << EOF
[client]
host=billing-db
port=3306
user=root
password=${MYSQL_ROOT_PASSWORD}
EOF

# Generate shift.cnf
cat > monitoring/exporters/shift.cnf << EOF
[client]
host=shift-db
port=3306
user=root
password=${MYSQL_ROOT_PASSWORD}
EOF

echo "✅ .cnf files generated"
echo "Restarting exporters..."

docker compose up -d --force-recreate weight-db-exporter billing-db-exporter shift-db-exporter

sleep 3
echo "✅ Exporters restarted. Checking metrics..."

curl -s http://localhost:9104/metrics | grep "^mysql_global_status" | head -3
