import os
import mysql.connector
from flask import Flask, jsonify, request

app = Flask(__name__)


# --------------------------------
# DATABASE CONNECTION
# --------------------------------

def get_db_connection():
    connection = mysql.connector.connect(
        host="localhost",
        user="root",
        password=os.getenv("DB_PASSWORD"),
        database="support_api"
    )
    return connection


# --------------------------------
# HOME ROUTE
# --------------------------------

@app.route("/", methods=["GET"])
def home():
    return "Support Ticket Management API is running!", 200


# --------------------------------
# 1. GET ALL CUSTOMERS
# --------------------------------

@app.route("/api/customers", methods=["GET"])
def get_customers():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        cursor.execute(
            "SELECT id, name, email FROM customers ORDER BY id ASC"
        )

        customers = cursor.fetchall()

        return jsonify(customers), 200

    except mysql.connector.Error:
        return jsonify({"error": "Database unavailable"}), 503

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------
# 2. GET ALL TICKETS
# WITH FILTERING AND PAGINATION
# --------------------------------

@app.route("/api/tickets", methods=["GET"])
def get_tickets():

    connection = None
    cursor = None

    try:
        allowed = {"status", "priority", "page", "page_size"}

        # Check unknown and repeated parameters
        for key in request.args:
            if key not in allowed or len(request.args.getlist(key)) != 1:
                return jsonify({"error": "Invalid query parameter"}), 400

        status = request.args.get("status")
        priority = request.args.get("priority")
        page = request.args.get("page", "1")
        page_size = request.args.get("page_size", "10")

        # Validate status
        if status is not None and status not in [
            "open", "in_progress", "resolved"
        ]:
            return jsonify({"error": "Invalid status"}), 400

        # Validate priority
        if priority is not None and priority not in [
            "low", "medium", "high"
        ]:
            return jsonify({"error": "Invalid priority"}), 400

        # Validate pagination
        if not page.isdigit() or not page_size.isdigit():
            return jsonify({"error": "Invalid pagination"}), 400

        page = int(page)
        page_size = int(page_size)

        if not (1 <= page <= 1000000):
            return jsonify({"error": "Invalid page"}), 400

        if not (1 <= page_size <= 100):
            return jsonify({"error": "Invalid page_size"}), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                t.id,
                t.customer_id,
                c.name AS customer_name,
                t.subject,
                t.priority,
                t.status
            FROM tickets t
            JOIN customers c ON t.customer_id = c.id
            WHERE 1=1
        """

        values = []

        if status:
            query += " AND t.status = %s"
            values.append(status)

        if priority:
            query += " AND t.priority = %s"
            values.append(priority)

        query += " ORDER BY t.id ASC LIMIT %s OFFSET %s"

        offset = (page - 1) * page_size
        values.extend([page_size, offset])

        cursor.execute(query, tuple(values))

        tickets = cursor.fetchall()

        return jsonify({
            "page": page,
            "page_size": page_size,
            "items": tickets
        }), 200

    except mysql.connector.Error:
        return jsonify({"error": "Database unavailable"}), 503

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------
# 3. GET A SINGLE TICKET BY ID
# --------------------------------

@app.route("/api/tickets/<int:ticket_id>", methods=["GET"])
def get_ticket(ticket_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                t.id,
                t.customer_id,
                c.name AS customer_name,
                t.subject,
                t.priority,
                t.status
            FROM tickets t
            JOIN customers c ON t.customer_id = c.id
            WHERE t.id = %s
        """

        cursor.execute(query, (ticket_id,))

        ticket = cursor.fetchone()

        if ticket is None:
            return jsonify({"error": "Ticket not found"}), 404

        return jsonify(ticket), 200

    except mysql.connector.Error:
        return jsonify({"error": "Database unavailable"}), 503

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------
# 4. CREATE A NEW TICKET
# --------------------------------

@app.route("/api/tickets", methods=["POST"])
def create_ticket():

    connection = None
    cursor = None

    try:
        # Check Content-Type
        if not request.is_json:
            return jsonify({
                "error": "Content-Type must be application/json"
            }), 415

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON body"}), 400

        # Check allowed fields
        allowed = {"customer_id", "subject", "priority", "status"}

        if not data or set(data.keys()) - allowed:
            return jsonify({"error": "Invalid fields"}), 400

        # Check required fields
        if "customer_id" not in data or "subject" not in data:
            return jsonify({
                "error": "customer_id and subject are required"
            }), 400

        customer_id = data["customer_id"]
        subject = data["subject"]
        priority = data.get("priority", "medium")
        status = data.get("status", "open")

        # Validate customer ID
        if type(customer_id) is not int or customer_id <= 0:
            return jsonify({"error": "Invalid customer_id"}), 400

        # Validate subject
        if not isinstance(subject, str):
            return jsonify({"error": "Invalid subject"}), 400

        subject = subject.strip()

        if not (1 <= len(subject) <= 120):
            return jsonify({
                "error": "Subject must be 1 to 120 characters"
            }), 400

        # Validate priority
        if not isinstance(priority, str) or priority not in [
            "low", "medium", "high"
        ]:
            return jsonify({"error": "Invalid priority"}), 400

        # New tickets must have open status
        if not isinstance(status, str) or status != "open":
            return jsonify({
                "error": "New tickets must have open status"
            }), 400

        connection = get_db_connection()
        cursor = connection.cursor()

        # Check whether customer exists
        cursor.execute(
            "SELECT id FROM customers WHERE id = %s",
            (customer_id,)
        )

        if cursor.fetchone() is None:
            return jsonify({"error": "Customer not found"}), 400

        # Insert new ticket
        cursor.execute(
            """
            INSERT INTO tickets
            (customer_id, subject, priority, status)
            VALUES (%s, %s, %s, 'open')
            """,
            (customer_id, subject, priority)
        )

        connection.commit()

        new_ticket_id = cursor.lastrowid

        return jsonify({
            "id": new_ticket_id,
            "customer_id": customer_id,
            "subject": subject,
            "priority": priority,
            "status": "open"
        }), 201

    except mysql.connector.Error:
        if connection:
            connection.rollback()

        return jsonify({"error": "Database unavailable"}), 503

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()


