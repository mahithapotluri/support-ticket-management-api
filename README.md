
# Support Ticket Management API

## 1. Project Overview

The Support Ticket Management API is a backend application developed using Python Flask and MySQL.

It helps manage customer support tickets. Users can create tickets, view tickets, update ticket details, delete resolved tickets, and generate ticket status reports.

The API provides different endpoints to perform these operations and stores the information in a MySQL database.

## 2. Technologies Used

- Python – Programming language used for development.
- Flask – Python framework used to build the REST API.
- MySQL – Database used to store customer and ticket information.
- MySQL Connector – Used to connect Python with MySQL.
- Postman – Used to test API requests and responses.
- Visual Studio Code – Code editor used for development.

## 3. Project Structure

```text
Support_Ticket_API/
│
├── app.py
├── schema.sql
├── requirements.txt
├── README.md
└── Support Ticket Management API.postman_collection.json
```

## 4. Database Details

Database Name: `support_api`

The database contains two tables: `customers` and `tickets`.

### 4.1 Customers Table

The customers table stores customer information.

| Column | Description |
|---|---|
| id | Unique customer ID and primary key |
| name | Customer name |
| email | Customer email address (unique) |

### 4.2 Tickets Table

The tickets table stores customer support ticket information.

| Column | Description |
|---|---|
| id | Unique ticket ID and primary key |
| customer_id | ID of the customer who created the ticket |
| subject | Description of the issue |
| priority | low, medium, or high |
| status | open, in_progress, or resolved |

### 4.3 Relationship Between Customers and Tickets

The relationship between the customers and tickets tables is a One-to-Many relationship.

One customer can create multiple support tickets, but each ticket belongs to only one customer.

The `customer_id` column in the tickets table acts as a foreign key referencing the `id` column in the customers table.

The API uses an SQL JOIN between these tables to retrieve ticket information along with the corresponding customer name.

This avoids storing the customer name repeatedly in the tickets table.

## 5. Installation and Setup

### Step 1: Install Python

Install Python 3.11 or a compatible version.

### Step 2: Install MySQL

Install MySQL Server and MySQL Workbench.

Open MySQL Workbench and execute the `schema.sql` file to create the database, tables, and sample records.

Run the schema script once on a fresh database to avoid inserting duplicate sample records.

### Step 3: Open the Project

Open the `Support_Ticket_API` folder in Visual Studio Code.

### Step 4: Create a Virtual Environment

Open the VS Code terminal and execute:

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.venv\Scripts\activate
```

### Step 5: Install Dependencies

Execute the following command:

```powershell
python -m pip install -r requirements.txt
```

### Step 6: Configure Database Connection

Configure the MySQL host, username, and database name in the `get_db_connection()` function in `app.py`.

Set the MySQL password locally using a secure configuration method.

Do not include actual database passwords in the submitted source code.

### Step 7: Run the Application

Execute:

```powershell
python app.py
```

The Flask application runs at:

`http://127.0.0.1:5000`

## 6. API Endpoints

The following endpoints are available in the application.

| Method | Endpoint | Description |
|---|---|---|
| GET | /api/customers | Retrieve all customers |
| GET | /api/tickets | Retrieve tickets with filtering and pagination |
| GET | /api/tickets/{id} | Retrieve a ticket using its ID |
| POST | /api/tickets | Create a new ticket |
| PATCH | /api/tickets/{id} | Update an existing ticket |
| DELETE | /api/tickets/{id} | Delete a resolved ticket |
| GET | /api/reports/tickets | Generate ticket status report |

## 7. API Request and Response Examples

The base URL for all API requests is:

`http://127.0.0.1:5000`

### 7.1 Get All Customers

**Request:**

```http
GET /api/customers
```

**Example Response – 200 OK**

```json
[
  {
    "id": 1,
    "name": "Ananya Rao",
    "email": "ananya@example.com"
  },
  {
    "id": 2,
    "name": "Ravi Kumar",
    "email": "ravi@example.com"
  },
  {
    "id": 3,
    "name": "Meera Shah",
    "email": "meera@example.com"
  }
]
```

### 7.2 Get All Tickets with Filtering and Pagination

**Request:**

```http
GET /api/tickets?status=open&priority=high&page=1&page_size=10
```

The API supports filtering by status and priority.

Available status values:
- open
- in_progress
- resolved

Available priority values:
- low
- medium
- high

Pagination parameters:
- `page` – Page number (default: 1).
- `page_size` – Number of records per page (default: 10).

The page value must be between 1 and 1000000, and page_size must be between 1 and 100.

**Example Response – 200 OK**

```json
{
  "page": 1,
  "page_size": 10,
  "items": [
    {
      "id": 1,
      "customer_id": 1,
      "customer_name": "Ananya Rao",
      "subject": "Unable to log in",
      "priority": "high",
      "status": "open"
    }
  ]
}
```

If no records match the filters or requested page, the `items` array will be empty.

### 7.3 Get Ticket by ID

**Request:**

```http
GET /api/tickets/1
```

**Example Response – 200 OK**

