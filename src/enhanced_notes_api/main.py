from fastapi import FastAPI, HTTPException, UploadFile, File
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional

app = FastAPI(title="Advanced Notes API")


# Temporary in-memory database
notes = []

# Auto-increment ID
note_id_counter = 1


# 1. INPUT MODEL
class NoteIn(BaseModel):
    title: str = Field(min_length=3, max_length=50)
    content: str = Field(min_length=5, max_length=500)

    model_config = ConfigDict(extra="forbid")


# 2. OUTPUT MODEL
class NoteOut(BaseModel):
    id: int
    title: str
    content: str
    attached_file: Optional[str] = None


# 3. CREATE NOTE
@app.post("/notes", response_model=NoteOut, status_code=201)
def create_note(note: NoteIn):

    global note_id_counter

    new_note = {
        "id": note_id_counter,
        "title": note.title,
        "content": note.content,
        "attached_file": None
    }

    notes.append(new_note)

    note_id_counter += 1

    return new_note


# 4. GET ALL NOTES
@app.get("/notes", response_model=list[NoteOut])
def get_all_notes():

    return notes


# 5. GET NOTE BY ID
@app.get("/notes/{note_id}", response_model=NoteOut)
def get_note(note_id: int):

    for note in notes:
        if note["id"] == note_id:
            return note

    raise HTTPException(
        status_code=404,
        detail="Note not found"
    )


# 6. UPDATE NOTE
@app.put("/notes/{note_id}", response_model=NoteOut)
def update_note(note_id: int, updated_note: NoteIn):

    for note in notes:

        if note["id"] == note_id:

            note["title"] = updated_note.title
            note["content"] = updated_note.content

            return note

    raise HTTPException(
        status_code=404,
        detail="Note not found"
    )


# 7. DELETE NOTE
@app.delete("/notes/{note_id}")
def delete_note(note_id: int):

    for note in notes:

        if note["id"] == note_id:

            notes.remove(note)

            return {"message": "Note deleted successfully"}

    raise HTTPException(
        status_code=404,
        detail="Note not found"
    )


# 8. FILE ATTACHMENT
@app.post("/notes/{note_id}/attachment", response_model=NoteOut)
async def upload_attachment(
    note_id: int,
    assignment_file: UploadFile = File(...)
):

    for note in notes:

        if note["id"] == note_id:

            note["attached_file"] = assignment_file.filename

            return note

    raise HTTPException(
        status_code=404,
        detail="Note not found"
    )