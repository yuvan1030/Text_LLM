import pytesseract
import streamlit as st
from pypdf import PdfReader
from langchain.text_splitter import RecursiveCharacterTextSplitter
import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings
import google.generativeai as genai
from langchain.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains.question_answering import load_qa_chain
from langchain.prompts import PromptTemplate
from PIL import Image
import speech_recognition as sr
from pydub import AudioSegment
from pydub.utils import make_chunks
from dotenv import load_dotenv

load_dotenv()
os.getenv("GOOGLE_API_KEY")
genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))


def get_pdf_text(pdf_docs):
    text = ""
    for pdf in pdf_docs:
        pdf_reader = PdfReader(pdf)
        for page in pdf_reader.pages:
            text += page.extract_text()
    return text


def get_image_text(image):
    text = ""
    try:
        for img in image:
            img_reader = Image.open(img)
            text += pytesseract.image_to_string(img_reader)
    except Exception as e:
        st.error(f"Error processing image: {e}")
    return text


def get_audio_text(audio_files):
    text = ""
    recognizer = sr.Recognizer()

    for audio_file in audio_files:
        try:
            audio = AudioSegment.from_file(audio_file)
            chunks = make_chunks(audio, 30 * 1000)  # 30 seconds per chunk

            for i, chunk in enumerate(chunks):
                chunk_filename = f"temp_chunk_{i}.wav"
                chunk.export(chunk_filename, format="wav")

                with sr.AudioFile(chunk_filename) as source:
                    audio_data = recognizer.record(source)
                    text += recognizer.recognize_google(audio_data) + " "

                os.remove(chunk_filename)

        except Exception as e:
            st.error(f"Error processing audio: {e}")

    return text


def get_text_chunks(text):
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=10000, chunk_overlap=1000)
    chunks = text_splitter.split_text(text)
    return chunks


def get_vector_store(text_chunks):
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    vector_store = FAISS.from_texts(text_chunks, embedding=embeddings)
    vector_store.save_local("faiss_index")


def get_conversational_chain():

    prompt_template = """
    Answer the question as detailed as possible from the provided context, make sure to provide all the details, if the answer is not in
    provided context just say, "answer is not available in the context", don't provide the wrong answer\n\n
    Context:\n {context}?\n
    Question: \n{question}\n

    Answer:
    """

    model = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.3)

    prompt = PromptTemplate(
        template=prompt_template, input_variables=["context", "question"]
    )
    chain = load_qa_chain(model, chain_type="stuff", prompt=prompt)

    return chain


def user_input(user_question):
    embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")

    new_db = FAISS.load_local(
        "faiss_index", embeddings, allow_dangerous_deserialization=True
    )
    docs = new_db.similarity_search(user_question)

    chain = get_conversational_chain()

    response = chain(
        {"input_documents": docs, "question": user_question}, return_only_outputs=True
    )

    print(response)
    st.write("Reply: ", response["output_text"])


def main():
    st.set_page_config("Chat PDF")
    st.header("Chat with PDF using Gemini💁")

    user_question = st.text_input("Ask a Question from the PDF Files")

    if user_question:
        user_input(user_question)

    with st.sidebar:
        st.title("Menu:")
        pdf_docs = st.file_uploader(
            "Upload your PDF Files and Click on the Submit & Process Button",
            accept_multiple_files=True,
        )
        image_docs = st.file_uploader(
            "Upload your Image Files and Click on the Submit & Process Button",
            accept_multiple_files=True,
            type=["jpg", "jpeg", "png"],
        )
        audio_docs = st.file_uploader(
            "Upload Audio Files",
            accept_multiple_files=True,
            type=["mp3", "wav", "m4a"],
        )
        if st.button("Submit & Process"):
            with st.spinner("Processing..."):
                raw_text = ""
                if pdf_docs:
                    raw_text += get_pdf_text(pdf_docs)
                if image_docs:
                    raw_text += "\n" + get_image_text(image_docs)
                if audio_docs:
                    raw_text += "\n" + get_audio_text(audio_docs)

                if not raw_text.strip():
                    st.error("No text extracted from any file!")
                    return
                st.write(
                    "Extracted Text Preview: ", raw_text[:1000]
                )  # Preview only first 1000 chars
                text_chunks = get_text_chunks(raw_text)
                get_vector_store(text_chunks)
                st.success("Data processed and stored successfully!")
                st.balloons()


if __name__ == "__main__":
    main()
