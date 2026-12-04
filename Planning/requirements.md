# System requirements

## Purpose

Makers Market is a multi-vendor eCommerce application. It gives independent vendors controlled inventory tools while giving buyers a shared, session-backed cart and a persistent order history.

## Actors and goals

| Actor | Goals |
| --- | --- |
| Visitor | Browse active products and stores, search the catalogue, register, log in, or recover a password. |
| Buyer | Browse across stores, maintain a cart, check out, receive an invoice, view orders, and write reviews. |
| Vendor | Create, view, edit, and delete only their own stores and products; control price, stock, image, and visibility. |
| Administrator | Manage application records through Django admin using an explicitly created superuser. |

## Functional requirements and acceptance criteria

1. **Account roles.** Registration validates account details and password strength. A buyer joins the Buyers group; a vendor joins the Vendors group. Passwords are hashed by Django.
2. **Authentication.** Login establishes a one-hour session. Logout accepts POST only. Protected anonymous requests redirect to login.
3. **Store CRUD.** A vendor can create, view, edit, and delete owned stores. Another vendor receives 404 for an object they do not own.
4. **Product CRUD.** A vendor can manage products only within owned stores. Name, description, positive price, non-negative stock, optional image, and active state are validated.
5. **Catalogue.** Visitors and buyers see active products from different stores. Search matches product, description, or store names. Inactive products return 404 except to their owner.
6. **Session cart.** Buyers can add, update, and remove quantities. The cart is stored in the Django session and survives navigation. Quantities cannot exceed current stock.
7. **Checkout.** Checkout runs in a database transaction with locked product rows. It rechecks availability, creates an order and immutable item snapshots, decrements stock, and clears the cart.
8. **Invoice email.** A successful checkout sends a concise email containing only order number, date, purchased lines, total, and a thank-you message. Internal objects and debug data are excluded.
9. **Reviews.** Buyers may review without purchasing; those reviews are unverified. A matching order item makes a review verified. Only the author can edit or delete it.
10. **Password recovery.** An account email can generate a 30-minute, single-use reset link. Only a SHA-256 token hash is stored. Used and expired tokens return HTTP 400. Responses do not reveal whether an email is registered.
11. **MariaDB.** The default database backend is Django's MySQL engine through `mysqlclient`, configured for MariaDB using environment variables. Migration files are committed.
12. **Empty installation.** No demo users, stores, products, orders, reviews, or database files ship with the project. Only Django's required records and the two role groups are created by migration/post-migrate setup.

## Non-functional requirements

- Django MVT separation: models, validated forms, views, named URLs, and reusable templates.
- CSRF protection on state-changing forms; POST-only cart mutations and logout.
- Responsive layouts with 44 px minimum controls, visible keyboard focus, semantic landmarks, and reduced-motion support.
- Currency values use `Decimal`, never floating-point arithmetic.
- Secrets, passwords, and host settings come from `.env`; `.env` is excluded from Git.
- Order pages and object-management URLs enforce server-side ownership, not just hidden buttons.

## Scope boundary

This Part 1 build records orders but deliberately does not collect card details or integrate a payment gateway. Checkout is a functional inventory/order workflow, not a real payment service.
