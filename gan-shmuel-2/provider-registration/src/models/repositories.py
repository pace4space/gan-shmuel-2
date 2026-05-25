import uuid
from typing import List, Optional, Tuple
from ..database import execute_query
from ..utils.exceptions import NotFoundError, DuplicateError
import asyncpg


class CandidateRepository:

    async def create(self, data: dict) -> uuid.UUID:
        """Insert a new candidate and return its generated UUID."""
        try:
            row = await execute_query(
                """
                INSERT INTO candidates
                  (company_name, contact_email, phone, products,
                   truck_count, capacity_tons_per_day, location, description)
                VALUES ($1, $2, $3, $4::jsonb, $5, $6, $7, $8)
                RETURNING id
                """,
                data["company_name"],
                data["contact_email"],
                data["phone"],
                data["products"],
                data["truck_count"],
                data["capacity_tons_per_day"],
                data["location"],
                data.get("description"),
                fetch_one=True,
            )
            return row["id"]
        except asyncpg.UniqueViolationError:
            raise DuplicateError(
                f"A candidate with email {data['contact_email']} already exists"
            )

    async def list_candidates(
        self,
        status: Optional[str],
        product: Optional[str],
        limit: int,
        offset: int,
    ) -> Tuple[List[dict], int]:
        """Return (rows, total_count) with optional filters applied."""
        conditions = []
        args: list = []
        idx = 1

        if status:
            conditions.append(f"status = ${idx}")
            args.append(status)
            idx += 1

        if product:
            conditions.append(f"products @> ${idx}::jsonb")
            args.append([product])
            idx += 1

        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""

        count_row = await execute_query(
            f"SELECT COUNT(*) FROM candidates {where}",
            *args,
            fetch_one=True,
        )
        total = count_row[0] if count_row else 0

        rows = await execute_query(
            f"""
            SELECT id, company_name, contact_email, location, status,
                   products, truck_count, created_at
            FROM candidates
            {where}
            ORDER BY created_at DESC
            LIMIT ${idx} OFFSET ${idx + 1}
            """,
            *args,
            limit,
            offset,
            fetch_all=True,
        )
        return [dict(r) for r in (rows or [])], total

    async def get_by_id(self, candidate_id: uuid.UUID) -> dict:
        """Fetch a single candidate or raise NotFoundError."""
        row = await execute_query(
            "SELECT * FROM candidates WHERE id = $1",
            candidate_id,
            fetch_one=True,
        )
        if not row:
            raise NotFoundError(f"Candidate {candidate_id} not found")
        return dict(row)

    async def approve(self, candidate_id: uuid.UUID, provider_id: str) -> None:
        """Set status=approved, store provider_id, set approved_at timestamp."""
        await execute_query(
            """
            UPDATE candidates
            SET status = 'approved',
                provider_id = $1,
                approved_at = NOW()
            WHERE id = $2
            """,
            provider_id,
            candidate_id,
        )
