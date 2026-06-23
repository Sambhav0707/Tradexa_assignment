# AI-Assisted Box Selection System

An e-commerce warehouse shipping box recommendation engine built using Django and Django REST Framework. The system recommends the most suitable shipping box for a customer order containing one or more products, optimizing for lowest cost and smallest volume.

---

## 1. Tech Stack
- **Language**: Python 3.12+ (Tested on Python 3.13.2)
- **Framework**: Django 5.0.x
- **API Tooling**: Django REST Framework (DRF) 3.15.x
- **Database**: SQLite (built-in)
- **Test Engine**: pytest, pytest-django 4.12.x
- **Formatters**: black, isort, flake8

---

## 2. Installation and Setup

### Prerequisites
Ensure Python 3.12+ is installed on your local environment.

### Setup Steps
1. **Navigate to the Project Root**:
   ```bash
   cd box_selection_system
   ```

2. **Initialize a Virtual Environment**:
   ```bash
   python -m venv .venv
   ```

3. **Activate the Virtual Environment**:
   - **Windows (PowerShell)**:
     ```powershell
     .venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux**:
     ```bash
     source .venv/bin/activate
     ```

4. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Run Database Migrations**:
   ```bash
   python manage.py migrate
   ```

6. **Load Shipping Box Fixtures**:
   ```bash
   python manage.py loaddata fixtures/boxes.json
   ```

7. **Run the Development Server**:
   ```bash
   python manage.py runserver
   ```
   The application will be accessible at `http://127.0.0.1:8000/`.

---

## 3. Run Automated Tests

To execute the automated test suite verifying models, serializers, service layers, and integration view mappings, run:
```bash
pytest
```
To view historical execution logs, see [TEST_OUTPUT.md](TEST_OUTPUT.md).

---

## 4. API Reference Summary

### Recommendation Endpoint
- **URL**: `/api/shipping/recommend/`
- **Method**: `POST`
- **Headers**: `Content-Type: application/json`

#### Request Payload Schema
```json
{
  "products": [
    {
      "length": "Decimal (positive)",
      "width": "Decimal (positive)",
      "height": "Decimal (positive)",
      "weight": "Decimal (positive)"
    }
  ]
}
```

#### Response Envelope Schema
```json
{
  "success": "Boolean",
  "box": {
    "name": "String",
    "internal_length": "Decimal",
    "internal_width": "Decimal",
    "internal_height": "Decimal",
    "maximum_weight_capacity": "Decimal",
    "cost": "Decimal",
    "volume": "Decimal"
  },
  "message": "String"
}
```
*Note: If no box matches, `box` is returned as `null` with a `200 OK` status and `success: false`.*

For copy-pasteable requests and responses, see [api_examples.md](docs/api_examples.md).

---

## 5. Project Folder Structure
```text
box_selection_system/
│
├── manage.py
├── requirements.txt
├── README.md
├── AI_USAGE.md
├── TEST_OUTPUT.md
├── pytest.ini
├── .gitignore
│
├── config/                  # Settings, main routing, WSGI/ASGI entrypoints
│   ├── settings.py
│   └── urls.py
│
├── shipping/                # Core domain application folder
│   ├── admin.py             # Box Django admin configs
│   ├── models.py            # Box database structures & constraints
│   ├── serializers.py       # DRF validation & payload schemas
│   ├── services.py          # Optimal box selection algorithm
│   ├── urls.py              # Shipping API routes
│   └── views.py             # Thin REST View class
│
├── tests/                   # Automated pytest suite
│   ├── test_models.py       # Database constraints validation
│   ├── test_services.py     # Service logic & tie-breaker checks
│   ├── test_algorithm.py    # Dimension sorting & boundary checks
│   └── test_views.py        # API client integration tests
│
├── fixtures/                # Database seed files
│   └── boxes.json           # Available shipping boxes configuration
│
└── docs/                    # Architectural notes & Curl configurations
    ├── api_examples.md
    └── assignment_notes.md
```

---

## 6. Core Design Decisions
- **Non-Persistent Products**: Products are treated strictly as request-level input data. They are not stored in database tables, preventing database bloat and maintaining transactional cleanliness.
- **Sorted-Dimension Rotation**: Rotation is supported by pre-sorting both product and box dimensions in ascending order prior to comparisons.
- **Tie-Breaking Rule**: Evaluates lowest cost as primary criterion, resolving ties by selecting the box with the smallest internal volume to minimize packaging void-fill costs.
- **Decimal Fields**: Financial and dimensional values utilize `DecimalField` to prevent floating-point calculation errors.
- **Relational Integrity**: Enforces check constraints directly at the database level to ensure dimensions and weights cannot be set $\le 0$.

For deep-dive notes, see [assignment_notes.md](docs/assignment_notes.md).
