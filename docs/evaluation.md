# Evaluation data and method

[한국어](kor/evaluation.md)

The [README performance table](../README.md#performance) reports fact-level
information preservation, judged with `gpt-5.4-mini`. Scores are the proportion
of reference facts judged correctly preserved, including omissions and contradictions.
The General and Manufacturing sets are internal; Simple, Design and External
PDFs and their ground-truth Markdown are in [tools/eval](../tools/eval).
See [eval_prompt.md](../tools/eval/eval_prompt.md) for the judge prompt and examples.

## Reported experiment conditions

Configuration 1 uses the `default.yaml` pipeline with routing enabled, Dolphin v2
layout parsing, `light_vlm: gpt-6-luna`, `medium_vlm: gpt-6.1-terra`, and
`heavy_vlm: gpt-6.2-sol`. Reported parsing cost is approximately USD 0.007–0.02
per page, depending on document complexity.

This repository includes only Dolphin v1.5 usage. To test Configuration 1,
follow the [recommended settings](../README.md#recommended-settings) and use
Dolphin v2. PP-DocLayoutV3 is a commercial-use recommendation and is not part
of these scores; see [model conditions](model-and-data-assets.md).

The `gpt-6.2-sol only` control uses `gpt-6.2-sol` to convert page images directly
to Markdown, with `reasoning effort: low` and the original Korean prompt. It does
not use the parser's routing/layout/OCR pipeline. Its reported cost was
USD 0.0168 per page. Results for both configurations are in the README table.

## Control parsing prompt

The experiment used the [original Korean prompt](kor/evaluation.md#대조군-파싱-프롬프트).
The following is an English translation for reference, not a separate experiment:

```text
You are an AI bot specializing in Korean documents and converting them into natural language.
Convert the given image to Markdown.
1. Pay attention to the reading order and # headings.
2. Focus on reproducing the original content of the image faithfully. Do not summarize, translate, or omit any content.
3. Output tables only in HTML format.
4. If an image appears within the document, write its title and insert the tag "[!Image title](placeholder_image_path.png)" (replace the image title with a suitable string). Then, under the label "이미지 캡션:" (Image caption:), describe the image in detail or naturally extract the text within it. For flowcharts, use Markdown to express the sequence naturally.
5. If text color conveys information, include that information alongside the text.
```

## Reproduction and interpretation

Record the input and pipeline hashes, parser commit, model versions, prompts,
reasoning settings and output artifacts for each new run. Compare each page
against its reference facts using the same judge and report missing or invalid
judgments rather than excluding them. `eval_prompt.md` contains code excerpts;
provide the model callable, fact/page mapping and result collection in your own
environment. The repository does not include a complete judge runner.

These scores measure fact preservation, not visual fidelity or precision/recall.
Model output and LLM judgments can vary. The previously reported 126-page timing
is a separate historical measurement, not a timing result for the updated models.
Global Context profiles use `skip_levels: [1]`; record this setting when rerunning
an evaluation. See [asset records](model-and-data-assets.md) for dataset conditions.
