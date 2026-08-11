from flask import Flask, render_template, request, session, redirect, url_for
from openai import OpenAI
import os
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
from query import generate_response, ask_openai
from comparison import compare_summaries_to_baseline

# Load environment variables from the .env file
load_dotenv()

# Initialize the OpenAI API with the API key from environment variables
OpenAI.api_key = os.getenv('OPENAI_API_KEY')

# Create a new Flask application
app = Flask(__name__)

# Set the secret key for the Flask app, used for session management
app.secret_key = os.getenv('FLASK_SECRET_KEY')  

# Configure the Flask app with settings from environment variables
app.config['RAW_FOLDER'] = os.getenv('RAW_FOLDER')  # Directory for uploaded files
app.config['PROCESSED_FOLDER'] = os.getenv('PROCESSED_FOLDER')  # Directory for processed text files
app.config['ALLOWED_EXTENSIONS'] = set(os.getenv('ALLOWED_EXTENSIONS').split(','))  # Allowed file extensions for uploads

# Load the prompt template from environment variables
PROMPT_TEMPLATE = os.getenv('PROMPT_TEMPLATE')

def allowed_file(filename):
    """
    Check if the file extension is allowed based on the configured extensions.
    """
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/', methods=['GET', 'POST'])
def rag():
    """
    Handle the main page of the application, including file uploads, querying RAG and OpenAI, 
    and comparing summaries.
    """
    # Initialize session variables if they don't exist
    if 'response_text_rag' not in session:
        session['response_text_rag'] = ""
    if 'response_text_openai' not in session:
        session['response_text_openai'] = ""
    if 'comparison_results' not in session:
        session['comparison_results'] = ""

    if request.method == 'POST':
        # Handle file upload
        if 'upload' in request.files:
            file = request.files['upload']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['RAW_FOLDER'], filename))
                return redirect(url_for('rag'))
        
        # Handle RAG query
        if 'query_rag' in request.form:
            query_text = request.form['query_rag']
            session['response_text_rag'] = generate_response(query_text)
        
        # Handle OpenAI query
        if 'query_openai' in request.form:
            query_text = request.form['query_openai']
            session['response_text_openai'] = ask_openai(query_text)

        # Handle comparison of summaries
        if 'compare_summaries' in request.form:
            baseline_summary = request.form.get('baseline_summary', '').strip()
            if not baseline_summary or not session['response_text_openai'] or not session['response_text_rag']:
                session['comparison_results'] = "Error: Missing baseline summary or one of the summaries (OpenAI or RAG)."
            else:
                session['comparison_results'] = compare_summaries_to_baseline(
                    baseline_summary, session['response_text_rag'], session['response_text_openai']
                )
    
    # List files in the processed folder
    filenames = []
    if os.path.exists(app.config['PROCESSED_FOLDER']):
        filenames = [f for f in os.listdir(app.config['PROCESSED_FOLDER']) if os.path.isfile(os.path.join(app.config['PROCESSED_FOLDER'], f))]

    # Render the HTML template with context
    return render_template('index.html',
                           response_text_rag=session['response_text_rag'],
                           response_text_openai=session['response_text_openai'],
                           filenames=filenames,
                           comparison_results=session['comparison_results'])

# Run the Flask app with debug mode on and using the configured port
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=int(os.environ.get('PORT', 8080)))