```json
{
  "id": 1,
  "customer_id": 1,
  "customer_name": "Ananya Rao",
  "subject": "Unable to log in",
  "priority": "high",
  "status": "open"
}
```

If the ticket does not exist, the API returns 404 Not Found.

### 7.4 Create a New Ticket

**Request:**

```http
POST /api/tickets
Content-Type: application/json
```

**Request Body:**

```json
{
  "customer_id": 1,
  "subject": "Unable to access my account",
  "priority": "high"
}
```

The status field is optional and defaults to `open`. New tickets must have the open status.

**Example Response – 201 Created**

```json
{
  "id": 4,
  "customer_id": 1,
  "subject": "Unable to access my account",
  "priority": "high",
  "status": "open"
}
```

The generated ticket ID may differ.

### 7.5 Update an Existing Ticket

**Request:**

```http
PATCH /api/tickets/1
Content-Type: application/json
```

**Request Body:**

```json
{
  "status": "in_progress",
  "priority": "medium"
}
```

The following fields can be updated:
- subject
- priority
- status

**Example Response – 200 OK**

```json
{
  "id": 1,
  "customer_id": 1,
  "customer_name": "Ananya Rao",
  "subject": "Unable to log in",
  "priority": "medium",
  "status": "in_progress"
}
```

If the ticket does not exist, the API returns 404 Not Found.

### 7.6 Delete a Resolved Ticket

**Request:**

```http
DELETE /api/tickets/1
```

Only tickets with `resolved` status can be deleted.

**Successful Response:**

`204 No Content`

If the ticket is not resolved, the API returns 409 Conflict.

If the ticket does not exist, the API returns 404 Not Found.

### 7.7 Get Ticket Status Report

**Request:**

```http
GET /api/reports/tickets
```

**Example Response – 200 OK**

```json
{
  "open": 1,
  "in_progress": 1,
  "resolved": 1,
  "total": 3
}
```

The counts depend on the current records in the database.

The report provides the number of tickets in each status along with the total number of tickets.

## 8. Transactions and Database Safety

The application uses MySQL Connector to communicate with the database.

For ticket creation, updating, and deletion, the application uses database transactions.

- `connection.commit()` is used to save successful database changes.
- `connection.rollback()` is used to undo uncommitted changes when a database error occurs during a write operation.

This helps maintain database consistency and prevents incomplete changes from being saved.

The application also closes database cursors and connections after completing each request.

Parameterized SQL queries are used to safely pass values into database queries. This helps prevent SQL injection.

## 9. Input Validation and Error Handling

The API validates user input before performing database operations.

### 9.1 Ticket Creation Validation

- Customer ID and subject are required.
- Customer ID must be a positive integer.
- The customer ID must exist in the customers table.
- Subject must contain between 1 and 120 characters after removing extra spaces at the beginning and end.
- Priority must be low, medium, or high.
- Priority defaults to medium if it is not provided.
- New tickets must have open status.
- Unknown fields and invalid values are rejected.

### 9.2 Ticket Update Validation

- The request body must be a non-empty JSON object.
- Only subject, priority, and status can be updated.
- Subject must contain between 1 and 120 characters.
- Priority must be low, medium, or high.
- Status must be open, in_progress, or resolved.
- Invalid fields and values are rejected.

### 9.3 Ticket Listing Validation

- Only status, priority, page, and page_size parameters are accepted.
- Invalid or repeated query parameters are rejected.
- Status and priority must match the allowed values.
- Page and page_size must be within their allowed ranges.

### 9.4 Delete Validation

- Only resolved tickets can be deleted.
- Attempting to delete an unresolved ticket returns 409 Conflict.

### 9.5 HTTP Status Codes

| Status Code | Description |
|---|---|
| 200 OK | Request completed successfully |
| 201 Created | New ticket created successfully |
| 204 No Content | Ticket deleted successfully |
| 400 Bad Request | Invalid input or query parameters |
| 404 Not Found | Requested ticket does not exist |
| 409 Conflict | Attempt to delete a ticket that is not resolved |
| 415 Unsupported Media Type | Request does not use the required JSON content type |
| 503 Service Unavailable | Database operation failed or database is unavailable |

Error responses are returned in JSON format.

**Example Error Response:**

```json
{
  "error": "Invalid priority"
}
```

## 10. Testing

The API endpoints are tested using Postman.

Testing includes:

- Retrieving all customers.
- Retrieving all tickets.
- Retrieving a ticket by ID.
- Creating new tickets.
- Updating existing tickets.
- Deleting resolved tickets.
- Filtering tickets by status and priority.
- Testing pagination.
- Testing invalid input values.
- Checking error responses and HTTP status codes.
- Generating ticket status reports.

The included Postman collection contains the API requests used for testing.

## 11. Conclusion

The Support Ticket Management API demonstrates backend development using Python Flask and MySQL.

It provides REST API operations for managing customer support tickets, including creating, retrieving, updating, and deleting tickets.

The application also includes filtering, pagination, database connectivity, input validation, transaction handling, and ticket status reporting.
