# Verification record

## Automated verification

Command:

```bash
python manage.py test --settings=makers_market.test_settings
```

Result:

```text
Found 50 test(s).
System check identified no issues (0 silenced).
..................................................
Ran 50 tests in 0.480s
OK
```

Coverage includes:

- Buyers/Vendors groups and their model permissions.
- Buyer/vendor registration, password hashing, unique email, weak-password rejection, login redirect, session expiry, and POST-only logout.
- Vendor dashboard protection, role-specific navigation, store CRUD, product CRUD, friendly duplicate validation, price validation, and object ownership.
- Inactive-product visibility and catalogue search.
- Anonymous/vendor cart denial, session aggregation, quantity updates/removal, stock limits, and totals.
- Successful checkout, stock decrement, cart clearing, order/item snapshots, order ownership, and empty/stale checkout failures.
- Exact invoice subject, sender, recipient, order number, line item, total, and thank-you text; absence of internal/debug strings.
- Unverified reviews, verified purchase reviews, duplicate prevention, author ownership, editing, and deletion.
- Reset-token hashing, 30-minute expiry, generic unknown-email response, password change, token reuse rejection, and older-token invalidation.
- Named URL resolution, CSRF rendering, and static-file discovery.

Additional commands passed:

```text
python manage.py check
System check identified no issues (0 silenced).

python manage.py makemigrations --check --dry-run --settings=makers_market.test_settings
No changes detected
```

All migrations were also applied to a fresh isolated database. The default application settings use MariaDB and `mysqlclient`; the sandbox did not provide a running MariaDB daemon, so automated application tests used the explicitly isolated SQLite test settings. No SQLite database is shipped, and this does not change the production/default configuration.

## Manual browser verification

Browser: Chromium. Desktop viewport: 1440 × 1000. Mobile viewport: 375 × 812. Verification used an empty, isolated browser-test database that is not part of the submission.

| Flow | Observed result |
| --- | --- |
| Empty catalogue | Hero, filters, navigation, and useful no-products state rendered. |
| Vendor registration | Valid form created a vendor, logged them in, and opened `/shop/`. |
| Vendor navigation | “My shop” visible; buyer cart/orders links absent. |
| Create store | “Chosen 4 Beyond” created through the form and its detail page opened. |
| Create product | “Sneakers”, price $30.00, stock 10, and active state saved. |
| Vendor product actions | Edit and remove actions visible to the product owner. |
| Logout | POST logout returned to public catalogue and removed vendor controls. |
| Buyer registration | Buyer account created; Orders and Cart appeared, My shop did not. |
| Product/cart | Added one Sneakers; Cart badge became 1; line and total were $30.00. |
| Checkout | Review page showed buyer email and product line; POST created an order. |
| Order result | Cart cleared to 0, stock changed from 10 to 9, invoice-style order page rendered. |
| Verified review | Buyer posted a five-star review after purchase; “Verified purchase” displayed. |
| Direct authorization URL | Logged-in buyer opening `/shop/` received the designed HTTP 403 page. |
| Mobile product/catalogue | No horizontal overflow; `scrollWidth` equalled the 375 px viewport. |
| Runtime monitoring | No unexpected console errors, warnings, or missing assets after favicon correction. The intentional `/shop/` 403 is an expected browser error response. |

The invoice email's exact text is asserted in the automated checkout test. The browser's invoice page independently confirmed the same buyer-facing information and order history.
