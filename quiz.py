import random
from google import genai
from pydantic import BaseModel, Field

class Quiz(BaseModel) :
    question : str
    choices : list[str] = Field(min_length=4, max_length=4)
    answer_index : int = Field(ge=0, le=3)
    explanation : str

def make_quiz(note : str) -> Quiz :
    client = genai.Client()
    prompt = f"""Please ask me one complex question for checking understanding based on this summary : {note} in thai language and give me \
        4 choices with the correct answer. The correct answer must be randomly placed among the 4 choices. \
        All 4 choices should has the same lenght as possible. \
        And also please give a little short explanation about the correct answer in thai language at the end of the question. \
        Make sure that the question is not too easy and not too hard, but just right for checking understanding. \
        And may include some tricky questions that require careful thinking and analysis or maybe diverse scenarios. \
        The question does not need to include every single detail from the summary, but it should focus on the most important concepts and ideas. \
        You can even ask simple question. Doesn't have to include every topic.  But has to relate to the concepts. 
        And is make sense to link to the concepts in the summary. \
        The question does not need to contain the words 'Class', 'Object', 'Attributes', 'Methods', and 'Encapsulation' in the question, but it should be clear that the question is related to these concepts. \
        Do not include A, B, or similar labels(such as 1, 2, or ก, ข) before the options, and do not refer to them in the explanation. 
        Noted that if there are the specific names, it will still be in English for easy to identify. \
        Again, please make sure the correct answer is RANDOMLY PLACED."""
    
    interaction = client.interactions.create(
        model = "gemini-3.5-flash-lite",
        input = prompt,
        store = False,
        response_format = {
            "type": "text",
            "mime_type": "application/json",
            "schema": Quiz.model_json_schema(),
        }
    )
    quiz = Quiz.model_validate_json(interaction.output_text)
    correct = quiz.choices[quiz.answer_index]
    random.shuffle(quiz.choices)
    quiz.answer_index = quiz.choices.index(correct)
    return quiz