# Reproducibility

## When and how this check ran

This web-only novelty check ran on 2026-12-24 UTC, starting at about 01:04. It used no experiment code and produced no trained models. All work consisted of searching, fetching, reading and comparing published texts.

## Tools

Searches were run with aii-web-tools search and fetch scripts, the built-in WebSearch tool, and the APIs of Semantic Scholar, OpenAlex, Crossref and arXiv. Two helper agents carried out the convention table (source code and documentation reads) and the bibliography check (fetching and verifying bibliographic records). The arXiv API was used for metadata queries; arXiv papers were read by web fetch because no alphaXiv key was present.

## Environment variables

The following environment variables were set and read by the search scripts:

- SERPER_API_KEY
- SEMANTIC_SCHOLAR_API_KEY
- AII_KEENABLE
- AII_POLITE_CONTACT

No values are recorded here. No alphaXiv API key was present.

## Access limits met and not bypassed

- The Helda repository copy of Smit et al. 2021 served a bot check, and research.aalto.fi returned HTTP 403 for another copy. The publisher version was then read from a public Aalto portal file link.
- The Aalto thesis repository served a bot check for Smit's 2019 doctoral thesis, which was not read.
- ACM returned HTTP 403 for Gage 1994, which was checked against a bibliography index only.
- OpenAlex rate limited the citation lookups for the two Smit papers, so Semantic Scholar was used instead.
- Semantic Scholar and arXiv rate limited some requests. An open copy lookup for the thesis was dropped for that reason.

No access restriction was bypassed.

## Steps to retrace

1. Run the queries listed below (and in search_log.md) through web search and scholarly search, in both general and scholarly modes.
2. Fetch the pages and files listed below (and in the fetched-pages list). Read full texts where available; read abstracts or records where full text was not accessible.
3. Run forward-citation lookups on the key papers (Smit et al. 2017, Smit et al. 2021, Jacobs and Pinter 2022, Uzan et al. 2024, Land and Meister 2026, Yavuz et al. 2026) through Semantic Scholar.
4. Apply the verdict rule to each claim. For claim 1, "already reported" requires all four ingredients (marker convention varied, BPE vs unigram, count-based n-gram model, held-out likelihood). "Partly reported" requires the marker convention varied with at least BPE-vs-unigram or the n-gram model. For claims 2 to 5, "already reported" means the same observation for the same kind of tokenizer and measure. "Partly reported" means the phenomenon or method in another setting. "Not found" means none.
5. Check the bibliography: verify authors, titles, venues, DOIs and URLs for all 47 sources.
6. Have a helper that has not seen the reasoning compare the report's statements with the downloaded texts, and correct what it finds.

## Queries in order

