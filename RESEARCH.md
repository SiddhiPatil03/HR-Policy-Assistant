# HR Policy Assistant – Research Notes

## 1. Chunking: How I split the handbook

Chunking means dividing a large document into smaller parts so that the relevant information can be retrieved easily.

| Option | How it works | Good for | Problem |
|---|---|---|---|
| By section heading | Splits the handbook using numbered policy headings | HR policies with section numbers and separate topics | Incorrect heading detection can mix content from different sections |
| Fixed-size chunks | Splits text after a fixed number of words | Documents without clear headings | May separate a policy from its heading or table |
| Fixed-size chunks with overlap | Splits text into fixed-size parts with repeated words between chunks | Preserving context across boundaries | Can create duplicate information |

**My choice:** I chose section-based chunking because the HR handbook already has numbered policy sections. Each section can be retrieved and returned with its original policy number.

I also made sure that a new chapter heading ends the previous section, so chapter introductions are not incorrectly attached to the previous policy. Appendix A is excluded because it contains outdated policies.

## 2. Retrieval: How I find the right section

Retrieval identifies the handbook section that best matches an employee's question.

| Option | How it works | Good for | Problem |
|---|---|---|---|
| Keyword retrieval (BM25) | Uses term frequency and document frequency to rank matching documents | Exact policy terms, numbers and section names | Can miss questions using different words |
| Vector search | Converts questions and document sections into numerical embeddings and compares semantic similarity | Different wording and questions with similar meaning | Requires an embedding model and may return semantically similar but incorrect policies |
| Hybrid retrieval | Combines keyword and vector search results | Both exact terms and meaning-based questions | More complex to implement and tune |

**My choice:** I implemented a lightweight keyword-overlap retrieval method using Python. It is inspired by lexical retrieval, but it is not a full BM25 implementation.

The system normalizes questions, removes common stop words, expands selected aliases and compares question keywords with policy titles and section content. It gives more weight to matches in section titles and uses a minimum score before accepting a section.

I chose this approach because the handbook is structured, contains many policy numbers and values, and can be processed without an external model or paid API.

## 3. Stopping made-up answers

The assistant must not invent an HR policy when the handbook does not contain the answer.

I used the following safeguards:

1. The assistant reads the handbook dynamically using `handbook_path()` and `load_handbook()`.
2. The handbook is split into numbered policy sections.
3. Appendix A and its outdated policies are excluded from retrieval.
4. The assistant uses keyword matching and a minimum relevance score to select a section.
5. If no suitable section or answer evidence is found, it returns: "The handbook does not cover this. Please ask HR."
6. Unsupported answers return `section: None`.
7. The assistant does not use general knowledge to fill missing policy information.

The parser also stops collecting a section when it encounters a new chapter heading. This prevents chapter introduction text from being attached to an unrelated policy section.

These rules reduce incorrect answers, although keyword-based retrieval can still make mistakes when questions are ambiguous or use unfamiliar wording.

## 4. My test set and accuracy

My tests are stored in:

- `tests/test_sample.py`
- `tests/test_extra.py`

The test set contains 31 questions in total:

- 8 original sample questions.
- 20 additional answerable questions.
- 3 additional unsupported questions.

The additional answerable questions cover office hours, attendance, compensatory leave, planned leave, earned leave, sick leave and learning hours. Unsupported questions cover free lunch, office parking fees and transport from the railway station.

### Test results

| Measure | Result |
|---|---|
| Total automated tests | 31 |
| Automated tests passed | 31/31 |
| Original sample fact and section checks | 8/8 passed |
| Additional answerable section checks | 20/20 passed |
| Additional unsupported-question refusal checks | 3/3 passed |
| Original unsupported-question refusal check | 1/1 passed |

The 20 additional answerable tests verify that the assistant returns a non-empty answer and the expected section. They do not independently verify every exact fact in those answers. Therefore, I do not claim 31/31 exact-fact accuracy.

I also manually checked the learning-hours question and confirmed that the answer returned 32 hours and section 18.1. The free-lunch and railway-station transport questions correctly returned `section: None` and asked the employee to contact HR.

**A problem I found and fixed:** The question about a restaurant providing free lunch was incorrectly matched to section 4.9. The cause was that the chapter introduction following section 4.9 was being included in that section. I corrected the parser to end a section at the next chapter heading. After the correction, all 31 automated tests passed.

## 5. Limitations and future improvements

- Keyword matching may not understand every synonym or differently worded question.
- The relevance threshold may reject some valid questions or accept an unrelated match.
- More tests should check the exact policy facts, not only the section number.
- A future version could use BM25 for improved lexical ranking.
- Vector or hybrid retrieval could improve matching for questions with different wording.
- More complex questions involving multiple policies need additional evaluation.

## 6. References

1. Elastic documentation – Ranking and BM25: https://www.elastic.co/docs/solutions/search/ranking
2. Sentence Transformers – Semantic Search: https://sbert.net/examples/sentence_transformer/applications/semantic-search/README.html
3. Elastic documentation – Hybrid Search: https://www.elastic.co/docs/solutions/search/hybrid-search

I used these references to understand the differences between keyword, vector and hybrid retrieval. The comparisons are research-based; I did not implement or benchmark all three methods in this project.

## 7. AI assistance

I used ChatGPT to understand retrieval approaches, debug Python code, improve the section parser and prepare additional test questions and documentation. I reviewed and tested the implementation using the generated HR handbook and pytest. The final design uses Python-based keyword retrieval without requiring an external language model.