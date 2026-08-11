# Gutenberg RAG

Retrieval-augmented summarisation over the Project Gutenberg corpus, with a
ROUGE evaluation harness comparing RAG-enhanced summaries against baselines.

Public-domain data end to end. Clone it and run it without credentials to anything
but your own LLM provider.

## What it does

Generating a good summary of a long book is a retrieval problem disguised as a generation
problem. A model summarising from parametric memory alone produces something fluent and
generic. This pipeline grounds the summary in passages actually retrieved from the text.

1. **Ingest**: clean raw Gutenberg `.txt` files: strip licence headers, footers, and markup
   artefacts that would otherwise be embedded as if they were content.
2. **Chunk**: tokenise and split with configurable size and overlap.
3. **Index**: embed and persist to ChromaDB, written in batches.
4. **Query**: similarity search returns the most relevant passages for a query.
5. **Summarise**: combine a model-generated summary with retrieved passages to produce a
   grounded, enhanced summary.
6. **Evaluate**: score against human-written baselines using ROUGE-1, ROUGE-2, and ROUGE-L.

## The evaluation harness

The reason this repo exists. Most public RAG projects ship a retrieval pipeline and stop.
You get a demo, with no way to tell whether retrieval improved anything.

`comparison.py` scores **two candidates against the same human-written reference**: a plain
LLM summary and a RAG-enhanced one. For each it reports ROUGE-1, ROUGE-2 and ROUGE-L
precision, recall and F1, then the percentage change from plain to RAG-enhanced, which is
the number that actually answers *did grounding help?*

```
Comparing RAG Enhanced Summary to Baseline:
rouge-1:
  Precision: ...
  Recall:    ...
  F1 Score:  ...
rouge-2: ...
rouge-l: ...

Comparing OpenAI Summary to Baseline:
...

Percentage Increase from OpenAI Summary to RAG Enhanced Summary:
rouge-1 Percentage Increases:
  Precision: ...%
  Recall:    ...%
  F1 Score:  ...%
```

Scores are computed per comparison and rendered in the app rather than persisted, so run it
against your own corpus and references. Mine wouldn't transfer regardless. ROUGE against a
given reference set is corpus-specific and not a portable benchmark. On Gutenberg texts
scored against Wikipedia references, RAG-enhanced summaries came out closer to the human
reference than plain LLM summaries across all three variants.

**A caveat worth stating plainly:** the reference summaries are human-written, largely sourced
from Wikipedia, and human summaries are not a clean ground truth. They vary in length, focus,
and quality. A higher ROUGE score against them means "closer to what a human wrote," which is
a proxy for quality, not quality itself. For summarisation specifically, reader preference
often disagrees with n-gram overlap. The metric is directional evidence, not a verdict.

## Two things that were harder than expected

**Chunk sizing is the whole ballgame.** Too small and retrieved passages lack the context to
be useful; too large and a single chunk swamps the prompt while burying the relevant sentence.
Size and overlap are exposed as configuration because the right values are corpus-dependent
and worth sweeping.

**ChromaDB caps how many chunks you can write at once.** A full-length book blows past it. The
indexer batches writes; `MAX_BATCH_SIZE` controls it. Worth knowing before you index a corpus
and watch it fail at the end.

## Setup

Requires Python 3.x. On Windows, ChromaDB needs
[Visual Studio Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/).

```bash
git clone https://github.com/GBLabMember002/gutenberg-rag && cd gutenberg-rag
python -m venv venv && source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # then add your key
```

Configuration lives in `.env`:

| Variable | Purpose |
|---|---|
| `OPENAI_API_KEY` | LLM provider key |
| `CHROMA_PATH` | Where the vector store persists |
| `RAW_FOLDER` / `PROCESSED_FOLDER` | Ingest input and output |
| `CHUNK_SIZE` / `CHUNK_OVERLAP` | Chunking parameters, tune these first |
| `MAX_BATCH_SIZE` | Chunks per Chroma write |
| `CHUNKS_FETCHED` | Passages retrieved per query |
| `PROMPT_TEMPLATE` | Summarisation prompt |

Drop `.txt` files into `data/raw`, then:

```bash
python preprocess.py     # clean and chunk
python database.py       # build the vector store
python app.py            # Flask UI
python comparison.py     # ROUGE evaluation
```

## Layout

```
preprocess.py    cleaning, tokenisation, chunking
database.py      Chroma index construction (batched)
query.py         similarity search
app.py           Flask web interface
comparison.py    ROUGE evaluation harness
```

## Use it

No licence, no attribution needed. Copy anything that's useful.
