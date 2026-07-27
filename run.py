from app import create_app

# Create the application using our factory function
app = create_app()

if __name__ == "__main__":
    # Run local server on port 5000 with debug mode enabled
    app.run(debug=True, port=5000)