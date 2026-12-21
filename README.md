# MDocAgent on FetaTab

A small-scale reproduction of [Han et al.](https://arxiv.org/abs/2503.13964) for a PAI assignment. We tested whether reviewing a multimodal answer helps on questions about tables. BM25 selects pages. Gemini 3.5 Flash-Lite plays five roles across separate calls.

[Research report](MDocAgent-Report.pdf) · [Comparison charts](Results-Comparison.pdf) · [Editable comparison](Results-Comparison.docx)

## What we found

| Evidence | Initial answer | Final answer |
| --- | ---: | ---: |
| Top 1 | 35.0% | 50.1% |
| Top 4 | 57.8% | 70.8% |

These are mean token F1 scores on the first six completed questions from two PDFs. One Henry I question accounted for most of the Top 4 gain. The authors used different models, retrieval and grading methods. Their accuracy scores cannot be compared directly with our F1.

The retrieval experiment covered ten questions from six PDFs. Top 4 covered 96.1% of distinct reference terms after stopword removal. This measures vocabulary coverage only.

## Run locally

Use Python 3.12 from this directory. The preparation script downloads public [FetaTab](https://huggingface.co/datasets/Lillianwei/Mdocagent-dataset/tree/main/FetaTab) annotations and six PDFs. The offline check requires the extracted pages.

~~~sh
python -m pip install -r requirements.txt
python prepare.py
python -X utf8 feta.py
python -X utf8 agents.py --check
~~~

For live inference run the following command and enter a Gemini key at the hidden prompt. Press Enter for one question or type 10 for the full subset. This sends public questions and evidence to Gemini and may incur charges. Set GEMINI_MODEL to select a supported model. The optional --revised flag separates the text and image clues. The published results use shared clues.

~~~sh
python -X utf8 agents.py --prompt
~~~

Open the generated HTML report in a browser. The first run uses a preview file for a single question. The original saved traces are in [Original-six.json](FetaTab/Original-six.json). To rebuild the comparison on Windows with Georgia and Calibri fonts, run python comparison.py. To run the optional paper walkthrough and rebuild the report, download the paper as MDocAgent.pdf and run demo.py and build_report.py after preparing the dataset.

## Credits

The [original MDocAgent project](https://github.com/aiming-lab/MDocAgent) supplies the dataset loader in MDocAgent-main/mydatasets. Its [MIT license](MDocAgent-main/LICENSE) is included. The full benchmark, model weights, API keys and runtime are excluded.
