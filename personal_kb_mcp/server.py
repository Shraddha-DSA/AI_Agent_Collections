from mcp.server import FastMCP
import json
import os
from sentence_transformers import SentenceTransformer
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

mcp = FastMCP("Knowledge Base")
NOTES_FILE = "notes.json"
def load_notes():
    if os.path.exists(NOTES_FILE):
        with open(NOTES_FILE,"r") as f:
            return json.load(f)
    return []
def save_notes(notes):
    with open(NOTES_FILE,"w") as f:
        json.dump(notes,f)
@mcp.tool()
def add_note(text: str):
    notes = load_notes()
    notes.append(text)
    save_notes(notes)
    return f"Added note: {text}"
@mcp.tool()
def show_notes():
    return load_notes()
@mcp.tool()
def search_notes_semantic(query: str):
    notes = load_notes()
    if not notes:
        return []
    query_embedding = model.encode(query)
    scores = []
    for note in notes:
        note_embedding = model.encode(note)
        similarity = np.dot(query_embedding,note_embedding)/(
            np.linalg.norm(query_embedding)*np.linalg.norm(note_embedding)
        )
        scores.append((similarity,note))
        scores.sort(reverse=True)
if __name__ == "__main__":
    mcp.run()