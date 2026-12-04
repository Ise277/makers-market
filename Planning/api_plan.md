# Part 2 API plan

## Resource representation

The API exposes the existing marketplace models through Django REST framework `ModelSerializer` classes. JSON is the default representation; clients can request XML with `Accept: application/xml`. Input can be JSON, form data, multipart form data, or XML.

- **Store:** `id`, `owner` (read-only username), `name`, `description`, `created_at`.
- **Product:** `id`, `store` (read-only name), `name`, `description`, `price`, `stock`, optional `image`, `is_active`, `created_at`.
- **Review:** `id`, `product` (read-only ID), `author` (read-only username), `rating`, `comment`, `verified`, `created_at`.

Clients cannot choose another store owner, product store, review author, or verification state. These relationships and security-sensitive values are assigned or preserved by the server. Store and product names are checked for duplicates in the same owner/store scope before saving.

## Endpoint design

Endpoints use plural nouns, nested resources, standard methods, trailing slashes, and meaningful status codes.

| Method and endpoint | Purpose | Access |
| --- | --- | --- |
| `GET /api/stores/` | List stores | Authenticated buyer/vendor with `view_store` |
| `POST /api/stores/` | Create own store | Authenticated vendor with `add_store` |
| `GET /api/vendors/{vendor_id}/stores/` | List one vendor's stores | Authenticated buyer/vendor with `view_store` |
| `GET /api/stores/{store_id}/products/` | List a store's products | Authenticated buyer/vendor with `view_product` |
| `POST /api/stores/{store_id}/products/` | Add a product to own store | Vendor with `add_product` and store ownership |
| `GET /api/products/{product_id}/reviews/` | Retrieve a product's reviews | Authenticated buyer/vendor with `view_review` |

`201 Created` indicates a successful POST, `400 Bad Request` invalid input, `401 Unauthorized` missing/invalid authentication, `403 Forbidden` insufficient role permission or ownership, `404 Not Found` an unknown resource, and `405 Method Not Allowed` an unsupported method.

## Authentication and authorisation

The API supports HTTP Basic Authentication for tools such as Postman and session authentication for an already logged-in browser. Every endpoint requires an authenticated user. Read and write operations additionally check the Django model permissions assigned to the Buyers/Vendors groups in Part 1. Product creation queries the target store and separately verifies that its owner is the authenticated vendor. Basic Authentication must be used only over HTTPS outside local development.

## Request/response sequence

The Part 2 sequence diagram shows a vendor using Postman to create a store and add a product, followed by a buyer retrieving reviews. The important security sequence is: authenticate request → check model permission → validate input → enforce object ownership where applicable → save/query → serialise response as JSON or XML.

## Third-party API plan

The public `/reddit/` page uses the **Django** subreddit. A helper in `marketplace/functions/reddit.py` constructs the Reddit JSON URL, sends a GET request with a descriptive User-Agent and explicit timeout, validates the HTTP/JSON response, and returns only `title`, `author`, and the original Reddit post URL. The Django view catches integration failures and presents a safe empty/error state without exposing credentials, stack traces, or raw upstream responses. Automated tests mock the network call so results do not depend on Reddit availability.
