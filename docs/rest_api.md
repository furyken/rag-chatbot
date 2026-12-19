# REST API Design

## HTTP Methods
GET reads a resource and must not change server state. POST creates a new resource. PUT replaces a whole resource and is idempotent. PATCH applies a partial update to a resource. DELETE removes a resource.

## Status Codes
Return 200 for success, 201 when a resource is created, and 204 when there is no content to return. Use 400 for invalid input, 401 when the caller is not authenticated, 403 when authenticated but not allowed, and 404 when the resource does not exist. Use 500 for unexpected server errors.

## Idempotency
An operation is idempotent if repeating it gives the same result as running it once. GET, PUT and DELETE are idempotent. POST usually is not, so clients should use an idempotency key when retrying payments.

## Pagination
Large collections should be paginated with limit and offset parameters or with a cursor. Return the total count or a next-page link so clients know when to stop.
