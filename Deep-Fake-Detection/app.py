# from flask import Flask, render_template, request, jsonify
# from flask_mysqldb import MySQL

# app = Flask(__name__)

# # MySQL configuration
# app.config['MYSQL_HOST'] = 'localhost'
# app.config['MYSQL_USER'] = 'root'       # your MySQL username
# app.config['MYSQL_PASSWORD'] = 'Vilora@1234'  # your MySQL password
# app.config['MYSQL_DB'] = 'faceDetector'       # your database name
# # 
# mysql = MySQL(app)

# @app.route('/')
# def home():
#     return "Flask-MySQL connection working!"

# @app.route('/add_user', methods=['POST'])
# def add_user():
#     data = request.get_json()
#     name = data.get('name')
#     email = data.get('email')

#     cur = mysql.connection.cursor()
#     cur.execute("INSERT INTO users (name, email) VALUES (%s, %s)", (name, email))
#     mysql.connection.commit()
#     cur.close()

#     return jsonify({"message": "User added successfully!"})

# @app.route('/users', methods=['GET'])
# def get_users():
#     cur = mysql.connection.cursor()
#     cur.execute("SELECT * FROM users")
#     rows = cur.fetchall()
#     cur.close()
#     return jsonify(rows)

# if __name__ == '__main__':
#     app.run(debug=True)
