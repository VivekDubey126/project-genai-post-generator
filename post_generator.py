import json
from llm_helper import llm
from few_shot import FewShotPosts

few_shot = FewShotPosts()


def get_length_str(length):
    if length == "Short":
        return "1 to 5 lines"
    if length == "Medium":
        return "6 to 10 lines"
    if length == "Long":
        return "11 to 15 lines"


def generate_post(length, language, tag, tone="Professional", audience="General Network"):
    prompt = get_prompt(length, language, tag, tone, audience)
    response = llm.invoke(prompt)
    return response.content


def get_prompt(length, language, tag, tone, audience):
    length_str = get_length_str(length)

    prompt = f'''
    Generate a LinkedIn post using the below information. No preamble.


    1) Topic: {tag}
    2) Length: {length_str}
    3) Language: {language}
    4) Tone/Voice: {tone}
    5) Target Audience: {audience}
    
    If Language is Hinglish then it means it is a mix of Hindi and English. 
    The script for the generated post should always be English.
    Ensure the writing strictly adheres to the requested Tone and speaks directly to the Target Audience.
    '''
    # prompt = prompt.format(post_topic=tag, post_length=length_str, post_language=language)

    examples = few_shot.get_filtered_posts(length, language, tag)

    if len(examples) > 0:
        prompt += "\n\n6) Use the writing style as per the following examples."

    for i, post in enumerate(examples):
        post_text = post['text']
        prompt += f'\n\n Example {i+1}: \n\n {post_text}'

        if i == 1: # Use max two samples
            break

    return prompt

def evaluate_post(post):
    """
    Evaluates a generated post and returns a Viral Score and brief feedback.
    """
    prompt = f'''
    You are an expert LinkedIn ghostwriter. Evaluate the following post based on these criteria:
    1. Hook strength (Does it grab attention?)
    2. Readability (Short sentences, good spacing)
    3. Call to Action (Does it encourage comments?)
    
    Give it a score out of 100 and a 1-sentence piece of feedback.
    You MUST respond with ONLY a valid JSON object in this format:
    {{
        "score": 85,
        "feedback": "Great hook, but try adding more line breaks."
    }}
    
    Post to evaluate:
    {post}
    '''
    try:
        response = llm.invoke(prompt)
        text = response.content.replace('```json', '').replace('```', '').strip()
        data = json.loads(text)
        return data
    except Exception as e:
        return {"score": 0, "feedback": "Evaluation failed: " + str(e)}

if __name__ == "__main__":
    test_post = generate_post("Medium", "English", "Mental Health")
    print("Post:", test_post)
    print("Evaluation:", evaluate_post(test_post))