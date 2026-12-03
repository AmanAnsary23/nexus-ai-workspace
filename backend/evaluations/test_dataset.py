
BLUEPEAK_ID = "e06f638f-9072-419a-bee5-32eb215ca83b"
NORTHSTAR_ID = "northstar_employee_handbook"

TEST_CASES = [
    
{
    "question": "What are the working hours at BluePeak Solutions?",
    "expected_document_id": BLUEPEAK_ID,
    "expected_chunk_ids": [
        "3ddc60f9-c9c4-4e1b-a37f-ab4ce4a6530e",
        "6af77d21-fccb-417b-af06-4ba98ef3c6a2"
    ]
},
{
    "question": "How many paid annual leave days do BluePeak employees receive?",
    "expected_document_id": BLUEPEAK_ID,
    "expected_chunk_ids": [
        "8a78c09f-2d4b-4b5c-84b0-1105f8d6d562",
        "dc8741ff-ddd3-4afa-a98a-d2c5fccd1735",
        "6af77d21-fccb-417b-af06-4ba98ef3c6a2"
    ]
},
{
    "question": "How should employees record attendance at BluePeak?",
    "expected_document_id": BLUEPEAK_ID,
    "expected_chunk_ids": [
        "3ddc60f9-c9c4-4e1b-a37f-ab4ce4a6530e",
        "6af77d21-fccb-417b-af06-4ba98ef3c6a2"
    ]
}
,
    
{
    "question": "How many paid annual leave days does a full-time Northstar employee receive?",
    "expected_document_id": NORTHSTAR_ID,
    "expected_chunk_ids": [
        "80ea88a5-3c16-4e98-b4e9-9189ed42380c",
        "a9aa82e2-8d1c-4ab5-8cde-e716acc9251a",
        "f464a727-6d73-4b43-88bf-1a29d2f92b3a"
    ]
}
,
    {
        "question": "What is the maternity leave policy at BluePeak Solutions?",
        "expected_document_id": None,
        "expected_chunk_ids": []
    }
]
