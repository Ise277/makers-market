# Failure and recovery plan

| Failure or unexpected behaviour | System response | Recovery / evidence |
| --- | --- | --- |
| Invalid registration, weak password, duplicate email | Render the form with field errors; do not create the user. | Correct input and resubmit. Automated registration tests. |
| Incorrect login credentials | Django's authentication form displays a generic error. | Retry or use password recovery. No account detail is exposed. |
| Unknown email during password recovery | Show the same success message as for a known email; send nothing. | Prevents straightforward account enumeration. Test included. |
| Expired, used, or unknown reset token | HTTP 400 with a request-new-link page. | Request another token. Automated tests cover expiry and reuse. |
| Anonymous protected request | Redirect to login with a safe `next` destination. | Log in with the correct role. |
| Wrong role or missing permission | HTTP 403; no protected data is changed. | Use an authorized account. Direct-URL tests included. |
| Vendor edits another vendor's object | HTTP 404 from the ownership-scoped query. | Return to own vendor dashboard. Tests included. |
| Inactive or deleted product requested | HTTP 404 for visitors/buyers; owner can manage inactive product. | Browse active catalogue or reactivate as owner. |
| Quantity exceeds stock | Keep cart unchanged and show available quantity. | Lower quantity. Test included. |
| Stock changes after item enters cart | Atomic checkout aborts before creating an order or sending email. | Review cart and adjust quantity. Test included. |
| Empty checkout | No order is created; show an error and return to catalogue/cart. | Add an item first. Test included. |
| Duplicate store/product name | Show a friendly form error before database insertion. | Choose a unique name for that owner/store. Tests included. |
| Invoice email backend fails | Order remains committed; log the error and tell the buyer the invoice is available in their order page. | Correct SMTP settings; no misleading rollback of a valid order. |
| Missing product image | Render an intentional store-branded geometric placeholder. | Vendor can upload an image later; no broken external asset. |
| Narrow mobile viewport | Single-column product/form layouts and wrapped navigation; no horizontal scrolling. | Verified at 375 px. |
| Production misconfiguration | Development defaults are explicitly documented as unsafe for production. | Set strong secret, `DEBUG=False`, proper hosts, HTTPS, and production services. |

No unhandled exception is intentionally converted into a false success. Unexpected server errors remain errors and should be logged by the production deployment.