# --------------------------------
# 5. UPDATE AN EXISTING TICKET
# --------------------------------

@app.route("/api/tickets/<int:ticket_id>", methods=["PATCH"])
def update_ticket(ticket_id):

    connection = None
    cursor = None

    try:
        # Check Content-Type
        if not request.is_json:
            return jsonify({
                "error": "Content-Type must be application/json"
            }), 415

        data = request.get_json(silent=True)

        if not isinstance(data, dict):
            return jsonify({"error": "Invalid JSON body"}), 400

        allowed = {"subject", "priority", "status"}

        # Check empty or invalid fields
        if not data or set(data.keys()) - allowed:
            return jsonify({"error": "Invalid fields"}), 400

        # Validate subject
        if "subject" in data:
            if not isinstance(data["subject"], str):
                return jsonify({"error": "Invalid subject"}), 400

            data["subject"] = data["subject"].strip()

            if not (1 <= len(data["subject"]) <= 120):
                return jsonify({"error": "Invalid subject length"}), 400

        # Validate priority
        if "priority" in data:
            if not isinstance(data["priority"], str) or data["priority"] not in [
                "low", "medium", "high"
            ]:
                return jsonify({"error": "Invalid priority"}), 400

        # Validate status
        if "status" in data:
            if not isinstance(data["status"], str) or data["status"] not in [
                "open", "in_progress", "resolved"
            ]:
                return jsonify({"error": "Invalid status"}), 400

        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        # Check whether ticket exists
        cursor.execute(
            "SELECT id FROM tickets WHERE id = %s",
            (ticket_id,)
        )

        if cursor.fetchone() is None:
            return jsonify({"error": "Ticket not found"}), 404

        # Build update query
        fields = []
        values = []

        for field in ["subject", "priority", "status"]:
            if field in data:
                fields.append(f"{field} = %s")
                values.append(data[field])

        values.append(ticket_id)

        query = "UPDATE tickets SET " + ", ".join(fields) + " WHERE id = %s"

        cursor.execute(query, tuple(values))
        connection.commit()

        # Get updated ticket
        cursor.execute(
            """
            SELECT
                t.id,
                t.customer_id,
                c.name AS customer_name,
                t.subject,
                t.priority,
                t.status
            FROM tickets t
            JOIN customers c ON t.customer_id = c.id
            WHERE t.id = %s
            """,
            (ticket_id,)
        )

        ticket = cursor.fetchone()

        return jsonify(ticket), 200

    except mysql.connector.Error:
        if connection:
            connection.rollback()

        return jsonify({"error": "Database unavailable"}), 503

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# --------------------------------
# 6. DELETE A RESOLVED TICKET
# --------------------------------

@app.route("/api/tickets/<int:ticket_id>", methods=["DELETE"])
def delete_ticket(ticket_id):

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor()

        # Check whether ticket exists
        cursor.execute(
            "SELECT status FROM tickets WHERE id = %s",
            (ticket_id,)
        )

        ticket = cursor.fetchone()

        if ticket is None:
            return jsonify({"error": "Ticket not found"}), 404

        # Allow deletion only for resolved tickets
        if ticket[0] != "resolved":
            return jsonify({
                "error": "Only resolved tickets can be deleted"
            }), 409

        # Delete the ticket
        cursor.execute(
            "DELETE FROM tickets WHERE id = %s",
            (ticket_id,)
        )

        connection.commit()

        return "", 204

    except mysql.connector.Error:
        if connection:
            connection.rollback()

        return jsonify({"error": "Database unavailable"}), 503

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

# --------------------------------
# START FLASK SERVER
# --------------------------------

# --------------------------------
# 7. TICKET STATUS REPORT
# --------------------------------

@app.route("/api/reports/tickets", methods=["GET"])
def ticket_report():

    connection = None
    cursor = None

    try:
        connection = get_db_connection()
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                COUNT(CASE WHEN status = 'open' THEN 1 END) AS open,
                COUNT(CASE WHEN status = 'in_progress' THEN 1 END) AS in_progress,
                COUNT(CASE WHEN status = 'resolved' THEN 1 END) AS resolved,
                COUNT(*) AS total
            FROM tickets
        """

        cursor.execute(query)
        report = cursor.fetchone()

        return jsonify(report), 200

    except mysql.connector.Error:
        return jsonify({"error": "Database unavailable"}), 503

    finally:
        if cursor:
            cursor.close()

        if connection and connection.is_connected():
            connection.close()

if __name__ == "__main__":
    app.run(debug=True)
