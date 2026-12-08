# 평가 자료와 방법

> 원문: [evaluation.md](../evaluation.md).

[README 성능표](README.md#성능)는 사실 단위 보존율을 보고합니다. 평가 디렉토리에는
PDF 3개, 사람이 읽을 수 있는 정답, 직렬화된 사실 사전, judge 프롬프트·예제가 있습니다.

| 세트 | 내용 | PDF | 정답 | 직렬화 사전 |
| --- | --- | --- | --- | --- |
| Simple | 비교적 쉬운 ebook | [PDF](../../tools/eval/dp_evalset_simple.pdf) | [Markdown](../../tools/eval/dp_evalset_simple_gt.md) | `fact_dict_simple.pkl` |
| Design | 가명화된 디자인·검토 문서 | [PDF](../../tools/eval/dp_evalset_design.pdf) | [Markdown](../../tools/eval/dp_evalset_design_gt.md) | `fact_dict_design.pkl` |
| External | 어려운 혼합 샘플 | [PDF](../../tools/eval/dp_evalset_external.pdf) | [Markdown](../../tools/eval/dp_evalset_external_gt.md) | `fact_dict_external.pkl` |

내부 general/manufacturing PDF는 공개 데이터가 아닙니다. 동봉 파일의 출처·라이선스·
허가는 [자산 목록](../assets/manifest.json)에서 기록하며 미기록 필드가 허가를 뜻하지
않습니다. 재게시 전 권리를 확인하세요. pickle은 신뢰하는 파일만 역직렬화하고
내용 확인에는 Markdown 정답을 사용할 수 있습니다.

## 재현 절차

1. [자산 안내](model-and-data-assets.md#무결성과-안전한-사용)에 따라 해시를 확인합니다.
2. 명시한 그래프·허가된 모델·새 출력 디렉토리로 PDF를 파싱하고 커밋·YAML/입력 해시·
   노드/모델·프롬프트 버전·추론 설정·최종 출력을 기록합니다.
3. 정답 사실과 페이지 출력을 일관되게 맞춥니다. 사전·분류 범위는
   [eval_prompt.md](../../tools/eval/eval_prompt.md)에 있습니다.
4. judge callable을 준비해 사실/출력 쌍마다 `judge_fact_from_text` 예제를 실행합니다.
   보고된 평가는 `gpt-5.4-mini`를 사용했습니다. 사용할 수 있는 모델로 대체하면 이를
   기록하세요. 사실·파싱 텍스트 전송에는 공개 위험과 비용이 있을 수 있습니다.
5. 모든 기대 사실에 유효한 판정이 있는지 확인하고 실패·누락·잘못된 응답을 별도
   기록합니다. 분모에서 조용히 제외하지 말고 이유·결과와 집계 방법을 보존합니다.

`eval_prompt.md`는 실행 CLI가 아닌 프롬프트·코드 발췌입니다. `llm(prompt)` callable,
시간 초과 예외와 Tenacity retry import, 사실/페이지 연결, 결과 수집은 실행 환경에서
준비해야 합니다. 원본 출력은 `이유`, `결과` 키가 있는 Python dict이며
`ast.literal_eval` 등으로 안전하게 파싱하고 스키마를 확인하세요. `eval`을 사용하지
마세요. 이 저장소에는 완전한 judge runner가 없습니다.

Global Context가 있는 프로필은 `skip_levels: [1]`을 사용합니다. 새 평가에는 이 값을
그래프·모델 버전과 함께 기록하세요. `[]`로 전체 대상 후처리를 복원할 수 있습니다.
과거 README 점수·비용·속도는 생략 정책의 실측 결과가 아닙니다.

## 점수의 의미와 한계

점수는 기준 사실 중 `True` 판정 비율이며 별도 precision/recall이나 시각적 재현
보장이 아닙니다. 예제는 추론·모순·누락·표의 행/빈 셀 의미를 다룹니다. LLM 판정과
출력은 달라질 수 있으므로 분모·누락 판정·데이터/페이지 범위·설정을 기록하세요.
예제 집계기는 제공된 판정만 세므로 전체 데이터 점수로 쓰려면 누락을 먼저 확인합니다.

PP-DocLayoutV3는 상업적 활용 권장 모델이며 해당 점수에 포함되지 않습니다.
[모델 조건](model-and-data-assets.md), [데이터 처리](privacy-and-data-handling.md),
[공개 점검](release-checklist.md)을 참고하세요.

## 보고된 실험 조건

설정1은 `default.yaml` 파이프라인에서 라우팅을 활성화하고 Dolphin v2를 사용합니다.
모델은 `light_vlm: gpt-6-luna`, `medium_vlm: gpt-6.1-terra`,
`heavy_vlm: gpt-6.2-sol`이며 문서 난이도에 따른 보고 비용은 페이지당 약
0.007–0.02 USD입니다.

이 저장소에는 Dolphin v1.5 사용만 포함돼 있습니다. 설정1을 테스트하려면
[권장 설정](README.md#권장-설정)에 따라 Dolphin v2를 사용하세요.

`gpt-6.2-sol only` 대조군은 파서의 라우팅·레이아웃·OCR 파이프라인 없이
페이지 이미지를 `gpt-6.2-sol`로 직접 Markdown으로 변환했습니다.
`reasoning effort`는 `low`였고 아래 한국어 프롬프트를 사용했습니다.
보고된 비용은 페이지당 0.0168 USD입니다. 두 구성의 점수는 README 성능표에 있습니다.
이전에 보고한 126페이지 처리 시간은 별도 측정이며 이번 모델 구성의 속도 결과가 아닙니다.

## 대조군 파싱 프롬프트

실험에 사용한 한국어 원문입니다. [영어 번역](../evaluation.md#control-parsing-prompt)은
문서 참고용이며 영어 프롬프트로 별도 실험한 결과는 아닙니다.

```text
당신은 문서를 자연어로 변환하는 한국어 전문 AI 봇입니다.
주어진 이미지를 markdown으로 변환하세요.
1. 순서와 # 헤더를 주의하세요.
2. 이미지를 원문 그대로 출력하는 것에 집중하세요. 축약하거나 번역하거나 내용을 빠뜨리지 마세요.
3. 테이블은 오직 html형태로만 출력하세요.
4. 중간에 이미지가 있는 경우 이미지의 제목을 작성하고 "[!이미지제목](가상이미지경로.png)" 라는 태그를 남긴 후 (이미지 제목은 적당한 문자열로 대치하세요), 이미지 캡션: 이라는 이름으로 이미지에 대한 설명을 자세히 작성하거나 이미지 속 텍스트를 자연스럽게 추출하세요. 순서도의 경우 순서를 자연스럽게 표현하도록 마크다운으로 표현하세요.
5. 글자 색상이 정보를 표현한다면 해당 정보를 글자와 같이 배치하세요.
```
