# Novelty check: end-of-word markers in tokenizer comparisons

## Summary

This web-only novelty check examined five claims from a small NLP study that compares BPE and unigram tokenizers under count-based n-gram models on isolated English words, varying the end-of-word marker convention. The study asks whether the choice of tokenizer measurably changes how well a subword n-gram baseline predicts English word frequencies, and whether the marker convention can reverse which tokenizer wins.

All five claims received the verdict "partly reported". Claim 1 (the marker convention changes the cross-entropy gap and can reverse the winner) has high confidence of being at least partly reported and moderate confidence that no single work has the full crossing of marker convention, BPE vs unigram, count-based n-gram model and held-out likelihood. The closest work is Smit et al. 2021 [1], which varied marker styles with Morfessor and character units in Finnish speech recognition, and Land and Meister 2026 [3], which compared BPE and a unigram-type trainer under boundary marker schemes with a neural model. Claim 2 (lone-marker rates differ sharply between tokenizers) is partly reported at moderate-low confidence, with only single examples and no measured rates found in the searches listed. Claim 3 (greedy longest match on a unigram vocabulary beats both standard tokenizers at equal stored n-grams) is partly reported at moderate confidence, because Uzan et al. 2024 [7] tested greedy inference on intrinsic measures but no work found in the searches listed measured held-out likelihood under an n-gram model. Claim 4 (equal vocabulary and equal stored n-grams give opposite winners) is partly reported at moderate confidence, because Varjokallio et al. 2013 [8] showed that segmenter ranking changes with model size but not for BPE vs unigram. Claim 5 (the gap is small next to the gain over a character model) is partly reported at moderate-high confidence, because Smit et al. 2021 [1] state the segmentation method has a minor effect on speech recognition, though they give no share-of-gain figure.

Several corrections to the study's earlier citations were needed: BPE merging should be cited to Sennrich et al. 2016 [10] and Gage 1994 [30], not to Bostrom and Durrett; Hirsimäki et al. 2006 [19] write word breaks as "#", not as a tag; and the Erdogan et al. arXiv preprint and IEEE ISIT paper are one work [36].

The check ran in English only, screened forward citations by title, and did not read Smit's 2019 doctoral thesis (bot check on the repository), the Gage 1994 article itself or the smoothing papers [31][32][33]. Sources [22][24][26][28][34][40][45] were read as abstracts or little more, and [30][31][32][33][35] as records only. Not checked: a passage quoted from [2] (Improved Subword Modeling for WFST-Based Speech Recognition) and [3] (Explicit Boundary Markers for Subword Vocabularies) and [6] (Improving Tokenisation by Alternative Treatment of Spaces) and [7] (Greed is All You Need: An Evaluation of Tokenizer Inference Methods) and [9] (Analysis of Morph-Based Speech Recognition and the Modeling of Out-of-Vocabulary Words Across Languages) was not found there, so what rests on those sources alone is unconfirmed.

## Research Findings

Claim 1 (marker convention changes the cross-entropy gap): PARTLY REPORTED, high confidence for partial overlap, moderate confidence that no single work has the full crossing. Smit et al. 2021 [1] varied marker styles with Morfessor units, n-gram models and perplexity in Finnish; in their Table 3(c) the Morfessor setting with the lowest perplexity changes with marker style (our reading, not their claim, and only approximately comparable). Land and Meister 2026 [3] compared BPE and MinGram under boundary marker schemes with a neural model. Neither work combines all four ingredients: marker convention varied, BPE vs unigram tokenizer, count-based n-gram model and held-out likelihood. Jacobs and Pinter 2022 [4] tested word-initial vs word-final marking with a bigram model but only for the unigram tokenizer. If the concurrent experiment confirms the claim, safe wording is: marker convention is known to matter in subword n-gram modelling for speech recognition and in tokenizer studies; what was not found is a measurement of how the BPE-versus-unigram cross-entropy gap under count-based n-gram models depends on it.

Claim 2 (lone-marker rates): PARTLY REPORTED, moderate-low confidence. The SentencePiece README [12] shows one example where a unigram model emits a lone marker, and Uzan et al. 2024 [7] show a segmentation where the boundary symbol stands apart. No work found in the searches listed counts how often unigram vs BPE emits a lone marker by word types or word tokens.

