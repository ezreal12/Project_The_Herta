from database.db_manager import init_db, insert_data, get_unreviewed_news
import util.file_util as file_util
import util.page_util as page_util
import util.log_util as log_util
import agent.contents_summury_module as summury_module
import agent.herta_module as herta_module
import agent.translator_agent_module as translator_agent_module
from langchain_community.chat_models import ChatOllama
from dotenv import load_dotenv
import os

load_dotenv(override=True)
BASE_URL = os.getenv('BASE_URL')

high_level_model = ChatOllama(
    base_url=BASE_URL, model="gemma2:27b-instruct-q6_K",
    temperature=0, num_predict=32768
)
high_level_model_json = ChatOllama(base_url=BASE_URL, model="gemma2:27b-instruct-q6_K", temperature=0, format='json')
low_level_model = ChatOllama(base_url=BASE_URL, model="gemma2:2b-instruct-fp16", temperature=0, num_predict=32768)

summury_agent = summury_module.get_summury_chain(high_level_model)
high_translator_agent = translator_agent_module.get_translator_agent_chain(high_level_model)
low_translator_agent = translator_agent_module.get_translator_agent_chain(low_level_model)

practicality_agent = herta_module.get_practicality_chain(high_level_model_json)
accuracy_agent = herta_module.get_accuracy_prompt_chain(high_level_model_json)
originality_agent = herta_module.get_originality_chain(high_level_model_json)
#relevance_agent = herta_module.get_relevance_chain(high_level_model_json)


def test():
    target_data = get_unreviewed_news()
    for data in target_data:
        print(type(data))
        #print(data)
        title = file_util.sanitize_filename(data[1]) 
        content = data[2]
        write_date = data[3]
        url = ""
        summury_content = summury_agent.invoke({"document": content})
        log_util.log(summury_content)
        practicality = practicality_agent.invoke({"document": summury_content})
        accuracy = accuracy_agent.invoke({"document": summury_content})
        originality = originality_agent.invoke({"document": summury_content})
        log_util.log(practicality)
        log_util.log(accuracy)
        log_util.log(originality)
        # 번역 처리
        ko_content = high_translator_agent.invoke({"document": summury_content})
        ko_practicality = low_translator_agent.invoke({"document": practicality['review']})
        ko_accuracy = low_translator_agent.invoke({"document": accuracy['review']})
        ko_originality = low_translator_agent.invoke({"document": originality['review']})  
        
        reviews_data = [
            {"name": "practicality", "score": practicality['score'], "comment": practicality['review']},
            {"name": "accuracy", "score": accuracy['score'], "comment": accuracy['review']},
            {"name": "originality", "score": originality['score'], "comment": originality['review']}
        ]

        translated_reviews_data = [
            ko_practicality,
            ko_accuracy,
            ko_originality
        ]

        page_util.generate_review_html(
            title=title,
            date=write_date,
            original_url=url,
            content=content,
            reviews=reviews_data,
            translated_content=ko_content,
            translated_reviews=translated_reviews_data
        )     

if __name__ == "__main__":
    test()