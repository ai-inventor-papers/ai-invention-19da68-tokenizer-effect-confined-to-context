#!/usr/bin/env bash
# Re-download the main pages and PDFs quoted in research_report.md into scratch/sources/.
# Usage (from this folder): bash restore_sources.sh
# Search result dumps are not restored here; re-run the queries listed in search_log.md.
set -u
out="scratch/sources"
mkdir -p "$out"
get() {  # get <file name> <url>
  if curl -sSfL --max-time 120 -A research-client -o "$out/$1" "$2"; then echo "ok   $1"; else echo "FAIL $1 $2"; fi
  sleep 1
}
get smit2021.pdf     https://acris.aalto.fi/ws/portalfiles/portal/52484122/ELEC_Smit_Advances_in_Subword_based_CSL.pdf
get smit2017.pdf     https://www.isca-archive.org/interspeech_2017/smit17_interspeech.pdf
get land_meister.pdf https://arxiv.org/pdf/2608.08847v3
get jacobs.pdf       https://arxiv.org/pdf/2208.01561v1
get yavuz.pdf        https://arxiv.org/pdf/2609.19145v1
get gowsmith.pdf     https://aclanthology.org/2022.emnlp-main.786.pdf
get uzan.pdf         https://arxiv.org/pdf/2403.01289v2
get varjokallio.pdf  http://users.ics.aalto.fi/svirpioj/online-papers/varjokallio2013asru.pdf
get creutz2007.pdf   https://aclanthology.org/N07-1048.pdf
get sennrich.pdf     https://aclanthology.org/P16-1162.pdf
get kudo_richardson.pdf https://aclanthology.org/D18-2012.pdf
get wu2016.pdf       https://arxiv.org/pdf/1609.08144v2
get hirsimaki2006.pdf https://aaltodoc.aalto.fi/server/api/core/bitstreams/b9490c4e-2504-417e-a2d8-0081ad2704c7/content
get tarjan2014.pdf   https://www.isca-archive.org/sltu_2014/tarjan14_sltu.pdf
get hronsky.pdf      https://aclanthology.org/2024.cawl-1.4.pdf
get bostrom.pdf      https://aclanthology.org/2020.findings-emnlp.414.pdf
get korean.pdf       https://arxiv.org/pdf/2612.11146v1
get subword_nmt_README.md https://raw.githubusercontent.com/rsennrich/subword-nmt/master/README.md
get sentencepiece_README.md https://raw.githubusercontent.com/google/sentencepiece/master/README.md
get sentencepiece_options.md https://raw.githubusercontent.com/google/sentencepiece/master/doc/options.md
get gpt2_encoder.py  https://raw.githubusercontent.com/openai/gpt-2/master/src/encoder.py
get bert_tokenization.py https://raw.githubusercontent.com/google-research/bert/master/tokenization.py
get hf_byte_level.rs https://raw.githubusercontent.com/huggingface/tokenizers/v0.21.0/tokenizers/src/pre_tokenizers/byte_level.rs
get hf_metaspace.rs  https://raw.githubusercontent.com/huggingface/tokenizers/v0.21.0/tokenizers/src/pre_tokenizers/metaspace.rs