| time (UTC) | query | tool |
|---|---|---|
| 01:08 | Peter Smit doctoral thesis "Modern subword-based models for automatic speech recognition" Aalto 2019 pdf | WebSearch standard |
| 01:08 | Smit Virpioja Kurimo "Advances in subword-based HMM-DNN speech recognition across languages" boundary marking n-gram language model units pdf | WebSearch standard |
| 01:11 | SentencePiece unigram tokenizer emits standalone "▁" token before word, lone space piece | WebSearch extended |
| 01:11 | unigram language model tokenizer splits off word boundary symbol as separate token more often than BPE rare words paper | WebSearch standard |
| 01:12 | "end-of-word marker" tokenizer comparison BPE unigram | aii-web-tools general (ddgs) |
| 01:12 | "end-of-word marker" tokenizer comparison BPE unigram | aii-web-tools scholarly (crossref) |
| 01:12 | end_of_word_suffix continuing_subword_prefix effect on language model | aii-web-tools general (ddgs) |
| 01:12 | end_of_word_suffix continuing_subword_prefix effect on language model | aii-web-tools scholarly (crossref) |
| 01:12 | word boundary marking subword language model | aii-web-tools general (exa) |
| 01:12 | word-final marker subword language model | aii-web-tools general (ddgs) |
| 01:12 | word-final marker subword language model | aii-web-tools scholarly (crossref) |
| 01:13 | Morfessor word boundary marking n-gram language model | aii-web-tools general (ddgs) |
| 01:13 | pre-tokenization BPE unigram comparison end of word | aii-web-tools general (ddgs) |
| 01:13 | pre-tokenization BPE unigram comparison end of word | aii-web-tools scholarly (crossref) |
| 01:13 | space marking tokenizer word-initial word-final | aii-web-tools general (exa) |
| 01:13 | space marking tokenizer word-initial word-final | aii-web-tools scholarly (crossref) |
| 01:13 | word boundary marking subword language model | aii-web-tools scholarly (crossref) |
| 01:14 | Korean-English morpheme boundary marker placement tokenizer | aii-web-tools general (exa) |
| 01:14 | Korean-English morpheme boundary marker placement tokenizer | aii-web-tools scholarly (crossref) |
| 01:14 | Morfessor word boundary marking n-gram language model | aii-web-tools scholarly (crossref) |
| 01:14 | Tarjan Mihajlik non-initial tagging word boundary morph language model | aii-web-tools general (ddgs) |
| 01:14 | Tarjan Mihajlik non-initial tagging word boundary morph language model | aii-web-tools scholarly (crossref) |
| 01:14 | left-marked right-marked subword units perplexity n-gram | aii-web-tools general (ddgs) |
| 01:14 | left-marked right-marked subword units perplexity n-gram | aii-web-tools scholarly (crossref) |
| 01:15 | Finnish transformer language models boundary marking subwords | aii-web-tools general (ddgs) |
| 01:15 | Finnish transformer language models boundary marking subwords | aii-web-tools scholarly (crossref) |
| 01:15 | SentencePiece standalone space token unigram | aii-web-tools general (ddgs) |
| 01:15 | SentencePiece standalone space token unigram | aii-web-tools scholarly (crossref) |
| 01:15 | lone metaspace token unigram tokenizer rare words | aii-web-tools general (ddgs) |
| 01:15 | lone metaspace token unigram tokenizer rare words | aii-web-tools scholarly (crossref) |
| 01:15 | unigram tokenizer emits separate end-of-word token | aii-web-tools general (exa) |
| 01:15 | unigram tokenizer emits separate end-of-word token | aii-web-tools scholarly (crossref) |
| 01:16 | greedy longest match unigram vocabulary language model perplexity | aii-web-tools general (ddgs) |
| 01:16 | greedy longest match unigram vocabulary language model perplexity | aii-web-tools scholarly (serper) |
| 01:16 | longest-match versus Viterbi segmentation n-gram language model | aii-web-tools general (ddgs) |
| 01:16 | longest-match versus Viterbi segmentation n-gram language model | aii-web-tools scholarly (crossref) |
| 01:16 | maximum matching subword segmentation n-gram language model | aii-web-tools general (exa) |
| 01:16 | maximum matching subword segmentation n-gram language model | aii-web-tools scholarly (crossref) |
| 01:16 | tokenizer comparison equal model size versus equal vocabulary size | aii-web-tools general (exa) |
| 01:17 | Siivola Hirsimaki Virpioja growing and pruning Kneser-Ney smoothed n-gram models | aii-web-tools general (exa) |
| 01:17 | Siivola Hirsimaki Virpioja growing and pruning Kneser-Ney smoothed n-gram models | aii-web-tools scholarly (crossref) |
| 01:17 | matched number of n-grams subword units language model comparison | aii-web-tools general (exa) |
| 01:17 | matched number of n-grams subword units language model comparison | aii-web-tools scholarly (crossref) |
| 01:17 | tokenizer comparison equal model size versus equal vocabulary size | aii-web-tools scholarly (crossref) |
| 01:18 | Creutz morph-based speech recognition out-of-vocabulary words across languages | aii-web-tools general (ddgs) |
| 01:18 | Hirsimaki unlimited vocabulary speech recognition morphs letters words units | aii-web-tools general (ddgs) |
| 01:18 | Hirsimaki unlimited vocabulary speech recognition morphs letters words units | aii-web-tools scholarly (crossref) |
| 01:18 | Scaling Laws with Vocabulary larger models deserve larger vocabularies | aii-web-tools general (exa) |
| 01:18 | Scaling Laws with Vocabulary larger models deserve larger vocabularies | aii-web-tools scholarly (crossref) |
| 01:18 | character n-gram versus subword n-gram word probability | aii-web-tools general (exa) |
| 01:18 | character n-gram versus subword n-gram word probability | aii-web-tools scholarly (crossref) |
| 01:19 | Creutz morph-based speech recognition out-of-vocabulary words across languages | aii-web-tools scholarly (crossref) |
| 01:19 | From characters to words the turning point of BPE merges | aii-web-tools general (ddgs) |
| 01:19 | From characters to words the turning point of BPE merges | aii-web-tools scholarly (crossref) |
| 01:19 | How (Non-)Optimal is the Lexicon Pimentel | aii-web-tools general (exa) |
| 01:19 | How (Non-)Optimal is the Lexicon Pimentel | aii-web-tools scholarly (crossref) |
| 01:19 | What kind of language is hard to language-model | aii-web-tools general (ddgs) |
| 01:19 | What kind of language is hard to language-model | aii-web-tools scholarly (crossref) |
| 01:19 | predicting word frequency with subword language model character baseline | aii-web-tools general (exa) |
| 01:20 | Icelandic subword modeling speech recognition BPE unigram Morfessor boundary marking style | aii-web-tools general (exa) |
| 01:20 | predicting word frequency with subword language model character baseline | aii-web-tools scholarly (crossref) |
| 01:20 | subword boundary marking BPE unigram SentencePiece n-gram speech recognition comparison perplexity | aii-web-tools general (ddgs) |
| 01:20 | subword boundary marking BPE unigram SentencePiece n-gram speech recognition comparison perplexity | aii-web-tools scholarly (crossref) |
| 01:21 | Icelandic subword modeling speech recognition BPE unigram Morfessor boundary marking style | aii-web-tools scholarly (crossref) |
| 01:21 | Northern Sami subword speech recognition marking styles Leinonen Smit | aii-web-tools general (ddgs) |
| 01:21 | Northern Sami subword speech recognition marking styles Leinonen Smit | aii-web-tools scholarly (crossref) |
| 01:21 | byte pair encoding end-of-word symbol ablation language model quality | aii-web-tools general (ddgs) |
| 01:21 | byte pair encoding end-of-word symbol ablation language model quality | aii-web-tools scholarly (crossref) |
| 01:21 | lexical unit marking style estonian finnish n-gram perplexity subword position markers | aii-web-tools general (ddgs) |
| 01:21 | lexical unit marking style estonian finnish n-gram perplexity subword position markers | aii-web-tools scholarly (crossref) |
| 01:21 | position of word boundary marker BPE n-gram language model perplexity per word | aii-web-tools general (ddgs) |
| 01:21 | position of word boundary marker BPE n-gram language model perplexity per word | aii-web-tools scholarly (crossref) |
| 01:22 | Hirsimaki importance of high-order n-gram models in morph-based speech recognition model size | aii-web-tools general (exa) |
| 01:22 | Hirsimaki importance of high-order n-gram models in morph-based speech recognition model size | aii-web-tools scholarly (crossref) |
| 01:22 | Varjokallio Kurimo Virpioja learning a subword vocabulary based on unigram likelihood | aii-web-tools general (ddgs) |
| 01:22 | Varjokallio Kurimo Virpioja learning a subword vocabulary based on unigram likelihood | aii-web-tools scholarly (crossref) |
| 01:22 | equal number of n-gram parameters BPE morfessor words letters language model size comparison | aii-web-tools general (ddgs) |
| 01:22 | equal number of n-gram parameters BPE morfessor words letters language model size comparison | aii-web-tools scholarly (crossref) |
| 01:29 | BPE vs unigram comparison reverses when matching n-gram model size instead of vocabulary size subword language model | WebSearch standard |
| 01:29 | SentencePiece unigram model often emits a lone "▁" token by itself before rare words, more often than BPE | WebSearch standard |
| 01:29 | greedy longest-match segmentation with Unigram vocabulary lower language model cross-entropy than Viterbi Unigram and BPE | WebSearch standard |
| 01:42 | Smit 2019 doctoral dissertation Modern subword-based models for automatic speech recognition acris.aalto.fi portalfiles isbn pdf | aii-web-tools general (ddgs) |

