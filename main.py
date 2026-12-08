import streamlit  as st
from app.config import EURI_API_KEY
import traceback
from app.chat_utils import get_chat_model, ask_chat_model
from app.pdf_utils import extract_text_from_pdf
from app.ui import pdf_uploader
from app.vectorstore_utils import create_faiss_index, retrive_similar_documents
from langchain_text_splitters import RecursiveCharacterTextSplitter
import os
import time

st.set_page_config(page_title="MedChatBot", page_icon=":robot_face:",
                   layout="wide", initial_sidebar_state="expanded")

st.markdown("""
<style>
    .chat-message {
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
        display: flex;
        flex-direction: column;
    }
    .chat-message.user {
        background-color: #2b313e;
        color: white;
    }
    .chat-message.assistant {
        background-color: #f0f2f6;
        color: black;
    }
    .chat-message .avatar {
        width: 2rem;
        height: 2rem;
        border-radius: 50%;
        margin-right: 0.5rem;
    }
    .chat-message .message {
        flex: 1;
    }
    .chat-message .timestamp {
        font-size: 0.8rem;
        opacity: 0.7;
        margin-top: 0.5rem;
    }
    .stButton > button {
        background-color: #ff4b4b;
        color: white;
        border-radius: 0.5rem;
        border: none;
        padding: 0.5rem 1rem;
        font-weight: bold;
    }
    .stButton > button:hover {
        background-color: #ff3333;
    }
    .upload-section {
        background-color: #f8f9fa;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .status-success {
        background-color: #d4edda;
        color: #155724;
        padding: 0.5rem;
        border-radius: 0.25rem;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)

if "messages" not in st.session_state:
    st.session_state.messages = []
if "vectorstore" not in st.session_state:
    st.session_state.vectorstore = None
if "chat_model" not in st.session_state:
    st.session_state.chat_model = None
    
st.markdown("""
<div style="text-align: center; padding: 2rem 0;">
    <h1 style="color: #ff4b4b; font-size: 3rem; margin-bottom: 0.5rem;">🏥 MediChat Pro</h1>
    <p style="font-size: 1.2rem; color: #666; margin-bottom: 2rem;">Your Intelligent Medical Document Assistant</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("### 📁 Document Upload")
    st.markdown("Upload your medical documents to start chatting!")
    
    uploaded_files = pdf_uploader()
    
    if uploaded_files:
        st.success(f"📄 {len(uploaded_files)} document(s) uploaded")
        
        # Process documents
        if st.button("🚀 Process Documents", type="primary"):
            with st.spinner("Processing your medical documents..."):
                try:
                    # Extract text from all PDFs
                    all_texts = []
                    for idx, file in enumerate(uploaded_files):
                        try:
                            st.write(f"📄 Processing: {file.name}")
                            text = extract_text_from_pdf(file)
                            if text.strip():
                                all_texts.append(text)
                            else:
                                st.warning(f"⚠️ No text extracted from {file.name}")
                        except Exception as e:
                            st.warning(f"⚠️ Error processing {file.name}: {str(e)}")
                            continue
                    
                    if not all_texts:
                        st.error("❌ No text could be extracted from any of the uploaded files")
                        st.stop()
                    
                    st.info(f"✅ Successfully extracted text from {len(all_texts)} document(s)")
                    
                    # Split texts into chunks
                    text_splitter = RecursiveCharacterTextSplitter(
                        chunk_size=1000,
                        chunk_overlap=200,
                        length_function=len,
                    )
                    
                    chunks = []
                    for text in all_texts:
                        chunks.extend(text_splitter.split_text(text))
                    
                    st.info(f"✅ Created {len(chunks)} text chunks for indexing")
                    
                    # Create FAISS index
                    with st.spinner("🔄 Creating search index..."):
                        vectorstore = create_faiss_index(chunks)
                        st.session_state.vectorstore = vectorstore
                    
                    st.info(f"✅ Search index created successfully")
                    
                    # Initialize chat model
                    try:
                        with st.spinner("🔄 Initializing chat model..."):
                            chat_model = get_chat_model(EURI_API_KEY)
                            st.session_state.chat_model = chat_model
                        st.success("✅ Documents processed successfully!")
                        st.balloons()
                    except ValueError as e:
                        st.error(f"❌ Configuration Error: {str(e)}")
                        st.stop()
                    except RuntimeError as e:
                        st.error(f"❌ API Error: {str(e)}") 
                        st.info("💡 Tip: Check that your EURI_API_KEY is valid and activated in your Euron account.")
                        st.stop()
                except Exception as e:
                    st.error(f"❌ Unexpected Error: {str(e)}")
                    import traceback
                    st.error(traceback.format_exc())
                    st.stop()

# Main chat interface
st.markdown("### 💬 Chat with Your Medical Documents")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        st.caption(message["timestamp"])

# Chat input
if prompt := st.chat_input("Ask about your medical documents..."):
    # Add user message to chat history
    timestamp = time.strftime("%H:%M")
    st.session_state.messages.append({
        "role": "user", 
        "content": prompt, 
        "timestamp": timestamp
    })
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
        st.caption(timestamp)
    
    # Generate response
    if st.session_state.vectorstore and st.session_state.chat_model:
        with st.chat_message("assistant"):
            with st.spinner("🔍 Searching documents..."):
                try:
                    # Retrieve relevant documents
                    relevant_docs = retrive_similar_documents(st.session_state.vectorstore, prompt)
                    
                    if not relevant_docs:
                        st.warning("⚠️ No relevant documents found for your query")
                        assistant_message = "I couldn't find relevant information in the uploaded documents to answer your question. Please try a different query or upload more documents."
                    else:
                        # Create context from relevant documents
                        context = "\n\n".join([doc.page_content for doc in relevant_docs])
                        
                        # Create prompt with context
                        system_prompt = f"""You are MediChat Pro, an intelligent medical document assistant. 
                Based on the following medical documents, provide accurate and helpful answers. 
                If the information is not in the documents, clearly state that.

                Medical Documents:
                {context}

                User Question: {prompt}

                Answer:"""
                        
                        try:
                            assistant_message = ask_chat_model(st.session_state.chat_model, system_prompt)
                        except RuntimeError as e:
                            error_msg = str(e)
                            if "401" in error_msg or "Unauthorized" in error_msg:
                                st.error("❌ Authentication Failed (401)")
                                st.error("Your API key is invalid or expired. Please check:")
                                st.error("1. Your EURI_API_KEY is correct in the .env file")
                                st.error("2. Your API key is activated in your Euron account")
                                st.error("3. Your account has sufficient credits/permissions")
                            elif "429" in error_msg or "rate limit" in error_msg.lower():
                                st.error("❌ Rate Limit Exceeded (429)")
                                st.warning("The API is temporarily unavailable due to high demand.")
                                st.info("💡 What to do:")
                                st.info("• Wait a few minutes before sending another message")
                                st.info("• Try with a shorter question")
                                st.info("• Check your API rate limits at https://euron.one")
                                st.info("• The system will automatically retry with exponential backoff")
                            else:
                                st.error(f"❌ API Error: {error_msg}")
                            st.stop()
                    
                    st.markdown(assistant_message)
                    st.caption(timestamp)
                    
                    # Add assistant message to chat history
                    st.session_state.messages.append({
                        "role": "assistant", 
                        "content": assistant_message, 
                        "timestamp": timestamp
                    })
                    
                except Exception as e:
                    st.error(f"❌ Unexpected Error: {str(e)}")
                    import traceback
                    st.error(traceback.format_exc())
                    st.stop()
    else:
        with st.chat_message("assistant"):
            st.error("⚠️ Please upload and process documents first!")
            st.caption(timestamp)

# Footer
st.markdown("---")
st.markdown("""
<div style="text-align: center; color: #666; font-size: 0.9rem;">
    <p>🤖 Powered by OpenAI & LangChain | 🏥 Medical Document Intelligence</p>
</div>
""", unsafe_allow_html=True)    
