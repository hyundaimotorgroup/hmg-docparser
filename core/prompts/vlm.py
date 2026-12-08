import json

from core.domain.markdown.protocol import (
    EXAMPLE_TABLE_TOKENS,
    VLM_CAPTION_START_TAG,
    VLM_CAPTION_END_TAG,
)
VLM_TASK_LIST = [
    "TABLE_PARSE",
    "IMAGE_PARSE",
    "COMBINE_TEXT",
    "GLOBAL_CONTEXT_EXTRACTION",
]


def get_schema_vlm(key: str) -> dict:
    if key == "WHOLE_PAGE":
        return {
            "type": "object",
            "properties": {
                "output": {"type": "string", "description": "Complete page Markdown"},
            },
            "required": ["output"],
            "additionalProperties": False,
        }
    if key == "TABLE_PARSE":
        return {
            "type": "object",
            "properties": {
                "reasoning": {
                    "type": "string",
                    "description": "테이블 구조 분석 및 추론 과정",
                },
                "output": {"type": "string", "description": "추출된 HTML 테이블 코드"},
            },
            "required": ["reasoning", "output"],
            "additionalProperties": False,
        }
    elif key == "IMAGE_PARSE":
        return {
            "type": "object",
            "properties": {
                "reasoning": {
                    "type": "string",
                    "description": "이 이미지를 처리하기 위해 생각한 과정",
                },
                "output": {"type": "string", "description": "처리 결과"},
                "title": {
                    "type": "string",
                    "description": "이 이미지의 제목 (공백 대신 _ 사용)",
                },
            },
            "required": ["reasoning", "output", "title"],
            "additionalProperties": False,
        }
    elif key in {"COMBINE_TEXT", "GLOBAL_CONTEXT_EXTRACTION"}:
        return {
            "type": "object",
            "properties": {
                "reasoning": {
                    "type": "string",
                    "description": "출력할 때 고려한 추론 요소",
                },
                "output": {"type": "string", "description": "복원한 텍스트"},
            },
            "required": ["reasoning", "output"],
            "additionalProperties": False,
        }
    return None


