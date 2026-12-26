"""Hindi (Devanagari) to easy Hinglish in English letters, for on-screen captions.  romanise("आपकी कार") -> "aapki car" """

import re

V = dict(zip('अआइईउऊऋएऐओऔऑऍ', 'a aa i ee u oo ri e ai o au o e'.split()))
M = dict(zip('ािीुूृेैोौॉॅ', 'aa i ee u oo ri e ai o au o e'.split()))
C = dict(
    zip(
        'कखगघङचछजझञटठडढणतथदधनपफबभमयरलवशषसहळ',
        'k kh g gh n ch chh j jh n t th d dh n t th d dh n p f b bh m y r l v sh sh s h l'.split(),
    )
)
N = {'क': 'q', 'ख': 'kh', 'ग': 'g', 'ज': 'z', 'ड': 'd', 'ढ': 'dh', 'फ': 'f', 'य': 'y'}
PRE = {'क़': 'क़', 'ख़': 'ख़', 'ग़': 'ग़', 'ज़': 'ज़', 'ड़': 'ड़', 'ढ़': 'ढ़', 'फ़': 'फ़'}
# common words, and English words people write in Hindi letters
W = dict(
    l.split(':')
    for l in '''है:hai|हैं:hain|हूँ:hoon|हूं:hoon|में:mein|मैं:main|नहीं:nahi|नही:nahi|और:aur|यह:yeh|ये:ye|वह:woh|वो:wo|क्या:kya|क्यों:kyun|कैसे:kaise|से:se|को:ko|का:ka|की:ki|के:ke|पर:par|तो:to|भी:bhi|ही:hi|आप:aap|आपका:aapka|आपकी:aapki|आपके:aapke|आपको:aapko|हम:hum|अब:ab|तक:tak|लाख:lakh|हज़ार:hazaar|हजार:hazaar|करोड़:crore|रुपये:rupaye|रुपए:rupaye|पैसा:paisa|पैसे:paise|गाड़ी:gaadi|चाबी:chaabi|दो:do|एक:ek|तीन:teen|चार:chaar|पांच:paanch|पाँच:paanch|दस:das|बिना:bina|मत:mat|कर:kar|करो:karo|करें:karein|लिए:liye|गया:gaya|गई:gayi|हुआ:hua|हो:ho|था:tha|थी:thi|थे:the|कि:ki|जो:jo|सब:sab|कुछ:kuch|बहुत:bahut|अभी:abhi|घर:ghar|बैंक:bank|लोन:loan|कार:car|ईएमआई:EMI|इएमआई:EMI|टॉप:top|अप:up|पेपर:paper|पेपर्स:papers|डॉक्यूमेंट:document|डॉक्यूमेंट्स:documents|अप्लाई:apply|अप्रूवल:approval|कस्टमर:customer|ऑनलाइन:online|फोन:phone|फ़ोन:phone|मैसेज:message|वीडियो:video|बिज़नेस:business|बिजनेस:business|पर्सनल:personal|इंटरेस्ट:interest|रेट:rate|स्टेटमेंट:statement|क्रेडिट:credit|कार्ड:card|स्कोर:score|वैल्यू:value|मार्केट:market|ओनर:owner|ओनर्स:owners|डीएम:DM|कॉल:call|लिंक:link|कमेंट:comment|फॉलो:follow|शेयर:share|सेव:save|घंटे:ghante|घंटों:ghanton|दिन:din|महीने:mahine|साल:saal|रनिंग:running|एक्स्ट्रा:extra|फंड:fund|फंड्स:funds|फाइनेंस:finance|चेक:check|फ्री:free|गोल्ड:gold|होम:home|सिंपल:simple|प्रोसेस:process|टेंशन:tension|जरूरत:zaroorat|ज़रूरत:zaroorat|जरूरी:zaroori|ज़रूरी:zaroori|जरूर:zaroor|ज़रूर:zaroor|शुरू:shuru|शुरु:shuru|हजारों:hazaaron|हज़ारों:hazaaron|लाखों:laakhon|करोड़ों:croreon|ज्यादा:zyada|ज़्यादा:zyada|जिंदगी:zindagi|ज़िंदगी:zindagi|जल्दी:jaldi|बाद:baad|पहले:pehle|पहली:pehli|पहला:pehla|रहती:rehti|रहते:rehte|रहता:rehta|कहते:kehte|कहना:kehna|चाहिए:chahiye|इसलिए:isliye|क्योंकि:kyunki|लेकिन:lekin|मगर:magar|नए:naye|नई:nayi|कोई:koi|कई:kai|कीजिए:kijiye|दीजिए:dijiye|लीजिए:lijiye|टाइम:time|यूज:use|यूज़:use|अकाउंट:account|मेसेज:message|मैसेज:message|टीम:team|मर्ज:merge|सिंगल:single|इजी:easy|इज़ी:easy|परसेंट:percent|प्रतिशत:percent|पॉसिबल:possible|पॉसिबिलिटी:possibility|प्रॉब्लम:problem|सॉल्यूशन:solution|गूगल:Google|व्हाट्सएप:WhatsApp|वॉट्सऐप:WhatsApp|फेसबुक:Facebook|कंपनी:company|मैनेजर:manager|सर्विस:service|प्रोडक्ट:product|ऑफर:offer|डिस्काउंट:discount|प्राइस:price|कॉस्ट:cost|बजट:budget|प्रॉफिट:profit|लॉस:loss|सेल:sale|सेल्स:sales|मार्केटिंग:marketing|कंटेंट:content|क्रिएटर:creator|फॉलोअर्स:followers|व्यूज:views|पोस्ट:post|स्टोरी:story|फोटो:photo|कैमरा:camera|लैपटॉप:laptop|कंप्यूटर:computer|इंटरनेट:internet|एआई:AI|डेटा:data|फाइल:file|फॉर्म:form|डाउनलोड:download|अपलोड:upload|ट्रिक:trick|टिप:tip|टिप्स:tips|स्टेप:step|स्टेप्स:steps|गलती:galti|दोस्त:dost|दोस्तों:doston|इन्वेस्ट:invest|इन्वेस्टमेंट:investment|इंश्योरेंस:insurance|सेविंग्स:savings|प्रॉपर्टी:property|रेंट:rent|होटल:hotel|ट्रिप:trip|फ्लाइट:flight|टिकट:ticket|डॉक्टर:doctor|हॉस्पिटल:hospital|स्कूल:school|कॉलेज:college|एग्जाम:exam|जॉब:job|बॉस:boss|आईटीआर:ITR|पैन:PAN|आधार:Aadhaar|जीएसटी:GST|यूपीआई:UPI|एटीएम:ATM|एजी:easy|कीजिये:kijiye|दीजिये:dijiye|लीजिये:lijiye|या:ya|टौप:top|यानी:yaani|फिर:phir|ईज़ी:easy|ईजी:easy|इंस्टेंट:instant|भारत:Bharat|बाज़ार:bazaar|बाजार:bazaar|जमाना:zamana|फायदा:fayda|फायदे:fayde|विश्वास:vishwas|फूल:phool|फल:phal|फंस:phans|हलो:hello|हेलो:hello|हैलो:hello|मिनिट:minute|मिनट:minute|मिनिट्स:minutes|सेकंड:second|इंस्टाग्राम:Instagram|यूट्यूब:YouTube|रील:reel|रील्स:reels|बिल:bill|टैक्स:tax|सैलरी:salary|ऑफिस:office|मोबाइल:mobile|ऐप:app|वेबसाइट:website|नंबर:number|प्लान:plan|आइडिया:idea'''.split(
        '|'
    )
)
DIG = str.maketrans('०१२३४५६७८९', '0123456789')


