# Part 2 REST API guide

The API is mounted at `/api/` and uses the same Buyers/Vendors groups and Django model permissions as the HTML application. JSON is the default representation. Add `Accept: application/xml` to a request to receive XML.

## Authentication

Postman: open **Authorization**, choose **Basic Auth**, and enter the username/password of a registered buyer or vendor. Every endpoint requires authentication. Outside local development, Basic Authentication must be sent only over HTTPS.

A logged-in browser can also use session authentication. Session-authenticated writes remain subject to Django REST framework's CSRF checks.

## Endpoints

| Method | Endpoint | Successful response | Purpose |
| --- | --- | --- | --- |
| GET | `/api/stores/` | 200 | List stores. |
| POST | `/api/stores/` | 201 | Vendor creates an own store. |
| GET | `/api/vendors/{vendor_id}/stores/` | 200 | Retrieve stores under one vendor. |
| GET | `/api/stores/{store_id}/products/` | 200 | Retrieve products for one store. |
| POST | `/api/stores/{store_id}/products/` | 201 | Vendor adds a product to an owned store. |
| GET | `/api/products/{product_id}/reviews/` | 200 | Retrieve reviews for one product. |

Buyers can read but receive `403 Forbidden` for creation. A vendor receives `403 Forbidden` when attempting to add a product to another vendor's store. Non-owner read responses include only active products; owners can also retrieve their inactive products.

## Create a store

Request:

```http
POST /api/stores/
Authorization: Basic <vendor-credentials>
Content-Type: application/json
```

```json
{
  "name": "Clay Works",
  "description": "Small-batch ceramics."
}
```

Successful response: `201 Created`.

```json
{
  "id": 1,
  "owner": "vendor_name",
  "owner_id": 1,
  "name": "Clay Works",
  "description": "Small-batch ceramics.",
  "created_at": "2026-12-04T12:00:00Z"
}
```

The server always assigns `owner` from the authenticated request. Do not send another user's ID.

## Add a product to a store

Replace `1` with the ID returned by store creation:

```http
POST /api/stores/1/products/
Authorization: Basic <vendor-credentials>
Content-Type: application/json
```

```json
{
  "name": "Stoneware mug",
  "description": "Hand-finished mug.",
  "price": "24.50",
  "stock": 12,
  "is_active": true
}
```

Successful response: `201 Created`. The server assigns the store from the URL. Price must be at least `0.01`, stock cannot be negative, and duplicate product names within the store return `400 Bad Request`.

## Retrieve as XML

In Postman, open **Headers**, add `Accept` with value `application/xml`, and send any supported GET or POST request. For example:

```http
GET /api/stores/1/products/
Accept: application/xml
Authorization: Basic <buyer-or-vendor-credentials>
```

```xml
<?xml version="1.0" encoding="utf-8"?>
<root>
  <list-item>
    <id>1</id>
    <store>Clay Works</store>
    <name>Stoneware mug</name>
    <price>24.50</price>
    <stock>12</stock>
  </list-item>
</root>
```

The actual response also includes the remaining serializer fields.

## Status codes

- `200 OK`: retrieval succeeded.
- `201 Created`: valid store/product created.
- `400 Bad Request`: malformed or invalid input, including duplicates.
- `401 Unauthorized`: credentials missing or invalid.
- `403 Forbidden`: valid account without the required role permission or ownership.
- `404 Not Found`: vendor, store, or product does not exist.
- `405 Method Not Allowed`: endpoint does not support that HTTP method.

## Postman collection

Import `docs/makers_market_api.postman_collection.json` into Postman. Set the collection variables `base_url`, `vendor_username`, `vendor_password`, `buyer_username`, and `buyer_password`. After creating a store/product, set `vendor_id`, `store_id`, and `product_id` to the returned IDs. No real credentials are included in the collection.

## Reddit integration

Visit `http://127.0.0.1:8000/reddit/`. The helper requests the public r/django JSON feed with a descriptive User-Agent, explicit timeout, and a maximum of eight posts. Titles, authors, and original Reddit links are displayed. Network errors, non-success responses, invalid JSON, and unexpected payloads produce a safe fallback with a direct r/django link rather than a server error.
