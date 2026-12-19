from langchain.prompts import (
    PromptTemplate,
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)

from langchain_core.output_parsers import JsonOutputParser

commonn_prompt = """ 
Please review the IT document I have attached and evaluate the content of the IT document using the criteria below and give it a score.
Please write your answer in JSON format, enter the review content in the value of the "review" key, and enter the score with one decimal place in the value of the "score" key.
The "score" value must be a number greater than or equal to 0 and less than or equal to 5. Do not enter a non-numeric value such as "N/A" for "score".
"""

def get_practicality_chain(llm):
    json_str = """
    {
        "review": "string", "score": "number"
    }
    """
    
    # 시스템 프롬프트 정의
    system_prompt = SystemMessagePromptTemplate.from_template("""
        {commonn_prompt}
        - Can the content presented in this document be realistically applied to development?
        - Is the proposed technology or method applicable to various projects?
        - Can it be implemented immediately without additional preparation?
        
        ### Output Format:
        Follow the JSON structure below for your output:
        ```json
        {json_str}
        ```
        
    """)
    
    system_prompt = system_prompt.format(commonn_prompt=commonn_prompt, json_str=json_str)

    # 사용자 프롬프트 정의
    user_prompt = HumanMessagePromptTemplate.from_template("""
        IT document:
        {document}
    """)

    # ChatPromptTemplate을 사용해 시스템과 사용자 프롬프트 결합
    chat_prompt = ChatPromptTemplate.from_messages([system_prompt, user_prompt])

    # Chain 생성
    chain =  chat_prompt | llm | JsonOutputParser()

    return chain


def get_accuracy_prompt_chain(llm):
    json_str = """
    {
        "review": "string", "score": "number"
    }
    """
    
    # 시스템 프롬프트 정의
    system_prompt = SystemMessagePromptTemplate.from_template("""
        {commonn_prompt}
        1. Are there any technical errors or contradictions in the document?
        2. Does the explanation and logic align with current technical standards and remain consistent?
        3. If there are areas for improvement, suggest specific recommendations.
        
        ### Output Format:
        Follow the JSON structure below for your output:
        ```json
        {json_str}
        ```
        
    """)
    
    system_prompt = system_prompt.format(commonn_prompt=commonn_prompt, json_str=json_str)

    # 사용자 프롬프트 정의
    user_prompt = HumanMessagePromptTemplate.from_template("""
        IT document:
        {document}
    """)

    # ChatPromptTemplate을 사용해 시스템과 사용자 프롬프트 결합
    chat_prompt = ChatPromptTemplate.from_messages([system_prompt, user_prompt])

    # Chain 생성
    chain =  chat_prompt | llm | JsonOutputParser()

    return chain


def get_originality_chain(llm):
    json_str = """
    {
        "review": "string", "score": "number"
    }
    """
    
    # 시스템 프롬프트 정의
    system_prompt = SystemMessagePromptTemplate.from_template("""
        {commonn_prompt}
        1. How innovative or unique is the topic or idea presented in this document?
        2. Does it offer a new perspective or idea compared to commonly discussed topics?
        3. Suggest ways to enhance originality if needed.
        
        ### Output Format:
        Follow the JSON structure below for your output:
        ```json
        {json_str}
        ```
        
    """)
    
    system_prompt = system_prompt.format(commonn_prompt=commonn_prompt, json_str=json_str)

    # 사용자 프롬프트 정의
    user_prompt = HumanMessagePromptTemplate.from_template("""
        IT document:
        {document}
    """)

    # ChatPromptTemplate을 사용해 시스템과 사용자 프롬프트 결합
    chat_prompt = ChatPromptTemplate.from_messages([system_prompt, user_prompt])

    # Chain 생성
    chain =  chat_prompt | llm | JsonOutputParser()

    return chain

def get_relevance_chain(llm):
    json_str = """
    {
        "review": "string", "score": "number"
    }
    """
    
    # 시스템 프롬프트 정의
    system_prompt = SystemMessagePromptTemplate.from_template("""
        {commonn_prompt}
        1. How relevant is the document to the given keyword?
        2. Is the overall structure and flow of the document coherent and natural?
        3. Suggest specific improvements to enhance relevance to the topic if needed.    
        ### Output Format:
        Follow the JSON structure below for your output:
        ```json
        {json_str}
        ```
        
    """)
    
    system_prompt = system_prompt.format(commonn_prompt=commonn_prompt, json_str=json_str)

    # 사용자 프롬프트 정의
    user_prompt = HumanMessagePromptTemplate.from_template("""
        Keyword: {keyword}
        
        IT document:
        {document}
    """)

    # ChatPromptTemplate을 사용해 시스템과 사용자 프롬프트 결합
    chat_prompt = ChatPromptTemplate.from_messages([system_prompt, user_prompt])

    # Chain 생성
    chain =  chat_prompt | llm | JsonOutputParser()

    return chain