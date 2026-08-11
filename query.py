import os
from dotenv import load_dotenv
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from openai import OpenAI

# Load environment variables from .env file
load_dotenv()

# Constants loaded from environment variables
CHROMA_PATH = os.getenv("CHROMA_PATH")  # Directory for Chroma vector store
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")  # OpenAI API key
PROMPT_TEMPLATE = os.getenv("PROMPT_TEMPLATE")  # Prompt template
CHUNKS_FETCHED = os.getenv("CHUNKS_FETCHED") # Number of chunks fetched

def generate_response(search_query: str) -> str:
    """
    Generate a response based on the search query using the Chroma vector store and OpenAI model.
    
    Args:
        search_query (str): The query to search for in the vector store.
    
    Returns:
        str: The generated response or an error message if no results are found.
    """
    # Initialize the embedding function with OpenAI API key
    embedding_function = OpenAIEmbeddings(openai_api_key=OPENAI_API_KEY)
    
    # Initialize Chroma vector store
    db = Chroma(persist_directory=CHROMA_PATH, embedding_function=embedding_function)
    
    # Perform similarity search on the Chroma vector store using the search query
    results = db.similarity_search_with_relevance_scores(search_query, k=CHUNKS_FETCHED)
    
    # Check if any results were returned and if they meet the relevance threshold
    if len(results) == 0 or results[0][1] < 0.7:
        return "Unable to find matching results."
    
    # Combine the context texts from the search results
    context_text = "\n\n---\n\n".join([doc.page_content for doc, _score in results])
    
    # Create a prompt template and format it with the context and search query
    prompt_template = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    prompt = prompt_template.format(context=context_text, name=search_query)

    print(context_text)
    
    # Initialize the ChatOpenAI model with OpenAI API key
    model = ChatOpenAI(model="gpt-4o-mini",openai_api_key=OPENAI_API_KEY)
    
    # Generate a response using the formatted prompt
    response_text = model.invoke(prompt)
    
    # Collect source metadata from the search results
    sources = [doc.metadata.get("source", None) for doc, _score in results]
    
    # Format the response to include sources
    formatted_response = f"{response_text.content}\nSources: {sources[0]}"
    
    return formatted_response

def ask_openai(question: str) -> str:
    """
    Ask a question to OpenAI's chat model and get a response.
    
    Args:
        question (str): The question to ask.
    
    Returns:
        str: The answer from OpenAI's chat model.
    """
    # Initialize the OpenAI client with API key
    client = OpenAI(api_key=OPENAI_API_KEY)

    # Generate the response using OpenAI's chat model
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "user",
                "content": question,
            }
        ],
    )
    
    # Extract the response text
    answer = response.choices[0].message.content

    return answer
