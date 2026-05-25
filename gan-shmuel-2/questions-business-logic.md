# Workshop Questions — Business Logic (Billing Rate Logic)
Generated: 2026-05-25

---

### Q1: Where does the billing service decide which rate to apply to a transaction, and what is the precedence rule?

**Look at:** `billing-service/src/services/bill_service.py:162-185` (`_find_applicable_rate`)
**Hands-on:** Trace what happens when a provider has both an `ALL`-scoped rate and a provider-specific rate for the same product. Which wins? Add a second `elif` branch that catches a third scope and verify whether it would ever be reached.

---

### Q2: How does `scope` in the `Rates` table distinguish a general rate from a provider-specific one, and why is the current schema problematic?

**Look at:** `billing-service/billingdb.sql` + `billing-service/src/services/bill_service.py:179-181`
**Hands-on:** Open `billingdb.sql`. The `scope` column is `varchar(50)`. The code compares it with `str(provider_id)` and `'ALL'`. What would happen if a provider ID came back as `10001` (the `AUTO_INCREMENT` start value) and a rate row had `scope = '10001'`? Insert a test row and call `GET /bill/10001?from=...&to=...` to confirm.

---

### Q3: What happens to a bill if the weight service is unreachable during `generate_bill`?

**Look at:** `billing-service/src/services/bill_service.py:53-57`
**Hands-on:** Stop the weight service container (`docker stop weight-service`), then call `curl "http://localhost:5002/bill/1?from=20260101000000&to=20260201000000"`. What does the response say? Is it an error or a valid bill? What is the `total`? Restart the service after.

---

### Q4: The `_calculate_bill_totals` method skips transactions where `produce == 'na'` or `neto == 'na'`. What real-world weighing scenario produces a transaction with `neto = 'na'`?

**Look at:** `billing-service/src/services/bill_service.py:110-115` then cross-reference `weight-service/CLAUDE.md` (weighing process flow — OUT step)
**Hands-on:** Look up the weight service's `POST /weight` spec. What direction produces the `neto` value? Can a truck exit without having entered? If a truck goes directly OUT without an IN session, what does `neto` equal in the weight service response?

---

### Q5: Why does the `rate` field stored in `products_data` always reflect the rate of the *first* matching transaction for a product, even if later transactions had a different rate?

**Look at:** `billing-service/src/services/bill_service.py:132-143`
**Hands-on:** Find the line that sets `products_data[product]['rate']`. Now add a second rate for the same product with a different scope and imagine two transactions arrive — one matched to `ALL`, one matched to provider-specific. Would the reported `rate` in the response be correct? Is the `pay` total still accurate even if the displayed rate is wrong?

---

### Q6: Rate uploads use `DELETE FROM Rates` before inserting new rows, with `autocommit=True` on the connection. What is the failure mode if the upload crashes mid-insert?

**Look at:** `billing-service/src/database.py:31` (pool config `autocommit=True`) and any route in `billing-service/src/routers/rates.py` that handles `POST /rates`
**Hands-on:** Check whether `POST /rates` wraps the delete + inserts in a transaction. What is the state of the `Rates` table if the upload of 100 rows fails after row 50? How would you reproduce this with a malformed Excel row?

---

### Q7: The bill response includes a `truckCount` that reflects trucks *registered* to the provider, not trucks that *appeared* in transactions. Could `truckCount` and `sessionCount` diverge, and what would that tell an operator?

**Look at:** `billing-service/src/services/bill_service.py:46-47` vs `billing-service/src/services/bill_service.py:144`
**Hands-on:** Register a provider with 3 trucks but only submit weight transactions for 1. Call `GET /bill/{id}`. Observe `truckCount` vs `sessionCount`. Is the gap surfaced to the user in the API response schema? Should it be?
