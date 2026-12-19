from jinja2 import Template
import os

def generate_review_html(title, date, original_url, content, reviews,dir="document_dir",translated_title=None, translated_content=None, translated_reviews=None):
    # Calculate average score
    if not os.path.exists(dir):
        os.makedirs(dir)
        
    output_file = dir+"/"+title+".html"
    total_score = sum([review['score'] for review in reviews])
    average_score = total_score / len(reviews) if reviews else 0
    # HTML template with inline CSS
    html_template = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{{ title }}</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                line-height: 1.6;
                margin: 0;
                padding: 0;
                background-color: #f9f9f9;
                color: #333;
            }
            .container {
                max-width: 800px;
                margin: 20px auto;
                padding: 20px;
                background: white;
                border-radius: 10px;
                box-shadow: 0 4px 8px rgba(0, 0, 0, 0.1);
            }
            h1, h2, h3 {
                margin: 10px 0;
            }
            a {
                color: #007BFF;
                text-decoration: none;
            }
            a:hover {
                text-decoration: underline;
            }
            .review {
                border-bottom: 1px solid #ddd;
                padding: 10px 0;
            }
            .review:last-child {
                border-bottom: none;
            }
            .stars {
                color: gold;
            }
            .average-score {
                font-size: 1.2em;
                font-weight: bold;
                margin-top: 20px;
                text-align: center;
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>{{ title }}</h1>
            {% if translated_title %}
            <h2>{{ translated_title }}</h2>
            {% endif %}
            <p><strong>작성일:</strong> {{ date }}</p>
            <p><strong>원본URL:</strong> <a href="{{ original_url }}">{{ original_url }}</a></p>
            <hr>
            <div class="content">
                <p>{{ content }}</p>
                {% if translated_content %}
                <p>{{ translated_content }}</p>
                {% endif %}
            </div>
            <hr>
            <h2>평가</h2>
            {% for review in reviews %}
            <div class="review">
                <p><strong>평가자:</strong> {{ review.name }}</p>
                <p><strong>점수:</strong> {{ review.score }} <span class="stars">{{ '★' * review.score|round(0)|int }}</span></p>
                <p><strong>내용:</strong> {{ review.comment }}</p>
                {% if translated_reviews and loop.index <= translated_reviews|length %}
                <p>{{ translated_reviews[loop.index0] }}</p>
                {% endif %}
            </div>
            {% endfor %}
            <div class="average-score">
                총 평가자 점수 평균: {{ average_score|round(2) }} <span class="stars">{{ '★' * average_score|round(0)|int }}</span>
            </div>
        </div>
    </body>
    </html>
    """

    # Compile the template
    template = Template(html_template)
    rendered_html = template.render(
        title=title,
        date=date,
        original_url=original_url,
        content=content,
        reviews=reviews,
        average_score=average_score,
        translated_title=translated_title,
        translated_content=translated_content,
        translated_reviews=translated_reviews
    )

    # Save to file
    with open(output_file, "w", encoding="utf-8") as file:
        file.write(rendered_html)

    print(f"HTML file saved as {output_file}")


if __name__ == "__main__":
    # Example usage
    reviews_data = [
        {"name": "User1", "score": 5, "comment": "Great work!"},
        {"name": "User2", "score": 4.25, "comment": "Very good, but could improve."},
        {"name": "User3", "score": 3.3, "comment": "It was okay."}
    ]

    translated_reviews_data = [
        "훌륭한 작업!",
        "매우 좋지만 개선이 필요합니다.",
        "괜찮았어요."
    ]

    generate_review_html(
        title="Sample Document",
        date="2025-01-27",
        original_url="https://example.com",
        content="This is the main content of the document.",
        reviews=reviews_data,
        translated_title="샘플 문서",
        translated_content="이것은 문서의 주요 내용입니다.",
        output_file="reviews.html",
        translated_reviews=translated_reviews_data
    )
