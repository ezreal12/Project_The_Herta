from langchain.vectorstores import Chroma
from langchain_community.embeddings import OllamaEmbeddings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.docstore.document import Document
import os

from dotenv import load_dotenv
import os

load_dotenv(override=True)
base_url = os.getenv('BASE_URL')

embedding_model = "snowflake-arctic-embed2:latest"
embeddings = OllamaEmbeddings(base_url=base_url, model=embedding_model)

# 1. 장문의 블로그 포스팅 텍스트를 로컬 Chroma DB에 추가하는 함수
def add_to_chroma_db(blog_text, db_dir="chroma_db"):
    """
    블로그 텍스트를 로컬 Chroma DB에 추가하는 함수.

    :param blog_text: str, 추가할 블로그 포스팅 텍스트
    :param db_dir: str, 로컬 Chroma DB의 경로 (기본값: "chroma_db")
    """
    # 텍스트를 분할하기 위한 설정
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,  # 한 덩어리의 크기
        chunk_overlap=100  # 덩어리 사이의 중복
    )
    
    # 텍스트를 문서로 분할
    docs = text_splitter.split_text(blog_text)
    documents = [Document(page_content=doc) for doc in docs]

    # Chroma DB 초기화 (DB가 없으면 생성)
    vectorstore = Chroma(persist_directory=db_dir, embedding_function=embeddings)
    
    # 문서를 추가하고 DB 저장
    vectorstore.add_documents(documents)
    vectorstore.persist()
    print(f"Chroma DB에 데이터가 추가되었습니다. 저장 경로: {db_dir}")


# 2. 기존 로컬 Chroma DB를 이용하여 리트리버 생성 및 반환하는 함수
def get_retriever_from_chroma_db(db_dir="chroma_db", search_type="similarity", search_kwargs=None):
    """
    기존 로컬 Chroma DB에서 리트리버를 생성하는 함수.

    :param db_dir: str, 로컬 Chroma DB의 경로 (기본값: "chroma_db")
    :param search_type: str, 검색 유형 (기본값: "similarity")
    :param search_kwargs: dict, 검색에 사용할 추가 옵션
    :return: 리트리버 객체
    """

    # 기존 Chroma DB 불러오기
    if not os.path.exists(db_dir):
        raise FileNotFoundError(f"Chroma DB 경로 '{db_dir}'가 존재하지 않습니다. 먼저 데이터를 추가하세요.")

    vectorstore = Chroma(persist_directory=db_dir, embedding_function=embeddings)

    # 리트리버 생성
    retriever = vectorstore.as_retriever(search_type=search_type, search_kwargs=search_kwargs or {})
    print(f"Chroma DB에서 리트리버를 생성했습니다. 경로: {db_dir}")
    return retriever


# 사용 예시
if __name__ == "__main__":
    # 예제 블로그 텍스트
    example_blog_text = """
    LangChain은 강력한 AI 워크플로우를 개발하는 데 사용되는 Python 라이브러리입니다.
    이를 통해 대규모 언어 모델과 벡터 데이터베이스를 쉽게 통합할 수 있습니다.
    """
    test_dir = "test_chroma_db"
    # 1. 블로그 텍스트를 Chroma DB에 추가
    add_to_chroma_db(example_blog_text,db_dir=test_dir)

    # 2. 기존 Chroma DB에서 리트리버 생성
    retriever = get_retriever_from_chroma_db(db_dir=test_dir)
    print("리트리버 생성 완료!")
