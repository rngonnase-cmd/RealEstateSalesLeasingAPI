# Sample Data for Swagger Demo

JSON fixtures matching the exact fields returned/expected by each app's serializers, for pasting into Swagger UI ("Try it out") or seeding a demo. IDs cross-reference each other (e.g. `properties` created_by matches a user in `01_auth.json`, `reviews.property` matches a property id, etc.) so the dataset is internally consistent.

| File | Covers | Endpoints |
|---|---|---|
| `01_auth.json` | Users, register/login/refresh/logout, password reset, email verification, profile | `/api/accounts/*` |
| `02_categories.json` | Property categories | `/api/categories/*` |
| `03_agents.json` | Agent profiles, register/approve/reject | `/api/agents/*`, `/api/admin/agents/*` |
| `04_properties.json` | Properties (list + detail shape), images | `/api/properties/*` |
| `05_reviews.json` | Property & agent reviews | `/api/reviews/*` |
| `06_favorites.json` | Saved/favorited properties | `/api/favorites/*` |
| `07_inquiries.json` | Buyer/renter inquiries + agent responses | `/api/inquiries/*` |
| `08_inspections.json` | Inspection bookings + status updates | `/api/inspections/*` |
| `09_notifications.json` | User notifications | `/api/notifications/*` |

Each file has a `_endpoints` key documenting which HTTP verbs/paths it applies to, plus `*_request` keys for POST/PATCH bodies and `results`/`*_response` keys shaped like the actual API responses (list endpoints use the paginated `results` array shape; swap in `{"count": N, "next": null, "previous": null, "results": [...]}` if pagination is enabled).

Passwords in `01_auth.json` are demo-only placeholders — never reuse them outside this sample dataset.
