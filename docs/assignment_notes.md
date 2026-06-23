# Engineering Architecture and Assignment Notes

This document highlights technical decisions, domain assumptions, complexity models, and design trade-offs made during development.

---

## 1. Domain Decisions & Assumptions

### Simplified Box Selection Strategy
Instead of a complex, non-deterministic 3D bin packing solver (which is NP-hard, difficult to test, and computationally expensive for standard warehouse endpoints), we use a deterministic sorted-dimension verification strategy:
- A box is a valid candidate for the order if:
  - **Individual fit**: Every product in the order individually fits within the box dimensions (allowing rotation).
  - **Combined weight**: The combined weight of all products is $\le$ the box's weight limit.
- If multiple boxes meet these conditions, we select:
  1. The **lowest cost** box.
  2. If costs are identical, the box with the **smallest internal volume**.

This keeps calculations deterministic, reliable, and performant.

### Non-Persistent Products
Products are represented solely in the input request payload validation layer using serializer objects (`ProductInputSerializer`). We do not store products in the database. Product items represent incoming customer cart orders and do not represent static warehouse layouts, preventing SQLite DB bloat.

---

## 2. Algorithm Complexity Analysis
Evaluating an order with $P$ products against $B$ warehouse shipping boxes:
- For each box candidate ($B$ records):
  - Sorting the box's 3 dimensions: $O(3 \log 3) \approx O(1)$ constant time.
  - Sorting each product's 3 dimensions: $P \times O(3 \log 3) \approx O(P)$ linear time.
  - Comparing sorted dimensions: $O(P)$ comparisons.
  - Accumulating combined weight: $O(P)$ additions.
- Python sorting of valid candidates: $O(C \log C)$ where $C$ is the count of matches ($C \le B$).

Since sorting 3 values is $O(1)$, the evaluation per box scales strictly linearly with the number of products in the payload.
- **Overall Time Complexity**: **$O(B \times P)$**
- **Auxiliary Space Complexity**: **$O(P + C)$** to hold normalized arrays and valid database candidates.

This provides maximum horizontal scalability and response speeds.

---

## 3. Database Integrity & Constraints
SQLite is lightweight but supports complete relational SQL validation:
- **`CheckConstraints`**: Enforced at the SQLite engine level to ensure dimensions and weight capacity are strictly greater than zero and costs are $\ge 0$.
- **Precision (Decimal vs Float)**: Using `DecimalField` for dimensions, weights, and costs prevents floating-point conversion errors during comparisons and financial calculations.
