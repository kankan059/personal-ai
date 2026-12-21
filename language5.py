"""Per-turn language routing. Never re-run an earlier command."""
import re
HINDI=re.compile(r'[\u0900-\u097f]|\b(?:kya|kiya|kyu|kyun|kiyu|kaise|kese|kitni|kitna|hai|hain|kaun|karo|karna|bhai|mera|meri|mere|batao|bata|kholo|mujhe|tum|tumhe|sunao|nahi|nehi|raha|rahi|haan|rakho|phir|fir|samjha\w*|mein|chahiye|sahiye|iska|bhi|bolo|bolna|hoon|hu|kaam|aur|thoda|thik|accha|achha|theek|matlab|aise|waise|hoga|wala|wali|hota|hoti|karta|karti|apna|yaar|ka|ki|ke|ko|se|ye|yeh|jab|agar|ek|toh|kar|tumhara|naam|abhi|ab|bataiye|bataoge|dekho|likho|bilkul|aap|jaisa|jaise|jabki|lekin|liye|tha|thi|gaya|gayi|sakte|sakta|sakti|ho|kyunki)\b|\b(?:answer|reply|jawa?b|bata|bol|samjha) (?:de|do|kar)\b',re.I)
MIX=r'(?:h[i]?nglish|hinglis|हिंग्लिश)'
def explicit(q):
    q=q.lower()
    if re.search(r'\b(?:in english|english (?:me|mein|only)|reply english|answer english)\b',q):return 'en'
    if re.search(r'\b'+MIX+r'\b',q) and not re.search(r'what is hinglish|meaning of hinglish',q):return 'mix'
    return ''
def english(q,history=None):
    chosen=explicit(q)
    if chosen:return chosen=='en'
    if HINDI.search(q):return False
    if history and re.fullmatch(r'(?i)(?:more|continue|example|next|why|ok|yes|go on|details|day \d+|joke)[ .?!]*',q):
        for m in reversed(history):
            if m['role']=='user' and len(m['content'].split())>1:return english(m['content'])
    return True
def switch(q):
    return bool(explicit(q) and re.fullmatch(r'(?i)(?:bhai|please|pls|tell|say|explain|ab|sirf|bas|in|english|'+MIX+r'|me|mein|answer|do|de|reply|bolo|bol|batao|samjhao|karo|likho|only|give|the|it|again|[\s,.!?])+',q))
def question(q,history):
    if not switch(q):return q
    for m in reversed(history or []):
        if m['role']=='user' and not switch(m['content']):
            return 'Re-answer this previous question in the requested language. Do not perform actions. Question: '+m['content'][:1500]
    return ''
GUIDE=' Write all prose in conversational Roman Hinglish. Hindi grammar in Latin letters mixed with English technical terms. Example style: Isko samajhne ke liye ek example dekhte hain. Avoid pure English and Devanagari. Give a complete answer with steps and an example for learning questions.'
def wrong(answer,en):
    prose=re.sub(r'```.*?```|`[^`]+`','',answer,flags=re.S)
    if en:return bool(re.search(r'[\u0900-\u097f]',prose))
    return len(prose.split())>=5 and not HINDI.search(prose)
