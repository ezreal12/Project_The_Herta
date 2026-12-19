from langchain.prompts import (
    PromptTemplate,
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from langchain_core.output_parsers import StrOutputParser

def get_summury_chain(llm):
    # 시스템 프롬프트 정의
    system_prompt = SystemMessagePromptTemplate.from_template("""
        Based on the lengthy document provided below, create a concise and clear summary following the structure outlined below. The summary should not distort the document’s content and must accurately convey the author’s intent.

        ### Summary Structure
        1. **Title:**
        Summarize the document’s main topic in a single concise sentence.

        2. **Summary:**
        Provide a brief overview of the entire document in 3–5 sentences. Include the main topic, key issues, and conclusions.

        3. **Key Takeaways:**
        Summarize the main points of the document under the following categories:
        - **Problem Definition:** The main issue or topic addressed in the document
        - **Key Insights:** The document’s primary analysis, findings, or arguments
        - **Solution:** The proposed methods, resolutions, or conclusions

        4. **Conclusion & Recommendations:**
        Summarize the document’s final message and provide specific, actionable recommendations for the reader.

        5. **Additional Information (Optional):**
        If relevant, suggest further reading or related resources.

        ### Additional Instructions
        - Keep the summary concise, approximately 200 words. 
        - Maintain the tone and style of the original document.
        - Exclude minor or unimportant details.
    """)

    # 사용자 프롬프트 정의
    user_prompt = HumanMessagePromptTemplate.from_template("""
            ### Document Content:
            {document}
    """)

    # ChatPromptTemplate을 사용해 시스템과 사용자 프롬프트 결합
    chat_prompt = ChatPromptTemplate.from_messages([system_prompt, user_prompt])

    # Chain 생성
    chain =  chat_prompt | llm | StrOutputParser()

    return chain