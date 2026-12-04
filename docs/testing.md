# Verification record

## Automated verification

Command:

```bash
python manage.py test --settings=makers_market.test_settings
```

Result:

```text
Found 86 test(s).
System check identified no issues (0 silenced).
......................................................................................
Ran 86 tests in 0.621s
OK
```

### Part 1 regression coverage

- Buyers/Vendors groups and model permissions.
- Registration, password hashing, unique email, login/session behaviour, and POST-only logout.
- Vendor store/product CRUD, friendly duplicate validation, role-specific navigation, and object ownership.
- Catalogue visibility, session cart, stock limits, transactional checkout, order snapshots, and exact invoice email content.
- Verified/unverified reviews, duplicate prevention, author ownership, editing, and deletion.
- Hashed, expiring, single-use password-reset tokens.
- Named URL resolution, CSRF rendering, and static-file discovery.

### Part 2 API coverage

- Anonymous requests return 401 and Basic Authentication succeeds.
- Buyers and vendors retrieve stores, vendor-specific stores, products, and reviews.
- Vendors create stores/products with 201 responses and server-assigned relationships.
- Buyers cannot create stores/products; vendors cannot add products to another vendor's store.
- Invalid fields, duplicate names, and invalid prices return 400 rather than database errors.
- Unknown resources return 404 and unsupported methods return 405.
- JSON and XML response representations.
- Non-owners see only active products; owners also see inactive products.
- Session authentication works for a logged-in browser.

### Part 2 Reddit coverage

- Request URL, descriptive User-Agent, parameters, and explicit timeout.
- Successful JSON parsing into title, author, and original Reddit permalink.
- Safe handling of timeouts, HTTP errors, invalid JSON, and unexpected payload shapes.
- Subreddit/limit validation before network access.
- Successful, empty, and failure template states, safe external-link attributes, and GET-only routing.
- External requests are mocked in automated tests, making the suite deterministic.

Additional commands passed:

```text
python manage.py check
System check identified no issues (0 silenced).

python manage.py makemigrations --check --dry-run --settings=makers_market.test_settings
No changes detected
```

Part 2 required no model changes. All migrations were applied to a fresh isolated browser-test database. The default application settings use MariaDB and `mysqlclient`; the sandbox did not provide a running MariaDB daemon, so automated tests used the explicitly isolated SQLite test settings. No SQLite database is shipped.

## Live HTTP API verification

An isolated test server and database were used. Accounts and records created during verification are not included in the submission.

| Request | Observed result |
| --- | --- |
| Anonymous `GET /api/stores/` | 401 Unauthorized. |
| Vendor `POST /api/stores/` | 201 Created; response owner was `api_vendor`. |
| Vendor `POST /api/stores/1/products/` | 201 Created; product price `24.50`, stock `12`, and store ID `1`. |
| Buyer `GET /api/stores/` | 200 OK; created store returned as JSON. |
| Buyer `GET /api/stores/1/products/` with `Accept: application/xml` | 200 OK; `application/xml` response contained the created product. |
| Buyer `POST /api/stores/` | 403 Forbidden with a safe permission message. |
| Vendor `GET /api/products/1/reviews/` | 200 OK; review author, rating, comment, and verified state returned. |

The importable Postman collection in `docs/` provides equivalent requests without credentials.

## Browser verification

Browser: Chromium. Desktop viewport: 1440 × 1000. Mobile viewport: 375 × 812.

### Part 1 flows

The original browser record verified vendor/buyer registration, store/product creation, cart and checkout, stock decrement, invoice/order pages, verified reviews, role-specific navigation, and the intentional buyer `/shop/` 403 response. The invoice email's exact text is asserted in the automated checkout test.

### Part 2 Reddit page

- `/reddit/` loaded through the real Django view and route at desktop and mobile sizes.
- Populated states were visually checked using a temporary mocked helper response: post titles, authors, original links, count, and long-title wrapping rendered correctly without horizontal overflow.
- A real outbound Reddit request was also attempted. The environment returned network timeout/SSL failures, so the page displayed the designed safe fallback with a direct r/django link. No live Reddit post success is claimed.
- Successful parsing and post display remain covered by deterministic automated tests. On a network that permits Reddit access, the same view displays the fetched posts without code changes.
