# API Reference and Request Examples

This document lists representative API curl request commands and JSON payloads to interact with the Box Selection System.

## Endpoint Context
- **Path**: `POST /api/shipping/recommend/`
- **Headers**: `Content-Type: application/json`

---

## 1. Box Found Successfully

### Request (cURL)
```bash
curl -X POST http://127.0.0.1:8000/api/shipping/recommend/ \
  -H "Content-Type: application/json" \
  -d '{
    "products": [
      {"length": "10.00", "width": "5.00", "height": "5.00", "weight": "2.00"},
      {"length": "12.00", "width": "12.00", "height": "12.00", "weight": "1.50"}
    ]
  }'
```

### JSON Response (200 OK)
```json
{
  "success": true,
  "box": {
    "name": "Medium Box",
    "internal_length": "30.00",
    "internal_width": "30.00",
    "internal_height": "30.00",
    "maximum_weight_capacity": "15.00",
    "cost": "3.00",
    "volume": 27000.00
  },
  "message": "Box recommended successfully."
}
```

---

## 2. No Suitable Box Found (Dimensions Exceeded)

### Request (cURL)
```bash
curl -X POST http://127.0.0.1:8000/api/shipping/recommend/ \
  -H "Content-Type: application/json" \
  -d '{
    "products": [
      {"length": "100.00", "width": "10.00", "height": "10.00", "weight": "2.00"}
    ]
  }'
```

### JSON Response (200 OK)
```json
{
  "success": false,
  "box": null,
  "message": "No suitable box found for the order."
}
```

---

## 3. No Suitable Box Found (Weight Capacity Exceeded)

### Request (cURL)
```bash
curl -X POST http://127.0.0.1:8000/api/shipping/recommend/ \
  -H "Content-Type: application/json" \
  -d '{
    "products": [
      {"length": "10.00", "width": "10.00", "height": "10.00", "weight": "60.00"}
    ]
  }'
```

### JSON Response (200 OK)
```json
{
  "success": false,
  "box": null,
  "message": "No suitable box found for the order."
}
```

---

## 4. Validation Error (Negative Values)

### Request (cURL)
```bash
curl -X POST http://127.0.0.1:8000/api/shipping/recommend/ \
  -H "Content-Type: application/json" \
  -d '{
    "products": [
      {"length": "-1.00", "width": "10.00", "height": "10.00", "weight": "2.00"}
    ]
  }'
```

### JSON Response (400 Bad Request)
```json
{
  "products": [
    {
      "length": [
        "Ensure this value is greater than or equal to 0.01."
      ]
    }
  ]
}
```

---

## 5. Validation Error (Empty Products List)

### Request (cURL)
```bash
curl -X POST http://127.0.0.1:8000/api/shipping/recommend/ \
  -H "Content-Type: application/json" \
  -d '{
    "products": []
  }'
```

### JSON Response (400 Bad Request)
```json
{
  "products": {
    "non_field_errors": [
      "This list may not be empty."
    ]
  }
}
```