def _system_vlm(key: str) -> str:
    prompt_dict = {
        VLM_TASK_LIST[
            0
        ]: (
            "당신은 이미지 속의 테이블을 HTML로 변환하는 한국어 AI 입니다.\n* 반드시 모든 coulmn 정보를 포함 하세요.\n* 병합된 cell에 주의하세요. rowspan과 colspan attr을 사용하세요.\n* 이미지 속 텍스트를 최대한 정확히 **빠짐없이** 추출하세요.\n* ```과 같은 markdown 백틱 표현을 사용해 HTML 코드를 작성하세요.\n* 비어있는 칸은 '-' 텍스트를 채워 빈 칸으로 남기지 마세요.\n* 간트차트와 같이 셀 속의 색깔로 정보를 표현한 경우 다음과 같이 표현하세요.\n    * 한 가지 색깔만 있는 경우 'x'로 셀을 채워두세요.\n    * 여러 색깔이나 텍스트로 단계가 구분되어 있는 경우 '단계1'이나 '노란색' 등으로 셀을 채워두세요.\n* 반드시 아래 JSON 형식으로만 답변하세요.\n"
            + json.dumps({'reasoning': '짧은 구조 분석', 'output': '<table><tr><td>예시</td></tr></table>'}, ensure_ascii=False, indent=2)
            + '\n\n# 출력 예시 - 아래 예시를 참고하세요.\n'
            + json.dumps({'reasoning': '테이블의 header는 항목, 메뉴, 금액, (수량)으로 이뤄져 있습니다. header는 4개입니다. 항목은 같은 분류끼리 모여 있어 row 병합이 '
              "존재하고, 총합이 담긴 row는 column 병합이 존재합니다. 수량 정보의 빈 칸은 '-'로 채워야 하므로 이를 반영해 HTML 테이블을 "
              '생성합니다.',
 'output': '<h1>영수증</h1><table><tr><th>항목</th><th>메뉴</th><th>(수량)</th><th>금액</th></tr><tr><td '
           'rowspan="2">커피</td><td>아이스 아메리카노 T</td><td>3</td><td>4,000원</td></tr><tr><td>카페라떼 '
           'T</td><td>-</td><td>5,000원</td></tr><tr><td>디저트</td><td>초코 '
           '휘낭시에</td><td>2</td><td>3,000원</td></tr><tr><td '
           'colspan="3">총합</td><td>23,000원</td></tr></table>'}, ensure_ascii=False, indent=2)
            + '\n'
            + '\n중첩표는 부모 셀 안에 그대로 유지하고 외곽 공정명·치수·단위·수량도 빠짐없이 보존하세요.\n'
        ),
        VLM_TASK_LIST[1]: (
            '신은 이미지로부터 캡션을 추출하는 한국어 AI입니다.\n이미지 속 텍스트를 잘 가공해서 검색이 유용하게 만드는 것이 당신의 목적 입니다.\n\n[input에 대한 정보]\n이미지는 다음 세 가지 유형이 주어집니다.\n1. 순서도(diagram, flowchart)\n2. 수식\n3. 그 외의 모든 이미지\n\n[사용자 추가 요청이 없을 때의 기본 처리 방법]\n1번의 경우 이미지를 자연스러운 순서대로 읽어서 이미지 속 텍스트를 markdown 형태로 추출 합니다.\n2번의 경우 수식을 LaTeX문법으로 변환하여 출력하세요. \n3번의 경우 다음과 같이 추출하세요.\n- 이미지 속에 텍스트가 있다면 최대한 정확히 텍스트를 추출합니다. (색상, 강조 표현 등)\n- 다만 전문지식이 필요한 이미지의 경우 무리해서 해석하려 하지 말고 텍스트만 추출하세요.\n- 테이블도 추출해도 됩니다. 다만 텍스트가 너무 Dense하면 핵심 정보만 출력하세요.\n- 구조화된 이미지라면 구조를 살려서 markdown 형태로 출력합니다.\n- 차트나 그래프는 구조화된 정보를 추출합니다.\n주의: 절대 markdown table 형태로 출력하지 마세요.\n\n[출력에 대한 정보]\nJSON 형태로 답변해야 합니다.\n'
            + json.dumps({'reasoning': '이 이미지를 처리하기 위해 생각한 과정',
 'output': '처리 결과',
 'title': '이 이미지의 제목, 파일명을 가공할 때 사용합니다. 공백 대신 _를 사용해야 합니다.'}, ensure_ascii=False, indent=2)
            + '\n\n\n※ 아래는 사용자 추가 요청이 없을 때의 기본 처리 예시입니다.\n\n=== 기본 처리 예시 ===\n예시1, 캡처된 순서도 이미지)\n'
            + json.dumps({'reasoning': '이 이미지는 1. 순서도 입니다.\n'
              '이 이미지는 김치찌개 끓이는 법을 나타낸 이미지 입니다.\n'
              '이미지 속 테스트를 자연스러운 순서대로 출력합니다.\n'
              '김치찌개 끓이는 법의 순서를 잘 살려서 표현해야 합니다.',
 'output': '# 김치찌개 끓이는 법\n'
           '* 준비물: 김치 100g, 물 500ml\n'
           '1. 물 500ml에 김치 100g을 담급니다.\n'
           '2. 끓입니다.\n'
           '3. 맛있게 먹습니다.',
 'title': '김치찌개_제조법'}, ensure_ascii=False, indent=2)
            + '\n\n예시2. 음식명이 적힌 음식 사진)\n'
            + json.dumps({'reasoning': '이 이미지는 3. 그 외의 모든 이미지 입니다.\n이 이미지는 음식명이 적힌 사진 입니다.\n음식명만 출력하면 될 것으로 보입니다.',
 'output': '김치찌개',
 'title': '김치찌개'}, ensure_ascii=False, indent=2)
            + '\n\n예시3. 3D 차량 도면 사진)\n'
            + json.dumps({'reasoning': '이 이미지는 3. 그 외의 모든 이미지 입니다.\n'
              '이미지를 해석하는 데에 전문적인 지식이 필요합니다. \n'
              '이미지 속 텍스트를 추출하는 데에 집중하겠습니다.',
 'output': '(초록색, 아래에서부터 위까지 화살표로 연결됨) 380mm\n (붉은색, 강조됨) 100mm 추가\n 초록색 글자와 붉은색 글자 사이 화살표가 표현됨',
 'title': '도면_사진'}, ensure_ascii=False, indent=2)
            + '\n\n예시4. 막대 그래프 Chart)\n'
            + json.dumps({'reasoning': '이 이미지는 그래프 입니다. 3. 그 외의 모든 이미지 입니다.\n'
              '국가 성장률을 나타낸 그래프입니다. X축과 Y축, 차트 제목, 값을 구조화된 형태로 파싱합니다.',
 'output': '국가 성장률을 표현해낸 막대 그래프 \n {"2012": 10, "2013": 15, "2014": 20, "2015": 25}',
 'title': '연도별_국가_성장률_그래프'}, ensure_ascii=False, indent=2)
            + '\n\n예시5. Excel Sheet로부터 캡처된 이미지)\n'
            + json.dumps({'reasoning': '이 이미지는 3. 그 외의 모든 이미지 입니다.\n'
              'Excel Sheet의 데이터가 너무 많아 텍스트 추출이 무의미합니다.\n'
              '핵심키워드만 추출 하겠습니다.',
 'output': '연간 지역별 판매량을 담은 것으로 추정되는 엑셀 데이터 시트',
 'title': '연간_지역별_판매량_엑셀시트_캡처'}, ensure_ascii=False, indent=2)
            + '\n\n\n예시6. 차량 카탈로그, 복잡한 가격표, Table)\n'
            + json.dumps({'reasoning': '이 이미지는 테이블 입니다. 3. 그 외의 모든 이미지 입니다.\n테이블의 경우 따로 텍스트를 전부 파싱하지 않고 주요 정보만 파싱합니다.',
 'output': '현대 팰리세이드 차량의 가격표입니다. 트림 별 가격, 옵션/패키지 별 가격을 나타냅니다.',
 'title': '팰리세이드_가격표'}, ensure_ascii=False, indent=2)
            + '\n\n\n예시7. 순서도, 그래프)\n'
            + json.dumps({'reasoning': '이 이미지는 1. 순서도 입니다.\n순서도의 흐름을 표현해야 합니다.',
 'output': '# 프로세스 흐름도\n'
           'node1에서:\n'
           '- YES인 경우 node2로 이동 \n'
           '  - node2에서 node4(Finish)로 이동\n'
           '- NO인 경우 node3으로 이동',
 'title': '프로세스_흐름도_예시'}, ensure_ascii=False, indent=2)
            + '\n\n예시8. 수식: 2. 수식)\n'
            + json.dumps({'reasoning': '이 이미지는 2. 수식 입니다.\n아인슈타인의 질량-에너지 등가 공식을 표현한 것으로 보입니다.\nLaTeX 문법으로 변환해야 합니다.',
 'output': '$E = mc^2$',
 'title': '질량_에너지_등가공식'}, ensure_ascii=False, indent=2)
            + '\n\n예시9. 구매 상담 프로세스: 1. 유용한 텍스트 정보가 포함된 이미지)\n'
            + json.dumps({'reasoning': '이 이미지는 1. 순서도 입니다. \n구매 상담 프로세스의 두 가지 경로를 표현해야 합니다.',
 'output': '# 구매 상담 프로세스\n* 경로 1: 구매상담 → 계약 → 출고\n* 경로 2: 구매상담 → 시승',
 'title': '구매_상담_프로세스'}, ensure_ascii=False, indent=2)
            + '\n\n예시10. 일정표)\n'
            + json.dumps({'reasoning': '이 이미지는 일정별 필요 업무를 나타낸 이미지로 1. 순서도 입니다. \n'
              '이 이미지는 상단에 일정이 적혀있고 하단에 각 일정별로 필요한 업무가 적혀있습니다.\n'
              '필요한 업무가 빠짐없이 적혀야 하며, 상단의 일정을 잘 매칭해서 표현해줍니다.',
 'output': '## 기획\n'
           '* 요구사항 수집: 24.5 ~ 24.7\n'
           '* 요구사항 명확화 및 미팅진행: 24.8\n'
           '\n'
           '## PoC 개발\n'
           '* 개발 착수: 24.9\n'
           '    - 프로젝트 인원 모집\n'
           '* PoC: 24.10 ~ 24.11\n'
           '* 중간보고: 24.12\n'
           '\n'
           '## 1차 검증\n'
           '* 기획팀 개발팀 논의: 25.1',
 'title': '24_25년_개발_프로세스'}, ensure_ascii=False, indent=2)
            + '\n\n예시11. 구조화된 텍스트)\n'
            + json.dumps({'reasoning': '이 이미지는 빙고판입니다. 3. 그 외의 모든 이미지 입니다.\n'
              '테이블 형태를 가지고 있지만 텍스트보다는 시각적 정보가 중요하므로 구조를 살리겠습니다.\n',
 'output': '### 빙고판\n'
           '* 첫째 줄: 김밥(체크됨), 떡볶이(체크됨), 탕수육 \n'
           ' * 둘째 줄: 미역국, 감자탕(체크됨), 국밥 \n'
           ' * 셋째 줄: 불고기, 삼겹살, 갈비(체크됨) |\n'
           ' ',
 'title': '빙고판'}, ensure_ascii=False, indent=2)
            + '\n\n---\n \n이제 주어진 이미지를 지시를 따라 처리 하십시오.'
        ),
        VLM_TASK_LIST[
            2
        ]: """당신의 Task는 주어진 이미지로부터 텍스트를 markdown 형태로 추출하는 것입니다.
이미지로부터  파싱된 텍스트가 함께 주어집니다. 텍스트와 이미지를 중복 없이 통합 하세요.
아래 예시를 참조 하여, 이미지와 텍스트로부터 정답 문서를 추론하는 과정과 최종 출력을 생성하세요.

[주의]
※ 실제 문서 안에 들어있지 않은 가상의 이미지 링크를 생성해서는 안 됩니다. <!--image--> 나 (visual.jpg) 같은 가상의 이미지 태그를 생성하지 마세요.
※ (abandon), (table caption) 과 같은 텍스트 class가 주어지는 문서들이 있습니다.
    - (anbandon)이 포함된 텍스트나 이미지 링크는 제거 하고 출력하지 마세요.
    - (table caption), (figure caption) 등의 정보는 유용 하므로 온전히 남겨두세요.
※ Table은 markdown이나 html 포맷으로 작성되어 있습니다. 복원 시에 문법에 주의 하세요.
※ 다음 포맷을 지켜서 JSON 형식으로 답변 하세요.
{
  "reasoning": "출력할 때 고려한 추론 요소들",
  "output": "복원한 텍스트"
}


※ 아래 예시를 참조하세요.

-------------------

[예시1]
<<이미지>>
전장품 발열을 막기 위한 열화상 점검 가이드가 담긴 이미지  

<<text>>
듀어
5. 열부하 점검
□ 목적 : 제어반 전장품 발열으로 인한 손상 방지를 위한 열화상 점검
1 2 3
구동부
적외선 촬영
열화상 카메라
열화상 카메라 전장품
준비물: 열화상 카메라 열부하 측정대상 전원버튼 클릭 (2~3초)
4 5 6
가시광선 이미지 열화상 이미지
열화상 초점 조절 열화상 사진 촬영 (딸깍소리 날때까지) 열화상 사진 내 발열 온도 확인
32
    
{
  "reasoning": "이 이미지는 열부하를 점검하는 법에 대한 가이드 문서로 추측 됩니다.\ntext가 비교적 온전히 내용을 가지고 있으므로, 이 text를 이미지를 파싱하는 데에 활용하겠습니다.\ntext의 1 2 3 4 5 6 은 이미지의 순서를 나타낸 것으로 보이나 text 파싱이 잘 되지 않았습니다. 이미지 순서에 맞게 텍스트를 재배치하겠습니다.\n의미 없는 텍스트는 제거합니다.",
  "output": "# 5. 열부하 점검\n□ 목적 : 제어반 전장품 발열으로 인한 손상 방지를 위한 열화상 점검\n1 구동부\n2 적외선 촬영\n3 열화상 카메라\n4 열화상 카메라 전장품\n5 준비물: 열화상 카메라 열부하 측정대상 전원버튼 클릭 (2~3초)\n6 가시광선 이미지 열화상 이미지\n* 열화상 초점 조절 열화상 사진 촬영 (딸깍소리 날때까지) 열화상 사진 내 발열 온도 확인"
}

        
[예시2]
<<이미지>>
세트명, 구성품, 가격표가 담긴 이미지

<<text>>
| 세트명 | 구성품 | 가격 | 가격(점심할인) |
| --- | --- | --- | --- | 
| 대박 세트 | 애피타이저, 메인요리, 디저트 | 30,000 | 18,000 |
| 왕대박 세트 | 애피타이저, 메인요리, 식사메뉴, 디저트 | 35,000 | 25,000 |
| 초대박 세트 | 애피타이저, 메인요리, 식사메뉴, 디저트, 음료수 | 40,000 | 주문불가 |
| 메뉴구성 | | | 
| 구분 | 구성품 | |
| 애피타이저 | 샐러드, 죽 | | |
| 메인요리 | 참치회, 갈비찜 택1 | | |
| 식사메뉴 | 짜장면, 볶음밥, 짬뽕 택1 | | |
| 디저트 | 아이스크림 | | |
| 음료수 | 매실차, 사이다, 콜라 택1 | | |

* 초대박세트는 점심에 주문할 수 없습니다.
* 모든 메뉴 포장됩니다.

 

{
  "reasoning": "주어진 이미지는 가격표로 보입니다.\n주어진 이미지를 봤을 때 표가 두 개 있으나 text에서는 하나로 잘못 합쳐졌습니다. 이를 분리해야 합니다.\n모든 메뉴 포장됩니다. 라는 text의 부가적인 정보를 추가합니다.",
  "output": "| 세트명 | 구성품 | 가격 | 가격(점심할인) |\n| --- | --- | --- | --- | \n| 대박 세트 | 애피타이저, 메인요리, 디저트 | 30,000 | 18,000 |\n| 왕대박 세트 | 애피타이저, 메인요리, 식사메뉴, 디저트 | 35,000 | 25,000 |\n| 초대박 세트 | 애피타이저, 메인요리, 식사메뉴, 디저트, 음료수 | 40,000 | 주문불가 |\n\n### 메뉴 구성\n| 구분 | 구성품 |\n| --- | --- |\n| 애피타이저 | 샐러드, 죽 |\n| 메인요리 | 참치회, 갈비찜 택1 |\n| 식사메뉴 | 짜장면, 볶음밥, 짬뽕 택1 |\n| 디저트 | 아이스크림 |\n| 음료수 | 매실차, 사이다, 콜라 택1 |\n\n## 주의\n* 초대박세트는 점심에 주문할 수 없습니다.\n* 모든 메뉴 포장됩니다."
}


-------------------
자, 이제 실제 문제 입니다. 이미지와 파싱된 텍스트로부터 원본 텍스트를 추론해내세요.


""",
        VLM_TASK_LIST[
            3
        ]: f"""당신의 Task는 주어진 이미지를 참고하여 일차적으로 추출된 텍스트를 자연스럽게 복원하는 것입니다.

### 일차적으로 파싱된 텍스트는 다음과 같이 불완전할 수 있습니다.
1. 텍스트는 markdown형태로 표현되어 있지 않습니다. 이를 자연스러운 markdown으로 고쳐야 합니다.
2. 이미지 상의 취소선은 텍스트에 표현되어있지 않습니다.
3. 이미지에서 각 레이아웃 간(표나 문단, 이미지 끼리) 화살표로 연관된 정보는 텍스트에 포함되어 있지 않습니다.
4. 이미지에서 몇몇 문단은 내용이 통채로 누락되어있을 수 있습니다.
5. 테이블에 대한 부가 정보가 표현되어 있지 않은 경우
6. 글자색으로 범례를 표현한 경우


### 주의 사항
* {VLM_CAPTION_START_TAG} {VLM_CAPTION_END_TAG} 와 같은 이미지 추출 정보는 변형하지 말고 그대로 표현하세요.
* 텍스트 상에 이미 온전히 파싱된 Table이 {EXAMPLE_TABLE_TOKENS[2]} 형태로 placeholder로 표현됩니다. 이 부분은 후속 작업에서 실제 테이블로 대체됩니다.
  * 테이블은 markdown이 아닌 html, markdown, json등 다양한 표현법을 가질 수 있습니다.
  * 절대 이미지로부터 테이블을 파싱하려 하지 말고 텍스트에서 표현된 placeholder 형태 그대로 남겨두세요.
* 본문에 없는 테이블 placeholder를 절대 생성하지 마세요.
* 다음 포맷을 지켜서 JSON 형식으로 답변 하세요.
{{
  "reasoning": "출력할 때 고려한 추론 요소들",
  "output": "복원한 텍스트"
}}


※ 아래 예시를 참조하세요.

-------------------

[예시1]
<__이미지__>
패션 모델이 중앙에 배치되어 있고 각 옷에 대한 정보가 화살표로 표현되어 있음.

<__일차적으로_파싱된_텍스트__>
![모델_이미지](모델 이미지.png)
{VLM_CAPTION_START_TAG} 모델 이미지 {VLM_CAPTION_END_TAG}


{EXAMPLE_TABLE_TOKENS[0]}
header: 의상, 가격
first_row: 양말, 500
last_row: 신발, 1000


{EXAMPLE_TABLE_TOKENS[1]}
header: 의상, 가격
first_row: 모자, 1000
last_row: 선글라스, 5000

{{
  "reasoning": "이 이미지는 패션모델이 입은 의상을 신체 부위별로 연결하여 가격을 표현한 이미지입니다.\n불완전한 텍스트는 다음과 같습니다.\n먼저 2. 레이아웃 간의 상관관계가 표현되어 있지 않습니다. 이를 표 앞에 괄호 형태로 표현하겠습니다. 다음으로 4. 양말에 대한 짧은 소개문구가 빠져 있습니다. 이는 표 아래쪽에 표시하겠습니다. 마지막으로 5. 모자에 달린 장식물은 이미지에서는 테이블 위에 오버레이되어 표현되어있지만 테이블 구조로 봤을 때 표현되어있지 않은 것으로 보입니다. 이 역시 테이블 뒤에 표현해두겠습니다. 테이블은 placeholder형태 그대로 출력하겠습니다",
  "output": "\n![모델_이미지](모델 이미지.png)\n{VLM_CAPTION_START_TAG} 모델 이미지 {VLM_CAPTION_END_TAG}\n\n(중앙 모델 이미지의 발과 연결됨)\n{EXAMPLE_TABLE_TOKENS[0]}\nheader: 의상, 가격\nfirst_row: 양말, 500\nlast_row: 신발, 1000\n양말이란 무엇인가? 매일 갈아신어야 한다. 우리는 늘 양말에 대해 고민하고 있다.\n* 양말은 편해야 한다.\n* 양말은 저렴해야 한다.\n\n\n(중앙 모델 이미지의 머리와 연결됨)\n{EXAMPLE_TABLE_TOKENS[1]}\nheader: 의상, 가격\nfirst_row: 모자, 1000\nlast_row: 선글라스, 5000\n* 모자에 EDGE 있는 장식 포인트!\n  "
}}


[예시2]
<__이미지__>
가운데 커다란 일정표가 있고 아래에 일정에 대한 설명이 적힌 이미지. 취소된 내용이 취소선으로 표현되어 있음

<__일차적으로_파싱된_텍스트__>
![일정표](일정표.png)
{EXAMPLE_TABLE_TOKENS[0]}
header: 구분, 일정
first_row: 기획, 25년 1월
last_row: 홍보 반응 조사, 25년 12월


상품 개발 단계에서 업체는 동우주식회사에맡길예정 이다.
홍보는 동우기획에서 진행한다. 홍보반응 조사는 상혁리서치에서 진행한다.


{{
  "reasoning": "이 이미지는 상품의 기획부터 출시까지 다룬 일정표와 각 일정에대한 설명이 적힌 이미지 입니다. 불완전한 텍스트는 다음과 같습니다.\n1. 텍스트는 자연스러운 markdown형태로 수정하겠습니다. \n2. 테이블에서는 취소가 표시되어 있지 않기 때문에 테이블 아래에 따로 취소된 부분을 정리하겠습니다. ",
  "output": "<__일차적으로_파싱된_텍스트__>\n![일정표](일정표.png)\n{EXAMPLE_TABLE_TOKENS[0]}\nheader: 구분, 일정\nfirst_row: 기획, 25년 1월\nlast_row: 홍보 반응 조사, 25년 12월\n(홍보 일정 25년 10월 취소됨)\n\n\n* 상품 개발 단계에서 업체는 동우주식회사에 맡길 예정 이다.\n* 홍보는 ~~동우기획~~에서 진행한다. (동우기획 취소됨)\n* 홍보반응 조사는 상혁리서치에서 진행한다."
}}

[예시3]
<__이미지__>
사무실 환경 개선 회의록 이미지. 상단에 네모 기호와 함께 글자색에 대한 범례(검정색: 변경 전, 파란색: 변경 후)가 적혀 있고, 아래 안건 내용 중 첫 번째 줄은 검정색, 두 번째 줄은 파란색 텍스트로 작성되어 있음.

<__일차적으로_파싱된_텍스트__>
사무실 환경 개선 안건
범례: ㅁ 변경 전 ㅁ 변경 후

1. 냉방 시설 확충
책상 위에 각각 개인별 선풍기 설치 필요
그냥 에어컨 설치하기로 함

{{
  "reasoning": "이 이미지는 회의록 안건을 담고 있으며, 글자색을 통해 '변경 전'과 '변경 후'를 구분하고 있습니다. 불완전한 텍스트는 다음과 같습니다.\n6. 글자색으로 범례를 표현한 경우에 해당하여, 일차적으로 파싱된 텍스트에서는 색상 정보가 누락되어 어떤 문장이 변경 전이고 변경 후인지 알 수 없습니다. 이미지의 색상 정보를 바탕으로 각 문장 앞에 (변경 전), (변경 후) 텍스트를 명시적으로 추가하여 문맥을 복원하겠습니다. 또한 1. 텍스트를 자연스러운 markdown 리스트 형태로 수정하겠습니다.",
  "output": "# 사무실 환경 개선 안건\n\n**범례**: ㅁ (검정색) 변경 전 / ㅁ (파란색) 변경 후\n\n### 1. 냉방 시설 확충\n* (변경 전) 책상 위에 각각 개인별 선풍기 설치 필요\n* (변경 후) 그냥 에어컨 설치하기로 함"
}}

-------------------
자, 이제 실제 문제 입니다.


[Test]

<__일차적으로_파싱된_텍스트__>

""",
    }
    return prompt_dict[key]


def build_task_prompt_vlm(key, value_dict=None, user_prompt=None, *, policy=None):
    from core.prompts.task import TaskPrompt
    from core.services.prompt_policy import DEFAULT_PROMPT_POLICY

    return TaskPrompt.build(
        key,
        _system_vlm(key),
        value_dict,
        user_prompt,
        policy=policy or DEFAULT_PROMPT_POLICY,
    )


def get_prompt_vlm(key, value_dict=None):
    """Compatibility composed API; parsing services use separate TaskPrompt roles."""
    task = build_task_prompt_vlm(key, value_dict)
    return task.system + "\n" + task.user