## Pages and files requested

Times are when the command was issued. Addresses come from the session logs, including ones that failed or were refused. Entries with `$n` or `$q` are loops over issue numbers or search terms. Helper agents also ran a few lookups from their own scripts.

| time (UTC) | by | address |
|---|---|---|
| 01:04 | main | https://aclanthology.org/P16-1162.pdf |
| 01:04 | main | https://arxiv.org/html/2208.01561 |
| 01:04 | main | https://arxiv.org/html/2403.01289v2 |
| 01:04 | main | https://arxiv.org/html/2609.19145v1 |
| 01:04 | main | https://arxiv.org/pdf/2607.23362 |
| 01:04 | main | https://arxiv.org/pdf/2608.08847 |
| 01:04 | main | https://raw.githubusercontent.com/rsennrich/subword-nmt/master/README.md |
| 01:04 | main | https://www.isca-archive.org/interspeech_2017/smit17_interspeech.pdf |
| 01:06 | main | https://arxiv.org/html/2608.08847 |
| 01:08 | main | http://hdl.handle.net/10138/331507 |
| 01:08 | main | https://acris.aalto.fi/ws/portalfiles/portal/52484122/ELEC_Smit_Advances_in_Subword_based_CSL.pdf |
| 01:08 | main | https://api.github.com/repos/Ahmetcanyvz/comp-vs-like/git/trees/HEAD?recursive=1 |
| 01:08 | main | https://api.openalex.org/works/doi:10.1016/j.csl.2020.101158 |
| 01:08 | main | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.csl.2020.101158?fields=title,year,openAccessPdf,externalIds,abstract,citationCount |
| 01:08 | main | https://raw.githubusercontent.com/Ahmetcanyvz/comp-vs-like/HEAD/README.md |
| 01:08 | main | https://research.aalto.fi/files/52484122/ELEC_Smit_Advances_in_Subword_based_CSL.pdf |
| 01:10 | main | https://api.github.com/repos/rsennrich/subword-nmt/issues/$n |
| 01:10 | main | https://api.github.com/repos/rsennrich/subword-nmt/issues/$n/comments |
| 01:10 | main | https://api.github.com/search/issues?q=repo:google/sentencepiece+$q&per_page=20 |
| 01:10 | main | https://api.github.com/search/issues?q=repo:rsennrich/subword-nmt+%22%3C%2Fw%3E%22&per_page=30 |
| 01:10 | main | https://api.github.com/search/issues?q=repo:rsennrich/subword-nmt+%22end-of-word%22&per_page=30 |
| 01:10 | main | https://arxiv.org/abs/2607.23362 |
| 01:10 | main | https://raw.githubusercontent.com/rsennrich/subword-nmt/master/CHANGELOG.md |
| 01:11 | main | https://api.github.com/repos/google/sentencepiece/issues/$n |
| 01:11 | main | https://api.github.com/repos/google/sentencepiece/issues/$n/comments |
| 01:23 | main | https://arxiv.org/abs/2401.07923 |
| 01:23 | main | https://arxiv.org/abs/2607.05691 |
| 01:23 | main | https://arxiv.org/html/2612.11146 |
| 01:23 | main | https://arxiv.org/pdf/1707.04227 |
| 01:23 | main | https://arxiv.org/pdf/2003.11562 |
| 01:23 | main | https://github.com/svanhvitlilja/subword-asr-icelandic |
| 01:23 | main | https://ijcai.org/proceedings/2026/633.md |
| 01:24 | main | http://research.ics.aalto.fi/publications/info/mikkok.hirsimaki09.taslp.shtml |
| 01:24 | main | http://users.ics.aalto.fi/svirpioj/online-papers/varjokallio2013asru.pdf |
| 01:24 | main | http://users.ics.aalto.fi/vsiivola/papers/vari_lehti.pdf |
| 01:24 | main | https://aclanthology.org/N06-1062.pdf |
| 01:24 | main | https://aclanthology.org/N07-1048.pdf |
| 01:24 | main | https://www.isca-archive.org/sltu_2014/tarjan14_sltu.pdf |
| 01:24 | main | https://www.sri.com/wp-content/uploads/2021/12/morph-based_speech_recognition_and_modeling_of_out-of-vocabulary_words_across_languages.pdf |
| 01:26 | main | https://api.openalex.org/works/doi |
| 01:28 | main | http://arxiv.org/schemas/atom |
| 01:28 | main | http://www.w3.org/2005/Atom |
| 01:28 | main | https://aclanthology.org/2020.findings-emnlp.414.pdf |
| 01:28 | main | https://arxiv.org/pdf/2512.12641 |
| 01:28 | main | https://github.com/google/sentencepiece/issues/267 |
| 01:28 | main | https://tokencontributions.substack.com/p/unreachable-tokens-in-unigram-tok |
| 01:29 | main | https://github.com/google/sentencepiece/issues?q=%22%E2%96%81%22+separate+token |
| 01:30 | helper (bibliography) | https://api.crossref.org/works/$d |
| 01:30 | helper (bibliography) | https://export.arxiv.org/api/query?max_results=50&id_list=2506.07956,2109.02550,2601.09039,2404.08335,2605.13485,2112.10508,1609.07843,2309.11197,2608.08847,2609.19145,2208.01561,2512.12641 |
| 01:30 | helper (conventions) | https://huggingface.co/docs/tokenizers/$p |
| 01:30 | helper (conventions) | https://raw.githubusercontent.com |
| 01:30 | helper (conventions) | https://raw.githubusercontent.com/huggingface/tokenizers/main |
| 01:30 | helper (conventions) | https://raw.githubusercontent.com/huggingface/tokenizers/v0.21.0/tokenizers/src |
| 01:31 | helper (conventions) | http://research.ics.aalto.fi/publications/bibdb2012/public_html/Keyword/SPEECH-RECOGNITION.shtml |
| 01:31 | helper (bibliography) | https://aclanthology.org/$id.bib |
| 01:31 | helper (conventions) | https://api.openalex.org/works/doi:10.1016/j.csl.2005.07.002 |
| 01:31 | helper (conventions) | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1016/j.csl.2005.07.002?fields=title,abstract,openAccessPdf |
| 01:31 | helper (conventions) | https://raw.githubusercontent.com/huggingface/tokenizers/v0.21.0/bindings/python/src |
| 01:31 | helper (conventions) | https://research.aalto.fi/en/publications/unlimited-vocabulary-speech-recognition-with-morph-language-model/ |
| 01:31 | helper (conventions) | https://www.sciencedirect.com/science/article/abs/pii/S0885230805000550 |
| 01:32 | helper (bibliography) | https://aclanthology.org/$p.bib |
| 01:32 | helper (bibliography) | https://aclanthology.org/$p.pdf |
| 01:32 | helper (bibliography) | https://aclanthology.org/2021.emnlp-main.161.bib |
| 01:32 | helper (bibliography) | https://api.crossref.org/works/10.1109/asru.2013.6707697 |
| 01:32 | helper (bibliography) | https://arxiv.org/abs/2506.07956 |
| 01:32 | helper (bibliography) | https://arxiv.org/pdf/$p |
| 01:32 | helper (bibliography) | https://arxiv.org/pdf/2506.07956 |
| 01:32 | helper (bibliography) | https://arxiv.org/pdf/2601.09039 |
| 01:32 | helper (conventions) | https://doi.org/10.21437/Interspeech.2017-103 |
| 01:32 | helper (conventions) | https://github.com/google/sentencepiece/blob/master/README.md |
| 01:32 | helper (conventions) | https://github.com/google/sentencepiece/blob/master/doc/options.md |
| 01:32 | helper (conventions) | https://github.com/huggingface/tokenizers/blob/v0.21.0/tokenizers/src/pre_tokenizers/byte_level.rs |
| 01:32 | helper (conventions) | https://github.com/rsennrich/subword-nmt#how-implementation-differs-from-sennrich-et-al-2016 |
| 01:32 | helper (bibliography) | https://proceedings.mlr.press/ |
| 01:32 | helper (bibliography) | https://proceedings.mlr.press/v267/ |
| 01:32 | helper (bibliography) | https://proceedings.mlr.press/v267/vieira25a.html |
| 01:33 | helper (bibliography) | https://api.crossref.org/works?query.bibliographic=Improving+Tokenisation+by+Alternative+Treatment+of+Spaces&rows=2&select=DOI,title,page |
| 01:33 | helper (bibliography) | https://arxiv.org/pdf/2308.00683 |
| 01:33 | helper (bibliography) | https://export.arxiv.org/api/query?search_query=ti:%22Alternative+Treatment+of+Spaces%22+OR+ti:CodeBPE+OR+(au:Chirkova+AND+abs:tokenizer |
| 01:33 | helper (bibliography) | https://export.arxiv.org/api/query?search_query=ti:%22Alternative+Treatment+of+Spaces%22+OR+ti:CodeBPE+OR+(au:Chirkova+AND+all:tokenization |
| 01:34 | helper (bibliography) | https://aclanthology.org/2022.emnlp-main.786.bib |
| 01:34 | helper (bibliography) | https://aclanthology.org/2024.emnlp-main.1020.pdf |
| 01:34 | helper (bibliography) | https://aclanthology.org/2024.emnlp-main.202.pdf |
| 01:34 | helper (bibliography) | https://api.openalex.org/works/doi:$d |
| 01:34 | helper (bibliography) | https://api.openalex.org/works/doi:10.1111/cogs.12689 |
| 01:34 | helper (bibliography) | https://api.semanticscholar.org/graph/v1/paper/DOI:10.1111/cogs.12689?fields=openAccessPdf,externalIds |
| 01:34 | helper (bibliography) | https://arxiv.org/abs/2308.00683 |
| 01:34 | helper (bibliography) | https://arxiv.org/pdf/2204.04058 |
| 01:34 | helper (bibliography) | https://export.arxiv.org/api/query?search_query=ti:%22Word+forms+are+structured+for+efficient+use%22&max_results=3 |
| 01:34 | helper (bibliography) | https://onlinelibrary.wiley.com/doi/$u |
| 01:34 | helper (bibliography) | https://www.ebi.ac.uk/europepmc/webservices/rest/search?query=DOI:%2210.1111/cogs.13478%22+OR+DOI:%2210.1111/cogs.12689%22&format=json&resultType=core |
| 01:35 | helper (bibliography) | https://aclanthology.org/search/?q=x |
| 01:35 | helper (bibliography) | https://api.crossref.org/works/10.1111/cogs.12689 |
| 01:35 | helper (bibliography) | https://api.crossref.org/works/10.1111/cogs.13478 |
| 01:35 | helper (bibliography) | https://api.crossref.org/works?query.bibliographic=A+new+algorithm+for+data+compression+Gage&rows=3&select=title,author,container-title,DOI,issued |
| 01:35 | helper (bibliography) | https://api.openreview.net/notes?id=Byj72udxe |
| 01:35 | helper (bibliography) | https://api2.openreview.net/notes?forum=Byj72udxe&limit=3 |
| 01:35 | helper (bibliography) | https://dblp.org/search/publ/api?q=Lost%20in%20Space%20Marking&format=json&h=5 |
| 01:35 | helper (bibliography) | https://dblp.org/search/publ/api?q=Pointer%20Sentinel%20Mixture%20Models&format=json&h=5 |
| 01:35 | helper (bibliography) | https://dl.acm.org/doi/10.5555/177910.177914 |
| 01:35 | helper (bibliography) | https://huggingface.co/api/datasets/sedthh/gutenberg_english |
| 01:35 | helper (bibliography) | https://huggingface.co/datasets/sedthh/gutenberg_english/raw/main/README.md |
| 01:35 | helper (bibliography) | https://openreview.net/forum?id=Byj72udxe |
| 01:36 | helper (bibliography) | https://arxiv.org/pdf/2309.11197 |
| 01:36 | helper (bibliography) | https://cris.iucc.ac.il/en/publications/lost-in-space-marking/ |
| 01:36 | helper (bibliography) | https://iclr.cc/archive/www/doku.php%3Fid=iclr2017:conference_posters.html |
| 01:37 | main | https://aaltodoc.aalto.fi/server/api/core/bitstreams/b9490c4e-2504-417e-a2d8-0081ad2704c7/content |
| 01:37 | helper (bibliography) | https://aclanthology.org/2023.acl-long.284.pdf |
| 01:37 | helper (bibliography) | https://aclanthology.org/2024.acl-short.73.bib |
| 01:37 | helper (bibliography) | https://aclanthology.org/2026.findings-acl.316.bib |
| 01:37 | helper (bibliography) | https://aclanthology.org/D18-2012.bib |
| 01:37 | helper (bibliography) | https://aclanthology.org/N07-1048.bib |
| 01:37 | helper (bibliography) | https://aclanthology.org/P16-1162.bib |
| 01:37 | helper (bibliography) | https://aclanthology.org/P18-1007.bib |
| 01:37 | helper (bibliography) | https://api.crossref.org/works/10.1006/csla.1999.0128 |
| 01:37 | helper (bibliography) | https://api.crossref.org/works/10.1109/18.87000 |
| 01:37 | main | https://api.crossref.org/works/10.1109/ISIT62367.2026.11653797 |
| 01:37 | helper (bibliography) | https://api.crossref.org/works/10.1109/icassp.1995.479394 |
| 01:37 | helper (bibliography) | https://api.crossref.org/works/10.1109/tasl.2007.896666 |
| 01:37 | main | https://arxiv.org/pdf/1609.08144 |
| 01:37 | main | https://arxiv.org/pdf/2404.08335 |
| 01:37 | helper (bibliography) | https://dblp.org/rec/conf/iclr/MerityX0S17 |
| 01:37 | helper (bibliography) | https://github.com/Ahmetcanyvz/comp-vs-like |
| 01:37 | helper (bibliography) | https://github.com/sanderland/script_tok |
| 01:37 | main | https://raw.githubusercontent.com/google/sentencepiece/master/doc/options.md |
| 01:39 | main | https://aclanthology.org/2022.emnlp-main.786.pdf |
| 01:39 | main | https://aclanthology.org/2024.emnlp-main.40.pdf |
| 01:40 | main | https://raw.githubusercontent.com/google/sentencepiece/master/README.md |
| 01:41 | main | https://[^ |
| 01:41 | main | https://aaltodoc.aalto.fi/handle/123456789/38073 |
| 01:41 | main | https://api.crossref.org/works/10.1016/j.csl.2005.07.002 |
| 01:42 | main | https://api.semanticscholar.org/graph/v1/paper/c806bc2aa6b63b143ae12b536c62f6431cb3301f?fields=title,year,openAccessPdf,externalIds |
| 01:48 | main | https://aclanthology.org/2024.cawl-1.4.pdf |
| 01:48 | main | https://aclanthology.org/D18-2012.pdf |
| 01:48 | main | https://arxiv.org/pdf/1609.08144v2 |
| 01:48 | main | https://arxiv.org/pdf/2208.01561v1 |
| 01:48 | main | https://arxiv.org/pdf/2403.01289v2 |
| 01:48 | main | https://arxiv.org/pdf/2608.08847v3 |
| 01:48 | main | https://arxiv.org/pdf/2609.19145v1 |
| 01:48 | main | https://arxiv.org/pdf/2612.11146v1 |
| 01:48 | main | https://raw.githubusercontent.com/google-research/bert/master/tokenization.py |
| 01:48 | main | https://raw.githubusercontent.com/huggingface/tokenizers/v0.21.0/tokenizers/src/pre_tokenizers/byte_level.rs |
| 01:48 | main | https://raw.githubusercontent.com/huggingface/tokenizers/v0.21.0/tokenizers/src/pre_tokenizers/metaspace.rs |
| 01:48 | main | https://raw.githubusercontent.com/openai/gpt-2/master/src/encoder.py |
| 01:55 | main | https://aclanthology.org/2020.findings-emnlp.414 |
| 01:55 | main | https://aclanthology.org/2021.emnlp-main.161 |
| 01:55 | main | https://aclanthology.org/2022.emnlp-main.786 |
| 01:55 | main | https://aclanthology.org/2023.acl-long.284 |
| 01:55 | main | https://aclanthology.org/2024.acl-short.73 |
| 01:55 | main | https://aclanthology.org/2024.cawl-1.4 |
| 01:55 | main | https://aclanthology.org/2024.emnlp-main.1020 |
| 01:55 | main | https://aclanthology.org/2024.emnlp-main.202 |
| 01:55 | main | https://aclanthology.org/2024.emnlp-main.40 |
| 01:55 | main | https://aclanthology.org/2026.findings-acl.316 |
| 01:55 | main | https://aclanthology.org/D18-2012 |
| 01:55 | main | https://aclanthology.org/N07-1048 |
| 01:55 | main | https://aclanthology.org/P16-1162 |
| 01:55 | main | https://aclanthology.org/P18-1007 |
| 01:55 | main | https://arxiv.org/abs/1609.07843 |
| 01:55 | main | https://arxiv.org/abs/1609.08144 |
| 01:55 | main | https://arxiv.org/abs/2112.10508 |
| 01:55 | main | https://arxiv.org/abs/2208.01561 |
| 01:55 | main | https://arxiv.org/abs/2309.11197 |
| 01:55 | main | https://arxiv.org/abs/2404.08335 |
| 01:55 | main | https://arxiv.org/abs/2601.09039 |
| 01:55 | main | https://arxiv.org/abs/2605.13485 |
| 01:55 | main | https://arxiv.org/abs/2608.08847 |
| 01:55 | main | https://arxiv.org/abs/2609.19145 |
| 01:55 | main | https://arxiv.org/abs/2612.11146 |
| 01:55 | main | https://cocosci.princeton.edu/papers/Meylan2024a.pdf |
| 01:55 | main | https://colala.berkeley.edu/papers/mahowald2018word.pdf |
| 01:55 | main | https://doi.org/10.1006/csla.1999.0128 |
| 01:55 | main | https://doi.org/10.1109/18.87000 |
| 01:55 | main | https://doi.org/10.1109/icassp.1995.479394 |
| 01:55 | main | https://ftp.math.utah.edu/pub/tex/bib/idx/cccuj/12/2/23_z.html |
| 01:55 | main | https://github.com/google-research/bert/blob/master/tokenization.py |
| 01:55 | main | https://github.com/google/sentencepiece |
| 01:55 | main | https://github.com/google/sentencepiece/issues/575 |
| 01:55 | main | https://github.com/huggingface/tokenizers/tree/v0.21.0 |
| 01:55 | main | https://github.com/openai/gpt-2/blob/master/src/encoder.py |
| 01:55 | main | https://github.com/rsennrich/subword-nmt |
| 01:55 | main | https://huggingface.co/datasets/sedthh/gutenberg_english |
| 01:55 | main | https://proceedings.mlr.press/v267/vieira25b.html |
| 01:55 | main | https://www.isca-archive.org/sltu_2014/tarjan14_sltu.html |
| 02:05 | main | https://aclanthology.org/P18-1007.pdf |
