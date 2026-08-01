# Entity Relationship Diagram

```mermaid
erDiagram
    USER ||--o| AGENTPROFILE : "has (if agent)"
    USER ||--o{ PROPERTY : "creates (as agent)"
    USER ||--o{ FAVORITE : "saves"
    USER ||--o{ INQUIRY : "submits"
    USER ||--o{ INSPECTIONBOOKING : "books"
    USER ||--o{ REVIEW : "writes"
    USER ||--o{ NOTIFICATION : "receives"
    USER ||--o{ EMAILVERIFICATIONTOKEN : "has"
    USER ||--o{ PASSWORDRESETTOKEN : "has"

    CATEGORY ||--o{ PROPERTY : "categorizes"

    PROPERTY ||--o{ PROPERTYIMAGE : "has"
    PROPERTY ||--o{ FAVORITE : "saved as"
    PROPERTY ||--o{ INQUIRY : "receives"
    PROPERTY ||--o{ INSPECTIONBOOKING : "scheduled for"
    PROPERTY ||--o{ REVIEW : "reviewed by"

    AGENTPROFILE ||--o{ REVIEW : "rated on"

    USER {
        uuid id PK
        string username
        string email UK
        string password
        string role
        string phone_number
        bool is_verified
        datetime created_at
    }

    AGENTPROFILE {
        uuid id PK
        uuid user_id FK
        string agency_name
        text bio
        string license_number
        int years_of_experience
        image profile_picture
        string status
        bool is_verified_badge
        text rejection_reason
    }

    CATEGORY {
        uuid id PK
        string name UK
        string slug UK
        text description
    }

    PROPERTY {
        uuid id PK
        string title
        string slug UK
        text description
        decimal price
        uuid property_type_id FK
        string status
        string publish_state
        int bedrooms
        int bathrooms
        int square_feet
        string address
        string city
        string state
        string country
        float latitude
        float longitude
        json amenities
        bool featured
        bool is_available
        int views_count
        uuid created_by_id FK
    }

    PROPERTYIMAGE {
        uuid id PK
        uuid property_id FK
        image image
        bool is_primary
        string caption
    }

    FAVORITE {
        uuid id PK
        uuid user_id FK
        uuid property_id FK
    }

    INQUIRY {
        uuid id PK
        uuid property_id FK
        uuid user_id FK
        string name
        string email
        string phone_number
        text message
        string status
        text agent_response
    }

    INSPECTIONBOOKING {
        uuid id PK
        uuid property_id FK
        uuid user_id FK
        datetime scheduled_date
        text notes
        string status
    }

    REVIEW {
        uuid id PK
        uuid user_id FK
        uuid property_id FK
        uuid agent_id FK
        int rating
        text comment
    }

    NOTIFICATION {
        uuid id PK
        uuid user_id FK
        string notification_type
        string title
        text message
        bool is_read
    }

    EMAILVERIFICATIONTOKEN {
        uuid id PK
        uuid user_id FK
        uuid token
        bool is_used
    }

    PASSWORDRESETTOKEN {
        uuid id PK
        uuid user_id FK
        uuid token
        bool is_used
    }
```

> Render this diagram at https://mermaid.live or with any Markdown viewer that supports Mermaid (GitHub renders it natively).
