# Access control and data security

## Role and permission matrix

| Capability | Visitor | Buyer | Vendor | Owner check |
| --- | --- | --- | --- | --- |
| Browse active products/stores | Yes | Yes | Yes | Not applicable |
| Register, log in, reset password | Yes | Yes | Yes | Reset token tied to user |
| Add/update/remove cart items | No | Yes | No | Buyer group + `view_product` |
| Checkout and send invoice | No | Yes | No | Buyer group + `add_order` |
| View order history/detail | No | Own only | No | `order.buyer == request.user` |
| Create review | No | Yes | No | Buyer group + `add_review` |
| Edit/delete review | No | Own only | No | `review.author == request.user` |
| Open vendor dashboard | No | No | Yes | Vendors group + `view_store` |
| Create store | No | No | Yes | Vendors group + `add_store` |
| Edit/delete store | No | No | Own only | `store.owner == request.user` |
| Add product | No | No | Own store only | Store ownership + `add_product` |
| Edit/delete product | No | No | Own product only | `product.store.owner == request.user` |
| Django admin | No | No | No | Separately created staff/superuser |

The navigation uses the same role checks to hide irrelevant options, but every protected view also applies authentication and permission decorators. Object-level queries include the owner/author/buyer constraint. A buyer manually entering `/shop/` receives 403; another vendor editing an unowned object receives 404.

## Data protection decisions

- Django's `UserCreationForm` and `SetPasswordForm` apply password validators; Django stores password hashes rather than plaintext.
- Reset tokens use `secrets.token_urlsafe(32)`. The raw token appears only in the emailed URL; the database stores its SHA-256 digest, expiry, and used state.
- Password-reset responses are identical for known and unknown email addresses to reduce account enumeration.
- Login sessions expire after one hour. Session cookies are HTTP-only and use `SameSite=Lax`.
- All forms include Django CSRF tokens. Logout, deletion, cart changes, and checkout use POST.
- MariaDB credentials, email credentials, `SECRET_KEY`, hosts, and debug mode are externalized. `.env` and database/media content are Git-ignored.
- Product image uploads are optional and stored outside source control. Production deployment requires validated content, size limits, HTTPS, secure cookies, and a production web/email server.

## Checkout integrity

`transaction.atomic()` wraps order creation and stock changes. `select_for_update()` locks affected products on MariaDB. The view rereads price, active state, and stock inside the transaction, so stale session values cannot set prices or oversell inventory. A failure aborts the order. Invoice item names, store names, quantities, and unit prices are copied into `OrderItem`, preserving historical invoices after later product edits.