def word(w):
    w = w.translate(DIG)
    for a, b in PRE.items():
        w = w.replace(a, b)
    if w in W:
        return W[w]
    if w.replace('ज़', 'ज').replace('फ़', 'फ') in W:
        return W[w.replace('ज़', 'ज').replace('फ़', 'फ')]
    out = []
    i = 0  # list of [consonants, vowel or None if silent-able]
    while i < len(w):
        ch = w[i]
        if ch in C:
            k = C[ch]
            j = i + 1
            if j < len(w) and w[j] == '़':
                k = N.get(ch, k)
                j += 1
            if j < len(w) and w[j] == '्':
                out.append([k, ''])
                j += 1
            elif j < len(w) and w[j] in M:
                out.append([k, M[w[j]]])
                j += 1
            else:
                out.append([k, 'A'])  # A = built-in "a", may be silent
            i = j
        elif ch in V:
            out.append(['', V[ch]])
            i += 1
        elif ch in 'ंँ':
            out.append(['n', ''])
            i += 1
        elif ch == 'ः':
            out.append(['h', ''])
            i += 1
        elif ch in '\u200c\u200d़्':
            i += 1
        else:
            out.append([ch, ''])
            i += 1
    if len(out) > 1 and out[-1][1] == 'A':
        out[-1][1] = ''
    for k in range(len(out) - 2, 0, -1):  # drop the silent "a" in the middle: करना -> karna
        if (
            out[k][1] == 'A'
            and out[k - 1][1] not in ('',)
            and out[k + 1][1] not in ('', 'A')
            and out[k + 1][0]
            and out[k][0] != 'n' + 'n'
        ):
            out[k][1] = ''
    for k, (c, v) in enumerate(out):  # सवाल -> sawaal
        if c == 'v' and v == 'aa':
            out[k][0] = 'w'
    syl = [k for k, (c, v) in enumerate(out) if v]
    if len(syl) >= 3:  # चलाने -> chalane, but काम stays kaam
        for k in syl[1:-1]:
            if out[k][1] == 'aa':
                out[k][1] = 'a'
    s = ''.join(c + ('a' if v == 'A' else v) for c, v in out)
    s = re.sub(r'aa$', 'a', s) if len(s) > 4 else s
    return re.sub(r'ee$', 'i', s) if len(s) > 3 else s


def romanise(t):
    return re.sub(r'[\u0900-\u0963\u0966-\u097f\u200c\u200d]+', lambda m: word(m.group()), t).replace(
        '।', '.'
    )


if __name__ == '__main__':
    import sys

    print(romanise(' '.join(sys.argv[1:]) or sys.stdin.read()))