Claim 3 (greedy longest match beats both tokenizers at equal stored n-grams): PARTLY REPORTED, moderate confidence. Uzan et al. [7] found that greedy inference methods work well on intrinsic measures for a UnigramLM vocabulary, but trained no language model. JOLT (Singh et al. 2026 [26], abstract only) learns vocabularies for greedy longest match and reports compression only. No work found in the searches listed measured held-out likelihood under an n-gram model for this segmentation.

Claim 4 (equal vocabulary and equal stored n-grams give opposite winners): PARTLY REPORTED, moderate confidence. Varjokallio et al. 2013 [8] showed that the ranking of segmenters changes with model size in Finnish. Smit et al. 2017 [2] matched about 40 million n-gram contexts across segmenters. The specific reversal between equal-vocabulary matching and equal-stored-n-gram matching for BPE vs unigram was not found.

Claim 5 (gap is small relative to the gain over a character model): PARTLY REPORTED, moderate-high confidence. Smit et al. 2021 [1] state that "the actual segmentation method has only a minor effect on the speech recognition performance" when language model size and context length are tuned to a comparable level. Yavuz et al. [5] show small absolute differences in bits per byte between BPE and UnigramLM but give no character baseline. No work found in the searches listed states a share-of-gain figure.

The convention table (section 3 of the report) documents how tools and papers mark word boundaries, covering SentencePiece [12][13], GPT-2 [15], BERT [16], GNMT [17], subword-nmt [10][11] and Hugging Face tokenizers [18]. Sennrich et al. 2016 / subword-nmt before version 0.2 [10][11] matches the study's optional word-final marker exactly; SentencePiece's treat_whitespace_as_suffix option [12] is the closest other match (that it can merge is our inference).

Corrections that matter for the study: cite BPE merging to Sennrich et al. 2016 [10] and Gage 1994 [30], not Bostrom and Durrett; Bostrom and Durrett [20] say the unigram method "matches or outperforms" BPE, not that it is strictly better; Hirsimäki et al. 2006 [19] write "#" for word breaks, not a tag; and Erdogan et al. [36] is one paper, not two.

Not read: Smit's 2019 Aalto doctoral thesis (bot check), Gage 1994, smoothing papers [31][32][33]. Read as abstracts or little more: [22][24][26][28][34][40][45]. Records only: [30][31][32][33][35]. Searches were in English; forward citations were screened by title only.

Not checked: a passage quoted from [2] (Improved Subword Modeling for WFST-Based Speech Recognition) and [3] (Explicit Boundary Markers for Subword Vocabularies) and [6] (Improving Tokenisation by Alternative Treatment of Spaces) and [7] (Greed is All You Need: An Evaluation of Tokenizer Inference Methods) and [9] (Analysis of Morph-Based Speech Recognition and the Modeling of Out-of-Vocabulary Words Across Languages) was not found there, so what rests on those sources alone is unconfirmed.

## Sources

