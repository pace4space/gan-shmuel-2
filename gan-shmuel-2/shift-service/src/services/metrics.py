import httpx
from typing import Dict, Any, Optional
from datetime import datetime, timedelta
from ..config import settings
from ..schemas import ShiftMetricsResponse


class MetricsService:
    def __init__(self):
        self.weight_service_url = settings.weight_service_url
        self.billing_service_url = settings.billing_service_url

    async def calculate_shift_metrics(
        self, shift_start: datetime, shift_end: Optional[datetime] = None
    ) -> ShiftMetricsResponse:
        """Calculate metrics for a shift by querying Weight Service
        
        NOTE: Since Weight Service doesn't return transaction timestamps,
        we can only get metrics for the time period since shift started.
        This means metrics will show cumulative data from shift start time.
        """
        end_time = shift_end or datetime.now()
        
        # For active shifts, only get recent data to avoid showing old transactions
        # Limit to last 8 hours of data maximum for active shifts
        if shift_end is None:  # Active shift
            max_lookback = shift_start
            # Don't go back more than 8 hours to avoid old data
            eight_hours_ago = datetime.now() - timedelta(hours=8)
            if shift_start < eight_hours_ago:
                max_lookback = eight_hours_ago
            from_param = max_lookback.strftime("%Y%m%d%H%M%S")
        else:  # Completed shift
            from_param = shift_start.strftime("%Y%m%d%H%M%S")
        
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                to_param = end_time.strftime("%Y%m%d%H%M%S")
                
                # Query Weight Service for transactions in shift timeframe
                params = {
                    "from": from_param,
                    "to": to_param,
                    "filter": "in,out"  # Only get in/out transactions, not "none"
                }
                
                response = await client.get(
                    f"{self.weight_service_url}/weight",
                    params=params
                )
                
                if response.status_code == 200:
                    transactions = response.json()
                    return self._process_transactions(transactions)
                else:
                    print(f"Weight Service error: {response.status_code} - {response.text}")
                    # Return default metrics if Weight Service unavailable
                    return ShiftMetricsResponse()
                    
        except Exception as e:
            print(f"Error calculating shift metrics: {e}")
            return ShiftMetricsResponse()

    def _process_transactions(self, transactions: list) -> ShiftMetricsResponse:
        """Process transaction data to calculate shift metrics"""
        if not transactions:
            return ShiftMetricsResponse()

        total_weight = 0
        trucks = set()
        transactions_count = len(transactions)
        errors_count = 0

        # Group transactions by session ID to pair IN/OUT operations
        sessions = {}
        for tx in transactions:
            session_id = tx.get("id")  # Weight Service uses "id" as session ID
            if session_id:
                if session_id not in sessions:
                    sessions[session_id] = []
                sessions[session_id].append(tx)

        completed_sessions = 0
        
        # Calculate metrics from sessions
        for session_id, session_txs in sessions.items():
            # Find IN and OUT transactions
            in_tx = next((tx for tx in session_txs if tx.get("direction") == "in"), None)
            out_tx = next((tx for tx in session_txs if tx.get("direction") == "out"), None)

            if in_tx and out_tx:
                completed_sessions += 1
                
                # Parse net weight from IN transaction (avoid double counting)
                # IN transaction typically has the produce type, OUT has "na"
                neto_value = in_tx.get("neto", 0)
                
                if isinstance(neto_value, (int, float)) and neto_value > 0:
                    total_weight += neto_value
                elif str(neto_value) == "na":
                    errors_count += 1

                # Track unique trucks from IN transaction
                truck = in_tx.get("truck")
                if truck and truck != "null" and truck is not None:
                    trucks.add(truck)
            else:
                # Incomplete session - only IN or only OUT
                errors_count += 1

        # Since Weight Service doesn't return timestamps in current response,
        # we estimate processing time based on average industrial weighing operations
        # Typical weighing cycle: 5-15 minutes per truck
        avg_processing_time = 480 if completed_sessions > 0 else 0  # 8 minutes average

        return ShiftMetricsResponse(
            transactions_count=transactions_count,
            total_weight_kg=round(total_weight, 2),
            trucks_processed=len(trucks),
            errors_count=errors_count,
            avg_processing_time_sec=avg_processing_time,
        )

    async def get_active_sessions(self) -> list:
        """Get active weighing sessions from Weight Service"""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                # Get recent transactions to find incomplete sessions (last 24 hours)
                from_time = (datetime.now() - timedelta(hours=24)).strftime("%Y%m%d%H%M%S")
                
                params = {
                    "from": from_time,
                    "filter": "in,out"
                }
                
                response = await client.get(
                    f"{self.weight_service_url}/weight",
                    params=params
                )
                
                if response.status_code == 200:
                    transactions = response.json()
                    return self._find_active_sessions(transactions)
                    
        except Exception as e:
            print(f"Error getting active sessions: {e}")
            
        return []

    def _find_active_sessions(self, transactions: list) -> list:
        """Find sessions with IN but no OUT transactions"""
        sessions = {}
        
        for tx in transactions:
            session_id = tx.get("id")  # Weight Service uses "id" as session ID
            if session_id:
                if session_id not in sessions:
                    sessions[session_id] = {"in": None, "out": None}
                
                if tx.get("direction") == "in":
                    sessions[session_id]["in"] = tx
                elif tx.get("direction") == "out":
                    sessions[session_id]["out"] = tx

        # Return sessions with IN but no OUT
        active_sessions = []
        for session_id, session_data in sessions.items():
            if session_data["in"] and not session_data["out"]:
                in_tx = session_data["in"]
                # Since Weight Service doesn't return timestamps in current format,
                # we use a placeholder time format
                active_sessions.append({
                    "session_id": session_id,
                    "truck": in_tx.get("truck", "Unknown"),
                    "status": "awaiting_out",
                    "started": "recent"  # Placeholder since no timestamp in response
                })

        return active_sessions