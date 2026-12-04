# User-interface layout plan

## Design direction

The interface uses an editorial marketplace layout: a split navigation header, a two-panel storefront hero, and a dense product-first grid. Deep teal identifies market actions, warm paper keeps forms readable, and pale yellow marks selections and order summaries. Dotted separators and geometric product placeholders provide a consistent craft-market signature without requiring demo data or remote images.

## Page map

- **Catalogue:** hero → search/store filters → active product grid → explicit empty state.
- **Store page:** vendor/store identity → description → owner management actions when authorized → product collection.
- **Product page:** large product visual → store, name, price, description, stock → buyer cart form or owner edit actions → reviews and verification labels.
- **Register/login:** explanatory role panel → validated form → recovery/navigation links.
- **Vendor dashboard:** store count and inventory summaries → add product, edit store, remove store → first-store empty state.
- **Cart:** editable quantity per row → remove action → line totals → checkout summary.
- **Checkout:** purchased lines and buyer email → final total → POST-only order button.
- **Orders:** chronological order list → invoice-style detail with preserved item snapshots.
- **Password recovery:** email form → generic confirmation → one-time reset form or invalid-link state.
- **403/404:** clear explanation and working route back to the market.

## Responsive behaviour

- Desktop: three-column catalogue, split product detail, two-column cart/checkout, and two-panel authentication forms.
- Tablet: two-column catalogue and condensed management rows.
- Mobile (375 px): one-column products and forms, stacked summaries, wrapped navigation, no fixed-width page element, and no horizontal scrolling.
- Controls have visible focus states and minimum touch heights. Reduced-motion preferences disable nonessential transitions.

## User feedback

Success, warning, and error messages appear beneath the header. Forms show field-level and non-field errors. Destructive actions use confirmation pages. Empty catalogues, stores, carts, orders, and review collections explain the next useful action instead of presenting blank content.