[1] [Advances in subword-based HMM-DNN speech recognition across languages](https://acris.aalto.fi/ws/portalfiles/portal/52484122/ELEC_Smit_Advances_in_Subword_based_CSL.pdf) (Peter Smit, Sami Virpioja, Mikko Kurimo; 2021) — Smit, Virpioja and Kurimo 2021. Subword speech recognition across languages with varied marker styles and Morfessor/character n-gram models. Full text.

> When we compare the speech recognition results with the perplexity values on the same development set (Table 3c), we see that they do not follow the same pattern.

Locator: sec. 3.2, Table 3(c)

> The language model perplexities reported in the experiments are normalized on the number of words

Locator: sec. 3.1.4

> the actual segmentation method has only a minor effect on the speech recognition performance

Locator: sec. 2

[2] [Improved Subword Modeling for WFST-Based Speech Recognition](https://www.isca-archive.org/interspeech_2017/smit17_interspeech.pdf) (Peter Smit, Sami Virpioja, Mikko Kurimo; 2017) — Smit, Virpioja and Kurimo 2017. Subword speech recognition comparing BPE, Morfessor and others at matched n-gram context sizes. Full text.

[3] [Explicit Boundary Markers for Subword Vocabularies](https://arxiv.org/abs/2608.08847) (Sander Land, Clara Meister; 2026) — Land and Meister 2026. Boundary marker schemes for BPE and MinGram with a neural model, three seeds, English/Korean/Russian. Full text.

[4] [Lost in Space Marking](https://arxiv.org/abs/2208.01561) (Cassandra L. Jacobs, Yuval Pinter; 2022) — Jacobs and Pinter 2022. Word-initial vs word-final marking for the unigram tokenizer with a bigram model and perplexity. Full text.

> a Unigram LM tokenizer trained on pre-tokenized English text is better off marking the word-initial token, while one trained on raw text benefits from marking word ends.

Locator: abstract

[5] [Objective vs. Search: Decomposing What Makes a Good Tokeniser](https://arxiv.org/abs/2609.19145) (Ahmetcan Yavuz, Clara Meister, Tiago Pimentel; 2026) — Yavuz, Meister and Pimentel 2026. Objective vs search for tokenizers; Llama-style models up to 1B parameters; BPE beats UnigramLM in English bits per byte. Full text.

> the search procedure—not the objective—is the dominant factor

Locator: abstract

> All four are trained with an identical preprocessing pipeline

Locator: sec. 6

[6] [Improving Tokenisation by Alternative Treatment of Spaces](https://aclanthology.org/2022.emnlp-main.786) (Edward Gow-Smith, Harish Tayyar Madabushi, Carolina Scarton, Aline Villavicencio; 2022) — Gow-Smith et al. 2022. Spaces as always-separate tokens for BPE and unigram; transformer downstream tasks, no perplexity. Full text searched.

[7] [Greed is All You Need: An Evaluation of Tokenizer Inference Methods](https://aclanthology.org/2024.acl-short.73) (Omri Uzan, Craig W. Schmidt, Chris Tanner, Yuval Pinter; 2024) — Uzan, Schmidt, Tanner and Pinter 2024. Greedy and other inference methods on UnigramLM vocabularies; intrinsic measures only, no language model. Full text.

[8] [Learning a subword vocabulary based on unigram likelihood](http://users.ics.aalto.fi/svirpioj/online-papers/varjokallio2013asru.pdf) (Matti Varjokallio, Mikko Kurimo, Sami Virpioja; 2013) — Varjokallio, Kurimo and Virpioja 2013. Unigram likelihood as vocabulary criterion; segmenter ranking changes with model size; Finnish. Full text.

> G1G and Morfessor LW perform better than baseline Morfessor method except for the smallest models.

Locator: sec. 3.4

[9] [Analysis of Morph-Based Speech Recognition and the Modeling of Out-of-Vocabulary Words Across Languages](https://aclanthology.org/N07-1048) (Mathias Creutz, Teemu Hirsimäki, Mikko Kurimo, Antti Puurula, Janne Pylkkönen, Vesa Siivola, Matti Varjokallio, Ebru Arisoy, Murat Saraçlar, Andreas Stolcke; 2007) — Creutz et al. 2007. Morph-based speech recognition across languages; morph n-gram models at roughly matched parameter budgets. Full text.

[10] [Neural Machine Translation of Rare Words with Subword Units](https://aclanthology.org/P16-1162) (Rico Sennrich, Barry Haddow, Alexandra Birch; 2016) — Sennrich, Haddow and Birch 2016. BPE for neural machine translation; introduced the word-final end-of-word symbol. Full text searched.

[11] [subword-nmt repository README](https://github.com/rsennrich/subword-nmt) — subword-nmt repository README. Documents the end-of-word token and its change from separate to fused in version 0.2. Full text.

[12] [SentencePiece repository README and training options](https://github.com/google/sentencepiece) — SentencePiece repository README and options. Documents the default word-initial meta symbol and treat_whitespace_as_suffix option. Full text.

> ['▁I', '▁saw', '▁a', '▁girl', '▁with', '▁a', '▁', 'te', 'le', 's', 'c', 'o', 'pe', '.']

Locator: README.md, line 54

[13] [SentencePiece: A simple and language independent subword tokenizer and detokenizer for Neural Text Processing](https://aclanthology.org/D18-2012) (Taku Kudo, John Richardson; 2018) — Kudo and Richardson 2018. SentencePiece library paper describing whitespace escaping and subword tokenization. Full text.

[14] [Subword Regularization: Improving Neural Network Translation Models with Multiple Subword Candidates](https://aclanthology.org/P18-1007) (Taku Kudo; 2018) — Kudo 2018. Unigram tokenizer and subword regularization; vocabulary built by iterative pruning. Full text, relevant section.

[15] [GPT-2 encoder.py](https://github.com/openai/gpt-2/blob/master/src/encoder.py) — GPT-2 encoder.py. Source code showing byte-level word-initial marking with the GPT-2 regex. Source code read.

[16] [BERT tokenization.py](https://github.com/google-research/bert/blob/master/tokenization.py) — BERT tokenization.py. Source code showing the "##" continuation prefix for WordPiece. Source code read.

[17] [Google's Neural Machine Translation System: Bridging the Gap between Human and Machine Translation](https://arxiv.org/abs/1609.08144) (Yonghui Wu, Mike Schuster, Zhifeng Chen, Quoc V. Le, Mohammad Norouzi, Wolfgang Macherey, Maxim Krikun, Yuan Cao, Qin Gao, Klaus Macherey, Jeff Klingner, Apurva Shah, Melvin Johnson, Xiaobing Liu, Łukasz Kaiser, Stephan Gouws, Yoshikiyo Kato, Taku Kudo, Hideto Kazawa, Keith Stevens, George Kurian, Nishant Patil, Wei Wang, Cliff Young, Jason Smith, Jason Riesa, Alex Rudnick, Oriol Vinyals, Greg Corrado, Macduff Hughes, Jeffrey Dean; 2016) — Wu et al. 2016 (GNMT). Word-initial underscore marking described in the neural machine translation system. Full text, relevant section.

[18] [Hugging Face tokenizers source code, tag v0.21.0](https://github.com/huggingface/tokenizers/tree/v0.21.0) — Hugging Face tokenizers v0.21.0 source. Boundary options: end_of_word_suffix, continuing_subword_prefix, ByteLevel, Metaspace. Source code read.

[19] [Unlimited vocabulary speech recognition with morph language models applied to Finnish](https://aaltodoc.aalto.fi/server/api/core/bitstreams/b9490c4e-2504-417e-a2d8-0081ad2704c7/content) (Teemu Hirsimäki, Mathias Creutz, Vesa Siivola, Mikko Kurimo, Sami Virpioja, Janne Pylkkönen; 2006) — Hirsimäki et al. 2006. Word boundaries as separate "#" units in morph n-gram models for Finnish speech recognition. Full text.

[20] [Byte Pair Encoding is Suboptimal for Language Model Pretraining](https://aclanthology.org/2020.findings-emnlp.414) (Kaj Bostrom, Greg Durrett; 2020) — Bostrom and Durrett 2020. Unigram tokenization matches or outperforms BPE on fine-tuned downstream tasks. Full text.

[21] [Tokenization via Language Modeling: the Role of Preceding Text](https://aclanthology.org/2024.cawl-1.4) (Rastislav Hronsky, Emmanuel Keuleers; 2024) — Hronsky and Keuleers 2024. Count-based n-gram models over word, Morfessor and BPE segmentations in English, Turkish, Chinese. Full text.

[22] [Leading Whitespaces of Language Models' Subword Vocabulary Pose a Confound for Calculating Word Probabilities](https://aclanthology.org/2024.emnlp-main.202) (Byung-Doh Oh, William Schuler; 2024) — Oh and Schuler 2024. Leading whitespaces make word probabilities ill-defined under subword models. Abstract only.

[23] [How to Compute the Probability of a Word](https://aclanthology.org/2024.emnlp-main.1020) (Tiago Pimentel, Clara Meister; 2024) — Pimentel and Meister 2024. Correcting word probability computation affects measured outcomes in comprehension studies. Full text, relevant section.

[24] [Word Forms Are Structured for Efficient Use](https://colala.berkeley.edu/papers/mahowald2018word.pdf) (Kyle Mahowald, Isabelle Dautriche, Edward Gibson, Steven T. Piantadosi; 2018) — Mahowald et al. 2018. More frequent word forms are more orthographically well-formed across 96 languages. Abstract only.

[25] [Word Forms Reflect Trade-Offs Between Speaker Effort and Robust Listener Recognition](https://cocosci.princeton.edu/papers/Meylan2024a.pdf) (Stephan C. Meylan, Thomas L. Griffiths; 2024) — Meylan and Griffiths 2024. Phonotactic probability correlates with word frequency more than word length across 13 languages. Full text, relevant parts.

[26] [Joint Optimization for Greedy Longest-match Tokenization](https://arxiv.org/abs/2607.23362) (Adhiraj Singh, Deepanshu Mody, Ghina Al Shdaifat, Hamza Alshamy, Adam Wiemerslage, Varshini Reddy, Craig W. Schmidt; 2026) — Singh et al. 2026 (JOLT). Learns vocabularies for greedy longest match; reports compression only. Abstract only.

[27] [A bilingual study on the prediction of morph-based improvement](https://www.isca-archive.org/sltu_2014/tarjan14_sltu.pdf) (Balázs Tarján, Tibor Fegyó, Péter Mihajlik; 2014) — Tarján, Fegyó and Mihajlik 2014. Two boundary schemes with Morfessor and n-gram models in Hungarian and Romanian speech recognition. Full text.

[28] [Tokenization and the Noiseless Channel](https://aclanthology.org/2023.acl-long.284) (Vilém Zouhar, Clara Meister, Juan Gastaldi, Li Du, Mrinmaya Sachan, Ryan Cotterell; 2023) — Zouhar et al. 2023. Rényi efficiency correlates with translation quality better than compressed length. Abstract and hypothesis section.

[29] [Tokenization Is More Than Compression](https://aclanthology.org/2024.emnlp-main.40) (Craig W. Schmidt, Varshini Reddy, Haoran Zhang, Alec Alameddine, Omri Uzan, Yuval Pinter, Chris Tanner; 2024) — Schmidt et al. 2024. More compression does not give better downstream results; pre-tokenization matters. Full text searched.

[30] [A New Algorithm for Data Compression](https://ftp.math.utah.edu/pub/tex/bib/idx/cccuj/12/2/23_z.html) (Philip Gage; 1994) — Gage 1994. Original BPE data compression algorithm. Index record only.

[31] [An empirical study of smoothing techniques for language modeling](https://doi.org/10.1006/csla.1999.0128) (Stanley F. Chen, Joshua Goodman; 1999) — Chen and Goodman 1999. Empirical study of smoothing techniques for language modelling. Record only.

[32] [Improved backing-off for M-gram language modeling](https://doi.org/10.1109/icassp.1995.479394) (R. Kneser, H. Ney; 1995) — Kneser and Ney 1995. Improved backing-off for n-gram language modelling. Record only.

[33] [The zero-frequency problem: estimating the probabilities of novel events in adaptive text compression](https://doi.org/10.1109/18.87000) (I. H. Witten, T. C. Bell; 1991) — Witten and Bell 1991. The zero-frequency problem in adaptive text compression. Record only.

[34] [Pointer Sentinel Mixture Models](https://arxiv.org/abs/1609.07843) (Stephen Merity, Caiming Xiong, James Bradbury, Richard Socher; 2016) — Merity et al. 2016. Pointer sentinel mixture models; introduced the WikiText dataset. Abstract only.

[35] [Between words and characters: A Brief History of Open-Vocabulary Modeling and Tokenization in NLP](https://arxiv.org/abs/2112.10508) (Sabrina J. Mielke, Zaid Alyafeai, Elizabeth Salesky, Colin Raffel, Manan Dey, Matthias Gallé, Arun Raja, Chenglei Si, Wilson Y. Lee, Benoît Sagot, Samson Tan; 2021) — Mielke et al. 2021. Survey of open-vocabulary modelling and tokenization in NLP. Record only.

[36] [An Information-Theoretic Perspective on LLM Tokenizers](https://arxiv.org/abs/2601.09039) (Mete Erdogan, Abhiram Gorle, Shubham Chandak, Mert Pilanci, Tsachy Weissman; 2026) — Erdogan et al. 2026. Information-theoretic analysis of tokenizer behaviour; token-context entropies for BPE, Unigram, WordPiece. Full text of preprint.

[37] [Effective Context in Transformers: An Analysis of Fragmentation and Tokenization](https://arxiv.org/abs/2605.13485) (Amirmehdi Jafari Fesharaki, Mohammadamin Rami, Aslan Tchamkerten; 2026) — Fesharaki, Rami and Tchamkerten 2026. Splitting symbols can hurt finite-context prediction; tokenization can extend effective context. Full text.

[38] [Toward a Theory of Tokenization in LLMs](https://arxiv.org/abs/2404.08335) (Nived Rajaraman, Jiantao Jiao, Kannan Ramchandran; 2024) — Rajaraman et al. 2024. Unigram models over tokens can be near optimal on Markov sources (proved); character-level result observed. Full text.

[39] [Language Models over Canonical Byte-Pair Encodings](https://proceedings.mlr.press/v267/vieira25b.html) (Tim Vieira, Tianyu Liu, Clemente Pasti, Yahya Emara, Brian DuSell, Benjamin LeBrun, Mario Giulianelli, Juan Luis Gastaldi, Timothy J. O'Donnell, Ryan Cotterell; 2025) — Vieira et al. 2025. Fixing non-canonical BPE token strings improves held-out likelihood. Full text.

[40] [You should evaluate your language model on marginal likelihood over tokenisations](https://aclanthology.org/2021.emnlp-main.161) (Kris Cao, Laura Rimell; 2021) — Cao and Rimell 2021. Language models should be evaluated on marginal likelihood over tokenisations. Abstract only.

[41] [Which Pieces Does Unigram Tokenization Really Need?](https://aclanthology.org/2026.findings-acl.316) (Sander Land, Yuval Pinter; 2026) — Land and Pinter 2026. Guide to unigram training; a simpler variant trades training loss for compression. Preprint read.

[42] [On Growing and Pruning Kneser-Ney Smoothed N-Gram Models](http://users.ics.aalto.fi/vsiivola/papers/vari_lehti.pdf) (Vesa Siivola, Teemu Hirsimäki, Sami Virpioja; 2007) — Siivola, Hirsimäki and Virpioja 2007. Growing and pruning Kneser-Ney n-gram models. Full text searched.

[43] [Project Gutenberg eBooks in English (Hugging Face dataset card)](https://huggingface.co/datasets/sedthh/gutenberg_english) (sedthh) — sedthh Gutenberg English dataset card on Hugging Face. Last modified 2023. Dataset card.

[44] [The Languini Kitchen: Enabling Language Modelling Research at Different Scales of Compute](https://arxiv.org/abs/2309.11197) (Aleksandar Stanić, Dylan Ashley, Oleg Serikov, Louis Kirsch, Francesco Faccio, Jürgen Schmidhuber, Thomas Hofmann, Imanol Schlag; 2023) — Stanić et al. 2023 (Languini kitchen). No significant difference in language modelling between unigram and BPE at vocabulary 32,768. Full text, relevant section.

[45] [Where to cut, how deep: BPE and Unigram-LM on chemistry SMILES](https://arxiv.org/abs/2607.05691) (Hunter Heidenreich; 2026) — Heidenreich 2026. BPE vs unigram under two boundary policies on chemistry SMILES; trains no language models. Abstract only.

[46] [Morpheme Boundary Marker Placement in Korean-English Neural Machine Translation](https://arxiv.org/abs/2612.11146) (Jimin Ha, Sumin An, Heeyoul Choi; 2026) — Ha, An and Choi 2026. Marker placement with BPE in Korean-English translation; BLEU differences at most 0.24 points. Full text.

[47] [SentencePiece issue 575 (user report)](https://github.com/google/sentencepiece/issues/575) (2020) — SentencePiece issue 575 (2020). User report that forcing a separate marker doubled token count and gave worse results. Issue thread.

## Verification

Numbered citations resolve to unique listed sources. Passage checks test text occurrence, not claim truth or entailment. Author/year metadata and locators are not independently verified. Details: `research_verification.json`.

- Source [1]: text found — When we compare the speech recognition results with the perplexity values on the same development se
- Source [1]: text found — The language model perplexities reported in the experiments are normalized on the number of words
- Source [1]: text found — the actual segmentation method has only a minor effect on the speech recognition performance
- Source [4]: text found — a Unigram LM tokenizer trained on pre-tokenized English text is better off marking the word-initial 
- Source [5]: text found — the search procedure—not the objective—is the dominant factor
- Source [5]: text found — All four are trained with an identical preprocessing pipeline
- Source [8]: text found — G1G and Morfessor LW perform better than baseline Morfessor method except for the smallest models.
- Source [12]: text found — ['▁I', '▁saw', '▁a', '▁girl', '▁with', '▁a', '▁', 'te', 'le', 's', 'c', 'o', 'pe', '.']

## Follow-up Questions

- Does the marker convention change the BPE-versus-unigram ranking under a neural language model at matched parameter budgets?
- How often does the unigram tokenizer emit a lone end-of-word marker compared with BPE, measured across vocabulary sizes and languages?
- Does greedy longest match on a unigram vocabulary improve held-out likelihood under models larger than count-based n-gram models?

---
*Generated by AI Inventor Pipeline*
