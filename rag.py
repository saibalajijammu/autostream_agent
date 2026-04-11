import json
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings

def load_data():
    with open("data.json") as f:
        data = json.load(f)

    docs = []

    for plan in data["plans"]:
        text = f"{plan['name']} costs {plan['price']} and includes {', '.join(plan['features'])}."
        docs.append(text)

    for policy in data["policies"]:
        docs.append(policy)

    return docs

def create_vector_db():
    docs = load_data()

    embedding = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    db = FAISS.from_texts(docs, embedding)
    return db

def retrieve_context(vector_db, query):
    docs = vector_db.similarity_search(query, k=2)
    return "\n".join([d.page_content for d in docs])