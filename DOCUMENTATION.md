# Documentation of the Process for Training an LLM Using Project Gutenberg Catalog for Book Summarization

## Overview

The objective of this project was to train a Large Language Model (LLM) using the Project Gutenberg Catalog to create enhanced book summaries. The process involved data collection, preprocessing, implementing a Retrieval-Augmented Generation (RAG) pipeline, evaluating the model, and documenting the entire process.

## Process

### 1. Data Collection

- **Manual Downloading**: We manually downloaded a selection of books in `.txt` format from the Project Gutenberg Catalog. The selection included a diverse set of genres and styles to ensure a comprehensive training dataset.
- **Reading and Formatting**: We read through the downloaded books to understand their formatting, which included headers, footers, and other extraneous information not pertinent to the book's content.

### 2. Preprocessing

- **Cleaning Text**: We wrote functions to remove unnecessary information such as headers, footers, and special characters. This step ensured that only the relevant text content was retained.
- **Tokenization**: The cleaned text was tokenized to prepare it for further processing. Tokenization involved breaking down the text into smaller units (tokens) that the model could process efficiently.
- **Chunking**: The tokenized text was transformed into chunks. The chunks had to be of the right size to balance between too little and too much information when queried from the vector store. This involved determining the optimal chunk size and chunk overlap.

### 3. Vector Store Setup

- **Choosing a Vector Store**: We utilized the LangChain community's free vector store model named ChromaDB. This choice was made based on its accessibility and community support.
- **Chunk Storage**: One of the challenges faced was saving the ChromaDB properly due to the high number of chunks. There is a limit to the number of chunks that can be saved at once, so we had to split the chunks into batches.
- **Datastore Creation**: Once the chunks were batched and saved, the datastore was created. At this point, the original `.txt` files were no longer needed, although a function was made to add more files to the datastore if needed.

### 4. Querying the Datastore

- **Similarity Search**: We implemented a similarity search function included in the LangChain package. This function assigns a relevance score to the query and the chunks in the database, finding the most relevant passages.
- **Goal-Oriented Queries**: For specific questions about a document in our database, querying this way provides accurate answers. However, for summary enhancement, we used a combination of OpenAI-generated summaries and retrieved relevant passages via the RAG pipeline.

### 5. RAG Pipeline Implementation

- **Summary Generation**: We used OpenAI's GPT-3.5 model to generate summaries. This model was chosen for its free availability and effectiveness without file processing limitations.
- **Enhanced Summaries**: To enhance the book summaries, we combined the OpenAI-generated summary with the most relevant passages retrieved through the RAG pipeline. This process was aimed at creating more comprehensive and informative summaries.

### 6. Evaluation Metrics

- **ROUGE Metrics**: We used the ROUGE (Recall-Oriented Understudy for Gisting Evaluation) metrics to compare the RAG-enhanced summaries with the baseline LLM-generated summaries. ROUGE evaluates precision, recall, and F1 scores using three different engines: ROUGE-1, ROUGE-2, and ROUGE-L.
- **Baseline Comparison**: The baseline summaries were human-made, primarily sourced from Wikipedia. The RAG-enhanced summaries generally performed better in all three ROUGE engines. However, it is noted that human summaries can be unreliable, and AI-generated summaries might sometimes be better. Ultimately, user preference plays a significant role in determining the quality of a summary.

### 7. Challenges

- **Data Formatting and Tokenization**: One of the main difficulties was formatting and tokenizing the raw data to simplify LLM processing.
- **Vector Store Construction**: Building the vector store with the right chunk size and number of chunks was critical for efficient query retrieval.
- **Query Optimization**: Crafting the right queries to retrieve important information for summaries was challenging.
- **Evaluation**: Finding a reliable way to compare summaries was complex due to the absence of a perfect baseline summary.

This documentation provides a detailed account of the entire process, from data collection to model evaluation, highlighting the key steps and challenges encountered.
