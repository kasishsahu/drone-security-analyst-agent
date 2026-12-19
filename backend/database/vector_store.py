

import chromadb
from sentence_transformers import SentenceTransformer

from backend.simulation.video import generate_video_frames
from backend.vision.analyzer import analyze_frame


# Initialize the ChromaDB persistent database
client = chromadb.PersistentClient(
    path="data/chroma_db"
)

collection = client.get_or_create_collection(
    name="drone_video_frames"
)


# Load the sentence embedding AI model
print("Loading Sentence Transformer model...")

model = SentenceTransformer("all-MiniLM-L6-v2")


def index_video_frames():
    """
    Analyze video frames, convert descriptions into
    embeddings, and store them in ChromaDB.
    """

    frames = generate_video_frames()

    analyzed_frames = [
        analyze_frame(frame) for frame in frames
    ]

    documents = [
        frame["description"] for frame in analyzed_frames
    ]

    embeddings = model.encode(
        documents,
        convert_to_numpy=True
    ).tolist()

    ids = [
        str(frame["frame_id"]) for frame in analyzed_frames
    ]

    metadatas = [
        {
            "timestamp": frame["timestamp"],
            "objects": ", ".join(frame["objects"]),
            "activities": ", ".join(frame["activities"])
        }
        for frame in analyzed_frames
    ]

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings,
        metadatas=metadatas
    )

    print(f"\nSuccessfully indexed {len(analyzed_frames)} frames.")


def search_similar_frames(query, n_results=3):
    """
    Retrieve video frames based on semantic similarity.
    Returns matching frames as Python dictionaries.
    """

    total_frames = collection.count()

    if total_frames == 0:
        print("No frames indexed yet.")
        return []

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True
    ).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=min(n_results, total_frames)
    )

    matching_frames = []

    for i in range(len(results["ids"][0])):

        frame = {
            "frame_id": results["ids"][0][i],
            "description": results["documents"][0][i],
            "metadata": results["metadatas"][0][i],
            "distance": results["distances"][0][i]
        }

        matching_frames.append(frame)

    return matching_frames


if __name__ == "__main__":

    # Index all simulated video frames
    index_video_frames()

    print("\n========== DRONE VIDEO SEARCH ==========")
    print("Ask questions about recorded drone activity.")
    print("Type 'exit' to stop.")

    while True:

        user_query = input("\nEnter your question: ")

        if user_query.lower() == "exit":
            print("Closing search system.")
            break

        matching_frames = search_similar_frames(
            user_query,
            n_results=3
        )

        print("\nMatching frames:")

        for frame in matching_frames:
            print(frame)
