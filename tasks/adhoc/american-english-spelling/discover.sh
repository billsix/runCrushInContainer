#!/usr/bin/env bash
# List the candidate British spellings in this repository's own prose, as
# "count word" lines, most frequent first. Run from anywhere in the repository:
#
#   bash tasks/adhoc/american-english-spelling/discover.sh > \
#       tasks/adhoc/american-english-spelling/data/words.txt
#
# Not searched: archived tasks and review records (they are records), the vendored
# Emacs packages, the licence texts, and this task's own files, which quote the
# British forms on purpose.
set -uo pipefail
cd "$(git rev-parse --show-toplevel)" || exit 1

# One alternative per pattern, each matching a whole word, case ignored:
#   -our endings       colour, behaviour, favourite, neighbouring
#   -ise / -yse verbs  organise, initialised, normalisation, analyse (and the words
#                      that are -ise in both varieties, which the fix skips by a list)
#   -re endings        centre, centred, fibre, metre, theatre, calibre
#   -ence nouns        licence, defence, offence, pretence
#   doubled l          travelled, modelling, labelled, cancelled, signalling
#   single l           fulfil, enrol, skilful, wilful, instalment
#   -ogue              catalogue, dialogue, analogue
#   single words       grey, programme, artefact, judgement, whilst, amongst, towards ...
pattern='\b('
pattern+='[a-z]*(colou|behaviou|favou|honou|labou|neighbou|flavou|humou|rumou|harbou|armou|vapou|endeavou|savou|vigou|rigou|odou|tumou|parlou|candou|clamou|glamou|demeanou|splendou|valou)r[a-z]*'
pattern+='|[a-z]{3,}(is|ys)(e|es|ed|ing|er|ers|ation|ations|able)'
pattern+='|(cent|fib|theat|calib|lit|sab|somb|spect|lust|meag)re[sd]?|centring|(kilo|centi|milli)?metres?'
pattern+='|(lic|def|off|pret)ences?'
pattern+='|[a-z]+(ell|all|ill|oll|ull)(ed|ing|er|ers|ors?)'
pattern+='|fulfil|fulfils|fulfilment|enrol|enrols|enrolment|skilful[a-z]*|wilful[a-z]*|instalments?'
pattern+='|(cata|dia|ana|mono|pro|epi)logues?'
pattern+='|grey[a-z]*|programmes?|artefacts?|(acknowledg|judg|abridg|lodg)ements?|whilst|amongst|towards'
pattern+='|learnt|spelt|dreamt|burnt|leapt|maths|tyres?|aluminium|plough[a-z]*|sceptic[a-z]*|cheques?'
pattern+='|manoeuv[a-z]*|ageing|cosy|storeys?|kerbs?|practis[a-z]*|speciality|orientat[a-z]*|moulds?'
pattern+='|draughts?|sulphur[a-z]*|enquir[a-z]*|jewellery|marvellous|woollen|counsell[a-z]*|doughnuts?'
pattern+='|[a-z]*(aemi|aeo|oeu|paed|aesth|aeth)[a-z]*|encyclopaedia|per cent|cancell[a-z]*|unshakeable|likeable|sizeable'
pattern+=')\b'

git grep -h -o -i -E "$pattern" -- . \
    ':(exclude)tasks/archive' \
    ':(exclude)tasks/review' \
    ':(exclude)tasks/adhoc/american-english-spelling' \
    ':(exclude)tasks/american-english-spelling.md' \
    ':(exclude)tasks/reference/american-english-spelling.md' \
    ':(exclude)*/.emacs.d/elpa/*' \
    ':(exclude)*.patch' \
    ':(exclude)LICENSE*' \
    ':(exclude)*/LICENSE*' |
    tr '[:upper:]' '[:lower:]' | sort | uniq -c | sort -k1,1nr -k2
